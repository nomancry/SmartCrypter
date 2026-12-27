// Simple Virus Library - Research Only
// Basic examples of virus components

pub mod simple_infection;
pub mod simple_payload;
pub mod simple_stealth;

// Re-export for easy access
pub use simple_infection::SimpleInfection;
pub use simple_payload::SimplePayload;
pub use simple_stealth::SimpleVirusStealth;