use std::net::{IpAddr, Ipv4Addr, TcpListener, TcpStream};
use std::time::Duration;
use tokio::time::timeout;
use std::sync::Arc;
use tokio::sync::Mutex;
use std::collections::{HashSet, HashMap};
use rand::Rng;
use tokio::io::{AsyncReadExt, AsyncWriteExt};

#[derive(Debug, Clone)]
pub struct HostInfo {
    pub ip: String,
    pub open_ports: Vec<u16>,
    pub os_fingerprint: Option<String>,
    pub services: HashMap<u16, String>,
    pub vulnerability_score: f32,
}

pub struct NetworkScanner {
    local_network: String,
    scanned_hosts: HashSet<String>,
    discovered_hosts: Vec<HostInfo>,
    scan_threads: usize,
    timeout: Duration,
}

impl NetworkScanner {
    pub fn new() -> Self {
        Self {
            local_network: Self::detect_local_network(),
            scanned_hosts: HashSet::new(),
            discovered_hosts: Vec::new(),
            scan_threads: 20,
            timeout: Duration::from_secs(5),
        }
    }

    fn detect_local_network() -> String {
        // This would detect the local network range
        // For now, return a default range
        "192.168.1.0/24".to_string()
    }

    pub async fn scan_network(&mut self) -> Result<Vec<HostInfo>, Box<dyn std::error::Error + Send + Sync>> {
        println!("🔍 Scanning network: {}", self.local_network);

        let ip_range = self.parse_network_range(&self.local_network)?;
        let mut tasks = Vec::new();

        // Create scanning tasks
        for ip in ip_range {
            if !self.scanned_hosts.contains(&ip) {
                let ip_clone = ip.clone();
                let timeout = self.timeout;

                let task = tokio::spawn(async move {
                    Self::scan_host(ip_clone, timeout).await
                });

                tasks.push(task);
                self.scanned_hosts.insert(ip);
            }
        }

        // Wait for all scans to complete
        let mut results = Vec::new();
        for task in tasks {
            if let Ok(result) = task.await {
                if let Ok(Some(host_info)) = result {
                    results.push(host_info);
                }
            }
        }

        self.discovered_hosts.extend(results.clone());
        println!("   Discovered {} hosts", results.len());

        Ok(results)
    }

    async fn scan_host(ip: String, timeout_duration: Duration) -> Result<Option<HostInfo>, Box<dyn std::error::Error + Send + Sync>> {
        let mut host_info = HostInfo {
            ip: ip.clone(),
            open_ports: Vec::new(),
            os_fingerprint: None,
            services: std::collections::HashMap::new(),
            vulnerability_score: 0.0,
        };

        // Common ports to scan
        let ports = vec![21, 22, 23, 25, 53, 80, 110, 135, 139, 143, 443, 445, 993, 995, 3389, 5985];

        // Check if host is up (ping)
        if !Self::host_is_up(&ip, timeout_duration).await {
            return Ok(None);
        }

        // Scan ports
        for &port in &ports {
            if Self::port_is_open(&ip, port, timeout_duration).await {
                host_info.open_ports.push(port);
                host_info.services.insert(port, Self::identify_service(port));
            }
        }

        // OS fingerprinting
        host_info.os_fingerprint = Self::fingerprint_os(&ip, &host_info.open_ports).await;

        // Calculate vulnerability score
        host_info.vulnerability_score = Self::calculate_vulnerability_score(&host_info);

        Ok(Some(host_info))
    }

    async fn host_is_up(ip: &str, timeout_duration: Duration) -> bool {
        // Try to connect to a common port to check if host is up
        Self::port_is_open(ip, 80, timeout_duration).await ||
        Self::port_is_open(ip, 443, timeout_duration).await ||
        Self::port_is_open(ip, 22, timeout_duration).await
    }

    async fn port_is_open(ip: &str, port: u16, timeout_duration: Duration) -> bool {
        match timeout(timeout_duration, tokio::net::TcpStream::connect((ip, port))).await {
            Ok(Ok(_)) => true,
            _ => false,
        }
    }

    fn identify_service(port: u16) -> String {
        match port {
            21 => "FTP".to_string(),
            22 => "SSH".to_string(),
            23 => "Telnet".to_string(),
            25 => "SMTP".to_string(),
            53 => "DNS".to_string(),
            80 => "HTTP".to_string(),
            110 => "POP3".to_string(),
            135 => "RPC".to_string(),
            139 => "NetBIOS".to_string(),
            143 => "IMAP".to_string(),
            443 => "HTTPS".to_string(),
            445 => "SMB".to_string(),
            993 => "IMAPS".to_string(),
            995 => "POP3S".to_string(),
            3389 => "RDP".to_string(),
            5985 => "WinRM".to_string(),
            _ => "Unknown".to_string(),
        }
    }

    async fn fingerprint_os(ip: &str, open_ports: &[u16]) -> Option<String> {
        // Simple OS fingerprinting based on open ports
        if open_ports.contains(&445) && open_ports.contains(&139) {
            return Some("Windows".to_string());
        }

        if open_ports.contains(&22) && !open_ports.contains(&445) {
            return Some("Linux/Unix".to_string());
        }

        if open_ports.contains(&80) && open_ports.contains(&443) {
            // Could be anything, try banner grabbing
            if let Some(banner) = Self::grab_http_banner(ip, 80).await {
                if banner.contains("Apache") {
                    return Some("Linux (Apache)".to_string());
                } else if banner.contains("IIS") {
                    return Some("Windows (IIS)".to_string());
                }
            }
        }

        Some("Unknown".to_string())
    }

