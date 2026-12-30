//! Built only in the ignored scratch directory with verified inputs.
const std = @import("std");
const p = @import("platform.zig");
const t = std.testing;

test "Q81A merged and recompiled FDT agree" {
    for ([_][]const u8{ @embedFile("q81a.dtb"), @embedFile("q81a-rebuilt.dtb") }) |blob| {
        const info = try p.inspect(blob);
        try t.expect(info.gic_match);
        try t.expectEqual(3, info.bank_count);
        try t.expectEqual(31, info.reserved_count);
        try t.expect(info.location(p.violin_entry, 1) == .reserved);
        try t.expect(info.location(p.upstream_mailbox, 24) == .outside);
        try t.expect(info.initrd() == .missing);
    }
}

test "both O1 reference boards and the unmerged O3 tree are rejected" {
    for ([_][]const u8{ @embedFile("violin.dtb"), @embedFile("jinghu.dtb"), @embedFile("o3.dtb") }) |blob| {
        try t.expectError(error.OtherBoard, p.inspect(blob));
    }
}

test "real FDT with truncated tail or broken structure" {
    const tree = @embedFile("q81a.dtb");
    try t.expectError(error.Truncated, p.inspect(tree[0 .. tree.len - 1]));
    const copy = try t.allocator.dupe(u8, tree);
    defer t.allocator.free(copy);
    const first = std.mem.readInt(u32, copy[8..12], .big);
    copy[first] = 0xff;
    try t.expectError(error.BadTree, p.inspect(copy));
}
