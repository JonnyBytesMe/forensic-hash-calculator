# Cross-Platform Testing Guide

## Overview

This guide outlines the testing procedures for ensuring the Forensic Hash Calculator works correctly across different operating systems and environments.

## Supported Platforms

### Windows
- Windows 10 (64-bit)
- Windows 11 (64-bit)
- Windows Server 2019/2022

### macOS
- macOS 10.15 (Catalina)
- macOS 11 (Big Sur)
- macOS 12 (Monterey)
- macOS 13 (Ventura)

### Linux
- Ubuntu 20.04 LTS
- Ubuntu 22.04 LTS
- Debian 11
- CentOS 8
- RHEL 8

## Testing Environment Setup

### Windows
1. Install Python 3.8 or higher
2. Install required dependencies:
   ```powershell
   pip install -r requirements.txt
   ```
3. Install Visual C++ Redistributable
4. Set up test environment:
   ```powershell
   python -m venv venv
   .\venv\Scripts\activate
   ```

### macOS
1. Install Python 3.8 or higher
2. Install required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Install Xcode Command Line Tools
4. Set up test environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

### Linux
1. Install Python 3.8 or higher
2. Install required dependencies:
   ```bash
   sudo apt-get update
   sudo apt-get install python3-venv python3-tk
   pip install -r requirements.txt
   ```
3. Set up test environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```

## Test Cases

### Basic Functionality
1. Application Launch
   - [ ] Application starts without errors
   - [ ] GUI elements display correctly
   - [ ] No console errors

2. File Selection
   - [ ] File dialog works
   - [ ] Drag and drop works
   - [ ] Directory selection works
   - [ ] File paths handled correctly

3. Hash Calculation
   - [ ] MD5 calculation works
   - [ ] SHA1 calculation works
   - [ ] SHA256 calculation works
   - [ ] Progress bar updates
   - [ ] Results display correctly

### Advanced Features
1. Batch Processing
   - [ ] Multiple file selection
   - [ ] Directory processing
   - [ ] Progress tracking
   - [ ] Error handling

2. Hash Verification
   - [ ] Manual verification
   - [ ] Batch verification
   - [ ] Hash format detection
   - [ ] Result reporting

3. Reporting
   - [ ] Text report generation
   - [ ] CSV export
   - [ ] HTML report
   - [ ] JSON export

### System Integration
1. File System
   - [ ] Local file access
   - [ ] Network file access
   - [ ] Permission handling
   - [ ] Path handling

2. Memory Management
   - [ ] Large file handling
   - [ ] Memory usage monitoring
   - [ ] Resource cleanup
   - [ ] Buffer management

3. Performance
   - [ ] Hash calculation speed
   - [ ] GUI responsiveness
   - [ ] Batch processing speed
   - [ ] Memory usage

### Error Handling
1. File Errors
   - [ ] Missing files
   - [ ] Permission denied
   - [ ] File in use
   - [ ] Corrupted files

2. System Errors
   - [ ] Disk space
   - [ ] Memory limits
   - [ ] CPU limits
   - [ ] Network issues

3. User Errors
   - [ ] Invalid input
   - [ ] Invalid paths
   - [ ] Invalid hashes
   - [ ] Invalid settings

## Test Data

### Test Files
1. Small Files
   - Empty file
   - 1 byte file
   - 1 KB file
   - 1 MB file

2. Large Files
   - 100 MB file
   - 1 GB file
   - 10 GB file

3. Special Files
   - Binary files
   - Text files
   - Compressed files
   - System files

### Test Directories
1. Local Directories
   - Empty directory
   - Single file
   - Multiple files
   - Nested directories

2. Network Directories
   - SMB shares
   - NFS mounts
   - WebDAV
   - Cloud storage

## Test Execution

### Automated Testing
1. Unit Tests
   ```bash
   python -m unittest test_suite.py
   ```

2. Integration Tests
   ```bash
   python -m unittest test_integration.py
   ```

3. Performance Tests
   ```bash
   python -m unittest test_performance.py
   ```

### Manual Testing
1. GUI Testing
   - [ ] Window resizing
   - [ ] Theme changes
   - [ ] Font changes
   - [ ] Language changes

2. Usability Testing
   - [ ] Menu navigation
   - [ ] Keyboard shortcuts
   - [ ] Context menus
   - [ ] Help system

3. Error Testing
   - [ ] Error messages
   - [ ] Recovery procedures
   - [ ] Logging
   - [ ] User feedback

## Test Reporting

### Test Results
1. Test Summary
   - Total tests
   - Passed tests
   - Failed tests
   - Skipped tests

2. Performance Metrics
   - Response time
   - Memory usage
   - CPU usage
   - Disk I/O

3. Error Reports
   - Error types
   - Error frequency
   - Error impact
   - Error resolution

### Documentation
1. Test Cases
   - Test descriptions
   - Test steps
   - Expected results
   - Actual results

2. Test Environment
   - OS version
   - Python version
   - Dependencies
   - Configuration

3. Test Data
   - File sizes
   - File types
   - Directory structure
   - Network setup

## Continuous Integration

### GitHub Actions
1. Windows Tests
   ```yaml
   - name: Windows Tests
     runs-on: windows-latest
     steps:
       - uses: actions/checkout@v2
       - name: Set up Python
         uses: actions/setup-python@v2
         with:
           python-version: '3.8'
       - name: Install dependencies
         run: pip install -r requirements.txt
       - name: Run tests
         run: python -m unittest test_suite.py
   ```

2. macOS Tests
   ```yaml
   - name: macOS Tests
     runs-on: macos-latest
     steps:
       - uses: actions/checkout@v2
       - name: Set up Python
         uses: actions/setup-python@v2
         with:
           python-version: '3.8'
       - name: Install dependencies
         run: pip install -r requirements.txt
       - name: Run tests
         run: python -m unittest test_suite.py
   ```

3. Linux Tests
   ```yaml
   - name: Linux Tests
     runs-on: ubuntu-latest
     steps:
       - uses: actions/checkout@v2
       - name: Set up Python
         uses: actions/setup-python@v2
         with:
           python-version: '3.8'
       - name: Install dependencies
         run: |
           sudo apt-get update
           sudo apt-get install python3-tk
           pip install -r requirements.txt
       - name: Run tests
         run: python -m unittest test_suite.py
   ```

## Test Maintenance

### Regular Updates
1. Test Cases
   - Review test coverage
   - Update test data
   - Add new test cases
   - Remove obsolete tests

2. Test Environment
   - Update dependencies
   - Update Python version
   - Update OS versions
   - Update tools

3. Documentation
   - Update test procedures
   - Update test results
   - Update test reports
   - Update test guides

### Quality Assurance
1. Code Review
   - Test code quality
   - Test coverage
   - Test performance
   - Test maintainability

2. Documentation Review
   - Test procedures
   - Test results
   - Test reports
   - Test guides

3. Performance Review
   - Test execution time
   - Resource usage
   - Test reliability
   - Test scalability 