"""Linux CLI regression with generated fixtures only."""
import hashlib
import json
from pathlib import Path
import resource
import subprocess
import sys
import tempfile


def probe(tool):
    limit = 64 * 1024 * 1024
    resource.setrlimit(resource.RLIMIT_AS, (limit, limit))
    results = {}
    for name, raw in (("text", b"Sample line 123\n" * 4096),
                      ("noise", hashlib.shake_256(b"3C fixture").digest(65536)),
                      ("stored", hashlib.shake_256(b"3C fixture").digest(1024))):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            def run(mode, data, output):
                (root / "input").write_bytes(data)
                r = subprocess.run([tool, mode, "-i", "input", "-o", output],
                                   cwd=root, capture_output=True, timeout=5)
                dest = root / output
                return r.returncode, dest.read_bytes() if dest.exists() else None, r.stderr

            enc, packed, _ = run("-encode", raw, "packed")
            if enc or not packed:
                raise ValueError("encode")
            dec, restored, _ = run("-decode", packed, "restored")
            if dec or restored != raw:
                raise ValueError("round trip")
            row = results[name] = dict(size=len(raw), packed=len(packed), equal=True)
            if name == "text":
                code, out, err = run("-decode", packed[:-4], "short")
                row.update(truncated_exit=code, malloc=b"malloc" in err, no_output=not out)
                if code != 1 or out or not row["malloc"]:
                    raise ValueError(row)
            elif name == "noise":
                if packed[:4] != b"bvx2":
                    raise ValueError("expected compressed block")
            else:
                if packed[:4] != b"bvx-" or packed[8:-4] != raw:
                    raise ValueError("expected stored block")
                changed = bytearray(packed)
                changed[8] ^= 1
                code, out, _ = run("-decode", changed, "changed")
                row.update(changed_exit=code, changed_equal=out == raw)
                if code or out != bytes(changed[8:-4]):
                    raise ValueError(row)
    print(json.dumps(results))


if __name__ == "__main__":
    probe(Path(sys.argv[1]).resolve())
