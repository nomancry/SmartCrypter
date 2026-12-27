# Build
cargo build --release --features backdoor
upx --ultra-brute target/release/backdoor.exe

# Deploy
- ฝังใน PDF, Office macro, ISO
- หรือใช้ spear-phishing