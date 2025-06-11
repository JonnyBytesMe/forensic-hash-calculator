#!/usr/bin/env python3
"""
Forensic Hash Calculator Test Suite
Comprehensive testing framework for forensic hash calculation functionality.

This module provides extensive testing capabilities including:
- Hash algorithm validation against known test vectors
- Large file handling and performance testing
- Batch processing stress testing
- Error condition testing
- Cross-platform compatibility verification

Author: Forensic Hash Calculator Team
Version: 1.0.0
License: MIT
"""

import unittest
import os
import tempfile
import shutil
import time
import hashlib
import random
import string
from pathlib import Path
from typing import Dict, List, Tuple
import psutil
import platform
import ctypes
from concurrent.futures import ThreadPoolExecutor

# Import the application modules
from hash_calculator import HashCalculator
from file_handler import FileHandler
from report_generator import ReportGenerator
from settings_manager import SettingsManager
from logger import ForensicLogger


class TestVectors:
    """Known test vectors for hash algorithm validation."""
    
    # RFC 1321 MD5 Test Vectors
    MD5_TEST_VECTORS = [
        ("", "d41d8cd98f00b204e9800998ecf8427e"),
        ("a", "0cc175b9c0f1b6a831c399e269772661"),
        ("abc", "900150983cd24fb0d6963f7d28e17f72"),
        ("message digest", "f96b697d7cb7938d525a2f31aaf161d0"),
        ("abcdefghijklmnopqrstuvwxyz", "c3fcd3d76192e4007dfb496cca67e13b"),
        ("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789",
         "d174ab98d277d9f5a5611c2c9f419d9f"),
        ("12345678901234567890123456789012345678901234567890123456789012345678901234567890",
         "57edf4a22be3c955ac49da2e2107b67a")
    ]
    
    # FIPS 180-1 SHA1 Test Vectors
    SHA1_TEST_VECTORS = [
        ("", "da39a3ee5e6b4b0d3255bfef95601890afd80709"),
        ("a", "86f7e437faa5a7fce15d1ddcb9eaeaea377667b8"),
        ("abc", "a9993e364706816aba3e25717850c26c9cd0d89d"),
        ("abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq",
         "84983e441c3bd26ebaae4aa1f95129e5e54670f1"),
        ("abcdefghbcdefghicdefghijdefghijkefghijklfghijklmghijklmnhijklmnoijklmnopjklmnopqklmnopqrlmnopqrsmnopqrstnopqrstu",
         "a49b2446a02c645bf419f995b67091253a04a259")
    ]
    
    # FIPS 180-2 SHA256 Test Vectors
    SHA256_TEST_VECTORS = [
        ("", "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"),
        ("a", "ca978112ca1bbdcafac231b39a23dc4da786eff8147c4e72b9807785afee48bb"),
        ("abc", "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"),
        ("abcdbcdecdefdefgefghfghighijhijkijkljklmklmnlmnomnopnopq",
         "248d6a61d20638b8e5c026930c3e6039a33ce45964ff2167f6ecedd419db06c1"),
        ("abcdefghbcdefghicdefghijdefghijkefghijklfghijklmghijklmnhijklmnoijklmnopjklmnopqklmnopqrlmnopqrsmnopqrstnopqrstu",
         "cf5b16a778af8380036ce59e7b0492370b249b11e8f07a51afac45037afee9d1")
    ]


class TestFileGenerator:
    """Utility class for generating test files of various sizes."""
    
    @staticmethod
    def create_test_file(size_bytes: int, directory: str = None) -> str:
        """Create a test file of specified size."""
        if directory is None:
            directory = tempfile.gettempdir()
        
        file_path = os.path.join(directory, f"test_file_{size_bytes}.bin")
        
        with open(file_path, 'wb') as f:
            # Write random data in chunks to avoid memory issues
            chunk_size = 1024 * 1024  # 1MB chunks
            remaining = size_bytes
            
            while remaining > 0:
                chunk = min(chunk_size, remaining)
                f.write(os.urandom(chunk))
                remaining -= chunk
        
        return file_path
    
    @staticmethod
    def create_test_files(sizes: List[int], directory: str = None) -> List[str]:
        """Create multiple test files of specified sizes."""
        return [TestFileGenerator.create_test_file(size, directory) for size in sizes]
    
    @staticmethod
    def cleanup_test_files(file_paths: List[str]):
        """Clean up test files."""
        for path in file_paths:
            try:
                os.remove(path)
            except Exception:
                pass


