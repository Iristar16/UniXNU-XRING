//! Q81A handoff inspection only. Physical addresses are data, never pointers.
const std = @import("std");
const mem = std.mem;
pub const max_dtb = 4 * 1024 * 1024;
pub const violin_entry = 0x200000;
pub const upstream_mailbox = 0xa70ff000;
const Range = struct {
    start: u64,
    end: u64,

    fn new(start: u64, size: u64) !Range {
        if (size == 0 or size > std.math.maxInt(u64) - start) return error.BadRange;
        return .{ .start = start, .end = start + size };
    }
    fn covers(self: Range, span: Range) bool {
        return self.start <= span.start and span.end <= self.end;
    }
    fn overlaps(self: Range, span: Range) bool {
        return self.start < span.end and span.start < self.end;
    }
};

pub const Info = struct {
    banks: [16]Range = undefined,
    bank_count: usize = 0,
    reserved: [128]Range = undefined,
    reserved_count: usize = 0,
    start: ?u64 = null,
    end: ?u64 = null,
    gic_match: bool = false,

    fn add(self: *Info, range: Range, ram: bool) !void {
        if (ram) {
            if (self.bank_count == self.banks.len) return error.TooManyRanges;
            self.banks[self.bank_count] = range;
            self.bank_count += 1;
        } else {
            if (self.reserved_count == self.reserved.len) return error.TooManyRanges;
            self.reserved[self.reserved_count] = range;
            self.reserved_count += 1;
        }
    }

    pub const Location = enum { outside, reserved, ram };
    pub fn location(self: *const Info, start: u64, size: u64) Location {
        const span = Range.new(start, size) catch return .outside;
        for (self.reserved[0..self.reserved_count]) |r| if (r.overlaps(span)) return .reserved;
        for (self.banks[0..self.bank_count]) |r| if (r.covers(span)) return .ram;
        return .outside;
    }

    // Boundaries alone do not prove FAT contents, lifetime, or ownership.
    pub const Initrd = enum { missing, malformed, outside, reserved, described };
    pub fn initrd(self: *const Info) Initrd {
        if (self.start == null and self.end == null) return .missing;
        const a = self.start orelse return .malformed;
        const b = self.end orelse return .malformed;
        if (a == 0 or b <= a) return .malformed;
        return switch (self.location(a, b - a)) {
            .ram => .described,
            .outside => .outside,
            .reserved => .reserved,
        };
    }
};

fn word(data: []const u8, i: usize) u32 {
    return mem.readInt(u32, data[i..][0..4], .big);
}
fn wide(data: []const u8, i: usize) u64 {
    return mem.readInt(u64, data[i..][0..8], .big);
}
fn cells(data: []const u8) !u64 {
    return switch (data.len) {
        4 => word(data, 0),
        8 => wide(data, 0),
        else => error.BadCells,
    };
}
fn eq(a: []const u8, b: []const u8) bool {
    return mem.eql(u8, a, b);
}
fn string(data: []const u8, i: usize) ![]const u8 {
    if (i >= data.len) return error.Truncated;
    const end = mem.indexOfScalarPos(u8, data, i, 0) orelse return error.Truncated;
    return data[i..end];
}
fn take(data: []const u8, pos: usize, n: usize) ![]const u8 {
    if (pos > data.len or n > data.len - pos) return error.Truncated;
    return data[pos..][0..n];
}

pub fn total(header: []const u8) !usize {
    if (header.len < 40 or word(header, 0) != 0xd00dfeed) return error.BadHeader;
    const size = word(header, 4);
    if (size < 40 or size > max_dtb or word(header, 20) != 17 or word(header, 24) > 17)
        return error.BadHeader;
    return size;
}

