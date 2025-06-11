"""
File Handler Module
Handles file operations, validation, and metadata collection for forensic applications.

This module provides secure file handling capabilities with proper error handling
and validation suitable for digital evidence processing.
"""

import os
import stat
from pathlib import Path
from typing import List, Dict, Optional, Set, Tuple
from datetime import datetime
import platform
import tkinter as tk
from tkinter import filedialog


class FileHandler:
    """
    Professional file handler for forensic applications.
    
    Provides secure file operations, validation, and metadata collection
    with comprehensive error handling for evidence processing.
    """
    
    def __init__(self):
        """Initialize the file handler."""
        # Supported file extensions (empty means all files)
        self.supported_extensions: Set[str] = set()
        
        # Maximum file size (default: 10GB)
        self.max_file_size = 10 * 1024 * 1024 * 1024
        
        # File access verification
        self.verify_access = True
        
        # Initialize tkinter root for file dialogs if not already initialized
        self._ensure_tkinter_root()
    
    def _ensure_tkinter_root(self):
        """Ensure tkinter root exists for file dialogs."""
        try:
            # Try to get existing root
            self.root = tk._default_root
            if self.root is None:
                # Create a temporary root if needed
                self.root = tk.Tk()
                self.root.withdraw()  # Hide the window
        except:
            # Create a new root if none exists
            self.root = tk.Tk()
            self.root.withdraw()  # Hide the window
        
    def validate_file(self, file_path: str) -> Dict[str, any]:
        """
        Validate a file for hash calculation.
        
        Args:
            file_path: Path to the file to validate
            
        Returns:
            Dictionary containing validation results and file metadata
            
        Raises:
            FileNotFoundError: If the file doesn't exist
            PermissionError: If the file cannot be accessed
            ValueError: If the file is invalid for processing
        """
        # Convert to Path object for better handling
        path = Path(file_path)
        
        # Check if file exists
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        # Check if it's actually a file (not a directory)
        if not path.is_file():
            raise ValueError(f"Path is not a file: {file_path}")
        
        # Check read permissions
        if self.verify_access and not os.access(file_path, os.R_OK):
            raise PermissionError(f"Cannot read file: {file_path}")
        
        # Get file statistics
        try:
            file_stats = path.stat()
        except OSError as e:
            raise PermissionError(f"Cannot access file metadata: {file_path} - {e}")
        
        # Check file size
        file_size = file_stats.st_size
        if file_size > self.max_file_size:
            raise ValueError(f"File too large: {file_size} bytes (max: {self.max_file_size})")
        
        # Check if file is empty
        if file_size == 0:
            raise ValueError(f"File is empty: {file_path}")
        
        # Check file extension if restrictions are set
        if self.supported_extensions:
            file_extension = path.suffix.lower()
            if file_extension not in self.supported_extensions:
                raise ValueError(f"Unsupported file type: {file_extension}")
        
        # Collect comprehensive file metadata
        metadata = self.get_file_metadata(file_path, file_stats)
        
        return {
            'valid': True,
            'file_path': str(path.resolve()),
            'file_name': path.name,
            'file_size': file_size,
            'metadata': metadata
        }
    
    def get_file_metadata(self, file_path: str, file_stats: Optional[os.stat_result] = None) -> Dict[str, any]:
        """
        Collect comprehensive file metadata for forensic documentation.
        
        Args:
            file_path: Path to the file
            file_stats: Pre-computed file statistics (optional)
            
        Returns:
            Dictionary containing detailed file metadata
        """
        path = Path(file_path)
        
        # Get file statistics if not provided
        if file_stats is None:
            try:
                file_stats = path.stat()
            except OSError:
                file_stats = None
        
        metadata = {
            'absolute_path': str(path.resolve()),
            'file_name': path.name,
            'file_extension': path.suffix.lower(),
            'directory': str(path.parent),
            'collection_timestamp': datetime.now().isoformat(),
            'platform': platform.system(),
            'hostname': platform.node()
        }
        
        if file_stats:
            metadata.update({
                'file_size_bytes': file_stats.st_size,
                'file_size_formatted': self.format_file_size(file_stats.st_size),
                'creation_time': datetime.fromtimestamp(file_stats.st_ctime).isoformat(),
                'modification_time': datetime.fromtimestamp(file_stats.st_mtime).isoformat(),
                'access_time': datetime.fromtimestamp(file_stats.st_atime).isoformat(),
                'file_mode': oct(file_stats.st_mode),
                'file_permissions': stat.filemode(file_stats.st_mode),
                'inode': getattr(file_stats, 'st_ino', None),
                'device': getattr(file_stats, 'st_dev', None),
                'links': getattr(file_stats, 'st_nlink', None),
                'uid': getattr(file_stats, 'st_uid', None),
                'gid': getattr(file_stats, 'st_gid', None)
            })
        
        return metadata
    
    def select_single_file(self) -> Optional[str]:
        """
        Open file dialog to select a single file.
        
        Returns:
            Full file path or None if cancelled/error
        """
        try:
            self._ensure_tkinter_root()
            
            file_path = filedialog.askopenfilename(
                title="Select File for Hash Calculation",
                filetypes=[
                    ("All Files", "*.*"),
                    ("Documents", "*.pdf *.doc *.docx *.txt"),
                    ("Images", "*.jpg *.jpeg *.png *.gif *.bmp"),
                    ("Videos", "*.mp4 *.avi *.mov *.wmv *.mkv"),
                    ("Archives", "*.zip *.rar *.7z *.tar *.gz"),
                    ("Executables", "*.exe *.dll *.msi"),
                ]
            )
            
            if file_path:
                # Validate the selected file
                if self.validate_file_access(file_path)[0]:
                    return file_path
                else:
                    return None
            
            return None
            
        except Exception as e:
            print(f"Error in file selection: {e}")
            return None
    
    def select_multiple_files(self) -> List[str]:
        """
        Open file dialog to select multiple files.
        
        Returns:
            List of valid file paths
        """
        try:
            self._ensure_tkinter_root()
            
            file_paths = filedialog.askopenfilenames(
                title="Select Files for Hash Calculation",
                filetypes=[
                    ("All Files", "*.*"),
                    ("Documents", "*.pdf *.doc *.docx *.txt"),
                    ("Images", "*.jpg *.jpeg *.png *.gif *.bmp"),
                    ("Videos", "*.mp4 *.avi *.mov *.wmv *.mkv"),
                    ("Archives", "*.zip *.rar *.7z *.tar *.gz"),
                    ("Executables", "*.exe *.dll *.msi"),
                ]
            )
            
            if file_paths:
                # Validate each selected file
                valid_files = []
                for file_path in file_paths:
                    is_valid, error_msg = self.validate_file_access(file_path)
                    if is_valid:
                        valid_files.append(file_path)
                    else:
                        print(f"Skipping invalid file {file_path}: {error_msg}")
                
                return valid_files
            
            return []
            
        except Exception as e:
            print(f"Error in multiple file selection: {e}")
            return []
    
    def get_file_info(self, filepath: str) -> Dict[str, any]:
        """
        Get comprehensive file information for display.
        
        Args:
            filepath: Path to the file
            
        Returns:
            Dictionary with file information
        """
        try:
            path = Path(filepath)
            
            if not path.exists():
                return {
                    'file_name': path.name,
                    'full_path': str(path),
                    'file_size_bytes': 0,
                    'file_size_formatted': '0 B',
                    'creation_date': 'Unknown',
                    'modification_date': 'Unknown',
                    'file_type': 'File not found',
                    'extension': path.suffix.lower(),
                    'accessible': False,
                    'error': 'File not found'
                }
            
            # Get file statistics
            try:
                file_stats = path.stat()
            except OSError as e:
                return {
                    'file_name': path.name,
                    'full_path': str(path),
                    'file_size_bytes': 0,
                    'file_size_formatted': '0 B',
                    'creation_date': 'Unknown',
                    'modification_date': 'Unknown',
                    'file_type': 'Access denied',
                    'extension': path.suffix.lower(),
                    'accessible': False,
                    'error': f'Cannot access file: {e}'
                }
            
            # Format dates
            try:
                creation_date = datetime.fromtimestamp(file_stats.st_ctime).strftime('%Y-%m-%d %H:%M:%S')
                modification_date = datetime.fromtimestamp(file_stats.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
            except (OSError, ValueError):
                creation_date = 'Unknown'
                modification_date = 'Unknown'
            
            # Get file type description
            file_type = self.get_file_type_description(filepath)
            
            # Check if file is accessible
            is_accessible, access_error = self.validate_file_access(filepath)
            
            return {
                'file_name': path.name,
                'full_path': str(path.resolve()),
                'file_size_bytes': file_stats.st_size,
                'file_size_formatted': self.format_file_size(file_stats.st_size),
                'creation_date': creation_date,
                'modification_date': modification_date,
                'file_type': file_type,
                'extension': path.suffix.lower(),
                'accessible': is_accessible,
                'error': access_error if not is_accessible else None,
                'permissions': stat.filemode(file_stats.st_mode),
                'is_hidden': self.is_hidden_file(filepath)
            }
            
        except Exception as e:
            return {
                'file_name': Path(filepath).name,
                'full_path': filepath,
                'file_size_bytes': 0,
                'file_size_formatted': '0 B',
                'creation_date': 'Unknown',
                'modification_date': 'Unknown',
                'file_type': 'Error',
                'extension': Path(filepath).suffix.lower(),
                'accessible': False,
                'error': f'Unexpected error: {e}'
            }
    
    def validate_file_access(self, filepath: str) -> Tuple[bool, Optional[str]]:
        """
        Validate file access and readability.
        
        Args:
            filepath: Path to the file to validate
            
        Returns:
            Tuple of (is_valid, error_message)
        """
        try:
            path = Path(filepath)
            
            # Check if file exists
            if not path.exists():
                return False, "File does not exist"
            
            # Check if it's actually a file (not a directory)
            if not path.is_file():
                return False, "Path is not a file"
            
            # Check read permissions
            if not os.access(filepath, os.R_OK):
                return False, "File is not readable (permission denied)"
            
            # Try to open the file briefly to check if it's locked
            try:
                with open(filepath, 'rb') as f:
                    # Try to read just one byte to test access
                    f.read(1)
            except PermissionError:
                return False, "File is locked or in use by another process"
            except IOError as e:
                return False, f"I/O error accessing file: {e}"
            except Exception as e:
                return False, f"Cannot access file: {e}"
            
            # Check file size (if size limits are set)
            try:
                file_size = path.stat().st_size
                if file_size > self.max_file_size:
                    return False, f"File too large ({self.format_file_size(file_size)}, max: {self.format_file_size(self.max_file_size)})"
                
                if file_size == 0:
                    return False, "File is empty"
                    
            except OSError as e:
                return False, f"Cannot get file size: {e}"
            
            # Check file extension if restrictions are set
            if self.supported_extensions:
                file_extension = path.suffix.lower()
                if file_extension not in self.supported_extensions:
                    return False, f"Unsupported file type: {file_extension}"
            
            return True, None
            
        except Exception as e:
            return False, f"Validation error: {e}"
    
    def get_files_from_directory(self, directory_path: str, recursive: bool = False, 
                                pattern: str = "*") -> List[str]:
        """
        Get all files from a directory for batch processing.
        
        Args:
            directory_path: Path to the directory
            recursive: Whether to search subdirectories
            pattern: File pattern to match (glob style)
            
        Returns:
            List of file paths
            
        Raises:
            NotADirectoryError: If the path is not a directory
            PermissionError: If the directory cannot be accessed
        """
        directory = Path(directory_path)
        
        # Validate directory
        if not directory.exists():
            raise FileNotFoundError(f"Directory not found: {directory_path}")
        
        if not directory.is_dir():
            raise NotADirectoryError(f"Path is not a directory: {directory_path}")
        
        if not os.access(directory_path, os.R_OK):
            raise PermissionError(f"Cannot access directory: {directory_path}")
        
        # Collect files
        files = []
        
        try:
            if recursive:
                # Use rglob for recursive search
                for file_path in directory.rglob(pattern):
                    if file_path.is_file():
                        files.append(str(file_path))
            else:
                # Use glob for single-level search
                for file_path in directory.glob(pattern):
                    if file_path.is_file():
                        files.append(str(file_path))
                        
        except PermissionError as e:
            raise PermissionError(f"Error accessing files in directory: {e}")
        
        # Sort files for consistent ordering
        files.sort()
        
        return files
    
    def validate_files_batch(self, file_paths: List[str]) -> Dict[str, any]:
        """
        Validate multiple files for batch processing.
        
        Args:
            file_paths: List of file paths to validate
            
        Returns:
            Dictionary containing validation results for all files
        """
        results = {
            'valid_files': [],
            'invalid_files': [],
            'total_size': 0,
            'total_count': len(file_paths),
            'validation_timestamp': datetime.now().isoformat()
        }
        
        for file_path in file_paths:
            try:
                validation_result = self.validate_file(file_path)
                results['valid_files'].append(validation_result)
                results['total_size'] += validation_result['file_size']
                
            except (FileNotFoundError, PermissionError, ValueError) as e:
                invalid_entry = {
                    'file_path': file_path,
                    'error': str(e),
                    'error_type': type(e).__name__
                }
                results['invalid_files'].append(invalid_entry)
        
        results['valid_count'] = len(results['valid_files'])
        results['invalid_count'] = len(results['invalid_files'])
        results['total_size_formatted'] = self.format_file_size(results['total_size'])
        
        return results
    
    def check_file_access(self, file_path: str) -> Dict[str, bool]:
        """
        Check various access permissions for a file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Dictionary of access permissions
        """
        path = Path(file_path)
        
        return {
            'exists': path.exists(),
            'is_file': path.is_file(),
            'readable': os.access(file_path, os.R_OK) if path.exists() else False,
            'writable': os.access(file_path, os.W_OK) if path.exists() else False,
            'executable': os.access(file_path, os.X_OK) if path.exists() else False
        }
    
    def get_file_hash_info(self, file_path: str) -> Dict[str, any]:
        """
        Get file information specifically formatted for hash operations.
        
        Args:
            file_path: Path to the file
            
        Returns:
            Dictionary containing file information for hash operations
        """
        try:
            validation_result = self.validate_file(file_path)
            
            return {
                'file_path': validation_result['file_path'],
                'file_name': validation_result['file_name'],
                'file_size': validation_result['file_size'],
                'file_size_formatted': self.format_file_size(validation_result['file_size']),
                'accessible': True,
                'error': None,
                'metadata': validation_result['metadata']
            }
            
        except Exception as e:
            return {
                'file_path': file_path,
                'file_name': Path(file_path).name,
                'file_size': 0,
                'file_size_formatted': '0 B',
                'accessible': False,
                'error': str(e),
                'metadata': {}
            }
    
    def set_file_extensions(self, extensions: List[str]):
        """
        Set allowed file extensions for validation.
        
        Args:
            extensions: List of file extensions (with or without dots)
        """
        # Normalize extensions (ensure they start with a dot)
        normalized_extensions = set()
        for ext in extensions:
            if not ext.startswith('.'):
                ext = '.' + ext
            normalized_extensions.add(ext.lower())
        
        self.supported_extensions = normalized_extensions
    
    def clear_file_extensions(self):
        """Clear file extension restrictions (allow all files)."""
        self.supported_extensions.clear()
    
    def set_max_file_size(self, size_bytes: int):
        """
        Set maximum file size for validation.
        
        Args:
            size_bytes: Maximum file size in bytes
        """
        if size_bytes <= 0:
            raise ValueError("Maximum file size must be positive")
        
        self.max_file_size = size_bytes
    
    @staticmethod
    def format_file_size(size_bytes: int) -> str:
        """
        Format file size in human-readable format.
        
        Args:
            size_bytes: Size in bytes
            
        Returns:
            Formatted size string
        """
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
    def is_hidden_file(file_path: str) -> bool:
        """
        Check if a file is hidden (starts with dot on Unix-like systems).
        
        Args:
            file_path: Path to the file
            
        Returns:
            True if the file is hidden
        """
        return Path(file_path).name.startswith('.')
    
    @staticmethod
    def get_file_type_description(file_path: str) -> str:
        """
        Get a human-readable description of the file type.
        
        Args:
            file_path: Path to the file
            
        Returns:
            File type description
        """
        extension = Path(file_path).suffix.lower()
        
        type_descriptions = {
            '.txt': 'Text Document',
            '.pdf': 'PDF Document',
            '.doc': 'Word Document',
            '.docx': 'Word Document',
            '.xls': 'Excel Spreadsheet',
            '.xlsx': 'Excel Spreadsheet',
            '.jpg': 'JPEG Image',
            '.jpeg': 'JPEG Image',
            '.png': 'PNG Image',
            '.gif': 'GIF Image',
            '.mp4': 'MP4 Video',
            '.avi': 'AVI Video',
            '.zip': 'ZIP Archive',
            '.rar': 'RAR Archive',
            '.exe': 'Executable File',
            '.dll': 'Dynamic Link Library',
            '.log': 'Log File',
            '.csv': 'CSV Data File',
            '.json': 'JSON Data File',
            '.xml': 'XML Data File'
        }
        
        return type_descriptions.get(extension, f'{extension.upper()} File' if extension else 'Unknown File Type') 