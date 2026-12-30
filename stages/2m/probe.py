"""Configuration-only experiment against pinned public inputs.

Never calls doconf -c, builds a kernel, accesses a device, or publishes raw inputs.
"""
import argparse
from hashlib import sha1, sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent
MANIFEST = json.loads((HERE / "sources.json").read_bytes())
SELECTORS = ("CONFIG_PMAP_PPL", "NOS_ARM_ASM", "NOS_ARM_PMAP", "CONFIG_SPTM")
MARKER = "XRING_RESEARCH_MARKER"
FILE_PATHS = (
    "osfmk/arm/pmap/pmap.c",
    "osfmk/arm64/sptm/pmap/pmap.c",
    "osfmk/arm64/sptm/arm_init_sptm.c",
    "osfmk/arm/arm_init.c",
)


def need(condition, reason):
    if not condition:
        raise ValueError(reason)


def git_blob(data):
    return sha1(f"blob {len(data)}\0".encode() + data).hexdigest()


def verify_input(data, record):
    need(sha256(data).hexdigest() == record["sha256"], "SHA-256 drift")
    need(git_blob(data) == record["git_blob"], "Git blob drift")


def parse_config(text):
    options = set()
    normal = []
    ignored = []
    for line in text.splitlines():
        words = line.split()
        if not words:
            continue
        if words[0] in ("objectdir", "sourcedir"):
            ignored.append(words[0])
            continue
        normal.append(" ".join(words))
        if words[0] == "options":
            need(len(words) >= 2, "empty option")
            match = re.match(r"([A-Z][A-Z0-9_]*)(?:=|$)", words[1])
            need(match is not None, "unsupported option syntax")
            options.add(match.group(1))
    need(sorted(ignored) == ["objectdir", "sourcedir"], "path directives")
    return options, normal


def selected_requirements(text):
    found = {}
    for line in text.splitlines():
        fields = line.split()
        if fields and fields[0] in FILE_PATHS:
            need(fields[0] not in found, "duplicate requested file")
            need(len(fields) >= 3 and fields[1] == "optional", "optional rule")
            need(all(re.fullmatch("[a-z][a-z0-9_]*", s) for s in fields[2:]),
                 "not a positive-option rule")
            found[fields[0]] = fields[2:]
    need(set(found) == set(FILE_PATHS), "incomplete requested file set")
    return found


def project(options, rules):
    enabled = {x.lower() for x in options}
    return {path: all(arg in enabled for arg in rule) for path, rule in rules.items()}


def invoke(cmd, cwd=None, env=None, expect=True):
    p = subprocess.run(cmd, cwd=cwd, env=env, text=True, capture_output=True,
                       encoding="utf-8", errors="replace", timeout=30)
    if expect:
        need(p.returncode == 0, "command failed: " + Path(cmd[0]).name + " exit " + str(p.returncode))
    return p


def observe(csh, doconf, root, output, config, soc, rules, expected_master):
    output.mkdir()
    conf = root / "config"
    conf_src = root / "osfmk/conf"
    env = dict(os.environ, LC_ALL="C", LANG="C", OBJROOT=str(output),
               SRCROOT=str(root), SOURCE=str(conf_src))
    # The upstream -c flag would invoke its config executable. Deliberately omit it.
    argv = [str(csh), "-f", str(doconf), "-verbose", "-cpu", "arm64",
            "-soc", soc, "-platform", "iPhoneOS", "-d", str(output),
            "-s", str(conf_src), "-m", str(conf), config]
    p = invoke(argv, cwd=root, env=env, expect=False)
    generated = output / f"config.{config}_ARM64"
    if expected_master is None:
        need(p.returncode != 0 and not generated.exists(), "missing fixture must fail")
        return {"exit_code": p.returncode, "generated": False}
    need(p.returncode == 0 and generated.is_file(), "configuration generation failed")
    masters = [Path(line.partition("=")[2]).name for line in p.stdout.splitlines()
               if line.startswith("MASTER_CPU=")]
    need(masters == [expected_master], "unexpected selected master")
    options, normal = parse_config(generated.read_text(encoding="utf-8"))
    need(options and normal, "empty configuration")
    return {
        "exit_code": 0,
        "generated": True,
        "selected_master": masters[0],
        "normalized_directive_count": len(normal),
        "distinct_option_count": len(options),
        "normalized_sha256": sha256(("\n".join(normal) + "\n").encode()).hexdigest(),
        "emitted_options": {key: key in options for key in SELECTORS},
        "projected_file_selection": project(options, rules),
        "synthetic_marker_present": MARKER in options,
    }


