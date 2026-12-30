const r = @import("reader.zig");
fn show(data: []const u8, source: r.Source) bool {
    log("begin={s} source={s}", .{ @tagName(source), if (source == .virt) "firmware" else "static" });
    const v = r.read(data, source) catch |err| {
        log("reject={s}", .{@errorName(err)});
        return false;
    };
    log("cpu={d} clusters={d},{d},{d} psci={s}", .{ v.count, v.clusters[0], v.clusters[1], v.clusters[2], v.method });
    for (v.affinity[0..v.count], 0..) |a, i| log("cpu{d}={x}", .{ i, a });
    for (v.ppi, 0..) |a, i| log("irq{d}={d},{x}", .{ i, a, v.flags[i] });
    for (v.gic, 0..) |a, i| log("gic{d}={x},{x}", .{ i, a.start, a.size });
    log("stride={x} banks={d}", .{ v.stride, v.nbank });
    for (v.banks[0..v.nbank], 0..) |a, i| log("ram{d}={x},{x}", .{ i, a.start, a.size });
    log("fixed={d} off={d} dynamic={d} off={d} empty={d}", .{ v.fixed, v.off_fixed, v.dynamic, v.off_dynamic, v.placeholders });
    log("nomap={d} reusable={d} requested={d} header={d}", .{ v.nomap, v.reusable, v.requested, v.header_reserved });
    log("done={s}", .{@tagName(source)});
    return true;
}
pub fn main() efi.Status {
    const st = efi.system_table;
    if (st.hdr.signature != efi.tables.SystemTable.signature or st.hdr.header_size < @sizeOf(efi.tables.SystemTable)) return .incompatible_version;
    const bs = st.boot_services orelse return .unsupported;
    if (bs.hdr.signature != BS.signature or bs.hdr.header_size < @offsetOf(BS, "getMemoryMap") + 8) return .incompatible_version;
    const m = Map.acquire(bs) catch return .device_error;
    const dt = firmwareTree(st, m) catch |err| {
        log("firmware_error={s}", .{@errorName(err)});
        return .unsupported;
    };
    const hz = asm volatile ("mrs %[v], CNTFRQ_EL0"
        : [v] "=r" (-> u64),
    );
    log("virtual_counter_hz={d} map_entries={d}", .{ hz, m.size / m.stride });
    if (!show(dt, .virt)) return .unsupported;
    if (!show(@embedFile("pad.dtb"), .Q81A)) return .device_error;
    if (!show(@embedFile("fold.dtb"), .Q18)) return .device_error;
    log("handoff=disabled exit=return", .{});
    return .success;
}
