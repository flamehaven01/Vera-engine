# VERA.yaml Specification v0.2

## Complete v0.2 Schema

```yaml
# Required: VERA version
version: 1.0  # or 2.0 for future specs

# Required: Paper metadata
metadata:
  title: "Your Paper Title"
  authors:
    - "Author 1"
    - "Author 2"
  keywords:
    - "keyword1"
    - "keyword2"
  doi: "10.xxxx/vera.2025.xxx"  # Optional
  abstract: "Brief abstract"     # Optional

# Optional but recommended: Claims to verify
claims:
  - id: "claim_1"
    description: "Model achieves >90% accuracy"
    verify_script: "python verify/test_claim_1.py"

# Required: Verification pipeline
verification:
  tiers:
    - level: "unit"                    # Fast tests
      description: "Unit tests"
      run: "pytest tests/unit/"
      required: true
      estimated_time: "30 seconds"
      estimated_cost: "$0"

    - level: "integration"             # Medium tests
      description: "Integration tests"
      run: "python src/train.py --mini"
      required: true
      estimated_time: "5 minutes"
      estimated_cost: "$0.10"

    - level: "checkpoint"              # Hash verification
      description: "Verify checkpoints"
      checkpoints:
        - file: "models/model.pkl"
          hash: "sha256:abc123..."
          verify: "python verify/check_model.py"  # Optional
      required: true

    - level: "reproduction"            # Full (optional)
      description: "Full reproduction"
      run: "python src/train.py --full"
      required: false
      estimated_time: "2 hours"
      estimated_cost: "$50"

    - level: "claims"                  # Verify all claims
      description: "Verify paper claims"
      run: "python verify/verify_all.py"
      required: true

# Required: Environment definition
environment:
  # Option 1: Use Dockerfile
  dockerfile: "Dockerfile"

  # Option 2: Use pre-built image
  # base_image: "tensorflow/tensorflow:2.13.0-gpu"

  # Optional: Environment variables
  env_vars:
    PYTHONUNBUFFERED: "1"
    TF_CPP_MIN_LOG_LEVEL: "2"

# NEW in v0.2: Resource configuration
resources:
  memory_gb: 8              # Memory limit (default: 4)
  cpu_cores: 4              # CPU cores (default: 2)
  gpu_required: false       # GPU requirement (default: false)
  gpu_count: 0              # Number of GPUs
  timeout_seconds: 7200     # Max execution time (default: 3600)
  disk_gb: 50               # Disk space requirement

# Optional: Data sources
data:
  sources:
    # Public HTTP/HTTPS data
    - id: "training_data"
      type: "public"
      uri: "https://example.com/dataset.tar.gz"
      hash: "sha256:e3b0c44298fc..."
      license: "CC-BY-4.0"
      description: "Training dataset"

    # S3 data (requires AWS credentials)
    - id: "large_dataset"
      type: "public"
      uri: "s3://bucket/dataset.zip"
      hash: "sha256:abc123..."
      license: "MIT"

    # Local data (already in repo)
    - id: "validation_data"
      type: "public"
      uri: "data/validation.csv"
      hash: "sha256:def456..."
      license: "CC0"

    # Restricted data (cannot be fetched)
    - id: "private_data"
      type: "restricted"
      description: "Hospital patient data (IRB #12345)"
      access_request: "contact@hospital.edu"
      verification:
        method: "summary_statistics"
        script: "python verify/check_distribution.py"

# Optional: Dependencies metadata
dependencies:
  python_version: "3.10"
  key_libraries:
    - "torch==2.0.0"
    - "numpy==1.24.0"
    - "pandas==2.0.0"

  # Papers this work builds upon
  based_on:
    - paper: "doi:10.xxxx/previous.paper"
      version: "v1.0"
      components: ["model.py", "train.py"]

# Optional: Licensing
license:
  code: "MIT"
  data: "CC-BY-4.0"
  paper: "CC-BY-NC-SA-4.0"

  # Patents or restrictions
  patents:
    - id: "US1234567"
      description: "Novel algorithm"
      restriction: "Research use only"

# NEW in v0.2: Logging configuration
logging:
  level: "INFO"              # DEBUG, INFO, WARNING, ERROR
  save_full_logs: true       # Save complete logs to files
  log_directory: "vera_logs" # Where to save logs

  # What to include in report
  report_includes:
    stdout: true
    stderr: true
    full_log_paths: true
    data_provenance: true

# Optional: Security settings
security:
  # Network isolation (enforced during verification phase)
  network_isolated: true

  # Require multiple engine consensus
  require_consensus:
    enabled: false
    min_engines: 3
    engines:
      - "stanford-vera"
      - "mit-vera"
      - "google-vera"

  # Sandbox restrictions
  sandbox:
    disable_network: true
    read_only_filesystem: false
    restrict_syscalls: false

# Optional: Provenance tracking
provenance:
  git_commit: "abc123..."
  timestamp: "2025-11-14T10:30:00Z"
  verified_by:
    - engine: "vera-engine"
      version: "0.2.0"
      timestamp: "2025-11-14T10:35:00Z"
      result: "passed"
```

## Key Improvements in v0.2

### 1. Resource Configuration

```yaml
resources:
  memory_gb: 8           # No more hardcoded 4GB!
  cpu_cores: 4
  timeout_seconds: 7200  # 2 hours
```

**Impact**: Papers can specify their actual resource needs.

### 2. Data Fetching Phase

The engine now has TWO distinct phases:

1. **Phase 1: Data Fetching** (network enabled)
   - Downloads all `data.sources`
   - Immediately verifies hashes
   - Deletes corrupted files

2. **Phase 2: Verification** (network disabled)
   - Runs all verification tiers
   - Cannot access network (security)
   - Uses only pre-fetched, verified data

**Impact**: Solves the "network paradox" - data is fetched securely, then network is locked down.

### 3. Enhanced Logging

```yaml
logging:
  save_full_logs: true
  log_directory: "vera_logs"
```

Each tier gets its own log file:
- `vera_logs/tier_unit.log` (full stdout/stderr)
- `vera_logs/tier_integration.log`
- etc.

Report includes last 1000 chars + path to full log.

**Impact**: No more lost error messages.

### 4. Explicit Data Types

```yaml
data:
  sources:
    - type: "public"      # Will be fetched
    - type: "restricted"  # Won't be fetched, only verified
```

**Impact**: Clear distinction between accessible and restricted data.
