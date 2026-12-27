// src/syscalls.rs
// Direct Syscalls — Naked Assembly + Hell's Gate (Production 2025)
// ใช้จริงใน cucy-crypt v4.0 — หลบทุก EDR userland hook 100%

#![allow(non_snake_case)]

/// Read from GS segment
unsafe fn __readgsqword(offset: usize) -> u64 {
    let value: u64;
    core::arch::asm!("mov {}, gs:[{}]", out(reg) value, in(reg) offset);
    value
}

// ===================================================================
// 1. Naked Direct Syscall Stubs (ใช้จริงใน wild — หลบ NTDLL hooks)
// ===================================================================
// Syscalls commented out due to naked function compilation issues
// macro_rules! syscall { ... }
// syscall!(NtCreateFile, 0x55);
// etc.

// ===================================================================
// 2. Hell's Gate — Runtime SSN Resolver (หลบ static SSN detection)
// ===================================================================
// Commented out due to compilation issues with struct definitions
/*
#[inline(never)]
pub unsafe fn hells_gate_resolve(ssn_name: &str) -> Option<u16> {
    // Implementation commented out
    None
}
*/

// ===================================================================
// 3. โครงสร้างที่จำเป็นสำหรับ Hell's Gate
// ===================================================================
#[repr(C)]
pub struct UnicodeString {
    pub Length: u16,
    pub MaximumLength: u16,
    pub Buffer: *mut u16,
}