    async fn grab_http_banner(ip: &str, port: u16) -> Option<String> {
        match timeout(Duration::from_secs(3), tokio::net::TcpStream::connect((ip, port))).await {
            Ok(Ok(mut stream)) => {
                let request = b"HEAD / HTTP/1.0\r\nHost: localhost\r\n\r\n";
                if stream.write_all(request).await.is_ok() {
                    let mut buffer = [0; 1024];
                    if let Ok(n) = stream.read(&mut buffer).await {
                        let response = String::from_utf8_lossy(&buffer[..n]);
                        return Some(response.to_string());
                    }
                }
            }
            _ => {}
        }
        None
    }

    fn calculate_vulnerability_score(host_info: &HostInfo) -> f32 {
        let mut score = 0.0;

        // Port-based scoring
        for &port in &host_info.open_ports {
            score += match port {
                445 => 0.9,  // SMB - high risk
                3389 => 0.8, // RDP - high risk
                135 => 0.7,  // RPC - medium-high risk
                139 => 0.6,  // NetBIOS - medium risk
                21 => 0.5,   // FTP - medium risk
                23 => 0.5,   // Telnet - medium risk
                80 => 0.3,   // HTTP - low-medium risk
                443 => 0.2,  // HTTPS - low risk
                _ => 0.1,     // Other ports - low risk
            };
        }

        // OS-based adjustments
        if let Some(os) = &host_info.os_fingerprint {
            if os.contains("Windows") {
                score *= 1.2; // Windows often more vulnerable
            } else if os.contains("Linux") {
                score *= 0.9; // Linux often more secure
            }
        }

        // Normalize score to 0-1 range
        (score / 10.0f32).min(1.0f32)
    }

    pub fn get_vulnerable_hosts(&self, min_score: f32) -> Vec<&HostInfo> {
        self.discovered_hosts.iter()
            .filter(|host| host.vulnerability_score >= min_score)
            .collect()
    }

    pub fn get_hosts_by_service(&self, service: &str) -> Vec<&HostInfo> {
        self.discovered_hosts.iter()
            .filter(|host| host.services.values().any(|s| s == service))
            .collect()
    }

    pub fn get_hosts_by_os(&self, os: &str) -> Vec<&HostInfo> {
        self.discovered_hosts.iter()
            .filter(|host| host.os_fingerprint.as_ref().map_or(false, |h_os| h_os.contains(os)))
            .collect()
    }

    pub async fn continuous_scan(&mut self) -> Result<(), Box<dyn std::error::Error + Send + Sync>> {
        loop {
            self.scan_network().await?;
            tokio::time::sleep(Duration::from_secs(300)).await; // Scan every 5 minutes
        }
    }

    fn parse_network_range(&self, network: &str) -> Result<Vec<String>, Box<dyn std::error::Error + Send + Sync>> {
        // Simple CIDR parsing for /24 networks
        if let Some((base_ip, mask)) = network.split_once('/') {
            if mask == "24" {
                let octets: Vec<&str> = base_ip.split('.').collect();
                if octets.len() == 4 {
                    if let Ok(base) = octets[0..3].join(".").parse::<Ipv4Addr>() {
                        let mut ips = Vec::new();
                        for i in 1..255 {
                            let ip = Ipv4Addr::new(base.octets()[0], base.octets()[1], base.octets()[2], i);
                            ips.push(ip.to_string());
                        }
                        return Ok(ips);
                    }
                }
            }
        }

        // Fallback: return some test IPs
        Ok(vec![
            "192.168.1.1".to_string(),
            "192.168.1.100".to_string(),
            "192.168.1.150".to_string(),
        ])
    }

    pub fn generate_scan_report(&self) -> String {
        let mut report = String::new();
        report.push_str("Network Scan Report\n");
        report.push_str("==================\n\n");

        report.push_str(&format!("Network Range: {}\n", self.local_network));
        report.push_str(&format!("Hosts Scanned: {}\n", self.scanned_hosts.len()));
        report.push_str(&format!("Hosts Discovered: {}\n\n", self.discovered_hosts.len()));

        report.push_str("Vulnerable Hosts (score > 0.5):\n");
        for host in self.get_vulnerable_hosts(0.5) {
            report.push_str(&format!("- {} (score: {:.2}, OS: {:?})\n",
                host.ip, host.vulnerability_score, host.os_fingerprint));
            report.push_str(&format!("  Open ports: {:?}\n", host.open_ports));
        }

        report.push_str("\nHosts by Operating System:\n");
        let windows_hosts = self.get_hosts_by_os("Windows");
        let linux_hosts = self.get_hosts_by_os("Linux");

        report.push_str(&format!("- Windows: {}\n", windows_hosts.len()));
        report.push_str(&format!("- Linux: {}\n", linux_hosts.len()));

        report.push_str("\nHosts by Service:\n");
        let smb_hosts = self.get_hosts_by_service("SMB");
        let rdp_hosts = self.get_hosts_by_service("RDP");
        let web_hosts = self.get_hosts_by_service("HTTP");

        report.push_str(&format!("- SMB: {}\n", smb_hosts.len()));
        report.push_str(&format!("- RDP: {}\n", rdp_hosts.len()));
        report.push_str(&format!("- HTTP: {}\n", web_hosts.len()));

        report
    }
}