def run(inputs, package):
    inputs, package = inputs.resolve(), package.resolve()
    for name, record in MANIFEST["inputs"].items():
        verify_input((inputs / name).read_bytes(), record)
    package_bytes = package.read_bytes()
    need(len(package_bytes) == MANIFEST["csh_package"]["size_bytes"], "csh package size")
    need(sha256(package_bytes).hexdigest() == MANIFEST["csh_package"]["sha256"], "csh package digest")
    rules = selected_requirements((inputs / "files.arm64").read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory(prefix="xring-config-only-") as scratch:
        temp = Path(scratch)
        root = temp / "source"
        conf = root / "config"
        conf_src = root / "osfmk/conf"
        conf.mkdir(parents=True)
        conf_src.mkdir(parents=True)
        shutil.copyfile(inputs / "MASTER", conf / "MASTER")
        shutil.copyfile(inputs / "files.arm64", conf_src / "files.arm64")
        doconf = temp / "doconf"
        shutil.copyfile(inputs / "doconf", doconf)
        # Apply only the hunk introducing the generic MASTER. Other hunks never run.
        patch_cmd = ["git", "apply", "--no-index",
                     "--include=config/MASTER.arm64.bcm2837"]
        invoke(patch_cmd + ["--check", str(inputs / "machine.patch")], cwd=root)
        invoke(patch_cmd + [str(inputs / "machine.patch")], cwd=root)
        machine = conf / "MASTER.arm64.bcm2837"
        need(git_blob(machine.read_bytes()) == MANIFEST["machine_file_blob"], "machine blob")
        csh_root = temp / "csh"
        invoke(["dpkg-deb", "-x", str(package), str(csh_root)])
        csh = csh_root / "bin/bsd-csh"
        need(csh.is_file(), "csh executable missing")
        base = observe(csh, doconf, root, temp / "baseline", "DEVELOPMENT",
                       "bcm2837", rules, machine.name)
        again = observe(csh, doconf, root, temp / "repeat", "DEVELOPMENT",
                        "bcm2837", rules, machine.name)
        release = observe(csh, doconf, root, temp / "release", "RELEASE",
                          "bcm2837", rules, machine.name)
        fixture = conf / "MASTER.arm64.bcm2837.iPhoneOS"
        fixture.write_bytes(machine.read_bytes() + b"\noptions XRING_RESEARCH_MARKER\n")
        overlay = observe(csh, doconf, root, temp / "overlay", "DEVELOPMENT",
                          "bcm2837", rules, fixture.name)
        fixture.unlink()
        missing = observe(csh, doconf, root, temp / "missing", "DEVELOPMENT",
                          "research_absent", rules, None)
        need(base == again, "repeat changed")
        need(not base["synthetic_marker_present"] and overlay["synthetic_marker_present"],
             "synthetic marker was not isolated")
        need(base["normalized_sha256"] != overlay["normalized_sha256"], "overlay did not change output")
        need(base["emitted_options"] == overlay["emitted_options"], "fixture changed tracked options")
        need(base["emitted_options"] == {
            "CONFIG_PMAP_PPL": True, "NOS_ARM_ASM": True,
            "NOS_ARM_PMAP": True, "CONFIG_SPTM": False}, "2L option mismatch")
    return {
        "schema": MANIFEST["schema"],
        "scope": "public generic template, configuration text only",
        "target_config_evidence": None,
        "runtime_call_evidence": None,
        "machine": "BCM2837 template, not XRING O3",
        "platform": "iPhoneOS",
        "architecture": "ARM64",
        "doconf_config_binary_invoked": False,
        "kernel_compiled": False,
        "actual_final_file_list_generated": False,
        "raw_generated_config_published": False,
        "input_source_sha256": {k: v["sha256"] for k, v in MANIFEST["inputs"].items()},
        "csh_package_sha256": MANIFEST["csh_package"]["sha256"],
        "machine_file_git_blob": MANIFEST["machine_file_blob"],
        "positive_requirements": rules,
        "cases": {"baseline_development": base, "repeat_development": again,
                  "public_release_comparison": release,
                  "synthetic_precedence_marker": overlay,
                  "missing_machine_and_fallback_fixture": missing},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", required=True, type=Path)
    parser.add_argument("--csh-package", required=True, type=Path)
    args = parser.parse_args()
    print(json.dumps(run(args.inputs, args.csh_package), indent=2, sort_keys=True))
