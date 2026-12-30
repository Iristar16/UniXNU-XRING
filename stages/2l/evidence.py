"""Read pinned public sources. Extract only the machine selection and boot order projection."""
import json
from hashlib import sha256
from pathlib import Path
import re
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "2k"))
import scan


def need(value, label):
    if not value:
        raise ValueError(label)


def extract(archive, repo, refs):
    files = {path for _, path, _, _ in refs.values()}
    data = {p: b for p, b in scan.apple(archive) if p in files}
    need(not files.intersection(data).difference(p for r, p, _, _ in refs.values() if r == "x"),
         "ambiguous path")
    for path in files - data.keys():
        data[path] = subprocess.check_output(["git", "-C", str(repo), "show", scan.UP + ":" + path])

    def section(key):
        _, path, lo, hi = refs[key]
        lines = data[path].decode().split("\n")
        need(1 <= lo <= hi <= len(lines), key)
        return "\n".join(lines[lo-1:hi])

    for key in refs:
        section(key)
    need(all(s in section("build") for s in ("ARCH_CONFIGS=ARM64", "MACHINE_CONFIGS=BCM2837",
                                             "KERNEL_CONFIGS=DEVELOPMENT")), "target")
    need(scan.APPLE in section("profile") and "bcm2837-machine-config.patch" in section("arch"), "pins")
    text = section("machine") + "\n" + section("dev")
    defs = dict(re.findall(r"^\+#\s+(\w+)\s*=\s*\[([^\]]*)\]", text, re.M))
    chain = ["DEVELOPMENT", "KERNEL_DEV", "KERNEL_BASE", "ARM_EXTRAS_BASE"]
    for key, child in zip(chain, chain[1:]):
        need(child in defs[key].split(), "machine dependency")
    required = {}
    for line in section("files").splitlines():
        fields = line.split()
        if fields and fields[0].endswith(("/arm_init.c", "/arm_init_sptm.c", "/pmap.c")):
            need(fields[1] == "optional", "file selector")
            required[fields[0]] = fields[2:]
    need(len(required) == 4, "file count")
    sequence = ["gDramBase =", "gDramSize =", "arm_vm_init(", "serial_init(",
                "STARTUP_SUB_KPRINTF", "PE_create_console(", "PE_init_platform(TRUE",
                "ml_map_cpu_pio(", "PE_init_cpu(", "machine_startup("]
    for code in (section("init") + section("calls"), section("sptm")):
        offsets = [code.index(token) for token in sequence]
        need(offsets == sorted(offsets), "call order")
    need(section("startup").index("STARTUP_SUB_KPRINTF") < section("startup").index("STARTUP_SUB_KMEM"),
         "phase order")
    return dict(revisions=scan.REVS, refs=refs, sha256={p: sha256(data[p]).hexdigest() for p in sorted(data)},
                selector=chain, options=defs[chain[-1]].split(), required=required)


if __name__ == "__main__":
    expected = json.loads((HERE / "sources.json").read_bytes())
    need(extract(*sys.argv[1:], expected["refs"]) == expected, "source drift")
    print("2L: selected public files, machine dependencies and call order match")
