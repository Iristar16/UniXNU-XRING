const p = @import("platform.zig");
const std = @import("std");

test "matrix: only the unmodified Q81A identity passes among seven inputs" {
    const q = try p.inspect(@embedFile("Q81A.dtb"));
    try std.testing.expect(q.gic_match);
    std.debug.print("\nQ81A: identity present, no handoff\n", .{});
    inline for (.{ "Q18", "Q1", "O81A", "O80", "model", "compatible" }) |id| {
        try std.testing.expectError(error.OtherBoard, p.inspect(@embedFile(id ++ ".dtb")));
        std.debug.print("{s}: OtherBoard\n", .{id});
    }
}
