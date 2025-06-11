# Forensic Hash Calculator User Manual

## IMPORTANT DISCLAIMER

This tool is intended for preliminary analysis and documentation assistance only. Results should be validated by other means if to be used evidentially. This is not a replacement for established forensic workflows and verification procedures. Users are responsible for validation in their specific legal jurisdiction.

## Table of Contents

1. [Introduction](#introduction)
2. [Installation](#installation)
3. [Getting Started](#getting-started)
4. [Features](#features)
5. [Hash Verification](#hash-verification)
6. [Batch Processing](#batch-processing)
7. [Reports](#reports)
8. [Settings](#settings)
9. [Keyboard Shortcuts](#keyboard-shortcuts)
10. [Troubleshooting](#troubleshooting)
11. [Legal Considerations](#legal-considerations)
12. [Technical Documentation](#technical-documentation)

## Introduction

The Forensic Hash Calculator is a professional-grade tool designed for digital forensics investigations. It provides comprehensive hash calculation capabilities with support for multiple algorithms, batch processing, and detailed reporting.

### Key Features

- Multiple hash algorithm support (MD5, SHA1, SHA256)
- Batch processing capabilities
- Detailed forensic reporting
- Chain of custody documentation
- System integrity verification
- Professional-grade error handling

## Installation

### System Requirements

- Windows 10/11, macOS 10.15+, or Linux
- Python 3.8 or higher
- 4GB RAM minimum (8GB recommended)
- 1GB free disk space

### Installation Steps

1. Download the latest release from the official repository
2. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   python main.py
   ```

### Windows Executable

For Windows users, a standalone executable is available:

1. Download the latest release
2. Run the installer
3. Launch from the Start menu or desktop shortcut

## Getting Started

### Basic Usage

1. Launch the application
2. Select files using:
   - File menu
   - Drag and drop
   - Directory selection
3. Choose hash algorithms
4. Click "Calculate Hashes"

### File Selection

- Single file: File > Open File
- Multiple files: File > Open Files
- Directory: File > Open Directory
- Drag and drop: Drag files into the application window

## Features

### Hash Algorithms

- MD5 (Message Digest 5)
- SHA1 (Secure Hash Algorithm 1)
- SHA256 (Secure Hash Algorithm 256)

### Batch Processing

- Process multiple files simultaneously
- Progress tracking
- Error handling and reporting
- Performance optimization

### Hash Verification

- Verify against known hashes
- Auto-detection of hash types
- Multiple hash format support
- Detailed verification reports

## Hash Verification

### Manual Verification

1. Select "Verify Hash" from the Tools menu
2. Choose the file to verify
3. Enter the expected hash
4. Select the hash algorithm
5. Click "Verify"

### Batch Verification

1. Select "Batch Verify" from the Tools menu
2. Choose the verification file (CSV format)
3. Select the target files
4. Click "Start Verification"

## Batch Processing

### Batch File Format

The batch file should be in CSV format with the following columns:
- File path
- Expected hash
- Algorithm (optional)

### Performance Considerations

- Adjust buffer size in settings
- Enable/disable multithreading
- Set maximum file size
- Configure memory usage limits

## Reports

### Report Types

- Text report
- CSV report
- HTML report
- JSON report

### Report Contents

- File information
- Hash values
- Processing details
- System information
- Chain of custody
- Verification results

## Settings

### General Settings

- Default algorithms
- File handling
- Performance options
- UI preferences

### Advanced Settings

- Buffer size
- Memory limits
- Thread count
- Logging options

## Keyboard Shortcuts

- Ctrl+O: Open file
- Ctrl+Shift+O: Open multiple files
- Ctrl+D: Open directory
- Ctrl+V: Verify hash
- Ctrl+Shift+V: Enhanced verify
- Ctrl+E: Export report
- Ctrl+S: Save hash list
- Ctrl+R: Clear results
- Ctrl+,: Settings
- F1: Help
- F5: Calculate hashes
- Esc: Stop processing

## Troubleshooting

### Common Issues

1. File Access Denied
   - Check file permissions
   - Run as administrator if needed
   - Verify file is not in use

2. Performance Issues
   - Adjust buffer size
   - Reduce thread count
   - Check system resources

3. Hash Verification Failures
   - Verify hash format
   - Check file integrity
   - Confirm algorithm selection

### Error Messages

- File not found
- Access denied
- Invalid hash format
- Memory limit exceeded
- Processing timeout

## Legal Considerations

### Chain of Custody

- Document all file access
- Maintain audit trail
- Record system state
- Preserve original files

### Court Admissibility

- Validate results independently
- Document methodology
- Maintain proper procedures
- Follow jurisdictional requirements

## Technical Documentation

### Hash Algorithms

#### MD5
- 128-bit hash
- RFC 1321 specification
- Not recommended for security-critical applications

#### SHA1
- 160-bit hash
- FIPS 180-1 specification
- NIST deprecated for security applications

#### SHA256
- 256-bit hash
- FIPS 180-2 specification
- Recommended for forensic use

### System Requirements

#### Minimum
- 4GB RAM
- 1GB free disk space
- 1GHz processor

#### Recommended
- 8GB RAM
- 2GB free disk space
- 2GHz processor
- SSD storage

### Performance Guidelines

- Buffer size: 64KB default
- Thread count: CPU cores - 1
- Memory limit: 512MB default
- Large file threshold: 1GB

### File Format Support

- All file types supported
- No file size limit
- Network file support
- Compressed file support

## Support

For technical support or feature requests, please contact:
- Email: support@forensic-hash-calculator.com
- Website: https://forensic-hash-calculator.com
- Documentation: https://docs.forensic-hash-calculator.com

## License

This software is licensed under the MIT License. See the LICENSE file for details. 