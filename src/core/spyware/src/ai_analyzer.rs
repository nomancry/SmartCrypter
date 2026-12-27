use ort::{Environment, GraphOptimizationLevel, Session, SessionBuilder};
use regex::Regex;
use std::collections::HashMap;
use std::path::Path;

pub struct DataAnalyzer {
    keystroke_model: Option<Session>,
    sensitive_pattern_model: Option<Session>,
    patterns: Vec<Regex>,
}

impl DataAnalyzer {
    pub fn new() -> Self {
        Self {
            keystroke_model: None,
            sensitive_pattern_model: None,
            patterns: Vec::new(),
        }
    }

    pub fn load_models(&mut self) -> Result<(), Box<dyn std::error::Error>> {
        let env = Environment::builder()
            .with_name("spyware_analyzer")
            .build()?;

        // Load keystroke analysis model
        let keystroke_path = Path::new("../../models/spyware/keystroke_analyzer.onnx");
        if keystroke_path.exists() {
            self.keystroke_model = Some(
                SessionBuilder::new(&env)?
                    .with_optimization_level(GraphOptimizationLevel::Level3)?
                    .with_model_from_file(keystroke_path)?
            );
        }

        // Load sensitive pattern model
        let pattern_path = Path::new("../../models/spyware/sensitive_pattern_analyzer.onnx");
        if pattern_path.exists() {
            self.sensitive_pattern_model = Some(
                SessionBuilder::new(&env)?
                    .with_optimization_level(GraphOptimizationLevel::Level3)?
                    .with_model_from_file(pattern_path)?
            );
        }

        // Initialize regex patterns for sensitive data
        self.initialize_patterns();

        Ok(())
    }

    fn initialize_patterns(&mut self) {
        self.patterns = vec![
            Regex::new(r"\b\d{4}[\s\-]?\d{4}[\s\-]?\d{4}[\s\-]?\d{4}\b").unwrap(), // Credit card
            Regex::new(r"\b\d{3}[\s\-]?\d{2}[\s\-]?\d{4}\b").unwrap(), // SSN
            Regex::new(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b").unwrap(), // Email
            Regex::new(r"\b\d{10,15}\b").unwrap(), // Phone numbers
            Regex::new(r"\bpassword\s*[:=]\s*\w+").unwrap(), // Password patterns
            Regex::new(r"\bapi[_-]?key\s*[:=]\s*\w+").unwrap(), // API keys
            Regex::new(r"\btoken\s*[:=]\s*\w+").unwrap(), // Tokens
        ];
    }

    pub fn analyze_sensitive_data(
        &self,
        keystrokes: &[String],
        clipboard: &[String],
    ) -> Result<Vec<String>, Box<dyn std::error::Error>> {
        let mut sensitive_data = Vec::new();

        // Combine all text data
        let mut all_text = keystrokes.join("");
        for clip in clipboard {
            all_text.push_str(clip);
        }

        // Check regex patterns
        for pattern in &self.patterns {
            for capture in pattern.find_iter(&all_text) {
                sensitive_data.push(capture.as_str().to_string());
            }
        }

        // Use AI model for additional analysis if available
        if let Some(model) = &self.keystroke_model {
            if let Ok(ai_sensitive) = self.analyze_with_ai(&all_text, model) {
                sensitive_data.extend(ai_sensitive);
            }
        }

        // Remove duplicates
        sensitive_data.sort();
        sensitive_data.dedup();

        Ok(sensitive_data)
    }

    fn analyze_with_ai(
        &self,
        text: &str,
        model: &Session,
    ) -> Result<Vec<String>, Box<dyn std::error::Error>> {
        // Convert text to features (simplified)
        let features = self.text_to_features(text);

        // Run inference
        let input_tensor = ort::Value::from_slice(&features)?;
        let outputs = model.run(vec![input_tensor])?;
        let output = outputs[0].extract_tensor::<f32>()?;

        // Process output to find sensitive patterns
        let mut sensitive = Vec::new();
        for (i, &score) in output.iter().enumerate() {
            if score > 0.8 { // Threshold for sensitive detection
                if let Some(pattern) = self.get_pattern_by_index(i) {
                    sensitive.push(pattern.to_string());
                }
            }
        }

        Ok(sensitive)
    }

    fn text_to_features(&self, text: &str) -> Vec<f32> {
        // Simplified feature extraction
        let mut features = vec![0.0; 100]; // Fixed size feature vector

        // Basic features
        features[0] = text.len() as f32 / 1000.0; // Normalized length
        features[1] = text.chars().filter(|c| c.is_ascii_digit()).count() as f32 / text.len() as f32;
        features[2] = text.chars().filter(|c| c.is_ascii_alphabetic()).count() as f32 / text.len() as f32;

        // Keyword presence
        let keywords = ["password", "email", "credit", "card", "phone", "address", "login"];
        for (i, keyword) in keywords.iter().enumerate() {
            if text.to_lowercase().contains(keyword) {
                features[3 + i] = 1.0;
            }
        }

        features
    }

    fn get_pattern_by_index(&self, index: usize) -> Option<&str> {
        match index {
            0 => Some("credit_card"),
            1 => Some("social_security"),
            2 => Some("email"),
            3 => Some("phone"),
            4 => Some("password"),
            5 => Some("api_key"),
            6 => Some("token"),
            _ => None,
        }
    }

    pub fn analyze_behavior_patterns(
        &self,
        keystrokes: &[String],
    ) -> Result<HashMap<String, f32>, Box<dyn std::error::Error>> {
        let mut patterns = HashMap::new();

        // Analyze typing patterns
        let avg_key_interval = self.calculate_avg_key_interval(keystrokes);
        patterns.insert("avg_key_interval".to_string(), avg_key_interval);

        // Detect potential passwords (sequences without spaces)
        let password_like = keystrokes
            .windows(10)
            .filter(|window| window.iter().all(|k| !k.contains(" ")))
            .count() as f32 / keystrokes.len() as f32;
        patterns.insert("password_like_ratio".to_string(), password_like);

        // Detect form filling patterns
        let form_patterns = self.detect_form_patterns(keystrokes);
        patterns.insert("form_filling_score".to_string(), form_patterns);

        Ok(patterns)
    }

    fn calculate_avg_key_interval(&self, keystrokes: &[String]) -> f32 {
        // Simplified - would need timestamps
        0.1 // Placeholder
    }

    fn detect_form_patterns(&self, keystrokes: &[String]) -> f32 {
        // Look for tab sequences, enter presses, etc.
        let tab_count = keystrokes.iter().filter(|k| k == "Tab").count();
        let enter_count = keystrokes.iter().filter(|k| k == "Enter" || k == "Return").count();

        (tab_count + enter_count) as f32 / keystrokes.len() as f32
    }
}