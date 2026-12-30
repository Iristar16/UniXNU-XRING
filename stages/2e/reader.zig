//! Single-threaded host/EFI diagnostic. Addresses stay integers.
const std = @import("std");
const mem = std.mem;
const pins = @import("pins.zig");
const platform = @import("platform.zig");
pub const Source = enum { virt, Q81A, Q18 };
fn eq(a: []const u8, b: []const u8) bool {
    return mem.eql(u8, a, b);
}
fn prefix(a: []const u8, b: []const u8) bool {
    return mem.startsWith(u8, a, b);
}
fn word(s: []const u8) u32 {
    return mem.readInt(u32, s[0..4], .big);
}
fn cell(s: []const u8) !u32 {
    if (s.len != 4) return error.Width;
    return word(s);
}
fn wide(s: []const u8) !u64 {
    if (s.len != 8) return error.Width;
    return mem.readInt(u64, s[0..8], .big);
}
fn slice(s: []const u8, i: usize, n: usize) ![]const u8 {
    if (i > s.len or n > s.len - i) return error.Truncated;
    return s[i..][0..n];
}
fn string(s: []const u8, i: usize) ![]const u8 {
    if (i >= s.len) return error.Truncated;
    return s[i .. mem.indexOfScalarPos(u8, s, i, 0) orelse return error.Truncated];
}
const Span = struct {
    start: u64 = 0,
    size: u64 = 0,
    fn parse(s: []const u8) !Span {
        if (s.len != 16) return error.Width;
        const a = try wide(s[0..8]);
        const n = try wide(s[8..]);
        if (n == 0 or a > std.math.maxInt(u64) - n) return error.BadSpan;
        return .{ .start = a, .size = n };
    }
};
pub const Info = struct {
    clusters: [3]u8 = @splat(0),
    affinity: [10]u64 = @splat(0),
    count: usize = 0,
    method: []const u8 = "",
    ppi: [4]u32 = @splat(0),
    flags: [4]u32 = @splat(0),
    gic: [2]Span = @splat(.{}),
    stride: u64 = 0,
    banks: [3]Span = @splat(.{}),
    nbank: usize = 0,
    fixed: u32 = 0,
    dynamic: u32 = 0,
    placeholders: u32 = 0,
    off_fixed: u32 = 0,
    off_dynamic: u32 = 0,
    nomap: u32 = 0,
    reusable: u32 = 0,
    requested: u64 = 0,
    header_reserved: u32 = 0,
};
const Node = struct {
    name: []const u8,
    reg: []const u8 = "",
    compat: []const u8 = "",
    model: []const u8 = "",
    method: []const u8 = "",
    irq: []const u8 = "",
    status: []const u8 = "",
    alloc: []const u8 = "",
    size: []const u8 = "",
    alignment: []const u8 = "",
    ph: u32 = 0,
    parent: u32 = 0,
    cpu: u32 = 0,
    stride: u64 = 0,
    nomap: bool = false,
    reusable: bool = false,
    children: bool = false,
    fn put(n: *Node, k: []const u8, v: []const u8) !void {
        if (n.children) return error.PropertyOrder;
        inline for (.{ "reg", "compatible", "model", "method", "interrupts", "status", "alloc-ranges", "size", "alignment" }, .{ "reg", "compat", "model", "method", "irq", "status", "alloc", "size", "alignment" }) |key, field| {
            if (eq(k, key)) {
                if (@field(n, field).len != 0) return error.Duplicate;
                @field(n, field) = v;
                return;
            }
        }
        if (eq(k, "phandle")) n.ph = try cell(v) else if (eq(k, "interrupt-parent")) n.parent = try cell(v) else if (eq(k, "redistributor-stride")) n.stride = try wide(v) else if (eq(k, "cpu") and prefix(n.name, "core")) n.cpu = try cell(v) else if (eq(k, "no-map")) n.nomap = true else if (eq(k, "reusable")) n.reusable = true;
    }
};
var stack: [48]Node = undefined;
const State = struct {
    out: Info = .{},
    handles: [10]u32 = @splat(0),
    regs: [10]u64 = @splat(0),
    refs: [10]u32 = @splat(0),
    refs_n: usize = 0,
    group: usize = 0,
    gic: u32 = 0,
    parent: u32 = 0,
    timer: bool = false,
    fn reserve(self: *State, n: Node) !void {
        const o = &self.out;
        const disabled = eq(n.status, "disabled\x00");
        if (n.status.len != 0 and !disabled and !eq(n.status, "okay\x00")) return error.Status;
        if (n.nomap and n.reusable) return error.Conflict;
        o.nomap += @intFromBool(n.nomap);
        o.reusable += @intFromBool(n.reusable);
        if (n.reg.len != 0) {
            if (n.size.len != 0 or n.alloc.len != 0) return error.Conflict;
            _ = try Span.parse(n.reg);
            o.fixed += 1;
            o.off_fixed += @intFromBool(disabled);
        } else if (n.size.len != 0) {
            const amount = try wide(n.size);
            const window = try Span.parse(n.alloc);
            if (amount == 0 or amount > window.size) return error.Request;
            if (n.alignment.len != 0 and !std.math.isPowerOfTwo(try wide(n.alignment))) return error.Alignment;
            o.dynamic += 1;
            o.off_dynamic += @intFromBool(disabled);
            if (!disabled) o.requested = try std.math.add(u64, o.requested, amount);
        } else if (eq(n.name, "pkvm_guest_firmware") and n.alloc.len == 0) {
            o.placeholders += 1;
        } else return error.NoRange;
    }
    fn end(self: *State, d: usize) !void {
        if (d == 0) return;
        const n = stack[d];
        const o = &self.out;
        if (d == 1 and eq(n.name, "psci")) {
            if (o.method.len != 0 or !prefix(n.compat, "arm,psci-1.0\x00") or
                (!eq(n.method, "hvc\x00") and !eq(n.method, "smc\x00"))) return error.Psci;
            o.method = n.method[0..3];
        } else if (d == 1 and eq(n.name, "timer")) {
            if (self.timer or n.irq.len != 48 or !prefix(n.compat, "arm,armv8-timer\x00")) return error.Timer;
            self.timer = true;
            self.parent = n.parent;
            for (0..4) |i| {
                const a = n.irq[i * 12 ..];
                if (word(a) != 1 or word(a[4..]) >= 16) return error.Ppi;
                o.ppi[i] = word(a[4..]);
                o.flags[i] = word(a[8..]);
            }
        } else if ((d == 1 or (d == 2 and eq(stack[1].name, "soc"))) and eq(n.compat, "arm,gic-v3\x00")) {
            if (self.gic != 0 or n.ph == 0 or n.reg.len != 32) return error.Gic;
            self.gic = n.ph;
            o.stride = n.stride;
            o.gic = .{ try Span.parse(n.reg[0..16]), try Span.parse(n.reg[16..]) };
        } else if (d == 1 and prefix(n.name, "memory@")) {
            if (n.reg.len % 16 != 0 or n.reg.len == 0) return error.Memory;
            for (0..n.reg.len / 16) |i| {
                if (o.nbank == 3) return error.Memory;
                const s = try Span.parse(n.reg[i * 16 ..][0..16]);
                for (o.banks[0..o.nbank]) |p| if (s.start < p.start + p.size and p.start < s.start + s.size) return error.Overlap;
                o.banks[o.nbank] = s;
                o.nbank += 1;
            }
        } else if (d == 2 and eq(stack[1].name, "reserved-memory")) {
            try self.reserve(n);
        } else if (eq(stack[1].name, "cpus")) {
            if (d == 2 and prefix(n.name, "cpu@")) {
                if (o.count == 10 or n.ph == 0) return error.Cpu;
                self.handles[o.count] = n.ph;
                self.regs[o.count] = if (n.reg.len == 4) try cell(n.reg) else try wide(n.reg);
                o.count += 1;
            } else if (d >= 3 and eq(stack[2].name, "cpu-map")) {
                if (prefix(n.name, "core")) {
                    if (self.group >= 3 or self.refs_n >= 10 or n.cpu == 0 or !prefix(stack[d - 1].name, "cluster")) return error.Map;
                    self.refs[self.refs_n] = n.cpu;
                    self.refs_n += 1;
                    o.clusters[self.group] += 1;
                } else if (prefix(n.name, "cluster")) {
                    if (self.group >= 3 or o.clusters[self.group] == 0) return error.Map;
                    self.group += 1;
                }
            }
        }
    }
    fn finish(self: *State) !Info {
        const o = &self.out;
        if (self.gic == 0 or (if (self.parent != 0) self.parent else stack[0].parent) != self.gic or
            !self.timer or o.method.len == 0 or o.nbank == 0) return error.Incomplete;
        if (o.count == 0 or self.refs_n != o.count or self.group == 0) return error.Map;
        for (self.refs[0..o.count], 0..) |ref, i| {
            if (mem.indexOfScalar(u32, self.refs[0..i], ref) != null) return error.Map;
            const index = mem.indexOfScalar(u32, self.handles[0..o.count], ref) orelse return error.Map;
            o.affinity[i] = self.regs[index];
        }
        return o.*;
    }
};
fn identity(root: Node, source: Source, blob: []const u8) !void {
    const model: []const u8 = switch (source) {
        .virt => "linux,dummy-virt\x00",
        .Q81A => "XiaoMi Xring_o3 Q81A PAD\x00",
        .Q18 => "XiaoMi Xring_o3 Q18 PHONE\x00",
    };
    const compatible: []const u8 = switch (source) {
        .virt => "linux,dummy-virt\x00",
        .Q81A => "XiaoMi,Xring_o3-q81a-pad\x00",
        .Q18 => "XiaoMi,Xring_o3-q18-phone\x00",
    };
    if (!eq(root.model, model) or !eq(root.compat, compatible)) return error.OtherBoard;
    if (source != .virt) {
        var hash: [32]u8 = undefined;
        std.crypto.hash.sha2.Sha256.hash(blob, &hash, .{});
        const hex = std.fmt.bytesToHex(hash, .lower);
        if (!eq(&hex, if (source == .Q81A) pins.pad else pins.fold)) return error.Unpinned;
    }
}
pub fn read(blob: []const u8, source: Source) !Info {
    if (try platform.total(blob) != blob.len) return error.Size;
    const start: usize = word(blob[8..]);
    const ns: usize = word(blob[12..]);
    var r: usize = word(blob[16..]);
    const body = try slice(blob, start, word(blob[36..]));
    const names = try slice(blob, ns, word(blob[32..]));
    if (r < 40 or r % 8 != 0 or start % 4 != 0 or start + body.len > ns) return error.Layout;
    var st = State{};
    while (true) : (r += 16) {
        const pair = try slice(blob[0..start], r, 16);
        if (mem.allEqual(u8, pair, 0)) break;
        _ = try Span.parse(pair);
        st.out.header_reserved += 1;
    }
    var depth: usize = 0;
    var i: usize = 0;
    var checked = false;
    while (i < body.len) {
        const tag = word(try slice(body, i, 4));
        i += 4;
        switch (tag) {
            1 => {
                const name = try string(body, i);
                if (depth == stack.len or (depth == 0 and (name.len != 0 or checked))) return error.Depth;
                if (depth == 1 and !checked) {
                    try identity(stack[0], source, blob);
                    checked = true;
                }
                if (depth != 0) stack[depth - 1].children = true;
                stack[depth] = .{ .name = name };
                depth += 1;
                i = mem.alignForward(usize, i + name.len + 1, 4);
            },
            2 => {
                if (depth == 0) return error.Depth;
                depth -= 1;
                try st.end(depth);
            },
            3 => {
                if (depth == 0) return error.Depth;
                const attr = try slice(body, i, 8);
                i += 8;
                const v = try slice(body, i, word(attr));
                try stack[depth - 1].put(try string(names, word(attr[4..])), v);
                i = mem.alignForward(usize, i + v.len, 4);
            },
            4 => {},
            9 => {
                if (depth != 0 or !checked or i != body.len) return error.End;
                return st.finish();
            },
            else => return error.Token,
        }
    }
    return error.End;
}
