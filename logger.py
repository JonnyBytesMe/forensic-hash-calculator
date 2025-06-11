#!/usr/bin/env python3
"""
Forensic Logger
Comprehensive logging system for digital forensics applications.

This module provides professional logging capabilities including audit trails,
error tracking, performance monitoring, and compliance documentation for
forensic hash calculation operations.

Author: Forensic Hash Calculator Team
Version: 1.0.0
License: MIT
"""

import logging
import logging.handlers
import os
import sys
import time
import threading
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, Dict, Any, List
import json
import traceback
import psutil


class ForensicLogger:
    """
    Professional logging system for forensic operations.
    
    Provides comprehensive logging with audit trails, performance metrics,
    and compliance documentation suitable for forensic investigations.
    """
    
    def __init__(self, name: str = "ForensicHashCalculator", log_dir: Optional[str] = None):
        """
        Initialize the forensic logger.
        
        Args:
            name: Logger name
            log_dir: Custom log directory (uses default if None)
        """
        self.name = name
        self.log_dir = self._get_log_directory(log_dir)
        self.logger = None
        self.audit_logger = None
        self.performance_logger = None
        
        # Performance tracking
        self.operation_start_times = {}
        self.performance_metrics = []
        
        # Thread safety
        self.lock = threading.Lock()
        
        # Setup loggers
        self._setup_loggers()
        
    def _get_log_directory(self, custom_dir: Optional[str] = None) -> Path:
        """Get the appropriate log directory."""
        if custom_dir:
            log_dir = Path(custom_dir)
        else:
            if sys.platform == "win32":
                # Windows: Use AppData/Local
                appdata = os.environ.get('LOCALAPPDATA', os.path.expanduser('~'))
                log_dir = Path(appdata) / "ForensicHashCalculator" / "logs"
            elif sys.platform == "darwin":
                # macOS: Use ~/Library/Logs
                log_dir = Path.home() / "Library" / "Logs" / "ForensicHashCalculator"
            else:
                # Linux: Use ~/.local/share
                share_home = os.environ.get('XDG_DATA_HOME', Path.home() / ".local" / "share")
                log_dir = Path(share_home) / "ForensicHashCalculator" / "logs"
        
        # Create directory if it doesn't exist
        log_dir.mkdir(parents=True, exist_ok=True)
        return log_dir
    
    def _setup_loggers(self):
        """Setup the logging infrastructure."""
        # Main application logger
        self.logger = logging.getLogger(f"{self.name}.main")
        self.logger.setLevel(logging.DEBUG)
        
        # Audit trail logger
        self.audit_logger = logging.getLogger(f"{self.name}.audit")
        self.audit_logger.setLevel(logging.INFO)
        
        # Performance logger
        self.performance_logger = logging.getLogger(f"{self.name}.performance")
        self.performance_logger.setLevel(logging.INFO)
        
        # Clear existing handlers
        for logger in [self.logger, self.audit_logger, self.performance_logger]:
            logger.handlers.clear()
            logger.propagate = False
        
        # Setup handlers
        self._setup_main_handler()
        self._setup_audit_handler()
        self._setup_performance_handler()
        self._setup_console_handler()
    
    def _setup_main_handler(self):
        """Setup main application log handler."""
        log_file = self.log_dir / f"{self.name}.log"
        
        # Rotating file handler (10MB max, keep 5 files)
        handler = logging.handlers.RotatingFileHandler(
            log_file, maxBytes=10*1024*1024, backupCount=5, encoding='utf-8'
        )
        
        formatter = logging.Formatter(
            '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
        )
        handler.setFormatter(formatter)
        self.logger.addHandler(handler)
    
    def _setup_audit_handler(self):
        """Setup audit trail handler."""
        audit_file = self.log_dir / f"{self.name}_audit.log"
        
        # Time-based rotating handler (daily rotation, keep 30 days)
        handler = logging.handlers.TimedRotatingFileHandler(
            audit_file, when='midnight', interval=1, backupCount=30, encoding='utf-8'
        )
        
        # Custom audit formatter
        formatter = AuditFormatter()
        handler.setFormatter(formatter)
        self.audit_logger.addHandler(handler)
    
    def _setup_performance_handler(self):
        """Setup performance metrics handler."""
        perf_file = self.log_dir / f"{self.name}_performance.log"
        
        handler = logging.handlers.RotatingFileHandler(
            perf_file, maxBytes=5*1024*1024, backupCount=3, encoding='utf-8'
        )
        
        formatter = logging.Formatter(
            '%(asctime)s - PERF - %(message)s'
        )
        handler.setFormatter(formatter)
        self.performance_logger.addHandler(handler)
    
    def _setup_console_handler(self):
        """Setup console handler for development."""
        if os.environ.get('FORENSIC_DEBUG'):
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setLevel(logging.DEBUG)
            
            formatter = logging.Formatter(
                '%(asctime)s - %(levelname)s - %(message)s'
            )
            console_handler.setFormatter(formatter)
            self.logger.addHandler(console_handler)
    
    def set_level(self, level: str):
        """Set the logging level."""
        level_map = {
            'DEBUG': logging.DEBUG,
            'INFO': logging.INFO,
            'WARNING': logging.WARNING,
            'ERROR': logging.ERROR,
            'CRITICAL': logging.CRITICAL
        }
        
        if level.upper() in level_map:
            self.logger.setLevel(level_map[level.upper()])
    
    def debug(self, message: str, **kwargs):
        """Log debug message."""
        self._log_with_context(logging.DEBUG, message, **kwargs)
    
    def info(self, message: str, **kwargs):
        """Log info message."""
        self._log_with_context(logging.INFO, message, **kwargs)
    
    def warning(self, message: str, **kwargs):
        """Log warning message."""
        self._log_with_context(logging.WARNING, message, **kwargs)
    
    def error(self, message: str, exception: Optional[Exception] = None, **kwargs):
        """Log error message with optional exception details."""
        if exception:
            message += f" - Exception: {str(exception)}"
            kwargs['exception_type'] = type(exception).__name__
            kwargs['traceback'] = traceback.format_exc()
        
        self._log_with_context(logging.ERROR, message, **kwargs)
    
    def critical(self, message: str, exception: Optional[Exception] = None, **kwargs):
        """Log critical message."""
        if exception:
            message += f" - Critical Exception: {str(exception)}"
            kwargs['exception_type'] = type(exception).__name__
            kwargs['traceback'] = traceback.format_exc()
        
        self._log_with_context(logging.CRITICAL, message, **kwargs)
    
    def _log_with_context(self, level: int, message: str, **kwargs):
        """Log message with additional context."""
        with self.lock:
            # Add system context
            context = {
                'thread_id': threading.get_ident(),
                'process_id': os.getpid(),
                'memory_usage': self._get_memory_usage(),
                **kwargs
            }
            
            # Format message with context
            if context:
                context_str = " | ".join([f"{k}={v}" for k, v in context.items() if v is not None])
                full_message = f"{message} | {context_str}"
            else:
                full_message = message
            
            self.logger.log(level, full_message)
    
    def audit(self, action: str, details: Dict[str, Any], result: str = "SUCCESS"):
        """
        Log audit trail entry.
        
        Args:
            action: Action performed
            details: Action details
            result: Action result (SUCCESS, FAILURE, etc.)
        """
        audit_entry = {
            'timestamp': datetime.now().isoformat(),
            'action': action,
            'result': result,
            'details': details,
            'system_info': {
                'process_id': os.getpid(),
                'thread_id': threading.get_ident(),
                'memory_usage': self._get_memory_usage()
            }
        }
        
        self.audit_logger.info(json.dumps(audit_entry, default=str))
    
    def start_operation(self, operation_id: str, operation_type: str, details: Dict[str, Any] = None):
        """
        Start tracking a forensic operation.
        
        Args:
            operation_id: Unique operation identifier
            operation_type: Type of operation
            details: Additional operation details
        """
        with self.lock:
            start_time = time.time()
            self.operation_start_times[operation_id] = start_time
            
            self.audit(
                action=f"START_{operation_type}",
                details={
                    'operation_id': operation_id,
                    'start_time': datetime.fromtimestamp(start_time).isoformat(),
                    **(details or {})
                }
            )
            
            self.info(f"Started operation: {operation_type}", operation_id=operation_id)
    
    def end_operation(self, operation_id: str, operation_type: str, result: str = "SUCCESS", 
                     details: Dict[str, Any] = None):
        """
        End tracking a forensic operation.
        
        Args:
            operation_id: Unique operation identifier
            operation_type: Type of operation
            result: Operation result
            details: Additional operation details
        """
        with self.lock:
            end_time = time.time()
            start_time = self.operation_start_times.pop(operation_id, end_time)
            duration = end_time - start_time
            
            # Log performance metrics
            perf_data = {
                'operation_id': operation_id,
                'operation_type': operation_type,
                'duration_seconds': duration,
                'start_time': datetime.fromtimestamp(start_time).isoformat(),
                'end_time': datetime.fromtimestamp(end_time).isoformat(),
                'result': result,
                'memory_usage': self._get_memory_usage(),
                **(details or {})
            }
            
            self.performance_metrics.append(perf_data)
            self.performance_logger.info(json.dumps(perf_data, default=str))
            
            # Audit log
            self.audit(
                action=f"END_{operation_type}",
                details=perf_data,
                result=result
            )
            
            self.info(f"Completed operation: {operation_type} in {duration:.2f}s", 
                     operation_id=operation_id, duration=duration, result=result)
    
    def log_file_operation(self, operation: str, file_path: str, file_size: int = None, 
                          hashes: Dict[str, str] = None, result: str = "SUCCESS", 
                          error: str = None):
        """
        Log file operation for audit trail.
        
        Args:
            operation: Operation type (hash_calculation, verification, etc.)
            file_path: Path to the file
            file_size: File size in bytes
            hashes: Calculated hashes
            result: Operation result
            error: Error message if failed
        """
        details = {
            'file_path': str(file_path),
            'file_size': file_size,
            'hashes': hashes,
            'error': error
        }
        
        self.audit(
            action=f"FILE_{operation.upper()}",
            details={k: v for k, v in details.items() if v is not None},
            result=result
        )
    
    def log_hash_verification(self, file_path: str, algorithm: str, expected_hash: str, 
                            calculated_hash: str, matches: bool, verification_details: Dict[str, Any] = None):
        """
        Log hash verification details with enhanced forensic context.
        
        Args:
            file_path: Path to the verified file
            algorithm: Hash algorithm used
            expected_hash: Expected hash value
            calculated_hash: Calculated hash value
            matches: Whether hashes match
            verification_details: Additional verification metadata
        """
        details = {
            'file_path': file_path,
            'file_name': os.path.basename(file_path),
            'file_size': os.path.getsize(file_path),
            'algorithm': algorithm,
            'expected_hash': expected_hash,
            'calculated_hash': calculated_hash,
            'verification_result': 'MATCH' if matches else 'MISMATCH',
            'verification_time': datetime.now().isoformat(),
            'system_info': self._get_system_info()
        }
        
        if verification_details:
            details.update(verification_details)
        
        # Log to audit trail
        self.audit_logger.info(
            f"Hash Verification - {details['verification_result']}",
            extra={'details': details}
        )
        
        # Log to main logger
        if matches:
            self.info(f"Hash verification successful for {file_path}")
        else:
            self.warning(
                f"Hash verification failed for {file_path}",
                verification_details=details
            )
    
    def log_report_generation(self, report_type: str, file_path: str, file_count: int, 
                            case_info: Dict[str, Any] = None):
        """
        Log report generation operation.
        
        Args:
            report_type: Type of report generated
            file_path: Path where report was saved
            file_count: Number of files in report
            case_info: Case information included
        """
        self.audit(
            action="REPORT_GENERATION",
            details={
                'report_type': report_type,
                'output_file': str(file_path),
                'file_count': file_count,
                'case_info': case_info
            }
        )
    
    def log_system_info(self):
        """Log system information for forensic context."""
        try:
            system_info = {
                'platform': sys.platform,
                'python_version': sys.version,
                'cpu_count': os.cpu_count(),
                'memory_total': psutil.virtual_memory().total if psutil else 'Unknown',
                'disk_usage': dict(psutil.disk_usage('/')) if psutil else 'Unknown',
                'hostname': os.uname().nodename if hasattr(os, 'uname') else 'Unknown',
                'user': os.environ.get('USER', os.environ.get('USERNAME', 'Unknown'))
            }
            
            self.audit(
                action="SYSTEM_INFO",
                details=system_info
            )
            
        except Exception as e:
            self.error("Failed to log system information", exception=e)
    
    def log_error_with_context(self, error: Exception, context: Dict[str, Any] = None):
        """
        Log error with comprehensive context.
        
        Args:
            error: Exception that occurred
            context: Additional context information
        """
        error_details = {
            'error_type': type(error).__name__,
            'error_message': str(error),
            'traceback': traceback.format_exc(),
            'context': context or {}
        }
        
        self.audit(
            action="ERROR_OCCURRED",
            details=error_details,
            result="ERROR"
        )
        
        self.error(f"Error in operation: {str(error)}", exception=error, **error_details)
    
    def get_performance_summary(self, operation_type: str = None, 
                              hours: int = 24) -> Dict[str, Any]:
        """
        Get performance summary for operations.
        
        Args:
            operation_type: Filter by operation type
            hours: Look back hours
            
        Returns:
            Performance summary dictionary
        """
        cutoff_time = datetime.now() - timedelta(hours=hours)
        
        # Filter metrics
        filtered_metrics = []
        for metric in self.performance_metrics:
            metric_time = datetime.fromisoformat(metric['start_time'])
            if metric_time >= cutoff_time:
                if not operation_type or metric['operation_type'] == operation_type:
                    filtered_metrics.append(metric)
        
        if not filtered_metrics:
            return {'message': 'No operations found in time range'}
        
        # Calculate summary
        durations = [m['duration_seconds'] for m in filtered_metrics]
        
        summary = {
            'operation_count': len(filtered_metrics),
            'avg_duration': sum(durations) / len(durations),
            'min_duration': min(durations),
            'max_duration': max(durations),
            'total_duration': sum(durations),
            'success_rate': len([m for m in filtered_metrics if m['result'] == 'SUCCESS']) / len(filtered_metrics),
            'time_range_hours': hours
        }
        
        return summary
    
    def cleanup_old_logs(self, days: int = 30):
        """
        Clean up old log files.
        
        Args:
            days: Number of days to keep
        """
        try:
            cutoff_date = datetime.now() - timedelta(days=days)
            
            for log_file in self.log_dir.glob("*.log*"):
                try:
                    file_time = datetime.fromtimestamp(log_file.stat().st_mtime)
                    if file_time < cutoff_date:
                        log_file.unlink()
                        self.info(f"Cleaned up old log file: {log_file.name}")
                except Exception as e:
                    self.warning(f"Failed to clean up log file {log_file.name}: {e}")
                    
        except Exception as e:
            self.error("Failed to cleanup old logs", exception=e)
    
    def _get_memory_usage(self) -> Optional[str]:
        """Get current memory usage."""
        try:
            if psutil:
                process = psutil.Process()
                memory_info = process.memory_info()
                return f"{memory_info.rss / (1024*1024):.1f}MB"
            return None
        except Exception:
            return None
    
    def export_audit_log(self, file_path: str, start_date: datetime = None, 
                        end_date: datetime = None) -> bool:
        """
        Export audit log for a specific time range.
        
        Args:
            file_path: Output file path
            start_date: Start date for export
            end_date: End date for export
            
        Returns:
            True if export successful, False otherwise
        """
        try:
            audit_file = self.log_dir / f"{self.name}_audit.log"
            
            if not audit_file.exists():
                return False
            
            with open(audit_file, 'r', encoding='utf-8') as infile:
                with open(file_path, 'w', encoding='utf-8') as outfile:
                    for line in infile:
                        try:
                            # Parse audit entry
                            entry = json.loads(line.strip())
                            entry_time = datetime.fromisoformat(entry['timestamp'])
                            
                            # Check date range
                            if start_date and entry_time < start_date:
                                continue
                            if end_date and entry_time > end_date:
                                continue
                            
                            outfile.write(line)
                            
                        except (json.JSONDecodeError, KeyError):
                            # Skip malformed entries
                            continue
            
            return True
            
        except Exception as e:
            self.error("Failed to export audit log", exception=e)
            return False
    
    def _get_system_info(self) -> Dict[str, Any]:
        """Get detailed system information for forensic context."""
        try:
            return {
                'timestamp': datetime.now().isoformat(),
                'platform': sys.platform,
                'python_version': sys.version,
                'hostname': os.uname().nodename if hasattr(os, 'uname') else os.environ.get('COMPUTERNAME', ''),
                'username': os.getlogin(),
                'memory_usage': self._get_memory_usage(),
                'cpu_usage': psutil.cpu_percent(),
                'disk_usage': {
                    'total': psutil.disk_usage('/').total,
                    'used': psutil.disk_usage('/').used,
                    'free': psutil.disk_usage('/').free
                }
            }
        except Exception as e:
            self.warning(f"Error getting system info: {e}")
            return {'error': str(e)}
    
    def log_batch_operation(self, operation_type: str, file_count: int, 
                          success_count: int, error_count: int,
                          total_size: int, duration: float,
                          errors: List[Dict[str, Any]] = None):
        """
        Log batch operation details with performance metrics.
        
        Args:
            operation_type: Type of batch operation
            file_count: Total number of files
            success_count: Number of successful operations
            error_count: Number of failed operations
            total_size: Total size of processed files
            duration: Operation duration in seconds
            errors: List of error details
        """
        details = {
            'operation_type': operation_type,
            'file_count': file_count,
            'success_count': success_count,
            'error_count': error_count,
            'total_size': total_size,
            'duration': duration,
            'average_speed': total_size / duration if duration > 0 else 0,
            'timestamp': datetime.now().isoformat(),
            'system_info': self._get_system_info()
        }
        
        if errors:
            details['errors'] = errors
        
        # Log to audit trail
        self.audit_logger.info(
            f"Batch Operation - {operation_type}",
            extra={'details': details}
        )
        
        # Log to performance logger
        self.performance_logger.info(
            f"Batch Performance - {operation_type}",
            extra={'metrics': details}
        )
        
        # Log to main logger
        self.info(
            f"Batch operation completed: {success_count}/{file_count} successful",
            batch_details=details
        )


