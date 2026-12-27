// src/shellcode.rs
// Interface to Zig shellcode executor

extern "C" {
    pub fn zig_execute_shellcode(code: *const u8, len: usize);
}

pub fn execute_shellcode(code: &[u8]) {
    unsafe {
        zig_execute_shellcode(code.as_ptr(), code.len());
    }
}