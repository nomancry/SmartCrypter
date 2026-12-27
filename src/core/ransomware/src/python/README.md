This directory contains generated training datasets and exported models from train_tiny_target_model.py

Files:
- dataset_<n>.csv.gz  : compressed CSV dataset used to train the model
- model.onnx          : ONNX model exported from sklearn
- model_quant.onnx    : Quantized ONNX model
- model_encrypted.bin : AES-GCM encrypted quantized model for embedding in Rust
- model_encrypted.key : (optional) raw AES key used to encrypt the model

Notes:
- To regenerate, run:

  python train_tiny_target_model.py --samples 1000 --output-dir "D:\\Github\\Ransomware-attack\\cucy-crypt\\src\\python\\data"

- To train using an existing CSV dataset, pass the path with --dataset-path:
  python train_tiny_target_model.py --dataset-path "D:\\Github\\Ransomware-attack\\cucy-crypt\\src\\python\\data\\Datasetcrypt-TH.csv" --output-dir "D:\\Github\\Ransomware-attack\\cucy-crypt\\src\\python\\data"
  python train_tiny_target_model.py --dataset-path "D:\\Github\\Ransomware-attack\\cucy-crypt\\src\\python\\data\\Datasetcrypt-TH.csv" --output-dir "D:\\Github\\Ransomware-attack\\cucy-crypt\\src\\python\\data" --model-dir "D:\\Github\\Ransomware-attack\\cucy-crypt\\src\\python\\model"

Resume training from an existing sklearn model (model.pkl is stored in --model-dir):

  python train_tiny_target_model.py --dataset-path "D:\\Github\\Ransomware-attack\\cucy-crypt\\src\\python\\data\\dataset_50.csv.gz" --model-dir "D:\\Github\\Ransomware-attack\\cucy-crypt\\src\\python\\model" --resume-model "D:\\Github\\Ransomware-attack\\cucy-crypt\\src\\python\\model\\model.pkl" --resume-mode warm_start --add-trees 10

Notes:
- Resume mode 'warm_start' will attempt to add the number of trees in --add-trees to the existing RandomForest (requires the model to be a scikit-learn RandomForestClassifier saved as model.pkl).
- If no --resume-model is provided, the script will attempt to load `model.pkl` from `--model-dir` if present.

- Be mindful that large sample counts may produce large dataset files (GBytes). Use compressed CSV and --no-save-dataset to avoid saving full generated dataset.

CLI Reference
-------------

All available command-line options for `train_tiny_target_model.py`:

- `--samples` (int, default: 12000000)
  - Number of synthetic samples to generate when not using `--dataset-path`.

- `--size-kb` (float, default: 4.7)
  - Target model size in KB used as informational output; the script attempts quantization to reduce model size and reports the final size.

- `--output-dir` (str, default: `D:\Github\Ransomware-attack\cucy-crypt\src\python\data`)
  - Directory where the training dataset (dataset_<n>.csv.gz) will be written. Use `--no-save-dataset` to avoid writing it.

- `--model-dir` (str, default: `D:\Github\Ransomware-attack\cucy-crypt\src\python\model`)
  - Directory where model artifacts will be written: `model.onnx`, `model_quant.onnx`, `model_encrypted.bin`, `model_encrypted.key`, and `model.pkl` (sklearn pickle).

- `--no-save-dataset` (flag)
  - When present, the generated dataset will not be saved to disk. Use when you only want the model artifacts.

- `--dataset-path` (str)
  - Path to an existing CSV dataset to use instead of generating synthetic data. Supported formats:
    - Raw CSV with columns: `id, filename, ext, size_bytes, entropy, value_score` (will be converted into feature columns automatically).
    - Preprocessed CSV with feature columns: `path_len, size_log, entropy, high_ext, med_ext, label`.

- `--resume-model` (str)
  - Path to an existing sklearn `model.pkl` to resume training from. If not set, the script will attempt to load `model.pkl` from `--model-dir` if present.

- `--resume-mode` (str, choices: `warm_start` (default), `retrain`)
  - `warm_start` attempts to add trees to the existing RandomForest (see `--add-trees`); `retrain` rebuilds a new RandomForest from scratch.

- `--add-trees` (int, default: 0)
  - Number of trees to add when using `--resume-mode warm_start`. The loaded RandomForest must be compatible with warm_start.

Examples
--------

- Train from the provided CSV and write model artifacts to `model` folder (no dataset saved):
  
  python train_tiny_target_model.py --dataset-path "D:\Github\Ransomware-attack\cucy-crypt\src\python\data\Datasetcrypt-TH.csv" --model-dir "D:\Github\Ransomware-attack\cucy-crypt\src\python\model" --no-save-dataset

- Resume training from an existing sklearn model and add 10 trees using `dataset_50.csv.gz`:

  python train_tiny_target_model.py --dataset-path "D:\Github\Ransomware-attack\cucy-crypt\src\python\data\dataset_50.csv.gz" --model-dir "D:\Github\Ransomware-attack\cucy-crypt\src\python\model" --resume-model "D:\Github\Ransomware-attack\cucy-crypt\src\python\model\model.pkl" --resume-mode warm_start --add-trees 10

Security Notes
--------------
- `model_encrypted.key` is saved in plaintext within `--model-dir` by default for development convenience. For production or security-sensitive usage, do not save keys to disk; instead use secrets management (e.g., Azure Key Vault, AWS Secrets Manager) or environment variables and remove file writes.

