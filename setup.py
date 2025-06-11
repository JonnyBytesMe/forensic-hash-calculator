#!/usr/bin/env python3
"""
Forensic Hash Calculator Setup
Installation script for the forensic hash calculator application.

Author: Forensic Hash Calculator Team
Version: 1.0.0
License: MIT
"""

from setuptools import setup, find_packages
import os
import sys

# Read requirements from requirements.txt
with open('requirements.txt') as f:
    requirements = [line.strip() for line in f if line.strip() and not line.startswith('#')]

# Read long description from README.md
with open('README.md', encoding='utf-8') as f:
    long_description = f.read()

setup(
    name="forensic_hash_calculator",
    version="1.0.0",
    description="Professional forensic file hash calculator",
    long_description=long_description,
    long_description_content_type="text/markdown",
    author="Forensic Hash Calculator Team",
    author_email="support@forensic-hash-calculator.com",
    url="https://forensic-hash-calculator.com",
    packages=find_packages(),
    include_package_data=True,
    install_requires=requirements,
    python_requires=">=3.8",
    classifiers=[
        "Development Status :: 5 - Production/Stable",
        "Intended Audience :: Legal Industry",
        "Intended Audience :: Information Technology",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Security",
        "Topic :: System :: Systems Administration",
        "Topic :: Utilities",
    ],
    entry_points={
        "console_scripts": [
            "forensic-hash-calculator=forensic_hash_calculator.main:main",
        ],
    },
    project_urls={
        "Documentation": "https://docs.forensic-hash-calculator.com",
        "Source": "https://github.com/forensic-hash-calculator",
        "Tracker": "https://github.com/forensic-hash-calculator/issues",
    },
    options={
        "build_exe": {
            "packages": ["os", "sys", "tkinter", "hashlib", "json", "datetime"],
            "include_files": [
                "README.md",
                "LICENSE",
                "forensic_hash_calculator_manual.md",
            ],
        },
    },
) 