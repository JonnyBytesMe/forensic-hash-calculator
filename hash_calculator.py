"""
Hash Calculator Module
Provides forensic-grade hash calculation capabilities for digital evidence processing.

This module implements industry-standard hashing algorithms with proper error handling
and progress tracking suitable for forensic applications.
"""

import hashlib
import os
import time
from threading import Thread, Event, Lock
from typing import Dict, List, Callable, Optional, Any, Tuple
import logging
from datetime import datetime
import concurrent.futures


class HashCalculator:
    """
    Professional hash calculator for forensic applications.
    
    Supports MD5, SHA1, and SHA256 algorithms with progress tracking,
    error handling, and thread-safe operations suitable for legal evidence processing.
    """
    
    def __init__(self):
        """Initialize the hash calculator."""
        self.stop_event = Event()
        self.calculation_lock = Lock()
        
        # Supported algorithms
        self.algorithms = {
            'md5': hashlib.md5,
            'sha1': hashlib.sha1,
            'sha256': hashlib.sha256
        }
        
        # Buffer size for reading files (64KB as specified)
        self.buffer_size = 65536  # 64KB chunks
        
        # Setup logging for forensic reliability
        self.setup_logging()
        
        # Statistics
        self.stats = {
            'total_files_processed': 0,
            'total_bytes_processed': 0,
            'total_processing_time': 0,
            'errors_encountered': 0
        }
    
    def setup_logging(self):
        """Setup logging for forensic reliability."""
        self.logger = logging.getLogger('ForensicHashCalculator')
        self.logger.setLevel(logging.DEBUG)
        
        if not self.logger.handlers:
            # Create console handler
            console_handler = logging.StreamHandler()
            console_handler.setLevel(logging.INFO)
            
            # Create formatter
            formatter = logging.Formatter(
                '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            )
            console_handler.setFormatter(formatter)
            
            self.logger.addHandler(console_handler)
    
    def calculate_file_hashes(self, filepath: str, 
                            algorithms: List[str] = ['md5', 'sha1', 'sha256'],
                            progress_callback: Optional[Callable[[float], None]] = None) -> Dict[str, str]:
        """
        Calculate hash values for a single file using specified algorithms.
        
        Args:
            filepath: Path to the file to hash
            algorithms: List of algorithm names to calculate (default: ['md5', 'sha1', 'sha256'])
            progress_callback: Optional callback function for progress updates (0.0 to 100.0)
            
        Returns:
            Dictionary mapping algorithm names to hash values in uppercase
            
        Raises:
            FileNotFoundError: If the file doesn't exist
            PermissionError: If the file cannot be read
            ValueError: If an unsupported algorithm is specified
            OSError: For other file system errors
        """
        start_time = time.time()
        
        try:
            with self.calculation_lock:
                self.logger.info(f"Starting hash calculation for: {filepath}")
                
                # Validate file exists and is accessible
                if not os.path.exists(filepath):
                    raise FileNotFoundError(f"File not found: {filepath}")
                    
                if not os.path.isfile(filepath):
                    raise ValueError(f"Path is not a file: {filepath}")
                    
                if not os.access(filepath, os.R_OK):
                    raise PermissionError(f"Cannot read file: {filepath}")
                
                # Validate algorithms
                invalid_algorithms = [alg for alg in algorithms if alg.lower() not in self.algorithms]
                if invalid_algorithms:
                    raise ValueError(f"Unsupported algorithms: {invalid_algorithms}")
                
                # Normalize algorithm names to lowercase
                algorithms = [alg.lower() for alg in algorithms]
                
                # Initialize hash objects
                hash_objects = {}
                for algorithm in algorithms:
                    hash_objects[algorithm] = self.algorithms[algorithm]()
                
                # Get file size for progress calculation
                try:
                    file_size = os.path.getsize(filepath)
                except OSError as e:
                    raise OSError(f"Cannot get file size: {e}")
                
                if file_size == 0:
                    self.logger.warning(f"File is empty: {filepath}")
                    # Return empty file hashes
                    results = {}
                    for algorithm in algorithms:
                        results[algorithm] = hash_objects[algorithm].hexdigest().upper()
                    return results
                
                bytes_processed = 0
                last_progress_update = 0
                
                self.logger.debug(f"Processing file: {filepath} ({self._format_file_size(file_size)})")
                
                try:
                    with open(filepath, 'rb') as file:
                        while not self.stop_event.is_set():
                            # Read chunk
                            try:
                                chunk = file.read(self.buffer_size)
                            except IOError as e:
                                raise OSError(f"I/O error reading file: {e}")
                            
                            if not chunk:
                                break  # End of file
                            
                            # Update all hash objects simultaneously
                            for hash_obj in hash_objects.values():
                                hash_obj.update(chunk)
                            
                            # Update progress
                            bytes_processed += len(chunk)
                            
                            # Call progress callback (limit frequency for performance)
                            if progress_callback and file_size > 0:
                                progress = (bytes_processed / file_size) * 100
                                
                                # Only update progress every 1% or every 1MB processed
                                if (progress - last_progress_update >= 1.0 or 
                                    bytes_processed - (last_progress_update * file_size / 100) >= 1048576):
                                    progress_callback(progress)
                                    last_progress_update = progress
                        
                        # Check if processing was stopped
                        if self.stop_event.is_set():
                            self.logger.warning(f"Hash calculation stopped for: {filepath}")
                            raise InterruptedError("Hash calculation was stopped by user")
                        
                        # Ensure final progress update
                        if progress_callback:
                            progress_callback(100.0)
                        
                except PermissionError as e:
                    raise PermissionError(f"File access denied during reading: {e}")
                except MemoryError as e:
                    raise MemoryError(f"Insufficient memory to process file: {e}")
                except OSError as e:
                    raise OSError(f"File system error: {e}")
                
                # Generate final hash values
                results = {}
                for algorithm, hash_obj in hash_objects.items():
                    results[algorithm] = hash_obj.hexdigest().upper()
                
                # Update statistics
                processing_time = time.time() - start_time
                self.stats['total_files_processed'] += 1
                self.stats['total_bytes_processed'] += bytes_processed
                self.stats['total_processing_time'] += processing_time
                
                self.logger.info(f"Hash calculation completed for: {filepath} "
                               f"({self._format_file_size(bytes_processed)} in {processing_time:.2f}s)")
                
                return results
                
        except Exception as e:
            self.stats['errors_encountered'] += 1
            self.logger.error(f"Error calculating hashes for {filepath}: {e}")
            raise
    
    def verify_hash(self, filepath: str, expected_hash: str, algorithm: str) -> Tuple[bool, str, Dict[str, Any]]:
        """
        Verify a file's hash against an expected value.
        
        Args:
            filepath: Path to the file to verify
            expected_hash: Expected hash value to compare against
            algorithm: Hash algorithm to use
            
        Returns:
            Tuple containing:
            - Boolean indicating if hash matches
            - Actual hash value
            - Dictionary with verification details
        """
        try:
            # Normalize the expected hash
            expected_hash = self._normalize_hash(expected_hash)
            
            # Calculate the file's hash
            result = self.calculate_file_hashes(filepath, [algorithm])
            actual_hash = result[algorithm]
            
            # Prepare verification details
            verification_details = {
                'file_path': filepath,
                'algorithm': algorithm,
                'expected_hash': expected_hash,
                'actual_hash': actual_hash,
                'verification_time': datetime.now().isoformat(),
                'file_size': os.path.getsize(filepath),
                'verification_status': 'success' if actual_hash == expected_hash else 'mismatch'
            }
            
            return actual_hash == expected_hash, actual_hash, verification_details
            
        except Exception as e:
            self.logger.error(f"Hash verification failed for {filepath}: {e}")
            raise
    
    def _normalize_hash(self, hash_value: str) -> str:
        """
        Normalize hash value to standard format.

        Args:
            hash_value: Hash value to normalize

        Returns:
            Normalized hash value in uppercase without spaces or special characters
        """
        # Remove common prefixes first (before removing separators)
        prefixes = ['md5:', 'sha1:', 'sha256:', '0x']
        for prefix in prefixes:
            if hash_value.lower().startswith(prefix):
                hash_value = hash_value[len(prefix):]
                break

        # Remove common separators and whitespace
        hash_value = hash_value.replace(' ', '').replace('-', '').replace(':', '')

        return hash_value.upper()
    
    def auto_detect_hash_type(self, hash_value: str) -> Optional[str]:
        """
        Automatically detect the hash algorithm based on the hash value.
        
        Args:
            hash_value: Hash value to analyze
            
        Returns:
            Detected algorithm name or None if unknown
        """
        # Normalize the hash value
        hash_value = self._normalize_hash(hash_value)
        
        # Common hash lengths
        hash_lengths = {
            32: 'md5',      # MD5: 32 characters
            40: 'sha1',     # SHA1: 40 characters
            64: 'sha256'    # SHA256: 64 characters
        }
        
        return hash_lengths.get(len(hash_value))
    
    def batch_calculate_hashes(self, file_list: List[str], 
                             algorithms: List[str] = ['md5', 'sha1', 'sha256'],
                             progress_callback: Optional[Callable[[float, str], None]] = None,
                             max_workers: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        Calculate hashes for multiple files in parallel.
        
        Args:
            file_list: List of file paths to process
            algorithms: List of algorithms to calculate
            progress_callback: Optional callback for progress updates
            max_workers: Maximum number of worker threads (default: CPU count)
            
        Returns:
            List of dictionaries containing hash results and metadata
        """
        if not file_list:
            return []
            
        # Determine optimal number of workers
        if max_workers is None:
            max_workers = min(os.cpu_count() or 1, len(file_list))
        
        results = []
        errors = []
        total_files = len(file_list)
        processed_files = 0
        
        try:
            with concurrent.futures.ThreadPoolExecutor(max_workers=max_workers) as executor:
                # Create future to file mapping
                future_to_file = {
                    executor.submit(self.calculate_file_hashes, filepath, algorithms): filepath
                    for filepath in file_list
                }
                
                # Process completed futures
                for future in concurrent.futures.as_completed(future_to_file):
                    filepath = future_to_file[future]
                    processed_files += 1
                    
                    try:
                        # Get hash results
                        hash_results = future.result()
                        
                        # Prepare result entry
                        result_entry = {
                            'file_path': filepath,
                            'file_name': os.path.basename(filepath),
                            'file_size': os.path.getsize(filepath),
                            'hashes': hash_results,
                            'status': 'success',
                            'processing_time': time.time() - self.stats['total_processing_time']
                        }
                        results.append(result_entry)
                        
                    except Exception as e:
                        error_entry = {
                            'file_path': filepath,
                            'file_name': os.path.basename(filepath),
                            'error': str(e),
                            'status': 'error'
                        }
                        errors.append(error_entry)
                        self.logger.error(f"Error processing {filepath}: {e}")
                    
                    # Update progress
                    if progress_callback:
                        progress = (processed_files / total_files) * 100
                        progress_callback(progress, filepath)
            
            # Add error information to results
            if errors:
                results.append({
                    'batch_summary': {
                        'total_files': total_files,
                        'successful_files': len(results),
                        'failed_files': len(errors),
                        'errors': errors
                    }
                })
            
            return results
            
        except Exception as e:
            self.logger.error(f"Batch processing failed: {e}")
            raise
    
    def stop_calculation(self):
        """Stop the current hash calculation process."""
        self.logger.info("Stop requested for hash calculation")
        self.stop_event.set()
    
    def reset(self):
        """Reset the calculator for a new operation."""
        self.stop_event.clear()
        self.logger.debug("Hash calculator reset for new operation")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get processing statistics for forensic reporting."""
        return {
            'total_files_processed': self.stats['total_files_processed'],
            'total_bytes_processed': self.stats['total_bytes_processed'],
            'total_bytes_formatted': self._format_file_size(self.stats['total_bytes_processed']),
            'total_processing_time': self.stats['total_processing_time'],
            'average_speed_mbps': self._calculate_average_speed(),
            'errors_encountered': self.stats['errors_encountered'],
            'buffer_size': self.buffer_size,
            'supported_algorithms': list(self.algorithms.keys())
        }
    
    def _calculate_average_speed(self) -> float:
        """Calculate average processing speed in MB/s."""
        if self.stats['total_processing_time'] > 0:
            return (self.stats['total_bytes_processed'] / (1024 * 1024)) / self.stats['total_processing_time']
        return 0.0
    
    @staticmethod
    def _format_file_size(size_bytes: int) -> str:
        """Format file size in human-readable format."""
        if size_bytes == 0:
            return "0 B"
        
        size_names = ["B", "KB", "MB", "GB", "TB", "PB"]
        i = 0
        size = float(size_bytes)
        
        while size >= 1024.0 and i < len(size_names) - 1:
            size /= 1024.0
            i += 1
        
        if i == 0:
            return f"{int(size)} {size_names[i]}"
        else:
            return f"{size:.1f} {size_names[i]}"
    
    @staticmethod
    def get_algorithm_display_name(algorithm: str) -> str:
        """Get display name for algorithm."""
        display_names = {
            'md5': 'MD5',
            'sha1': 'SHA-1',
            'sha256': 'SHA-256'
        }
        return display_names.get(algorithm.lower(), algorithm.upper())
    
    def is_processing(self) -> bool:
        """Check if a calculation is currently in progress."""
        return self.calculation_lock.locked() 