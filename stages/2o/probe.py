"""Compile an original ordinary function into relocatable objects only."""
import json
import pathlib
import struct
import subprocess
import tempfile


def classify(data):
    if len(data) >= 32 and data[:4] == b'\xcf\xfa\xed\xfe':
        cpu, _, kind = struct.unpack_from('<III', data, 4)
        if cpu == 0x0100000C and kind == 1:
            return 'arm64-mach-o-relocatable'
    if len(data) >= 64 and data[:6] == b'\x7fELF\x02\x01':
        kind, cpu = struct.unpack_from('<HH', data, 16)
        if kind == 1 and cpu == 183:
            return 'aarch64-elf-relocatable'
    raise ValueError('unsupported or nonrelocatable object')


def probe():
    result = {}
    with tempfile.TemporaryDirectory() as tmp:
        root = pathlib.Path(tmp)
        src = root / 'generic.c'
        obj = root / 'generic.o'
        src.write_text('int square(int x) { return x * x; }\n', encoding='utf-8')
        for target, expected in [('arm64-apple-macos11', 'arm64-mach-o-relocatable'),
                                 ('aarch64-linux-gnu', 'aarch64-elf-relocatable')]:
            subprocess.run(['clang', '-target', target, '-c', str(src), '-o', str(obj)], check=True)
            data = obj.read_bytes()
            kind = classify(data)
            description = subprocess.check_output(['file', '-b', str(obj)], text=True).strip()
            if kind != expected:
                raise ValueError('unexpected object format')
            if target.startswith('arm64') and 'Mach-O 64-bit arm64 object' not in description:
                raise ValueError('independent file check failed')
            if target.startswith('aarch64') and 'relocatable, ARM aarch64' not in description:
                raise ValueError('independent file check failed')
            result[target] = {'bytes': len(data), 'kind': kind, 'file': description}
    return result


if __name__ == '__main__':
    print(json.dumps(probe(), indent=2, ensure_ascii=True, sort_keys=True))
