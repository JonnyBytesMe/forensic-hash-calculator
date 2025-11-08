#!/usr/bin/env python3
"""
Forensic Hash Calculator Demo
Demonstrates core functionality without GUI.
"""

import os
import tempfile
from hash_calculator import HashCalculator


def print_separator():
    print("=" * 70)


def demo_basic_hashing():
    """Demonstrate basic hash calculation."""
    print_separator()
    print("DEMO 1: Basic Hash Calculation")
    print_separator()

    # Create a test file
    test_file = os.path.join(tempfile.gettempdir(), "demo_evidence.txt")
    with open(test_file, 'w') as f:
        f.write("This is a digital evidence file for demonstration purposes.")

    # Initialize calculator
    calculator = HashCalculator()

    # Calculate hashes
    print(f"\nFile: {test_file}")
    print(f"Size: {os.path.getsize(test_file)} bytes")
    print("\nCalculating hashes...")

    results = calculator.calculate_file_hashes(test_file, ['md5', 'sha1', 'sha256'])

    print("\nResults:")
    print(f"  MD5:    {results['md5']}")
    print(f"  SHA1:   {results['sha1']}")
    print(f"  SHA256: {results['sha256']}")

    # Clean up
    os.remove(test_file)
    print("\n✅ Demo 1 completed successfully!")


def demo_hash_verification():
    """Demonstrate hash verification."""
    print_separator()
    print("DEMO 2: Hash Verification")
    print_separator()

    # Create a test file
    test_file = os.path.join(tempfile.gettempdir(), "demo_verify.txt")
    with open(test_file, 'w') as f:
        f.write("Evidence requiring verification")

    calculator = HashCalculator()

    # Calculate original hash
    print(f"\nFile: {test_file}")
    original = calculator.calculate_file_hashes(test_file, ['sha256'])
    print(f"Original SHA256: {original['sha256']}")

    # Verify with correct hash
    print("\nVerifying with correct hash...")
    is_match, actual, details = calculator.verify_hash(
        test_file,
        original['sha256'],
        'sha256'
    )
    print(f"  Match: {is_match}")
    print(f"  Status: {details['verification_status']}")

    # Verify with incorrect hash
    print("\nVerifying with incorrect hash...")
    wrong_hash = "0" * 64
    is_match, actual, details = calculator.verify_hash(
        test_file,
        wrong_hash,
        'sha256'
    )
    print(f"  Match: {is_match}")
    print(f"  Status: {details['verification_status']}")

    # Clean up
    os.remove(test_file)
    print("\n✅ Demo 2 completed successfully!")


def demo_batch_processing():
    """Demonstrate batch processing."""
    print_separator()
    print("DEMO 3: Batch Processing")
    print_separator()

    # Create multiple test files
    test_files = []
    for i in range(5):
        test_file = os.path.join(tempfile.gettempdir(), f"demo_batch_{i}.txt")
        with open(test_file, 'w') as f:
            f.write(f"Evidence file {i} - " + "data " * 100)
        test_files.append(test_file)

    calculator = HashCalculator()

    print(f"\nProcessing {len(test_files)} files in batch...")
    print("Files:")
    for f in test_files:
        print(f"  - {os.path.basename(f)} ({os.path.getsize(f)} bytes)")

    # Process batch
    results = calculator.batch_calculate_hashes(test_files, ['md5', 'sha256'])

    print("\nResults:")
    for result in results:
        if 'file_name' in result:
            print(f"\n  {result['file_name']}:")
            print(f"    MD5:    {result['hashes']['md5']}")
            print(f"    SHA256: {result['hashes']['sha256']}")
            print(f"    Status: {result['status']}")

    # Clean up
    for test_file in test_files:
        os.remove(test_file)

    print("\n✅ Demo 3 completed successfully!")


def demo_statistics():
    """Demonstrate statistics collection."""
    print_separator()
    print("DEMO 4: Statistics Collection")
    print_separator()

    calculator = HashCalculator()

    # Reset stats
    calculator.stats = {
        'total_files_processed': 0,
        'total_bytes_processed': 0,
        'total_processing_time': 0,
        'errors_encountered': 0
    }

    # Process some files
    print("\nProcessing files for statistics...")
    test_files = []
    for i in range(3):
        test_file = os.path.join(tempfile.gettempdir(), f"demo_stats_{i}.txt")
        with open(test_file, 'w') as f:
            f.write("Test data " * 500)
        calculator.calculate_file_hashes(test_file, ['md5', 'sha1', 'sha256'])
        test_files.append(test_file)

    # Get statistics
    stats = calculator.get_statistics()

    print("\nStatistics:")
    print(f"  Files Processed: {stats['total_files_processed']}")
    print(f"  Bytes Processed: {stats['total_bytes_formatted']}")
    print(f"  Total Time: {stats['total_processing_time']:.4f}s")
    print(f"  Average Speed: {stats['average_speed_mbps']:.2f} MB/s")
    print(f"  Errors: {stats['errors_encountered']}")
    print(f"  Buffer Size: {stats['buffer_size']} bytes")
    print(f"  Supported Algorithms: {', '.join(stats['supported_algorithms'])}")

    # Clean up
    for test_file in test_files:
        os.remove(test_file)

    print("\n✅ Demo 4 completed successfully!")


def demo_hash_detection():
    """Demonstrate hash type auto-detection."""
    print_separator()
    print("DEMO 5: Hash Type Auto-Detection")
    print_separator()

    calculator = HashCalculator()

    test_hashes = [
        ("900150983CD24FB0D6963F7D28E17F72", "MD5"),
        ("A9993E364706816ABA3E25717850C26C9CD0D89D", "SHA1"),
        ("BA7816BF8F01CFEA414140DE5DAE2223B00361A396177A9CB410FF61F20015AD", "SHA256"),
    ]

    print("\nAuto-detecting hash types...")
    for hash_value, expected in test_hashes:
        detected = calculator.auto_detect_hash_type(hash_value)
        print(f"\n  Hash: {hash_value[:20]}...")
        print(f"  Length: {len(hash_value)} characters")
        print(f"  Detected: {detected.upper()}")
        print(f"  Expected: {expected}")
        print(f"  ✓ Match!" if detected == expected.lower() else "  ✗ No match")

    print("\n✅ Demo 5 completed successfully!")


def main():
    """Run all demos."""
    print("\n" + "=" * 70)
    print(" " * 15 + "FORENSIC HASH CALCULATOR DEMO")
    print("=" * 70)
    print("\nDemonstrating core functionality without GUI\n")

    try:
        demo_basic_hashing()
        print()

        demo_hash_verification()
        print()

        demo_batch_processing()
        print()

        demo_statistics()
        print()

        demo_hash_detection()
        print()

        print_separator()
        print("ALL DEMOS COMPLETED SUCCESSFULLY!")
        print_separator()
        print("\n✅ The Forensic Hash Calculator is working correctly!")
        print("📝 See TEST_RESULTS.md for detailed test results")
        print()

    except Exception as e:
        print(f"\n❌ Error during demo: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
