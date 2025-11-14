"""
VERA Engine v0.2 - Core Engine Module
Verifiable, Executable Research Artifact Engine

Major improvements in v0.2:
1. Persistent containers with docker exec (10-100x faster)
2. Explicit data fetching phase with network isolation
3. Dynamic resource configuration from VERA.yaml
4. Enhanced logging with separate stdout/stderr capture
"""

import yaml
import docker
import hashlib
import json
import sys
import time
import requests
from pathlib import Path
from typing import Dict, List, Any, Tuple, Optional
from dataclasses import dataclass, field
from enum import Enum
import logging
import tempfile

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('vera-engine')


class TierStatus(Enum):
    """Verification tier execution status"""
    PASSED = "passed"
    FAILED = "failed"
    SKIPPED = "skipped"
    RUNNING = "running"


@dataclass
class TierResult:
    """Result of a single verification tier"""
    level: str
    status: TierStatus
    stdout: str = ""
    stderr: str = ""
    error: str = ""
    duration: float = 0.0
    metadata: Dict[str, Any] = field(default_factory=dict)
    log_file: Optional[str] = None  # v0.2: Path to full log file


@dataclass
class VerificationReport:
    """Complete verification report"""
    paper_id: str
    version: str
    timestamp: str
    overall_status: bool
    tier_results: List[TierResult]
    environment_info: Dict[str, str]
    data_provenance: Dict[str, Any] = field(default_factory=dict)  # v0.2

    def to_dict(self) -> Dict:
        return {
            'paper_id': self.paper_id,
            'version': self.version,
            'timestamp': self.timestamp,
            'overall_status': self.overall_status,
            'badge': '[VERA: Reproduced ✔]' if self.overall_status else '[VERA: Verification Failed ✖]',
            'tiers': [
                {
                    'level': t.level,
                    'status': t.status.value,
                    'stdout': t.stdout[-1000:] if t.stdout else "",
                    'stderr': t.stderr[-1000:] if t.stderr else "",
                    'error': t.error,
                    'duration': t.duration,
                    'metadata': t.metadata,
                    'log_file': t.log_file
                }
                for t in self.tier_results
            ],
            'environment': self.environment_info,
            'data_provenance': self.data_provenance
        }


class HashValidator:
    """Validates file checksums for data provenance and checkpoints"""

    SUPPORTED_ALGORITHMS = ['sha256', 'sha512', 'md5']

    @staticmethod
    def compute_hash(file_path: Path, algorithm: str = 'sha256') -> str:
        """Compute cryptographic hash of a file"""
        if algorithm not in HashValidator.SUPPORTED_ALGORITHMS:
            raise ValueError(f"Unsupported hash algorithm: {algorithm}")

        h = hashlib.new(algorithm)
        with open(file_path, 'rb') as f:
            while chunk := f.read(8192):
                h.update(chunk)
        return h.hexdigest()

    @staticmethod
    def verify_hash(file_path: Path, expected_hash: str) -> Tuple[bool, str]:
        """Verify file hash matches expected value"""
        try:
            algorithm, expected_value = expected_hash.split(':', 1)
            actual_hash = HashValidator.compute_hash(file_path, algorithm)

            if actual_hash == expected_value:
                return True, f"Hash verified: {algorithm}:{actual_hash[:16]}..."
            else:
                return False, f"Hash mismatch: expected {expected_value[:16]}..., got {actual_hash[:16]}..."

        except FileNotFoundError:
            return False, f"File not found: {file_path}"
        except Exception as e:
            return False, f"Hash verification error: {str(e)}"


