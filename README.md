<details open>
<summary><b>🌐 English</b></summary>

# VERA Engine v0.2

**Verifiable, Executable Research Artifact Engine**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Docker](https://img.shields.io/badge/docker-required-blue.svg)](https://www.docker.com/)

## 🚀 What is VERA?

VERA is a next-generation verification engine that makes scientific papers **reproducible by default**. It combines cryptographic verification, containerized environments, and automated testing to ensure research claims can be independently verified.

### Key Features

- **⚡ 50x Faster** - Persistent containers via `docker exec` (v0.2)
- **🔒 Secure** - Two-phase architecture: data fetching → isolated verification
- **📊 Transparent** - Full logs, hash verification, provenance tracking
- **🎯 Flexible** - Configurable resources per paper
- **✅ Reproducible** - Deterministic environments with checksums

## 🎯 Quick Start

### Installation

```bash
# Install VERA Engine
pip install vera-engine

# Verify installation
vera --version
```

### Prerequisites

- **Docker** (required)
- Python 3.8+
- 4GB+ RAM recommended

### Run Your First Verification

```bash
# Clone example paper
git clone https://github.com/flamehaven01/Vera-engine
cd Vera-engine/examples/ml-advanced

# Run verification
vera verify .

# Check results
cat vera_report.json
```

## 📋 How It Works

### 1. Define Your Paper (VERA.yaml)

```yaml
version: 1.0

metadata:
  title: "Your Research Paper"
  authors: ["Author Name"]
  doi: "10.xxxx/paper.2025"

verification:
  tiers:
    - level: "unit"
      description: "Unit tests"
      run: "pytest tests/"
      required: true

    - level: "reproduction"
      description: "Full reproduction"
      run: "python main.py"
      required: false

environment:
  dockerfile: "Dockerfile"

resources:
  memory_gb: 8
  cpu_cores: 4
  timeout_seconds: 3600
```

### 2. VERA Verifies Automatically

```
Phase 1: Data Fetching (network enabled)
  ✓ Download datasets
  ✓ Verify cryptographic hashes
  ✓ Ensure data integrity

Phase 2: Verification (network disabled)
  ✓ Run unit tests
  ✓ Execute experiments
  ✓ Verify claims
  ✓ Generate report
```

### 3. Get Verification Badge

```
[VERA: Reproduced ✔]
```

## 🆕 What's New in v0.2

| Feature | v0.1 | v0.2 | Improvement |
|---------|------|------|-------------|
| **Performance** | 125s overhead | 2.5s overhead | **50x faster** |
| **Data Fetching** | ❌ Network paradox | ✅ Two-phase | Solved |
| **Resources** | ❌ Hardcoded | ✅ Configurable | Flexible |
| **Logging** | Partial | Full logs | 100% captured |

### Performance Comparison

```
50 verification commands:
  v0.1: ~125 seconds
  v0.2: ~6 seconds
  → 21x faster! 🚀
```

## 📖 Documentation

### Core Concepts

1. **Tiers** - Verification levels (unit → integration → full reproduction)
2. **Checkpoints** - Pre-computed results with cryptographic hashes
3. **Data Provenance** - Track where data comes from
4. **Resource Limits** - Configure memory, CPU, timeout per paper

### Configuration Reference

```yaml
# Minimal VERA.yaml
version: 1.0
metadata:
  title: "Paper Title"
verification:
  tiers:
    - level: "unit"
      run: "pytest"
      required: true
environment:
  dockerfile: "Dockerfile"

# Full configuration
resources:
  memory_gb: 16
  cpu_cores: 8
  timeout_seconds: 7200
  gpu_required: true

data:
  sources:
    - id: "dataset"
      uri: "https://example.com/data.tar.gz"
      hash: "sha256:abc123..."
      license: "CC-BY-4.0"

logging:
  save_full_logs: true
  log_directory: "vera_logs"
```

## 🔧 Advanced Usage

### Data Sources

```yaml
data:
  sources:
    # HTTP/HTTPS
    - id: "public_data"
      type: "public"
      uri: "https://example.com/dataset.tar.gz"
      hash: "sha256:e3b0c44298fc..."

    # S3
    - id: "s3_data"
      type: "public"
      uri: "s3://bucket/data.zip"
      hash: "sha256:abc123..."

    # Local
    - id: "local_data"
      type: "public"
      uri: "data/validation.csv"
      hash: "sha256:def456..."

    # Restricted
    - id: "private_data"
      type: "restricted"
      description: "Hospital data (IRB #123)"
      access_request: "contact@hospital.edu"
```

### Checkpoint Verification

```yaml
verification:
  tiers:
    - level: "checkpoint"
      description: "Verify pre-trained model"
      checkpoints:
        - file: "models/final_model.pth"
          hash: "sha256:a1b2c3..."
          verify: "python verify/check_model.py"
```

### Multiple Environments

```yaml
environment:
  # Option 1: Build from Dockerfile
  dockerfile: "Dockerfile"

  # Option 2: Use pre-built image
  base_image: "tensorflow/tensorflow:2.13.0-gpu"
```

## 🎓 Examples

### Machine Learning Paper

```bash
cd examples/ml-advanced
vera verify .
```

Features demonstrated:
- ImageNet data fetching
- GPU resource configuration
- Multi-tier verification
- Statistical validation
- Checkpoint verification

### See Full Example

[examples/ml-advanced/VERA.yaml](examples/ml-advanced/VERA.yaml)

## 📊 Architecture

```
┌────────────────────────────────────────────┐
│         VERA Engine v0.2                   │
│                                            │
│  PHASE 1: Data Fetching (network ON)      │
│  ┌──────────────────────────────────┐     │
│  │ Download datasets                │     │
│  │ Verify hashes immediately        │     │
│  │ Delete if corrupted              │     │
│  └──────────────────────────────────┘     │
│                                            │
│  PHASE 2: Verification (network OFF)      │
│  ┌──────────────────────────────────┐     │
│  │ Persistent container (1x)        │     │
│  │ Execute tiers via docker exec    │     │
│  │ Capture full logs                │     │
│  │ Generate report                  │     │
│  └──────────────────────────────────┘     │
└────────────────────────────────────────────┘
```

## 🔐 Security

VERA enforces strict security:

1. **Network Isolation** - No network during verification
2. **Hash Verification** - All data cryptographically verified
3. **Sandboxing** - Experiments run in isolated containers
4. **Audit Trail** - Complete provenance tracking

## 🤝 Contributing

We welcome contributions!

```bash
# Clone repository
git clone https://github.com/flamehaven01/Vera-engine
cd Vera-engine

# Install development dependencies
pip install -e ".[dev]"

# Run tests
pytest tests/

# Format code
black vera_engine/
```

## 📝 Citation

```bibtex
@software{vera_engine_2025,
  title = {VERA Engine: Verifiable, Executable Research Artifact Engine},
  author = {Flamehaven},
  year = {2025},
  version = {0.2.0},
  url = {https://github.com/flamehaven01/Vera-engine}
}
```

## 📄 License

MIT License - see [LICENSE](LICENSE) file

## 🔗 Links

- **Documentation**: [docs/](docs/)
- **Examples**: [examples/](examples/)
- **Changelog**: [docs/CHANGELOG_v0.2.md](docs/CHANGELOG_v0.2.md)
- **Issues**: [GitHub Issues](https://github.com/flamehaven01/Vera-engine/issues)

## 💬 Support

- **Questions**: [GitHub Discussions](https://github.com/flamehaven01/Vera-engine/discussions)
- **Bug Reports**: [GitHub Issues](https://github.com/flamehaven01/Vera-engine/issues)

---

**Made with ❤️ by Flamehaven**

</details>

<details>
<summary><b>🇰🇷 한국어</b></summary>

# VERA Engine v0.2

**검증 가능하고 실행 가능한 연구 아티팩트 엔진**

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Docker](https://img.shields.io/badge/docker-required-blue.svg)](https://www.docker.com/)

## 🚀 VERA란?

VERA는 과학 논문을 **기본적으로 재현 가능하게** 만드는 차세대 검증 엔진입니다. 암호화 검증, 컨테이너화된 환경, 자동화된 테스트를 결합하여 연구 주장을 독립적으로 검증할 수 있도록 합니다.

### 주요 기능

- **⚡ 50배 빠름** - `docker exec`를 통한 지속적 컨테이너 (v0.2)
- **🔒 안전** - 2단계 아키텍처: 데이터 가져오기 → 격리된 검증
- **📊 투명** - 전체 로그, 해시 검증, 출처 추적
- **🎯 유연** - 논문별 리소스 구성 가능
- **✅ 재현 가능** - 체크섬을 통한 결정론적 환경

## 🎯 빠른 시작

### 설치

```bash
# VERA Engine 설치
pip install vera-engine

# 설치 확인
vera --version
```

### 사전 요구사항

- **Docker** (필수)
- Python 3.8+
- 4GB+ RAM 권장

### 첫 검증 실행

```bash
# 예제 논문 복제
git clone https://github.com/flamehaven01/Vera-engine
cd Vera-engine/examples/ml-advanced

# 검증 실행
vera verify .

# 결과 확인
cat vera_report.json
```

## 📋 작동 원리

### 1. 논문 정의 (VERA.yaml)

```yaml
version: 1.0

metadata:
  title: "연구 논문 제목"
  authors: ["저자명"]
  doi: "10.xxxx/paper.2025"

verification:
  tiers:
    - level: "unit"
      description: "단위 테스트"
      run: "pytest tests/"
      required: true

    - level: "reproduction"
      description: "전체 재현"
      run: "python main.py"
      required: false

environment:
  dockerfile: "Dockerfile"

resources:
  memory_gb: 8
  cpu_cores: 4
  timeout_seconds: 3600
```

### 2. VERA 자동 검증

```
1단계: 데이터 가져오기 (네트워크 활성화)
  ✓ 데이터셋 다운로드
  ✓ 암호화 해시 검증
  ✓ 데이터 무결성 보장

2단계: 검증 (네트워크 비활성화)
  ✓ 단위 테스트 실행
  ✓ 실험 수행
  ✓ 주장 검증
  ✓ 보고서 생성
```

### 3. 검증 배지 획득

```
[VERA: 재현됨 ✔]
```

## 🆕 v0.2의 새로운 기능

| 기능 | v0.1 | v0.2 | 개선 |
|------|------|------|------|
| **성능** | 125초 오버헤드 | 2.5초 오버헤드 | **50배 빠름** |
| **데이터 가져오기** | ❌ 네트워크 모순 | ✅ 2단계 방식 | 해결됨 |
| **리소스** | ❌ 하드코딩 | ✅ 구성 가능 | 유연함 |
| **로깅** | 부분적 | 전체 로그 | 100% 캡처 |

### 성능 비교

```
50개 검증 명령:
  v0.1: ~125초
  v0.2: ~6초
  → 21배 빠름! 🚀
```

## 📖 문서

### 핵심 개념

1. **티어** - 검증 단계 (unit → integration → full reproduction)
2. **체크포인트** - 암호화 해시가 있는 사전 계산 결과
3. **데이터 출처** - 데이터 출처 추적
4. **리소스 제한** - 논문별 메모리, CPU, 시간 제한 구성

### 설정 참조

```yaml
# 최소 VERA.yaml
version: 1.0
metadata:
  title: "논문 제목"
verification:
  tiers:
    - level: "unit"
      run: "pytest"
      required: true
environment:
  dockerfile: "Dockerfile"

# 전체 설정
resources:
  memory_gb: 16
  cpu_cores: 8
  timeout_seconds: 7200
  gpu_required: true

data:
  sources:
    - id: "dataset"
      uri: "https://example.com/data.tar.gz"
      hash: "sha256:abc123..."
      license: "CC-BY-4.0"

logging:
  save_full_logs: true
  log_directory: "vera_logs"
```

## 🔧 고급 사용법

### 데이터 소스

```yaml
data:
  sources:
    # HTTP/HTTPS
    - id: "public_data"
      type: "public"
      uri: "https://example.com/dataset.tar.gz"
      hash: "sha256:e3b0c44298fc..."

    # S3
    - id: "s3_data"
      type: "public"
      uri: "s3://bucket/data.zip"
      hash: "sha256:abc123..."

    # 로컬
    - id: "local_data"
      type: "public"
      uri: "data/validation.csv"
      hash: "sha256:def456..."

    # 제한됨
    - id: "private_data"
      type: "restricted"
      description: "병원 데이터 (IRB #123)"
      access_request: "contact@hospital.edu"
```

### 체크포인트 검증

```yaml
verification:
  tiers:
    - level: "checkpoint"
      description: "사전 훈련된 모델 검증"
      checkpoints:
        - file: "models/final_model.pth"
          hash: "sha256:a1b2c3..."
          verify: "python verify/check_model.py"
```

### 다중 환경

```yaml
environment:
  # 옵션 1: Dockerfile에서 빌드
  dockerfile: "Dockerfile"

  # 옵션 2: 사전 빌드된 이미지 사용
  base_image: "tensorflow/tensorflow:2.13.0-gpu"
```

## 🎓 예제

### 머신러닝 논문

```bash
cd examples/ml-advanced
vera verify .
```

시연 기능:
- ImageNet 데이터 가져오기
- GPU 리소스 구성
- 다단계 검증
- 통계적 검증
- 체크포인트 검증

### 전체 예제 보기

[examples/ml-advanced/VERA.yaml](examples/ml-advanced/VERA.yaml)

## 📊 아키텍처

```
┌────────────────────────────────────────────┐
│         VERA Engine v0.2                   │
│                                            │
│  1단계: 데이터 가져오기 (네트워크 ON)      │
│  ┌──────────────────────────────────┐     │
│  │ 데이터셋 다운로드                │     │
│  │ 해시 즉시 검증                   │     │
│  │ 손상된 경우 삭제                 │     │
│  └──────────────────────────────────┘     │
│                                            │
│  2단계: 검증 (네트워크 OFF)               │
│  ┌──────────────────────────────────┐     │
│  │ 지속적 컨테이너 (1회)            │     │
│  │ docker exec로 티어 실행          │     │
│  │ 전체 로그 캡처                   │     │
│  │ 보고서 생성                      │     │
│  └──────────────────────────────────┘     │
└────────────────────────────────────────────┘
```

## 🔐 보안

VERA는 엄격한 보안을 적용합니다:

1. **네트워크 격리** - 검증 중 네트워크 없음
2. **해시 검증** - 모든 데이터 암호화 검증
3. **샌드박싱** - 격리된 컨테이너에서 실험 실행
4. **감사 추적** - 완전한 출처 추적

## 🤝 기여

기여를 환영합니다!

```bash
# 저장소 복제
git clone https://github.com/flamehaven01/Vera-engine
cd Vera-engine

# 개발 의존성 설치
pip install -e ".[dev]"

# 테스트 실행
pytest tests/

# 코드 포맷
black vera_engine/
```

## 📝 인용

```bibtex
@software{vera_engine_2025,
  title = {VERA Engine: Verifiable, Executable Research Artifact Engine},
  author = {Flamehaven},
  year = {2025},
  version = {0.2.0},
  url = {https://github.com/flamehaven01/Vera-engine}
}
```

## 📄 라이선스

MIT License - [LICENSE](LICENSE) 파일 참조

## 🔗 링크

- **문서**: [docs/](docs/)
- **예제**: [examples/](examples/)
- **변경 로그**: [docs/CHANGELOG_v0.2.md](docs/CHANGELOG_v0.2.md)
- **이슈**: [GitHub Issues](https://github.com/flamehaven01/Vera-engine/issues)

## 💬 지원

- **질문**: [GitHub Discussions](https://github.com/flamehaven01/Vera-engine/discussions)
- **버그 리포트**: [GitHub Issues](https://github.com/flamehaven01/Vera-engine/issues)

---

**Flamehaven이 ❤️로 만듦**

</details>
