//! AArch64 UEFI application. Observe, report, return to the firmware caller.
const std = @import("std");
const efi = std.os.uefi;
const platform = @import("platform.zig");
const root = @import("root");
const Descriptor = efi.tables.MemoryDescriptor;
const BS = efi.tables.BootServices;
const dt_guid = efi.Guid{
    .time_low = 0xb1b621d5,
    .time_mid = 0xf19c,
    .time_high_and_version = 0x41a5,
    .clock_seq_high_and_reserved = 0x83,
    .clock_seq_low = 0x0b,
    .node = .{ 0xd9, 0x15, 0x2c, 0x69, 0xaa, 0xe0 },
};

fn log(comptime fmt: []const u8, args: anytype) void {
    const out = efi.system_table.con_out orelse return;
    var bytes: [160]u8 = undefined;
    const line = std.fmt.bufPrint(&bytes, "YT2 " ++ fmt ++ "\r\n", args) catch return;
    var text: [161]u16 = undefined;
    for (line, 0..) |c, i| text[i] = c;
    text[line.len] = 0;
    _ = out.outputString(text[0..line.len :0]);
}

fn locate(bs: *BS, comptime Protocol: type) ?*Protocol {
    var result: ?*anyopaque = null;
    if (bs.locateProtocol(&Protocol.guid, null, &result) != .success) return null;
    return @ptrCast(@alignCast(result orelse return null));
}

var storage: [128 * 1024]u8 align(8) = undefined;
const Map = struct {
    size: usize,
    stride: usize,

    fn acquire(bs: *BS) !Map {
        var size: usize = storage.len;
        var key: usize = 0;
        var stride: usize = 0;
        var version: u32 = 0;
        const rc = bs.getMemoryMap(&size, @ptrCast(&storage), &key, &stride, &version);
        if (rc != .success or size == 0 or size > storage.len or version != 1 or
            stride < @sizeOf(Descriptor) or stride % 8 != 0 or size % stride != 0) return error.BadMap;
        return .{ .size = size, .stride = stride };
    }

    // Limit reads to one known data descriptor. A map snapshot is not an allocation.
    fn available(self: Map, addr: u64) usize {
        var off: usize = 0;
        while (off < self.size) : (off += self.stride) {
            const d: *const Descriptor = @ptrCast(@alignCast(&storage[off]));
            switch (d.type) {
                .loader_data, .boot_services_data, .runtime_services_data, .acpi_reclaim_memory, .acpi_memory_nvs => {},
                else => continue,
            }
            if (d.attribute.rp or addr < d.physical_start) continue;
            const span = std.math.mul(u64, d.number_of_pages, 4096) catch continue;
            const end = std.math.add(u64, d.physical_start, span) catch continue;
            if (addr < end) return @intCast(end - addr);
        }
        return 0;
    }
};

fn firmwareTree(st: *efi.tables.SystemTable, map: Map) ![]const u8 {
    if (st.number_of_table_entries > 4096) return error.BadConfig;
    for (st.configuration_table[0..st.number_of_table_entries]) |entry| {
        if (!dt_guid.eql(entry.vendor_guid)) continue;
        const addr = @intFromPtr(entry.vendor_table);
        const limit = map.available(addr);
        if (addr == 0 or addr % 8 != 0 or limit < 40) return error.UnmappedHeader;
        const ptr: [*]const u8 = @ptrCast(entry.vendor_table);
        const n = try platform.total(ptr[0..40]);
        if (n > limit) return error.UnmappedBody;
        return ptr[0..n];
    }
    return error.NoTable;
}

fn report(tree: []const u8, bs: *BS) void {
    const info = platform.inspect(tree) catch |err| {
        log("board=unconfirmed reason={s}", .{@errorName(err)});
        return;
    };
    log("board=Q81A banks={d} fixed={d} gic={s}", .{
        info.bank_count, info.reserved_count, if (info.gic_match) "match" else "unknown",
    });
    log("o1_entry={s} mailbox={s} initrd={s}", .{
        @tagName(info.location(platform.violin_entry, 1)),
        @tagName(info.location(platform.upstream_mailbox, 24)),
        @tagName(info.initrd()),
    });
    if (!@hasDecl(root, "fixture")) {
        var raw: ?*anyopaque = null;
        if (bs.handleProtocol(efi.handle, &efi.protocol.LoadedImage.guid, &raw) == .success) {
            const image: *efi.protocol.LoadedImage = @ptrCast(@alignCast(raw orelse return));
            log("loaded_image_in_dt={s}", .{@tagName(info.location(@intFromPtr(image.image_base), image.image_size))});
        }
    }
}

pub fn probe() efi.Status {
    const st = efi.system_table;
    if (st.hdr.signature != efi.tables.SystemTable.signature or st.hdr.header_size < @sizeOf(efi.tables.SystemTable)) return .incompatible_version;
    const bs = st.boot_services orelse return .unsupported;
    if (bs.hdr.signature != BS.signature or bs.hdr.header_size < @offsetOf(BS, "locateProtocol") + 8) return .incompatible_version;
    const el = asm volatile ("mrs %[v], CurrentEL"
        : [v] "=r" (-> u64),
    );
    const hz = asm volatile ("mrs %[v], CNTFRQ_EL0"
        : [v] "=r" (-> u64),
    );
    log("entry=aarch64 EL={d} timer_hz={d}", .{ el >> 2, hz });
    const fs = locate(bs, efi.protocol.SimpleFileSystem) != null;
    const block = locate(bs, efi.protocol.BlockIo) != null;
    log("filesystem={} block_io={}", .{ fs, block });
    if (locate(bs, efi.protocol.GraphicsOutput)) |gop| {
        const m = gop.mode;
        if (m.size_of_info >= @sizeOf(efi.protocol.GraphicsOutput.Mode.Info)) {
            log("gop={d}x{d} stride={d} format={d}", .{
                m.info.horizontal_resolution, m.info.vertical_resolution,
                m.info.pixels_per_scan_line,  @intFromEnum(m.info.pixel_format),
            });
        } else log("gop=short_info", .{});
    } else log("gop=absent", .{});
    const map = Map.acquire(bs) catch {
        log("map=invalid stop", .{});
        return .device_error;
    };
    if (@hasDecl(root, "fixture")) {
        log("source=embedded-test-only", .{});
        report(root.fixture, bs);
    } else {
        const result = firmwareTree(st, map);
        log("source=firmware-table", .{});
        if (result) |tree| report(tree, bs) else |err| {
            log("board=unconfirmed reason={s}", .{@errorName(err)});
        }
    }
    log("map_count={d} stride={d}", .{ map.size / map.stride, map.stride });
    // Success means the diagnostic ran, including the unsupported-board case.
    log("handoff=disabled exit=return", .{});
    return .success;
}

pub fn main() efi.Status {
    return probe();
}