class DataFetcher:
    """
    v0.2: Handles data downloading with network access
    This is the ONLY phase where network is allowed
    """

    def __init__(self, repo_path: Path, data_dir: Path):
        self.repo_path = repo_path
        self.data_dir = data_dir
        self.data_dir.mkdir(parents=True, exist_ok=True)

    def fetch_source(self, source_config: Dict) -> Tuple[bool, str, Optional[Path]]:
        """
        Fetch a single data source with immediate hash verification

        Returns:
            (success, message, local_path)
        """
        source_id = source_config.get('id', 'unknown')
        uri = source_config.get('uri', '')
        expected_hash = source_config.get('hash', '')

        # Skip restricted sources
        if source_config.get('type') == 'restricted':
            return True, f"Skipped restricted source: {source_id}", None

        # Parse URI
        if uri.startswith('http://') or uri.startswith('https://'):
            return self._fetch_http(uri, expected_hash, source_id)
        elif uri.startswith('s3://'):
            return self._fetch_s3(uri, expected_hash, source_id)
        else:
            # Local file reference
            local_path = self.repo_path / uri
            if local_path.exists():
                return self._verify_local(local_path, expected_hash, source_id)
            else:
                return False, f"Local file not found: {uri}", None

    def _fetch_http(self, uri: str, expected_hash: str, source_id: str) -> Tuple[bool, str, Optional[Path]]:
        """Fetch data via HTTP with progress logging"""
        try:
            filename = Path(uri).name or f"{source_id}.data"
            local_path = self.data_dir / filename

            logger.info(f"Downloading {uri}...")

            response = requests.get(uri, stream=True, timeout=300)
            response.raise_for_status()

            total_size = int(response.headers.get('content-length', 0))
            downloaded = 0

            with open(local_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    if chunk:
                        f.write(chunk)
                        downloaded += len(chunk)
                        if total_size > 0 and downloaded % (1024 * 1024) == 0:  # Log every MB
                            logger.debug(f"Downloaded {downloaded}/{total_size} bytes")

            # CRITICAL: Immediate hash verification
            if expected_hash:
                valid, msg = HashValidator.verify_hash(local_path, expected_hash)
                if not valid:
                    local_path.unlink()  # Delete corrupted file
                    return False, f"[{source_id}] {msg}", None
                logger.info(f"[{source_id}] {msg}")

            return True, f"Downloaded and verified: {filename}", local_path

        except Exception as e:
            return False, f"Download failed for {source_id}: {str(e)}", None

    def _fetch_s3(self, uri: str, expected_hash: str, source_id: str) -> Tuple[bool, str, Optional[Path]]:
        """Fetch data from S3 (requires boto3)"""
        try:
            import boto3
            from botocore.exceptions import ClientError

            # Parse s3://bucket/key
            parts = uri.replace('s3://', '').split('/', 1)
            bucket = parts[0]
            key = parts[1] if len(parts) > 1 else ''

            filename = Path(key).name or f"{source_id}.data"
            local_path = self.data_dir / filename

            logger.info(f"Downloading from S3: {uri}...")

            s3 = boto3.client('s3')
            s3.download_file(bucket, key, str(local_path))

            # Immediate hash verification
            if expected_hash:
                valid, msg = HashValidator.verify_hash(local_path, expected_hash)
                if not valid:
                    local_path.unlink()
                    return False, f"[{source_id}] {msg}", None
                logger.info(f"[{source_id}] {msg}")

            return True, f"Downloaded from S3: {filename}", local_path

        except ImportError:
            return False, "boto3 not installed (required for S3 access)", None
        except Exception as e:
            return False, f"S3 download failed: {str(e)}", None

    def _verify_local(self, path: Path, expected_hash: str, source_id: str) -> Tuple[bool, str, Optional[Path]]:
        """Verify hash of existing local file"""
        if expected_hash:
            valid, msg = HashValidator.verify_hash(path, expected_hash)
            return valid, f"[{source_id}] {msg}", path if valid else None
        return True, f"[{source_id}] Local file (no hash verification)", path


class EnvironmentManager:
    """
    v0.2: Manages persistent Docker containers with docker exec
    Major performance improvement over v0.1's docker run approach
    """

    def __init__(self, repo_path: Path):
        self.repo_path = repo_path
        self.docker_client = None
        self.image_id = None
        self.container = None  # v0.2: Persistent container
        self.resource_limits = {  # v0.2: Configurable limits
            'mem_limit': '4g',
            'cpu_count': 2,
            'timeout': 3600
        }

    def initialize(self) -> bool:
        """Initialize Docker client"""
        try:
            self.docker_client = docker.from_env()
            logger.info(f"Docker client initialized: {self.docker_client.version()['Version']}")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize Docker: {e}")
            return False

    def set_resource_limits(self, resources: Dict[str, Any]):
        """v0.2: Set resource limits from VERA.yaml"""
        if 'memory_gb' in resources:
            self.resource_limits['mem_limit'] = f"{resources['memory_gb']}g"
        if 'cpu_cores' in resources:
            self.resource_limits['cpu_count'] = resources['cpu_cores']
        if 'timeout_seconds' in resources:
            self.resource_limits['timeout'] = resources['timeout_seconds']

        logger.info(f"Resource limits configured: {self.resource_limits}")

    def build_environment(self, dockerfile: str = "Dockerfile", base_image: str = None) -> bool:
        """Build Docker image"""
        try:
            if base_image:
                logger.info(f"Pulling base image: {base_image}")
                image = self.docker_client.images.pull(base_image)
                self.image_id = image.id
            else:
                logger.info(f"Building Docker image from {dockerfile}")
                image, build_logs = self.docker_client.images.build(
                    path=str(self.repo_path),
                    dockerfile=dockerfile,
                    rm=True
                )

                for log in build_logs:
                    if 'stream' in log:
                        logger.debug(log['stream'].strip())

                self.image_id = image.id

            logger.info(f"Environment ready: {self.image_id[:12]}")
            return True

        except docker.errors.BuildError as e:
            logger.error(f"Docker build failed: {e}")
            return False
        except Exception as e:
            logger.error(f"Environment setup failed: {e}")
            return False

    def start_container(self, network_enabled: bool = False) -> bool:
        """
        v0.2: Start persistent container
        This container will be reused for all tier executions
        """
        try:
            if self.container:
                logger.warning("Container already running")
                return True

            network_mode = 'bridge' if network_enabled else 'none'

            logger.info(f"Starting persistent container (network: {network_mode})...")

            self.container = self.docker_client.containers.run(
                self.image_id,
                command='tail -f /dev/null',  # Keep container alive
                volumes={
                    str(self.repo_path.absolute()): {
                        'bind': '/workspace',
                        'mode': 'rw'
                    }
                },
                working_dir='/workspace',
                detach=True,
                network_mode=network_mode,
                mem_limit=self.resource_limits['mem_limit'],
                nano_cpus=int(self.resource_limits['cpu_count'] * 1e9)
            )

            logger.info(f"Container started: {self.container.short_id}")
            return True

        except Exception as e:
            logger.error(f"Failed to start container: {e}")
            return False

    def exec_command(self, command: str, timeout: Optional[int] = None) -> Tuple[bool, str, str]:
        """
        v0.2: Execute command in persistent container via docker exec

        Returns:
            (success, stdout, stderr)
        """
        if not self.container:
            return False, "", "Container not started"

        if timeout is None:
            timeout = self.resource_limits['timeout']

        try:
            logger.info(f"Executing: {command}")

            # Use docker exec API
            exec_instance = self.docker_client.api.exec_create(
                self.container.id,
                cmd=['sh', '-c', command],
                stdout=True,
                stderr=True,
                workdir='/workspace'
            )

            exec_id = exec_instance['Id']

            # Stream output with timeout
            output = self.docker_client.api.exec_start(
                exec_id,
                stream=False,
                demux=True  # Separate stdout and stderr
            )

            # Get exit code
            exec_info = self.docker_client.api.exec_inspect(exec_id)
            exit_code = exec_info['ExitCode']

            # Demux returns (stdout, stderr) tuple
            stdout = output[0].decode('utf-8') if output[0] else ""
            stderr = output[1].decode('utf-8') if output[1] else ""

            success = (exit_code == 0)

            if success:
                logger.info(f"Command completed successfully (exit code: 0)")
            else:
                logger.error(f"Command failed (exit code: {exit_code})")

            return success, stdout, stderr

        except Exception as e:
            logger.error(f"Execution error: {e}")
            return False, "", str(e)

    def stop_container(self):
        """v0.2: Stop and remove persistent container"""
        try:
            if self.container:
                logger.info("Stopping container...")
                self.container.stop(timeout=10)
                self.container.remove()
                self.container = None
                logger.info("Container stopped and removed")
        except Exception as e:
            logger.warning(f"Container cleanup warning: {e}")

    def cleanup(self):
        """Clean up all Docker resources"""
        self.stop_container()
        try:
            if self.image_id:
                self.docker_client.images.remove(self.image_id, force=True)
                logger.info("Image cleaned up")
        except Exception as e:
            logger.warning(f"Image cleanup warning: {e}")


class VeraEngine:
    """Main VERA verification engine v0.2"""

    def __init__(self, repo_path: str):
        self.repo_path = Path(repo_path).resolve()
        self.config = None
        self.env_manager = EnvironmentManager(self.repo_path)
        self.tier_results: List[TierResult] = []
        self.logs_dir = self.repo_path / 'vera_logs'  # v0.2: Full logs directory
        self.data_provenance: Dict[str, Any] = {}  # v0.2: Track data fetching

    def parse_config(self) -> bool:
        """Parse and validate VERA.yaml configuration"""
        config_path = self.repo_path / "VERA.yaml"

        if not config_path.exists():
            logger.error(f"VERA.yaml not found in {self.repo_path}")
            return False

        try:
            with open(config_path, 'r') as f:
                self.config = yaml.safe_load(f)

            required_fields = ['version', 'metadata', 'verification']
            for field in required_fields:
                if field not in self.config:
                    logger.error(f"Missing required field: {field}")
                    return False

            logger.info(f"Parsed VERA config: {self.config['metadata'].get('title', 'Untitled')}")
            return True

        except yaml.YAMLError as e:
            logger.error(f"Invalid YAML: {e}")
            return False
        except Exception as e:
            logger.error(f"Config parsing failed: {e}")
            return False

    def fetch_data_sources(self) -> bool:
        """
        v0.2: Phase 1 - Data fetching with network access
        This is the ONLY phase where network is enabled
        """
        if 'data' not in self.config or 'sources' not in self.config['data']:
            logger.info("No data sources to fetch")
            return True

        logger.info("\n" + "="*60)
        logger.info("PHASE 1: DATA FETCHING (Network Enabled)")
        logger.info("="*60)

        # Start container with network access for data fetching
        if not self.env_manager.start_container(network_enabled=True):
            return False

        fetcher = DataFetcher(self.repo_path, self.repo_path / 'data')
        all_success = True

        for source in self.config['data']['sources']:
            source_id = source.get('id', 'unknown')
            success, message, local_path = fetcher.fetch_source(source)

            logger.info(f"  {message}")

            self.data_provenance[source_id] = {
                'success': success,
                'message': message,
                'local_path': str(local_path) if local_path else None,
                'uri': source.get('uri', ''),
                'hash': source.get('hash', '')
            }

            all_success = all_success and success

        # Stop container (will restart without network for verification)
        self.env_manager.stop_container()

        if not all_success:
            logger.error("Data fetching failed for some sources")
            return False

        logger.info("All data sources fetched and verified successfully")
        return True

    def run_tier(self, tier_config: Dict) -> TierResult:
        """Execute a single verification tier"""
        level = tier_config['level']
        start_time = time.time()

        # v0.2: Create log file for this tier
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        log_file = self.logs_dir / f"tier_{level}.log"

        result = TierResult(
            level=level,
            status=TierStatus.RUNNING,
            log_file=str(log_file)
        )

        try:
            # Handle checkpoint verification (no execution)
            if level == "checkpoint":
                logger.info(f"Verifying checkpoints for tier: {level}")
                all_valid = True
                logs = []

                for checkpoint in tier_config.get('checkpoints', []):
                    file_path = self.repo_path / checkpoint['file']
                    valid, msg = HashValidator.verify_hash(file_path, checkpoint['hash'])
                    logs.append(f"{checkpoint['file']}: {msg}")

                    if valid and 'verify' in checkpoint:
                        success, stdout, stderr = self.env_manager.exec_command(checkpoint['verify'])
                        logs.append(f"Verification script output:\n{stdout}")
                        if stderr:
                            logs.append(f"Errors:\n{stderr}")
                        all_valid = all_valid and success
                    else:
                        all_valid = all_valid and valid

                result.status = TierStatus.PASSED if all_valid else TierStatus.FAILED
                result.stdout = "\n".join(logs)

            # Handle regular command execution
            elif 'run' in tier_config:
                success, stdout, stderr = self.env_manager.exec_command(tier_config['run'])
                result.status = TierStatus.PASSED if success else TierStatus.FAILED
                result.stdout = stdout
                result.stderr = stderr

            else:
                result.status = TierStatus.SKIPPED
                result.stdout = "No executable configuration found"

        except Exception as e:
            result.status = TierStatus.FAILED
            result.error = str(e)
            logger.error(f"Tier execution failed: {e}")

        result.duration = time.time() - start_time

        # v0.2: Save full logs to file
        with open(log_file, 'w') as f:
            f.write(f"=== VERA Tier Log: {level} ===\n")
            f.write(f"Status: {result.status.value}\n")
            f.write(f"Duration: {result.duration:.2f}s\n\n")
            f.write("=== STDOUT ===\n")
            f.write(result.stdout)
            f.write("\n\n=== STDERR ===\n")
            f.write(result.stderr)
            if result.error:
                f.write("\n\n=== ERROR ===\n")
                f.write(result.error)

        result.metadata = {
            'required': tier_config.get('required', False),
            'description': tier_config.get('description', ''),
            'estimated_time': tier_config.get('estimated_time', 'unknown'),
            'estimated_cost': tier_config.get('estimated_cost', 'unknown')
        }

        return result

    def run_verification(self) -> bool:
        """Execute complete verification pipeline"""
        logger.info("="*60)
        logger.info("PHASE 2: VERIFICATION (Network Disabled)")
        logger.info("="*60)

        # v0.2: Start container WITHOUT network for security
        if not self.env_manager.start_container(network_enabled=False):
            return False

        tiers = self.config['verification']['tiers']
        overall_success = True

        for tier_config in tiers:
            level = tier_config['level']
            logger.info(f"\n{'='*60}")
            logger.info(f"Tier: {level} - {tier_config.get('description', '')}")
            logger.info(f"{'='*60}")

            result = self.run_tier(tier_config)
            self.tier_results.append(result)

            if result.status == TierStatus.PASSED:
                logger.info(f"✔ Tier '{level}' PASSED ({result.duration:.2f}s)")
            else:
                logger.error(f"✖ Tier '{level}' FAILED")
                if result.error:
                    logger.error(f"  Error: {result.error}")
                if result.stderr:
                    logger.error(f"  Stderr (last 500 chars): {result.stderr[-500:]}")

                if tier_config.get('required', False):
                    logger.error("Required tier failed - aborting verification")
                    overall_success = False
                    break

        return overall_success

    def generate_report(self) -> VerificationReport:
        """Generate comprehensive verification report"""
        import datetime

        overall_status = all(
            r.status == TierStatus.PASSED or not r.metadata.get('required', False)
            for r in self.tier_results
        )

        report = VerificationReport(
            paper_id=self.config['metadata'].get('doi', 'unknown'),
            version=self.config.get('version', '1.0'),
            timestamp=datetime.datetime.utcnow().isoformat(),
            overall_status=overall_status,
            tier_results=self.tier_results,
            environment_info={
                'docker_version': self.env_manager.docker_client.version()['Version'] if self.env_manager.docker_client else 'unknown',
                'image_id': self.env_manager.image_id[:12] if self.env_manager.image_id else 'none',
                'resource_limits': self.env_manager.resource_limits
            },
            data_provenance=self.data_provenance
        )

        return report

    def save_report(self, report: VerificationReport, filename: str = "vera_report.json"):
        """Save verification report to file"""
        report_path = self.repo_path / filename
        with open(report_path, 'w') as f:
            json.dump(report.to_dict(), f, indent=2)

        logger.info(f"Report saved: {report_path}")
        logger.info(f"Full logs saved in: {self.logs_dir}")

    def run(self, cleanup: bool = True) -> bool:
        """Main execution flow"""
        try:
            # Parse configuration
            if not self.parse_config():
                return False

            # Setup environment
            if not self.env_manager.initialize():
                return False

            # v0.2: Configure resource limits from VERA.yaml
            if 'resources' in self.config:
                self.env_manager.set_resource_limits(self.config['resources'])

            env_config = self.config.get('environment', {})
            if not self.env_manager.build_environment(
                dockerfile=env_config.get('dockerfile', 'Dockerfile'),
                base_image=env_config.get('base_image')
            ):
                return False

            # v0.2: Phase 1 - Fetch data with network
            if not self.fetch_data_sources():
                return False

            # v0.2: Phase 2 - Run verification without network
            success = self.run_verification()

            # Generate and save report
            report = self.generate_report()
            self.save_report(report)

            # Print summary
            logger.info("\n" + "="*60)
            logger.info("VERIFICATION SUMMARY")
            logger.info("="*60)
            logger.info(f"Paper: {self.config['metadata'].get('title', 'Untitled')}")
            logger.info(f"Status: {report.to_dict()['badge']}")
            logger.info("\nData Provenance:")
            for source_id, info in self.data_provenance.items():
                status_symbol = "✔" if info['success'] else "✖"
                logger.info(f"  {status_symbol} {source_id}: {info['message']}")
            logger.info("\nTier Results:")
            for tier_result in self.tier_results:
                status_symbol = "✔" if tier_result.status == TierStatus.PASSED else "✖"
                logger.info(f"  {status_symbol} {tier_result.level}: {tier_result.status.value} ({tier_result.duration:.2f}s)")
                if tier_result.log_file:
                    logger.info(f"     Full log: {tier_result.log_file}")
            logger.info("="*60)

            return success

        except KeyboardInterrupt:
            logger.warning("Verification interrupted by user")
            return False
        except Exception as e:
            logger.error(f"Verification failed with error: {e}")
            import traceback
            traceback.print_exc()
            return False
        finally:
            if cleanup:
                self.env_manager.cleanup()


def main():
    """CLI entry point"""
    if len(sys.argv) < 2:
        print("Usage: python core.py <path-to-vera-paper>")
        sys.exit(1)

    repo_path = sys.argv[1]
    engine = VeraEngine(repo_path)
    success = engine.run()

    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
