"""Small reader for the single-section Mach-O and Darwin archive fixtures in 2P."""
import struct


def need(ok, why):
    if not ok:
        raise ValueError(why)


def take(data, offset, size):
    need(0 <= offset <= len(data) and 0 <= size <= len(data) - offset, "bounds")
    return data[offset:offset + size]


def words(data, offset, count):
    return struct.unpack("<" + "I" * count, take(data, offset, 4 * count))


def name_at(pool, index):
    end = pool.find(b"\0", index)
    need(end > index and (index == 0 or pool[index - 1] == 0), "string offset")
    return pool[index:end].decode("ascii")


def inspect_object(data):
    magic, cpu, subtype, kind, count, size, _, _ = words(data, 0, 8)
    need((magic, cpu, subtype, kind) == (0xfeedfacf, 0x100000c, 0, 1), "expected arm64 MH_OBJECT")
    commands = take(data, 32, size)
    pos = 0
    table = text = None
    for _ in range(count):
        cmd, length = words(commands, pos, 2)
        need(length >= 8 and length % 8 == 0, "load command size")
        block = take(commands, pos, length)
        if cmd == 0x19:  # LC_SEGMENT_64
            need(text is None and length == 152 and words(block, 64, 1) == (1,), "section count")
            need(block[72:88].rstrip(b"\0") == b"__text" and
                 block[88:104].rstrip(b"\0") == b"__TEXT", "text section")
            text = struct.unpack_from("<QQIIII", block, 104)
        elif cmd == 2:  # LC_SYMTAB
            need(table is None and length == 24, "symbol command")
            table = words(block, 8, 4)
        pos += length
    need(pos == size and table and text, "missing tables")
    origin, length, start, _, reloc, nreloc = text
    sym, nsym, strings, nstrings = table
    need(32 + size <= start < start + length <= sym and sym + nsym * 16 <= strings, "table overlap")
    if nreloc:
        need(start + length <= reloc and reloc + 8 * nreloc <= sym, "relocation bounds")
    pool = take(data, strings, nstrings)
    entries = []
    exports = []
    imports = []
    for i in range(nsym):
        ix, tag, section, _, value = struct.unpack("<IBBHQ", take(data, sym + 16 * i, 16))
        name = name_at(pool, ix)
        entries.append((name, tag))
        if tag == 0x0f and section == 1 and origin <= value < origin + length:
            exports.append(name)
        elif tag == 1 and section == 0 and value == 0:
            imports.append(name)
        else:
            need(tag == 0x0e and section == 1, "unexpected symbol")
    calls = []
    for i in range(nreloc):
        site, info = words(data, reloc + 8 * i, 2)
        index = info & 0xffffff
        # External, 4-byte, PC-relative ARM64_RELOC_BRANCH26.
        need(site % 4 == 0 and site + 4 <= length and info >> 24 == 0x2d, "branch relocation")
        need(index < nsym and entries[index][1] == 1, "external index")
        calls.append(entries[index][0])
    need(sorted(calls) == sorted(imports), "unexpected external references")
    return exports, calls


def members(data):
    need(data.startswith(b"!<arch>\n"), "archive magic")
    pos = 8
    rows = []
    while pos < len(data):
        header = take(data, pos, 60)
        need(pos % 8 == 0 and header.startswith(b"#1/") and header[58:] == b"\x60\n", "member header")
        name_size, size = (part.strip() for part in (header[3:16], header[48:58]))
        need(name_size.isdigit() and size.isdigit(), "member length")
        record = take(data, pos + 60, int(size))
        label = take(record, 0, int(name_size)).rstrip(b"\0")
        need(label and b"\0" not in label, "member name")
        rows.append((pos, label.decode("ascii"), record[int(name_size):]))
        pos += 60 + len(record)
    return rows


def index_entries(data):
    length, = words(data, 0, 1)
    need(length > 0 and length % 8 == 0, "index length")
    size, = words(data, length + 4, 1)
    pool = take(data, length + 8, size)
    result = {}
    for pos in range(4, 4 + length, 8):
        ix, location = words(data, pos, 2)
        name = name_at(pool, ix)
        need(name not in result, "duplicate index")
        result[name] = location
    return result


def resolve(caller, archive):
    exports, calls = inspect_object(caller)
    need(exports == ["_sample"] and calls == ["_scale"], "fixture caller")
    rows = members(archive)
    need(rows and rows[0][1] == "__.SYMDEF", "missing index")
    definitions, labels = {}, {}
    for offset, label, data in rows[1:]:
        need(label not in labels.values(), "duplicate member")
        labels[offset] = label
        names, references = inspect_object(data)
        need(len(names) == 1 and not references, "fixture member")
        need(names[0] not in definitions, "duplicate definition")
        definitions[names[0]] = offset
    lookup = index_entries(rows[0][2])
    need(lookup == definitions, "index disagreement")
    need(calls[0] in lookup, "missing definition")
    return labels[lookup[calls[0]]]
