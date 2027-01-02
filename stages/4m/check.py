"""Compare two pinned UniXNU generators on synthetic inputs, offline."""
import hashlib
import json
import struct
import sys
import tempfile
import types
from pathlib import Path

HERE = Path(__file__).resolve().parent
OLD = '061e9f2b7545d7fbe5771ced7fb11b8daef902b6'
NEW = 'c2ed8a2608a9b2e791ea040fd1b7252d08bdba2c'
PINS = {OLD: '5ce331796d3b0eb1cf859ba86bec005b4d8ca13a',
        NEW: 'd73113937d137b15ff96bc58553274f1a38202ee',
        'common': 'e1e907c56786ae945e314daee7e87394ef54d481'}
GIB = 1 << 30


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def pinned(path, key):
    data = path.read_bytes()
    digest = hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()
    check(digest == PINS[key], 'wrong Git blob for ' + key)
    return data


class Error(Exception):
    """Stand-in for unixnu.util.Error."""


def blocked(*args, **kwargs):
    raise RuntimeError('unexpected external command')


def load_generator(source, revision):
    # Only import bytes already checked against the exact upstream Git blob.
    helpers = types.ModuleType('fixture.util')
    helpers.Error, helpers.run, helpers.tool = Error, blocked, blocked
    sys.modules[helpers.__name__] = helpers
    module = types.ModuleType('fixture.gen_' + revision[:8])
    module.__package__ = 'fixture'
    sys.modules[module.__name__] = module
    exec(compile(source, revision, 'exec'), module.__dict__)
    return module.generate


def word(n):
    return struct.pack('>I', n)


def align(b):
    return b + bytes(-len(b) % 4)


def fdt(regions, split=False):
    """FDT v17, one synthetic CPU and peripheral. No firmware bytes."""
    strings = bytearray()

    def node(name, properties, children=b''):
        data = word(1) + align(name.encode() + b'\0')
        for key, value in properties.items():
            data += word(3) + word(len(value)) + word(len(strings)) + align(value)
            strings.extend(key.encode() + b'\0')
        return data + children + word(2)

    cells = {'#address-cells': word(2), '#size-cells': word(2)}
    groups = [[item] for item in regions] if split else [regions]
    memory = b''
    for group in groups:
        reg = b''.join(struct.pack('>QQ', base, size) for base, size in group)
        memory += node(f'memory@{group[0][0]:x}', {'device_type': b'memory\0', 'reg': reg})
    cpu = node('cpu@0', {'device_type': b'cpu\0', 'compatible': b'arm,cortex-a55\0', 'reg': word(0)})
    cpus = node('cpus', {'#address-cells': word(1), '#size-cells': word(0),
                         'timebase-frequency': word(24000000)}, cpu)
    io = node('mmio@b0000000', {'compatible': b'test,mmio\0', 'unixnu,adt-name': b'mmio\0',
                                'reg': struct.pack('>QQ', 0xb0000000, 4096)})
    soc = node('soc', {**cells, 'ranges': b''}, io)
    root = node('', {**cells, 'model': b'Fixture\0', 'compatible': b'test,board\0'}, memory + cpus + soc)
    body = root + word(9)
    header = struct.pack('>10I', 0xd00dfeed, 56 + len(body) + len(strings), 56,
                         56 + len(body), 40, 17, 16, 0, len(strings), len(body))
    return header + bytes(16) + body + strings


def decode(data):
    """Read the whole emitted ADT and remove only the variable random seed."""
    pos = 0

    def visit():
        nonlocal pos
        count, children = struct.unpack_from('<II', data, pos)
        pos += 8
        props, kids = {}, {}
        for _ in range(count):
            raw, n = struct.unpack_from('<32sI', data, pos)
            key = raw.rstrip(b'\0').decode()
            pos += 36
            check(key not in props and pos + n <= len(data), 'invalid property')
            props[key] = data[pos:pos+n]
            pos += (n + 3) & ~3
        for _ in range(children):
            child = visit()
            name = child[0]['name'].rstrip(b'\0').decode()
            check(name not in kids, 'duplicate child')
            kids[name] = child
        return props, kids

    tree = visit()
    check(pos == len(data), 'invalid ADT length')
    chosen = tree[1]['chosen'][0]
    check(len(chosen.pop('random-seed')) == 256, 'unexpected seed length')
    return tree, chosen