// Only the pinned board layout is recognized. Never infer missing resources.
pub fn inspect(blob: []const u8) !Info {
    const dt = try take(blob, 0, try total(blob));
    const off: usize = word(dt, 8);
    const names_at: usize = word(dt, 12);
    var rsv: usize = word(dt, 16);
    const names = try take(dt, names_at, word(dt, 32));
    const body = try take(dt, off, word(dt, 36));
    if (rsv < 40 or rsv % 8 != 0 or off % 4 != 0 or off + body.len > names_at)
        return error.BadLayout;
    var info = Info{};
    while (true) : (rsv += 16) {
        if (rsv + 16 > off) return error.BadLayout;
        const address = wide(dt, rsv);
        const size = wide(dt, rsv + 8);
        if (address == 0 and size == 0) break;
        try info.add(try Range.new(address, size), false);
    }
    var model = false;
    var compat = false;
    var address_ok = false;
    var size_ok = false;
    var depth: usize = 0;
    var root_seen = false;
    var path: [64][]const u8 = undefined;
    var pos: usize = 0;
    while (pos + 4 <= body.len) {
        const tag = word(body, pos);
        pos += 4;
        switch (tag) {
            1 => {
                if (depth == path.len) return error.BadTree;
                const name = try string(body, pos);
                if (depth == 0) {
                    if (root_seen or name.len != 0) return error.BadTree;
                    root_seen = true;
                }
                path[depth] = name;
                depth += 1;
                pos = mem.alignForward(usize, pos + name.len + 1, 4);
            },
            2 => {
                if (depth == 0) return error.BadTree;
                depth -= 1;
            },
            3 => {
                if (depth == 0 or pos + 8 > body.len) return error.BadTree;
                const name = try string(names, word(body, pos + 4));
                const value = try take(body, pos + 8, word(body, pos));
                pos = mem.alignForward(usize, pos + 8 + value.len, 4);
                if (depth == 1) {
                    if (eq(name, "model")) model = eq(value, "XiaoMi Xring_o3 Q81A PAD\x00");
                    if (eq(name, "compatible")) compat = eq(value, "XiaoMi,Xring_o3-q81a-pad\x00");
                    if (eq(name, "#address-cells")) address_ok = value.len == 4 and word(value, 0) == 2;
                    if (eq(name, "#size-cells")) size_ok = value.len == 4 and word(value, 0) == 2;
                } else if (depth == 2 and eq(path[1], "chosen")) {
                    if (eq(name, "linux,initrd-start")) {
                        if (info.start != null) return error.BadTree;
                        info.start = try cells(value);
                    }
                    if (eq(name, "linux,initrd-end")) {
                        if (info.end != null) return error.BadTree;
                        info.end = try cells(value);
                    }
                } else if (eq(name, "reg")) {
                    const ram = depth == 2 and mem.startsWith(u8, path[1], "memory@");
                    const reserved = depth == 3 and eq(path[1], "reserved-memory");
                    if ((ram or reserved) and model and compat) {
                        if (!address_ok or !size_ok or value.len % 16 != 0) return error.BadCells;
                        var i: usize = 0;
                        while (i < value.len) : (i += 16) {
                            try info.add(try Range.new(wide(value, i), wide(value, i + 8)), ram);
                        }
                    }
                    if (depth == 3 and eq(path[1], "soc") and mem.startsWith(u8, path[2], "interrupt-controller@") and
                        value.len >= 32 and wide(value, 0) == 0xddc00000 and wide(value, 16) == 0xddc80000)
                        info.gic_match = true;
                }
            },
            4 => {},
            9 => {
                if (!root_seen or depth != 0 or pos != body.len) return error.BadTree;
                if (!model or !compat) return error.OtherBoard;
                if (info.bank_count == 0 or info.reserved_count == 0) return error.MissingMap;
                return info;
            },
            else => return error.BadTree,
        }
    }
    return error.Truncated;
}

test "initrd windows and legacy intervals" {
    var info = Info{};
    try info.add(try Range.new(0, 0x1000000), true);
    try info.add(try Range.new(0x10000, 0x800000), false);
    try std.testing.expect(info.initrd() == .missing);
    info.start = 0x810000;
    try std.testing.expect(info.initrd() == .malformed);
    info.end = 0x820000;
    try std.testing.expect(info.initrd() == .described);
    info.start = 0x80ffff;
    try std.testing.expect(info.initrd() == .reserved);
    info.end = 1;
    try std.testing.expect(info.initrd() == .malformed);
    try std.testing.expect(info.location(std.math.maxInt(u64), 8) == .outside);
    try std.testing.expectError(error.BadRange, Range.new(std.math.maxInt(u64), 1));
}

test "truncated input and corrupt table offsets fail closed" {
    try std.testing.expectError(error.BadHeader, inspect("abc"));
    var fake = [_]u8{0} ** 40;
    mem.writeInt(u32, fake[0..4], 0xd00dfeed, .big);
    mem.writeInt(u32, fake[4..8], 40, .big);
    mem.writeInt(u32, fake[20..24], 17, .big);
    mem.writeInt(u32, fake[8..12], 0xffffffff, .big);
    try std.testing.expectError(error.Truncated, inspect(&fake));
}
