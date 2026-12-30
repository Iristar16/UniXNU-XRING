//! Separate test entry point. No fixture is linked by main.zig itself.
const app = @import("main.zig");
pub const fixture = @embedFile("fixture.dtb");
pub fn main() @import("std").os.uefi.Status {
    return app.probe();
}