def compare(oldpath, newpath):
    sources = [pinned(path, rev) for path, rev in ((oldpath, OLD), (newpath, NEW))]
    evidence = json.loads(pinned(HERE.parent / 'evidence/common.json', 'common'))
    banks = [(int(x['start'], 0), int(x['size'], 0)) for x in evidence['common']['memory']]
    total = sum(length for _, length in banks)
    span = banks[-1][0] + banks[-1][1] - banks[0][0]
    check(len(banks) == 3 and total == 8 * GIB and span == 131 * GIB // 2, 'geometry')
    old, new = [load_generator(data, rev) for data, rev in zip(sources, [OLD, NEW])]
    moved = banks[:2] + [(16 * GIB, banks[-1][1])]
    cases = {}
    with tempfile.TemporaryDirectory() as tmp:
        path = Path(tmp) / 'fixture.dtb'

        def run(label, gen=new, rows=banks, size=total, slots=8, split=False, reject=None):
            path.write_bytes(fdt(rows, split))
            payload = {'adt': {}}
            if slots is not None:
                payload['adt']['owned_memory_excluded_ranges'] = slots
            if size is not None:
                payload['dram_size'] = size
            try:
                raw = gen(path, {'payload': payload})
            except Error as exc:
                check(reject and reject in str(exc), label + ' unexpected rejection ' + str(exc))
                cases[label] = 'rejected as expected'
                return
            check(reject is None, label + ' should have failed')
            tree, chosen = decode(raw)
            check(struct.unpack('<Q', chosen['dram-base'])[0] == min(rows)[0], label + ' base')
            check(struct.unpack('<Q', chosen['dram-size'])[0] == size, label + ' size')
            if slots:
                check(chosen['darwinboot-memory-excluded'] == bytes(16 * slots), label + ' slots')
            cases[label] = 'accepted as expected'
            return tree

        run('old_single', old, banks[:1], banks[0][1], None)
        run('old_three', old, reject='one contiguous')
        ref = run('new_three')
        check(run('split_nodes', split=True) == ref, 'node grouping changed output')
        check(run('reversed', rows=banks[::-1]) == ref, 'order changed output')
        check(fdt(moved) != fdt(banks), 'identical input')
        check(run('move_high_bank', rows=moved) == ref, 'layout now represented in ADT')
        check(run('declared_span', size=span) != ref, 'declared size did not propagate')
        run('no_size', size=None, reject='Disjoint DRAM')
        run('no_table', slots=None, reject='Disjoint DRAM')
        run('small_size', size=total-1, reject='outside the valid')
        run('overlap', rows=[banks[0], (GIB, GIB)], reject='overlap')
        run('zero_length', rows=banks + [(80 * GIB, 0)], reject='valid DRAM ranges')
        run('over_limit', slots=4097, reject='table size')
        run('boolean_slots', slots=True, reject='table size')
        run('overflow', rows=[(2**64-1, 2)], reject='valid DRAM ranges')

    return {'source_blobs': PINS, 'cases': cases, 'count': len(cases),
            'evidence': 'host, synthetic FDT with static O3 memory geometry',
            'sum_bytes': total, 'span_bytes': span, 'gap_bytes': span-total,
            'unchanged_decoded_tree_after_moving_high_bank_except_seed': True,
            'hardware_tested': False, 'usable_bytes': None}


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('usage: check.py OLD_DEVICETREE_PY NEW_DEVICETREE_PY')
    print(json.dumps(compare(Path(sys.argv[1]), Path(sys.argv[2])), indent=2, sort_keys=True))
