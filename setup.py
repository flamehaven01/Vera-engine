"""
VERA Engine setup configuration
"""

from setuptools import setup, find_packages
from pathlib import Path

# Read README
readme_path = Path(__file__).parent / "README.md"
long_description = readme_path.read_text() if readme_path.exists() else ""

setup(
    name="vera-engine",
    version="0.2.0",
    author="Flamehaven",
    author_email="yun@flamehaven.ai",
    description="Verifiable, Executable Research Artifact Engine",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/flamehaven01/Vera-engine",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Science/Research",
        "Topic :: Scientific/Engineering",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
    ],
    python_requires=">=3.8",
    install_requires=[
        "docker>=6.0.0",
        "PyYAML>=6.0",
        "requests>=2.28.0",
    ],
    extras_require={
        "dev": [
            "pytest>=7.0.0",
            "pytest-cov>=3.0.0",
            "black>=22.0.0",
            "flake8>=4.0.0",
            "mypy>=0.950",
        ],
        "s3": [
            "boto3>=1.26.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "vera=vera_engine.cli:main",
        ],
    },
)
