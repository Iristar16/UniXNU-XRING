"""Stage the optional full checks in empty, ignored directories of a fresh clone."""
from pathlib import Path
from shutil import copyfile

ROOT = Path(__file__).resolve().parent
CACHE = ROOT.parent / "local"
FILES = {
    "2b": ("xring-matrix", "check.py boundary.zig"),
    "2c": ("lhasa", "extract.py compare.py wiring.py boundary.zig"),
    "2d": ("o3-2d", "o3.py profiles.py verify.py"),
    "2e": ("o3-2e", "layout.py lab.py reader.zig cases.zig probe.zig build_efi.py guest.py verify.py"),
    "2f": ("o3-2f", "capture.py snapshot.zig"),
}


def main():
    if CACHE.resolve() != CACHE:
        raise SystemExit("Use a clone with a regular local/ directory.")
    for folder, _ in FILES.values():
        if (CACHE / folder).exists():
            raise SystemExit(f"Existing {folder} left intact. Use a fresh clone.")
    for stage, (folder, names) in FILES.items():
        dest = CACHE / folder
        dest.mkdir(parents=True)
        for name in names.split():
            copyfile(ROOT / stage / name, dest / name)
        print(stage, "staged in local/" + folder)


if __name__ == "__main__":
    main()