class ForensicHashCalculatorTests(unittest.TestCase):
    """Comprehensive test suite for the forensic hash calculator."""
    
    @classmethod
    def setUpClass(cls):
        """Set up test environment."""
        cls.test_dir = tempfile.mkdtemp()
        cls.hash_calculator = HashCalculator()
        cls.file_handler = FileHandler()
        cls.report_generator = ReportGenerator()
        cls.settings_manager = SettingsManager()
        cls.logger = ForensicLogger()
        
        # Create test files of various sizes
        cls.test_files = TestFileGenerator.create_test_files([
            0,              # Empty file
            1,              # Single byte
            1024,          # 1KB
            1024 * 1024,   # 1MB
            10 * 1024 * 1024,  # 10MB
            100 * 1024 * 1024  # 100MB
        ], cls.test_dir)
    
    @classmethod
    def tearDownClass(cls):
        """Clean up test environment."""
        TestFileGenerator.cleanup_test_files(cls.test_files)
        shutil.rmtree(cls.test_dir)
    
    def test_md5_vectors(self):
        """Test MD5 implementation against RFC 1321 test vectors."""
        for test_input, expected_hash in TestVectors.MD5_TEST_VECTORS:
            with self.subTest(input=test_input):
                # Create temporary file with test input
                test_file = os.path.join(self.test_dir, "md5_test.txt")
                with open(test_file, 'w') as f:
                    f.write(test_input)
                
                # Calculate hash
                result = self.hash_calculator.calculate_file_hashes(test_file, ['md5'])
                
                # Verify result
                self.assertEqual(result['md5'].lower(), expected_hash.lower())
                
                # Clean up
                os.remove(test_file)
    
    def test_sha1_vectors(self):
        """Test SHA1 implementation against FIPS 180-1 test vectors."""
        for test_input, expected_hash in TestVectors.SHA1_TEST_VECTORS:
            with self.subTest(input=test_input):
                # Create temporary file with test input
                test_file = os.path.join(self.test_dir, "sha1_test.txt")
                with open(test_file, 'w') as f:
                    f.write(test_input)
                
                # Calculate hash
                result = self.hash_calculator.calculate_file_hashes(test_file, ['sha1'])
                
                # Verify result
                self.assertEqual(result['sha1'].lower(), expected_hash.lower())
                
                # Clean up
                os.remove(test_file)
    
    def test_sha256_vectors(self):
        """Test SHA256 implementation against FIPS 180-2 test vectors."""
        for test_input, expected_hash in TestVectors.SHA256_TEST_VECTORS:
            with self.subTest(input=test_input):
                # Create temporary file with test input
                test_file = os.path.join(self.test_dir, "sha256_test.txt")
                with open(test_file, 'w') as f:
                    f.write(test_input)
                
                # Calculate hash
                result = self.hash_calculator.calculate_file_hashes(test_file, ['sha256'])
                
                # Verify result
                self.assertEqual(result['sha256'].lower(), expected_hash.lower())
                
                # Clean up
                os.remove(test_file)
    
    def test_large_file_handling(self):
        """Test handling of large files."""
        # Create a 1GB test file
        large_file = TestFileGenerator.create_test_file(1024 * 1024 * 1024, self.test_dir)
        
        try:
            # Calculate hashes
            start_time = time.time()
            result = self.hash_calculator.calculate_file_hashes(
                large_file,
                ['md5', 'sha1', 'sha256']
            )
            duration = time.time() - start_time
            
            # Verify all hashes were calculated
            self.assertIn('md5', result)
            self.assertIn('sha1', result)
            self.assertIn('sha256', result)
            
            # Log performance metrics
            self.logger.info(
                f"Large file test completed in {duration:.2f} seconds",
                file_size=1024 * 1024 * 1024,
                duration=duration
            )
            
        finally:
            # Clean up
            os.remove(large_file)
    
    def test_batch_processing(self):
        """Test batch processing capabilities."""
        # Create multiple test files
        batch_files = TestFileGenerator.create_test_files([
            1024 * 1024,    # 1MB
            5 * 1024 * 1024,  # 5MB
            10 * 1024 * 1024  # 10MB
        ], self.test_dir)
        
        try:
            # Process files in batch
            start_time = time.time()
            results = self.hash_calculator.batch_calculate_hashes(
                batch_files,
                ['md5', 'sha1', 'sha256']
            )
            duration = time.time() - start_time
            
            # Verify results
            self.assertEqual(len(results), len(batch_files))
            for result in results:
                self.assertIn('hashes', result)
                self.assertIn('md5', result['hashes'])
                self.assertIn('sha1', result['hashes'])
                self.assertIn('sha256', result['hashes'])
            
            # Log performance metrics
            self.logger.info(
                f"Batch processing completed in {duration:.2f} seconds",
                file_count=len(batch_files),
                duration=duration
            )
            
        finally:
            # Clean up
            TestFileGenerator.cleanup_test_files(batch_files)
    
    def test_error_conditions(self):
        """Test handling of various error conditions."""
        # Test non-existent file
        with self.assertRaises(FileNotFoundError):
            self.hash_calculator.calculate_file_hashes("nonexistent.txt", ['md5'])
        
        # Test permission denied
        if platform.system() != "Windows":
            # Create a file with no read permissions
            test_file = os.path.join(self.test_dir, "no_access.txt")
            with open(test_file, 'w') as f:
                f.write("test")
            os.chmod(test_file, 0o000)
            
            try:
                with self.assertRaises(PermissionError):
                    self.hash_calculator.calculate_file_hashes(test_file, ['md5'])
            finally:
                os.chmod(test_file, 0o644)
                os.remove(test_file)
        
        # Test corrupted file
        test_file = os.path.join(self.test_dir, "corrupted.txt")
        with open(test_file, 'wb') as f:
            f.write(b'\x00\x01\x02\x03')
            f.seek(0)
            f.write(b'\xFF\xFE\xFD\xFC')  # Corrupt the file
        
        try:
            # Should not raise an exception, but should handle the corruption
            result = self.hash_calculator.calculate_file_hashes(test_file, ['md5'])
            self.assertIn('md5', result)
        finally:
            os.remove(test_file)
    
    def test_cross_platform(self):
        """Test cross-platform compatibility."""
        # Test file path handling
        test_file = os.path.join(self.test_dir, "cross_platform.txt")
        with open(test_file, 'w') as f:
            f.write("test")
        
        try:
            # Test with different path separators
            if platform.system() == "Windows":
                alt_path = test_file.replace('\\', '/')
            else:
                alt_path = test_file.replace('/', '\\')
            
            result1 = self.hash_calculator.calculate_file_hashes(test_file, ['md5'])
            result2 = self.hash_calculator.calculate_file_hashes(alt_path, ['md5'])
            
            self.assertEqual(result1['md5'], result2['md5'])
            
        finally:
            os.remove(test_file)
    
    def test_performance(self):
        """Test performance characteristics."""
        # Create test files of increasing size
        sizes = [1, 10, 100, 1000]  # KB
        test_files = []
        performance_data = []
        
        try:
            for size in sizes:
                # Create test file
                file_path = TestFileGenerator.create_test_file(
                    size * 1024,
                    self.test_dir
                )
                test_files.append(file_path)
                
                # Measure hash calculation time
                start_time = time.time()
                result = self.hash_calculator.calculate_file_hashes(
                    file_path,
                    ['md5', 'sha1', 'sha256']
                )
                duration = time.time() - start_time
                
                # Record performance data
                performance_data.append({
                    'size': size,
                    'duration': duration,
                    'speed': size / duration if duration > 0 else 0
                })
            
            # Log performance results
            self.logger.info(
                "Performance test results",
                performance_data=performance_data
            )
            
            # Verify performance is within acceptable range
            for data in performance_data:
                self.assertLess(data['duration'], 60)  # Should complete within 60 seconds
                
        finally:
            TestFileGenerator.cleanup_test_files(test_files)
    
    def test_memory_usage(self):
        """Test memory usage during operations."""
        # Create a large test file
        test_file = TestFileGenerator.create_test_file(
            100 * 1024 * 1024,  # 100MB
            self.test_dir
        )
        
        try:
            # Measure memory usage
            process = psutil.Process()
            initial_memory = process.memory_info().rss
            
            # Calculate hashes
            result = self.hash_calculator.calculate_file_hashes(
                test_file,
                ['md5', 'sha1', 'sha256']
            )
            
            final_memory = process.memory_info().rss
            memory_used = final_memory - initial_memory
            
            # Log memory usage
            self.logger.info(
                f"Memory usage test: {memory_used / 1024 / 1024:.2f} MB used"
            )
            
            # Verify memory usage is within acceptable range
            self.assertLess(memory_used, 500 * 1024 * 1024)  # Less than 500MB
            
        finally:
            os.remove(test_file)


if __name__ == '__main__':
    unittest.main(verbosity=2) 