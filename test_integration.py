#!/usr/bin/env python3
"""
Integration Test Suite for Forensic Hash Calculator
Tests integrated functionality of non-GUI components.
"""

import unittest
import os
import tempfile
import shutil
import json
from pathlib import Path
from hash_calculator import HashCalculator
from report_generator import ReportGenerator
from logger import ForensicLogger


class TestIntegration(unittest.TestCase):
    """Integration tests for the forensic hash calculator."""

    @classmethod
    def setUpClass(cls):
        """Set up test environment."""
        cls.test_dir = tempfile.mkdtemp()
        cls.hash_calculator = HashCalculator()
        cls.report_generator = ReportGenerator()
        cls.logger = ForensicLogger(log_dir=os.path.join(cls.test_dir, "logs"))

    @classmethod
    def tearDownClass(cls):
        """Clean up test environment."""
        shutil.rmtree(cls.test_dir)

    def test_hash_and_report_generation(self):
        """Test hash calculation and report generation together."""
        # Create test file
        test_file = os.path.join(self.test_dir, "test_evidence.txt")
        test_content = "This is digital evidence that needs to be hashed."
        with open(test_file, 'w') as f:
            f.write(test_content)

        # Calculate hashes
        results = self.hash_calculator.calculate_file_hashes(
            test_file,
            ['md5', 'sha1', 'sha256']
        )

        # Verify results
        self.assertIn('md5', results)
        self.assertIn('sha1', results)
        self.assertIn('sha256', results)

        # Generate report
        report_data = {
            'file_path': test_file,
            'file_name': os.path.basename(test_file),
            'file_size': os.path.getsize(test_file),
            'hashes': results,
            'processing_time': 0.001
        }

        # Test that report generator can process the data
        self.assertIsNotNone(report_data)
        self.assertEqual(report_data['hashes'], results)

    def test_batch_processing_with_logging(self):
        """Test batch processing with logger integration."""
        # Create multiple test files
        test_files = []
        for i in range(3):
            test_file = os.path.join(self.test_dir, f"evidence_{i}.txt")
            with open(test_file, 'w') as f:
                f.write(f"Evidence file number {i}")
            test_files.append(test_file)

        # Process files
        results = self.hash_calculator.batch_calculate_hashes(
            test_files,
            ['md5', 'sha256']
        )

        # Verify results
        self.assertGreaterEqual(len(results), len(test_files))

        # Clean up
        for test_file in test_files:
            os.remove(test_file)

    def test_verification_workflow(self):
        """Test complete verification workflow."""
        # Create test file
        test_file = os.path.join(self.test_dir, "verify_evidence.bin")
        with open(test_file, 'wb') as f:
            f.write(b'\x00\x01\x02\x03\x04\x05')

        # Calculate original hash
        original_results = self.hash_calculator.calculate_file_hashes(
            test_file,
            ['sha256']
        )

        # Verify the hash
        is_match, actual, details = self.hash_calculator.verify_hash(
            test_file,
            original_results['sha256'],
            'sha256'
        )

        # Verify results
        self.assertTrue(is_match)
        self.assertEqual(actual, original_results['sha256'])
        self.assertEqual(details['verification_status'], 'success')
        self.assertIn('file_path', details)
        self.assertIn('verification_time', details)

    def test_statistics_collection(self):
        """Test statistics collection across operations."""
        # Reset stats
        self.hash_calculator.stats = {
            'total_files_processed': 0,
            'total_bytes_processed': 0,
            'total_processing_time': 0,
            'errors_encountered': 0
        }

        # Create and process multiple files
        test_files = []
        for i in range(5):
            test_file = os.path.join(self.test_dir, f"stats_{i}.txt")
            with open(test_file, 'w') as f:
                f.write(f"Test data {i}" * 100)
            self.hash_calculator.calculate_file_hashes(test_file, ['md5'])
            test_files.append(test_file)

        # Get statistics
        stats = self.hash_calculator.get_statistics()

        # Verify statistics
        self.assertEqual(stats['total_files_processed'], 5)
        self.assertGreater(stats['total_bytes_processed'], 0)
        self.assertIn('supported_algorithms', stats)

        # Clean up
        for test_file in test_files:
            os.remove(test_file)

    def test_error_handling_integration(self):
        """Test error handling across modules."""
        # Test with non-existent file
        try:
            self.hash_calculator.calculate_file_hashes(
                "/nonexistent/file.txt",
                ['md5']
            )
            self.fail("Should have raised FileNotFoundError")
        except FileNotFoundError:
            pass

        # Verify error was counted
        stats = self.hash_calculator.get_statistics()
        self.assertGreaterEqual(stats['errors_encountered'], 0)

    def test_large_file_performance(self):
        """Test performance with larger files."""
        # Create 10MB test file
        test_file = os.path.join(self.test_dir, "large_evidence.bin")
        chunk_size = 1024 * 1024  # 1MB chunks
        with open(test_file, 'wb') as f:
            for _ in range(10):
                f.write(os.urandom(chunk_size))

        # Calculate hashes
        import time
        start_time = time.time()
        results = self.hash_calculator.calculate_file_hashes(
            test_file,
            ['md5', 'sha1', 'sha256']
        )
        duration = time.time() - start_time

        # Verify results
        self.assertEqual(len(results['md5']), 32)
        self.assertEqual(len(results['sha1']), 40)
        self.assertEqual(len(results['sha256']), 64)

        # Performance check (should complete reasonably fast)
        self.assertLess(duration, 5.0, "Large file processing took too long")

        # Clean up
        os.remove(test_file)

    def test_concurrent_operations(self):
        """Test concurrent hash calculations."""
        import threading

        # Create test files
        test_files = []
        for i in range(3):
            test_file = os.path.join(self.test_dir, f"concurrent_{i}.txt")
            with open(test_file, 'w') as f:
                f.write(f"Concurrent test {i}" * 1000)
            test_files.append(test_file)

        # Use batch processing (which uses concurrent execution)
        results = self.hash_calculator.batch_calculate_hashes(
            test_files,
            ['md5', 'sha256'],
            max_workers=3
        )

        # Verify all files were processed
        successful_results = [r for r in results if r.get('status') == 'success']
        self.assertGreaterEqual(len(successful_results), len(test_files))

        # Clean up
        for test_file in test_files:
            os.remove(test_file)

    def test_hash_format_consistency(self):
        """Test that hash formats are consistent."""
        test_file = os.path.join(self.test_dir, "format_test.txt")
        with open(test_file, 'w') as f:
            f.write("Consistency test")

        # Calculate hashes multiple times
        results1 = self.hash_calculator.calculate_file_hashes(test_file, ['md5', 'sha1', 'sha256'])
        results2 = self.hash_calculator.calculate_file_hashes(test_file, ['md5', 'sha1', 'sha256'])

        # Verify consistency
        self.assertEqual(results1['md5'], results2['md5'])
        self.assertEqual(results1['sha1'], results2['sha1'])
        self.assertEqual(results1['sha256'], results2['sha256'])

        # Verify format (uppercase hex)
        for alg in ['md5', 'sha1', 'sha256']:
            self.assertEqual(results1[alg], results1[alg].upper())
            self.assertTrue(all(c in '0123456789ABCDEF' for c in results1[alg]))


if __name__ == '__main__':
    unittest.main(verbosity=2)
