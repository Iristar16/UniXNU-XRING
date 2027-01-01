"""Isolated fault-injection test for a two-file artifact/stamp cache.
No external commands, external IO, actual compilation, linking or target builds.
Pass the public, pinned source file as an input; it is never bundled.
"""
import ast
import hashlib
import json
import sys
import tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

BLOB = "8d9243f80e6f0e08639126d0be2492a29ec85fa2"
SOURCE_COMMIT = "1d7dcc7b23c58ea0f9d7c0cff2c211b3d9e99767"
A, B = "mock-A", "mock-B"
def extract(path, candidate=False):
    raw = path.read_bytes()
    if hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest() != BLOB:
        raise ValueError("Unexpected source blob")
    tree = ast.parse(raw)
    fn, = [n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "build_cc_kext"]
    if candidate:
        # Single-writer experiment only; not an upstream patch or actual build.
        pos, = [i for i, node in enumerate(fn.body) if ast.unparse(node) == "pending.replace(out)"]
        fn.body.insert(pos, ast.parse("stamp.unlink(missing_ok=True)").body[0])
    return compile(ast.fix_missing_locations(ast.Module(body=[fn], type_ignores=[])), "<pinned isolated function>", "exec")

def run_suite(code, candidate):
    results = {}
    with tempfile.TemporaryDirectory(prefix="archive-cache-test-") as tmp:
        root = Path(tmp)
        fake = root / "fake"
        out = fake / "usr/local/lib/kernel/libcc_kext.a"
        stamp = out.with_name(out.name + ".target")
        state = {"compiles": 0, "archives": 0, "fetches": 0}
        env = {}
        def noop_fetch(*args):
            state["fetches"] += 1
        def fake_run(args, **kwargs):
            assert kwargs == {"check": True}
            assert args[0] == "xcrun"
            if args[1] == "clang":
                state["compiles"] += 1
                marker = args[args.index("-target") + 1]
                Path(args[args.index("-o") + 1]).write_text(marker)
            elif args[1] == "libtool":
                state["archives"] += 1
                output = Path(args[args.index("-o") + 1])
                inputs = [Path(x).read_text() for x in args[args.index("-o") + 2:]]
                assert len(set(inputs)) == 1
                output.write_text(inputs[0])
            else:
                raise AssertionError("Unexpected command")
        scope = {
            "__builtins__": {"str": str},
            "os": SimpleNamespace(environ=env),
            "subprocess": SimpleNamespace(run=fake_run),
            "fetch": noop_fetch,
            "info": lambda *_: None,
            "FAKEROOT": fake, "ROOT": root, "XNU": root / "unused",
            "LLVM_COMMIT": "synthetic", "LIBC_COMMIT": "synthetic",
            "PROFILE_SOURCES": ("one", "two"),
        }
        exec(code, scope)
        call = scope["build_cc_kext"]
        def request(target):
            env.update(UNIXNU_XNU_ARCH=target, UNIXNU_IOS_VERSION="0")
            call()
        def marker(target):
            return target + "-apple-ios0"
        def result(target):
            return (out.read_text() == marker(target) and stamp.read_text().strip() == marker(target))
        request(A)
        assert result(A)
        results["cold_cache"] = "pass"
        n = dict(state)
        request(A)
        assert result(A) and state == n
        results["same_key_reuses"] = "pass"
        request(B)
        assert result(B)
        request(A)
        assert result(A)
        results["normal_key_switch"] = "pass"
        stamp.unlink()
        n = state["archives"]
        request(A)
        assert result(A) and state["archives"] == n + 1
        results["missing_stamp_rebuilds"] = "pass"
        old_write = Path.write_text
        def fail_on_stamp(self, *args, **kwargs):
            if self == stamp:
                raise OSError("injected stamp write failure")
            return old_write(self, *args, **kwargs)
        with patch.object(Path, "write_text", fail_on_stamp):
            try:
                request(B)
            except OSError as exc:
                assert str(exc) == "injected stamp write failure"
            else:
                raise AssertionError("fault was not reached")
        assert out.read_text() == marker(B)
        assert stamp.is_file() != candidate
        if stamp.is_file():
            assert stamp.read_text().strip() == marker(A)
        n = state["archives"]
        request(A)
        # The original function returns stale B content under a matching A stamp.
        if candidate:
            assert result(A) and state["archives"] == n + 1
            results["stamp_write_failure_retry_A"] = "pass"
        else:
            assert out.read_text() == marker(B) and stamp.read_text().strip() == marker(A)
            assert state["archives"] == n
            results["stamp_write_failure_retry_A"] = "reproduced_wrong_cache_hit"
        # Normal convergence from the observed state with a missing stamp.
        stamp.unlink()
        request(A)
        assert result(A)
        results["manual_invalidation_rebuilds"] = "pass"
        # Force a publication failure, before the newly built data is visible.
        orig_replace = Path.replace
        def fail_on_replace(self, target):
            if target == out:
                raise OSError("injected data replace failure")
            return orig_replace(self, target)
        with patch.object(Path, "replace", fail_on_replace):
            try:
                request(B)
            except OSError as exc:
                assert str(exc) == "injected data replace failure"
            else:
                raise AssertionError("fault was not reached")
        assert out.read_text() == marker(A)
        request(A)
        assert result(A)
        results["failed_data_publish_retry_A"] = "pass"
    return results

if __name__ == "__main__":
    source = Path(sys.argv[1])
    print(json.dumps({"source_commit": SOURCE_COMMIT, "source_blob": BLOB,
          "original": run_suite(extract(source), False),
          "single_writer_candidate": run_suite(extract(source, True), True),
          "scope": "mocked subprocess and fetch; single writer; no target artifacts"}, indent=2, sort_keys=True))
