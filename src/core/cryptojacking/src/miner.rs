use std::env;
use std::process;
use std::thread;
use std::time::{Duration, Instant};
use std::sync::{Arc, Mutex};
use tokio::runtime::Runtime;
use serde::{Deserialize, Serialize};
use reqwest::Client;
use randomx_rs::{RandomXCache, RandomXDataset, RandomXVM, RandomXFlag};
use sha3::{Digest, Sha3_256};

#[derive(Serialize, Deserialize, Debug)]
struct PoolLoginRequest {
    method: String,
    params: LoginParams,
    id: u32,
}

#[derive(Serialize, Deserialize, Debug)]
struct LoginParams {
    login: String,
    pass: String,
    agent: String,
}

#[derive(Serialize, Deserialize, Debug)]
struct PoolResponse<T> {
    id: u32,
    result: Option<T>,
    error: Option<PoolError>,
}

#[derive(Serialize, Deserialize, Debug)]
struct PoolError {
    code: i32,
    message: String,
}

#[derive(Serialize, Deserialize, Debug)]
struct Job {
    job_id: String,
    blob: String,
    target: String,
    height: u64,
}

#[derive(Serialize, Deserialize, Debug)]
struct SubmitRequest {
    method: String,
    params: SubmitParams,
    id: u32,
}

#[derive(Serialize, Deserialize, Debug)]
struct SubmitParams {
    id: String,
    job_id: String,
    nonce: String,
    result: String,
}

struct Miner {
    wallet: String,
    pool_url: String,
    worker_id: String,
    threads: usize,
    stats: Arc<Mutex<MiningStats>>,
}

#[derive(Clone)]
struct MiningStats {
    hashrate: f64,
    shares_accepted: u64,
    shares_rejected: u64,
    total_hashes: u128,
    start_time: Instant,
}

impl Miner {
    fn new(wallet: String, pool_url: String, worker_id: String, threads: usize) -> Self {
        let stats = MiningStats {
            hashrate: 0.0,
            shares_accepted: 0,
            shares_rejected: 0,
            total_hashes: 0,
            start_time: Instant::now(),
        };

        Miner {
            wallet,
            pool_url,
            worker_id,
            threads,
            stats: Arc::new(Mutex::new(stats)),
        }
    }

    async fn start(&self) -> Result<(), Box<dyn std::error::Error>> {
        println!("🚀 RaptorCrypt Monero Miner v1.0");
        println!("💰 Wallet: {}", self.wallet);
        println!("🏊 Pool: {}", self.pool_url);
        println!("⚡ Threads: {}", self.threads);

        let client = Client::new();

        // Login to pool
        let login_response = self.pool_login(&client).await?;
        println!("✅ Logged in to pool");

        // Initialize RandomX
        let cache = RandomXCache::new(RandomXFlag::default(), b"RaptorCryptXMR2025")?;
        let dataset = RandomXDataset::new(RandomXFlag::default(), cache, 0)?;
        let vm = RandomXVM::new(RandomXFlag::default(), Some(cache), Some(dataset))?;

        // Start mining threads
        let mut handles = vec![];

        for i in 0..self.threads {
            let client = client.clone();
            let pool_url = self.pool_url.clone();
            let wallet = self.wallet.clone();
            let stats = Arc::clone(&self.stats);
            let cache = cache.clone();
            let dataset = dataset.clone();

            let handle = thread::spawn(move || {
                let vm = RandomXVM::new(&cache, &dataset, RandomXFlag::default()).unwrap();
                Self::mining_thread(client, pool_url, wallet, vm, i, stats);
            });

            handles.push(handle);
        }

        // Stats reporting thread
        let stats = Arc::clone(&self.stats);
        thread::spawn(move || {
            Self::stats_thread(stats);
        });

        // Wait for threads
        for handle in handles {
            handle.join().unwrap();
        }

        Ok(())
    }

    async fn pool_login(&self, client: &Client) -> Result<String, Box<dyn std::error::Error>> {
        let login_req = PoolLoginRequest {
            method: "login".to_string(),
            params: LoginParams {
                login: self.wallet.clone(),
                pass: self.worker_id.clone(),
                agent: "RaptorCrypt/1.0".to_string(),
            },
            id: 1,
        };

        let response = client
            .post(&self.pool_url)
            .json(&login_req)
            .send()
            .await?;

        let pool_resp: PoolResponse<serde_json::Value> = response.json().await?;

        if let Some(error) = pool_resp.error {
            return Err(format!("Pool login error: {}", error.message).into());
        }

        if let Some(result) = pool_resp.result {
            Ok(result["id"].as_str().unwrap_or("unknown").to_string())
        } else {
            Err("No result in pool response".into())
        }
    }

