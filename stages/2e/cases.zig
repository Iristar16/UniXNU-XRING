const std = @import("std");
const r = @import("reader.zig");
const t = std.testing;
const pad = @embedFile("pad.dtb");
const fold = @embedFile("fold.dtb");
test "both OTA identities and reservations" {
    for ([_]r.Info{ try r.read(pad, .Q81A), try r.read(fold, .Q18) }) |v| {
        try t.expect(v.fixed == 31 and v.dynamic == 12 and v.placeholders == 1);
        try t.expect(v.off_fixed == 1 and v.off_dynamic == 5 and v.requested == 412745728);
        try t.expect(v.count == 10 and v.nbank == 3);
    }
}
test "no cross selection or live fallback" {
    try t.expectError(error.OtherBoard, r.read(pad, .Q18));
    try t.expectError(error.OtherBoard, r.read(fold, .Q81A));
    try t.expectError(error.OtherBoard, r.read(fold, .virt));
    try t.expectError(error.OtherBoard, r.read(pad, .virt));
    try t.expectError(error.OtherBoard, r.read(@embedFile("virt.dtb"), .Q81A));
    try t.expectError(error.OtherBoard, r.read(@embedFile("virt.dtb"), .Q18));
}
test "O1, unknown board, bad model or compatible" {
    inline for (.{ "O81A", "O80", "Q1", "model", "compatible" }) |name| {
        const data = @embedFile(name ++ ".dtb");
        try t.expectError(error.OtherBoard, r.read(data, .Q81A));
        try t.expectError(error.OtherBoard, r.read(data, .Q18));
    }
}
test "proxy Q18 fails despite matching identity" {
    try t.expectError(error.Unpinned, r.read(@embedFile("proxy.dtb"), .Q18));
}
test "damage fails closed" {
    try t.expectError(error.BadHeader, r.read(pad[0..20], .Q81A));
    try t.expectError(error.Size, r.read(fold[0 .. fold.len - 1], .Q18));
    const b = try t.allocator.dupe(u8, pad);
    defer t.allocator.free(b);
    b[b.len - 1] ^= 1;
    try t.expectError(error.Unpinned, r.read(b, .Q81A));
    @memset(b[8..12], 255);
    try t.expectError(error.Truncated, r.read(b, .Q81A));
    b[0] = 0;
    try t.expectError(error.BadHeader, r.read(b, .Q81A));
}
test "generated virt FDT preflight only" {
    const v = try r.read(@embedFile("virt.dtb"), .virt);
    try t.expect(v.count == 2 and v.nbank == 1 and v.gic[0].start == 0x8000000);
}
