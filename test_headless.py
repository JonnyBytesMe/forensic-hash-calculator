#!/usr/bin/env python3
"""
Headless Test Suite for Forensic Hash Calculator
Tests core functionality without GUI dependencies.
"""

import unittest
import os
import tempfile
import shutil
from hash_calculator import HashCalculator


class TestHashCalculatorCore(unittest.TestCase):
    """Test suite for HashCalculator core functionality."""

    @classmethod
    def setUpClass(cls):
        """Set up test environment."""
        cls.test_dir = tempfile.mkdtemp()
        cls.hash_calculator = HashCalculator()

    @classmethod
    def tearDownClass(cls):
        """Clean up test environment."""
        shutil.rmtree(cls.test_dir)

    def test_md5_empty_file(self):
        """Test MD5 hash of empty file."""
        test_file = os.path.join(self.test_dir, "empty.txt")
        with open(test_file, 'w') as f:
            pass  # Create empty file

        result = self.hash_calculator.calculate_file_hashes(test_file, ['md5'])
        expected = "D41D8CD98F00B204E9800998ECF8427E"
        self.assertEqual(result['md5'], expected)

    def test_md5_known_vector(self):
        """Test MD5 hash against known test vector."""
        test_file = os.path.join(self.test_dir, "md5_test.txt")
        with open(test_file, 'w') as f:
            f.write("abc")

        result = self.hash_calculator.calculate_file_hashes(test_file, ['md5'])
        expected = "900150983CD24FB0D6963F7D28E17F72"
        self.assertEqual(result['md5'], expected)

    def test_sha1_known_vector(self):
        """Test SHA1 hash against known test vector."""
        test_file = os.path.join(self.test_dir, "sha1_test.txt")
        with open(test_file, 'w') as f:
            f.write("abc")

        result = self.hash_calculator.calculate_file_hashes(test_file, ['sha1'])
        expected = "A9993E364706816ABA3E25717850C26C9CD0D89D"
        self.assertEqual(result['sha1'], expected)

    def test_sha256_known_vector(self):
        """Test SHA256 hash against known test vector."""
        test_file = os.path.join(self.test_dir, "sha256_test.txt")
        with open(test_file, 'w') as f:
            f.write("abc")

        result = self.hash_calculator.calculate_file_hashes(test_file, ['sha256'])
        expected = "BA7816BF8F01CFEA414140DE5DAE2223B00361A396177A9CB410FF61F20015AD"
        self.assertEqual(result['sha256'], expected)

    def test_multiple_algorithms(self):
        """Test calculating multiple algorithms simultaneously."""
        test_file = os.path.join(self.test_dir, "multi_test.txt")
        with open(test_file, 'w') as f:
            f.write("abc")

        result = self.hash_calculator.calculate_file_hashes(test_file, ['md5', 'sha1', 'sha256'])

        self.assertIn('md5', result)
        self.assertIn('sha1', result)
        self.assertIn('sha256', result)
        self.assertEqual(result['md5'], "900150983CD24FB0D6963F7D28E17F72")
        self.assertEqual(result['sha1'], "A9993E364706816ABA3E25717850C26C9CD0D89D")
        self.assertEqual(result['sha256'], "BA7816BF8F01CFEA414140DE5DAE2223B00361A396177A9CB410FF61F20015AD")

    def test_file_not_found(self):
        """Test error handling for non-existent file."""
        with self.assertRaises(FileNotFoundError):
            self.hash_calculator.calculate_file_hashes("/nonexistent/file.txt", ['md5'])

    def test_invalid_algorithm(self):
        """Test error handling for invalid algorithm."""
        test_file = os.path.join(self.test_dir, "test.txt")
        with open(test_file, 'w') as f:
            f.write("test")

        with self.assertRaises(ValueError):
            self.hash_calculator.calculate_file_hashes(test_file, ['invalid_algo'])

    def test_verify_hash_success(self):
        """Test hash verification with matching hash."""
        test_file = os.path.join(self.test_dir, "verify_test.txt")
        with open(test_file, 'w') as f:
            f.write("abc")

        expected = "900150983CD24FB0D6963F7D28E17F72"
        is_match, actual, details = self.hash_calculator.verify_hash(test_file, expected, 'md5')

        self.assertTrue(is_match)
        self.assertEqual(actual, expected)
        self.assertEqual(details['verification_status'], 'success')

    def test_verify_hash_mismatch(self):
        """Test hash verification with non-matching hash."""
        test_file = os.path.join(self.test_dir, "verify_test2.txt")
        with open(test_file, 'w') as f:
            f.write("abc")

        wrong_hash = "0000000000000000000000000000000000000000"
        is_match, actual, details = self.hash_calculator.verify_hash(test_file, wrong_hash, 'sha1')

        self.assertFalse(is_match)
        self.assertNotEqual(actual, wrong_hash)
        self.assertEqual(details['verification_status'], 'mismatch')

    def test_hash_normalization(self):
        """Test hash value normalization."""
        # Test with spaces
        normalized = self.hash_calculator._normalize_hash("90 01 50 98 3c d2 4f b0")
        self.assertEqual(normalized, "900150983CD24FB0")

        # Test with dashes
        normalized = self.hash_calculator._normalize_hash("90-01-50-98-3c-d2-4f-b0")
        self.assertEqual(normalized, "900150983CD24FB0")

        # Test with prefix
        normalized = self.hash_calculator._normalize_hash("md5:900150983cd24fb0")
        self.assertEqual(normalized, "900150983CD24FB0")

    def test_auto_detect_hash_type(self):
        """Test automatic hash type detection."""
        # MD5 (32 characters)
        md5_hash = "900150983CD24FB0D6963F7D28E17F72"
        self.assertEqual(self.hash_calculator.auto_detect_hash_type(md5_hash), 'md5')

        # SHA1 (40 characters)
        sha1_hash = "A9993E364706816ABA3E25717850C26C9CD0D89D"
        self.assertEqual(self.hash_calculator.auto_detect_hash_type(sha1_hash), 'sha1')

        # SHA256 (64 characters)
        sha256_hash = "BA7816BF8F01CFEA414140DE5DAE2223B00361A396177A9CB410FF61F20015AD"
        self.assertEqual(self.hash_calculator.auto_detect_hash_type(sha256_hash), 'sha256')

    def test_binary_file_hashing(self):
        """Test hashing of binary file."""
        test_file = os.path.join(self.test_dir, "binary_test.bin")
        with open(test_file, 'wb') as f:
            f.write(b'\x00\x01\x02\x03\x04\x05\x06\x07\x08\x09')

        result = self.hash_calculator.calculate_file_hashes(test_file, ['md5'])
        # Verify it produces a hash (exact value doesn't matter for binary test)
        self.assertEqual(len(result['md5']), 32)

    def test_large_file_hashing(self):
        """Test hashing of larger file (1MB)."""
        test_file = os.path.join(self.test_dir, "large_test.bin")
        with open(test_file, 'wb') as f:
            # Write 1MB of zeros
            f.write(b'\x00' * (1024 * 1024))

        result = self.hash_calculator.calculate_file_hashes(test_file, ['md5', 'sha1', 'sha256'])

        # Verify all algorithms produced results
        self.assertEqual(len(result['md5']), 32)
        self.assertEqual(len(result['sha1']), 40)
        self.assertEqual(len(result['sha256']), 64)

    def test_statistics(self):
        """Test statistics collection."""
        test_file = os.path.join(self.test_dir, "stats_test.txt")
        with open(test_file, 'w') as f:
            f.write("test data for statistics")

        # Reset stats
        self.hash_calculator.stats = {
            'total_files_processed': 0,
            'total_bytes_processed': 0,
            'total_processing_time': 0,
            'errors_encountered': 0
        }

        # Process file
        self.hash_calculator.calculate_file_hashes(test_file, ['md5'])

        # Check statistics
        stats = self.hash_calculator.get_statistics()
        self.assertEqual(stats['total_files_processed'], 1)
        self.assertGreater(stats['total_bytes_processed'], 0)
        self.assertIn('supported_algorithms', stats)

    def test_format_file_size(self):
        """Test file size formatting."""
        self.assertEqual(HashCalculator._format_file_size(0), "0 B")
        self.assertEqual(HashCalculator._format_file_size(500), "500 B")
        self.assertEqual(HashCalculator._format_file_size(1024), "1.0 KB")
        self.assertEqual(HashCalculator._format_file_size(1024 * 1024), "1.0 MB")
        self.assertEqual(HashCalculator._format_file_size(1024 * 1024 * 1024), "1.0 GB")


if __name__ == '__main__':
    # Run tests with verbose output
    unittest.main(verbosity=2)