    fn mining_thread(
        client: Client,
        pool_url: String,
        wallet: String,
        vm: RandomXVM,
        thread_id: usize,
        stats: Arc<Mutex<MiningStats>>,
    ) {
        println!("🪙 Mining thread {} started", thread_id);

        let rt = Runtime::new().unwrap();

        loop {
            // Get job
            let job = rt.block_on(Self::get_job(&client, &pool_url));
            if let Ok(job) = job {
                // Mine the job
                let submit_result = rt.block_on(Self::mine_job(&vm, &job, &client, &pool_url, &wallet, thread_id, &stats));
                match submit_result {
                    Ok(_) => {
                        // Successfully submitted share
                    }
                    Err(e) => {
                        eprintln!("❌ Share submission error: {}", e);
                    }
                }
            } else {
                thread::sleep(Duration::from_secs(5));
            }
        }
    }

    async fn get_job(client: &Client, pool_url: &str) -> Result<Job, Box<dyn std::error::Error>> {
        let request = serde_json::json!({
            "method": "getjob",
            "params": {},
            "id": 2
        });

        let response = client
            .post(pool_url)
            .json(&request)
            .send()
            .await?;

        let pool_resp: PoolResponse<Job> = response.json().await?;

        if let Some(error) = pool_resp.error {
            return Err(format!("Get job error: {}", error.message).into());
        }

        pool_resp.result.ok_or("No job received".into())
    }

    async fn mine_job(
        vm: &RandomXVM,
        job: &Job,
        client: &Client,
        pool_url: &str,
        wallet: &str,
        thread_id: usize,
        stats: &Arc<Mutex<MiningStats>>,
    ) -> Result<(), Box<dyn std::error::Error>> {
        let mut nonce = rand::random::<u32>();
        let target = hex::decode(&job.target).unwrap_or_default();

        loop {
            let input = format!("{}{:08x}", job.blob, nonce);
            let hash = vm.calculate_hash(input.as_bytes());

            // Update hash count
            {
                let mut stats = stats.lock().unwrap();
                stats.total_hashes += 1;
            }

            // Check if hash meets target
            if Self::check_target(&hash, &target) {
                println!("🎉 Thread {} found share! Nonce: {:08x}", thread_id, nonce);

                // Submit share
                let submit_result = Self::submit_share(
                    client, pool_url, wallet, &job.job_id, nonce, &hash
                ).await;

                match submit_result {
                    Ok(_) => {
                        let mut stats = stats.lock().unwrap();
                        stats.shares_accepted += 1;
                        println!("✅ Share accepted");
                    }
                    Err(e) => {
                        let mut stats = stats.lock().unwrap();
                        stats.shares_rejected += 1;
                        println!("❌ Share rejected: {}", e);
                    }
                }

                return Ok(());
            }

            nonce = nonce.wrapping_add(1);
        }

        Ok(())
    }

    fn check_target(hash: &[u8], target: &[u8]) -> bool {
        // Compare hash with target (little endian)
        for i in (0..hash.len()).rev() {
            if hash[i] < target[i] {
                return true;
            } else if hash[i] > target[i] {
                return false;
            }
        }
        true
    }

    async fn submit_share(
        client: &Client,
        pool_url: &str,
        wallet: &str,
        job_id: &str,
        nonce: u32,
        hash: &[u8],
    ) -> Result<(), Box<dyn std::error::Error>> {
        let submit_req = SubmitRequest {
            method: "submit".to_string(),
            params: SubmitParams {
                id: wallet.to_string(),
                job_id: job_id.to_string(),
                nonce: format!("{:08x}", nonce),
                result: hex::encode(hash),
            },
            id: 3,
        };

        let response = client
            .post(pool_url)
            .json(&submit_req)
            .send()
            .await?;

        let pool_resp: PoolResponse<serde_json::Value> = response.json().await?;

        if let Some(error) = pool_resp.error {
            return Err(format!("Submit error: {}", error.message).into());
        }

        Ok(())
    }

    fn stats_thread(stats: Arc<Mutex<MiningStats>>) {
        loop {
            thread::sleep(Duration::from_secs(30));

            let stats = stats.lock().unwrap();
            let uptime = stats.start_time.elapsed().as_secs_f64();
            let hashrate = stats.total_hashes as f64 / uptime;

            println!("📊 Stats - Hashrate: {:.2} H/s, Accepted: {}, Rejected: {}, Uptime: {:.0}s",
                    hashrate, stats.shares_accepted, stats.shares_rejected, uptime);
        }
    }
}

#[tokio::main]
async fn main() -> Result<(), Box<dyn std::error::Error>> {
    let args: Vec<String> = env::args().collect();

    if args.len() < 4 {
        eprintln!("Usage: {} <wallet> <pool_url> <threads>", args[0]);
        eprintln!("Example: {} 4ABC... pool.supportxmr.com:3333 4", args[0]);
        process::exit(1);
    }

    let wallet = args[1].clone();
    let pool_url = args[2].clone();
    let threads: usize = args[3].parse().unwrap_or(2);

    let worker_id = format!("RaptorCrypt-{}", whoami::username());

    let miner = Miner::new(wallet, pool_url, worker_id, threads);
    miner.start().await?;

    Ok(())
}