class AuditFormatter(logging.Formatter):
    """Custom formatter for audit log entries."""
    
    def format(self, record):
        """Format audit log record."""
        try:
            # Parse JSON message
            audit_data = json.loads(record.getMessage())
            
            # Format as structured audit entry
            timestamp = audit_data.get('timestamp', 'Unknown')
            action = audit_data.get('action', 'Unknown')
            result = audit_data.get('result', 'Unknown')
            
            return f"[{timestamp}] {action} | {result} | {record.getMessage()}"
            
        except (json.JSONDecodeError, KeyError):
            # Fall back to standard formatting
            return super().format(record)


# Global logger instance
_logger_instance = None


def get_logger(name: str = "ForensicHashCalculator") -> ForensicLogger:
    """Get the global logger instance."""
    global _logger_instance
    if _logger_instance is None:
        _logger_instance = ForensicLogger(name)
    return _logger_instance


def setup_logging(settings: Dict[str, Any] = None):
    """
    Setup logging based on settings.
    
    Args:
        settings: Settings dictionary
    """
    logger = get_logger()
    
    if settings:
        # Apply settings
        if 'log_level' in settings:
            logger.set_level(settings['log_level'])
        
        # Log initial system info
        logger.log_system_info()
        
        logger.info("Logging system initialized", settings=settings) 