"""Optional offline cross-check with pinned local text and a trusted Zig preprocessor."""
import argparse
import json
from pathlib import Path
import subprocess
import tempfile
import tomllib

import pages


def sources(root, spec):
    return {p: pages.checked(root / p, digest).decode().splitlines()
            for p, digest in spec["sha256_lf"].items()}


def section(lines, first, last, patch=False):
    part = lines[first - 1:last]
    if patch:
        if any(line[:1] not in ("+", " ") for line in part):
            raise ValueError("unexpected diff line")
        part = [line[1:] for line in part]
    return "\n".join(part) + "\n"


def fragments(u, x):
    reg = x["osfmk/arm64/proc_reg.h"]
    vm = x["osfmk/mach/arm/vm_param.h"]
    init = x["osfmk/arm/arm_init.c"]
    option = u["patches/xnu-12377/arm64-bcm2837-16k-option.patch"]
    abi = u["patches/xnu-12377/native-4k-user-abi.patch"]
    # Restrict inputs to audited lines, without includes, the kernel or the build system.
    common = section(option, 37, 44, True)
    for first, last in ((389, 415), (944, 956), (981, 993), (1845, 1849)):
        common += section(reg, first, last)
    common += """
SHIFT ARM_PGSHIFT
#if TCR_TG0_GRANULE_SIZE == TCR_TG0_GRANULE_16KB
TG0 16384
#elif TCR_TG0_GRANULE_SIZE == TCR_TG0_GRANULE_4KB
TG0 4096
#endif
#if TCR_TG1_GRANULE_SIZE == TCR_TG1_GRANULE_16KB
TG1 16384
#elif TCR_TG1_GRANULE_SIZE == TCR_TG1_GRANULE_4KB
TG1 4096
#endif
"""
    kernel = section(vm, 67, 71) + section(vm, 100, 100) + "VM PAGE_SHIFT\n"
    kernel += section(abi, 27, 29, True) + section(init, 425, 441) + section(abi, 37, 37, True)
    kernel += section(abi, 9, 14, True)
    return common, kernel


def run(zig, tmp, source, defines, error=None):
    path = tmp / "selection.c"
    path.write_text(source, encoding="utf-8")
    cmd = [zig, "cc", "-target", "aarch64-freestanding", "-nostdinc", "-E", "-P",
           "-x", "c", *("-D" + item for item in defines), path]
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=20)
    if error:
        if result.returncode != 1 or "error: " + error not in result.stderr:
            raise ValueError("expected specific preprocessor rejection")
        return {}
    result.check_returncode()
    lines = [line.strip() for line in result.stdout.splitlines()]
    fields = dict(line.split(maxsplit=1) for line in lines
                  if line.startswith(("SHIFT ", "TG0 ", "TG1 ", "VM ", "vm_map_pageshift ",
                                      "if (args->memSize")))
    fields["assignments"] = [s.split()[-1] for s in lines if s.startswith("PAGE_SHIFT_CONST ")]
    return fields


def examples(u, x, revision):
    """Read the pinned selectors without invoking upstream build scripts."""
    profile = u["profiles/os/macos-27.3-26C5035r/profile.toml"]
    os_profile = tomllib.loads("\n".join(profile))["os"]
    if os_profile["xnu_revision"] != revision or os_profile["arch"] != "arm64e":
        raise ValueError("profile mismatch")
    series = u["profiles/arch/arm64e/patches/xnu/series"]
    for line, patch in ((1, "bcm2837-machine-config"), (54, "native-4k-user-abi"),
                        (77, "arm64-bcm2837-16k-option")):
        if not series[line - 1].endswith("/" + patch + ".patch"):
            raise ValueError("patch order changed")
    shell = u["scripts/build-xnu-4k-baseline.sh"]
    flag = shell[302].split()[-1].rstrip('"')
    patch = u["patches/xnu-12377/arm64-bcm2837-16k-option.patch"]
    if (flag != "-DXNU_ARM64_16K_PAGES=1" or "$(CFLAGS_EXTRA)" not in x["makedefs/MakeInc.def"][827]
            or "$(filter " + flag + ",$(CFLAGS_EXTRA))" not in patch[26]):
        raise ValueError("cannot trace exact flag to C and assembly")
    for filename in ("example_4k_defconfig", "example_defconfig"):
        cfg = u["examples/device/configs/" + filename]
        values = [s.split("=")[1] for s in cfg if s.startswith("CONFIG_XNU_ARM64_16K_PAGES=")]
        selected = pages.select(values)
        yield values[-1], selected, [flag[2:]] if selected == pages.LARGE else []


def verify(zig, unixnu, xnu):
    specs = json.loads(pages.checked(pages.HERE / "sources.json", pages.PINS))
    u = sources(unixnu, specs["UniXNU/UniXNU"])
    x = sources(xnu, specs["apple-oss-distributions/xnu"])
    common, kernel = fragments(u, x)
    with tempfile.TemporaryDirectory() as folder:
        tmp = Path(folder)
        for mode, selected, flags in examples(u, x, specs["apple-oss-distributions/xnu"]["revision"]):
            c = run(zig, tmp, common + kernel, flags + ["KERNEL_PRIVATE"])
            asm = run(zig, tmp, common, flags + ["__ASSEMBLER__", "ASSEMBLER"])
            if not pages.consistent(selected, int(c["SHIFT"]), int(asm["SHIFT"]),
                                    int(c["TG0"]), int(c["TG1"])):
                raise ValueError("C/assembly mismatch")
            if any(asm[k] != c[k] for k in ("TG0", "TG1")):
                raise ValueError("assembly granule mismatch")
            expected = ("14", "= SIXTEENK_PAGE_SHIFT;", True) if mode == "y" else (
                "PAGE_SHIFT_CONST", "= FOURK_PAGE_SHIFT;", False)
            if (c["VM"], c["vm_map_pageshift"], "if" in c) != expected:
                raise ValueError("VM or user branch mismatch")
            if c["assignments"] != [c["SHIFT"] + ";"] * (2 if mode == "y" else 1):
                raise ValueError("unexpected hardware fallback")
            print(mode, c["SHIFT"], asm["SHIFT"], c["TG0"], c["TG1"], c["VM"])
        zero = run(zig, tmp, common, ["__ARM_16K_PG__=0"])
        if (zero["SHIFT"], zero["TG0"], zero["TG1"]) != ("14", "4096", "4096"):
            raise ValueError("defined-zero control changed")
        mixed = ["__ARM_MIXED_PAGE_SIZE__=1"]
        run(zig, tmp, common, mixed, "__ARM_MIXED_PAGE_SIZE__ requires ARM_PARAMETERIZED_PMAP")
        parameterized = mixed + ["XNU_ARM64_16K_PAGES=1"]
        run(zig, tmp, common, parameterized)
        run(zig, tmp, common, parameterized + ["__ARM_KERNEL_PROTECT__=1"],
            "__ARM_MIXED_PAGE_SIZE__ and __ARM_KERNEL_PROTECT__ are mutually exclusive")
    print("24 pinned files. Eight preprocessing cases: six accepted, two expected errors.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("zig", type=Path)
    parser.add_argument("unixnu", type=Path)
    parser.add_argument("xnu", type=Path)
    args = parser.parse_args()
    verify(args.zig.resolve(), args.unixnu, args.xnu)
