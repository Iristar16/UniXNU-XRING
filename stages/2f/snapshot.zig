//! QEMU-only observation. The snapshot predates console output. No exit request.
const std = @import("std");
const efi = std.os.uefi;
const Desc = efi.tables.MemoryDescriptor;
var buffer: [128 * 1024]u8 align(8) = undefined;
fn log(comptime format: []const u8, args: anytype) void {
    const con = efi.system_table.con_out orelse return;
    var bytes: [148]u8 = undefined;
    const s = std.fmt.bufPrint(&bytes, "XR2F " ++ format ++ "\r\n", args) catch return;
    var out: [149]u16 = undefined;
    for (s, 0..) |c, i| out[i] = c;
    out[s.len] = 0;
    _ = con.outputString(out[0..s.len :0]);
}
pub fn main() efi.Status {
    const st = efi.system_table;
    if (st.hdr.signature != efi.tables.SystemTable.signature or st.hdr.header_size < @sizeOf(efi.tables.SystemTable)) return .incompatible_version;
    const bs = st.boot_services orelse return .unsupported;
    const BS = efi.tables.BootServices;
    if (bs.hdr.signature != BS.signature or bs.hdr.header_size < @offsetOf(BS, "getMemoryMap") + 8) return .incompatible_version;
    var size: usize = buffer.len;
    var stride: usize = 0;
    var key: usize = 0;
    var version: u32 = 0;
    if (bs.getMemoryMap(&size, @ptrCast(&buffer), &key, &stride, &version) != .success or
        size == 0 or size > buffer.len or stride < @sizeOf(Desc) or stride % 8 != 0 or size % stride != 0 or version != 1) return .device_error;
    log("map {d} {d} {d} {d}", .{ size, stride, version, size / stride });
    var i: usize = 0;
    while (i < size) : (i += stride) {
        const d: *const Desc = @ptrCast(@alignCast(&buffer[i]));
        const attr: u64 = @bitCast(d.attribute);
        log("d {d} {d} {x} {x} {d} {x}", .{ i / stride, @intFromEnum(d.type), d.physical_start, d.virtual_start, d.number_of_pages, attr });
    }
    log("no-handoff return", .{});
    return .success;
}
