const p = @import("platform.zig");
const std = @import("std");
test "lhasa: real Fold overlay must not select the Pad" {
    try std.testing.expectError(error.OtherBoard, p.inspect(@embedFile("q18.dtb")));
    std.debug.print("\nindependent lhasa Q18: OtherBoard\n", .{});
}
