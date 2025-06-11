#!/usr/bin/env python3
"""
Forensic Report Generator
Professional report generation for digital forensics hash calculations.

This module provides comprehensive report generation capabilities for forensic
hash calculation results, supporting multiple output formats suitable for
legal and investigative documentation.

Author: Forensic Hash Calculator Team
Version: 1.0.0
License: MIT
"""

import json
import csv
import html
import platform
import sys
import os
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from pathlib import Path
import uuid
import psutil
import time


class ReportGenerator:
    """
    Professional forensic report generator for hash calculation results.
    
    This class provides comprehensive report generation capabilities with
    multiple output formats suitable for forensic documentation and legal
    proceedings.
    """
    
    def __init__(self):
        """Initialize the report generator with system information."""
        self.software_version = "1.0.0"
        self.software_name = "Forensic File Hash Calculator"
        self.build_info = "Professional Edition"
        
        # Collect system information for forensic metadata
        self.system_info = {
            'operating_system': platform.system(),
            'os_version': platform.version(),
            'os_release': platform.release(),
            'python_version': sys.version,
            'platform': platform.platform(),
            'processor': platform.processor(),
            'hostname': platform.node()
        }
        
    def generate_hash_report(self, file_data_list: List[Dict], output_format: str = 'txt',
                           case_info: Optional[Dict] = None, operator_info: Optional[Dict] = None) -> str:
        """
        Generate a comprehensive forensic hash report in the specified format.
        
        Args:
            file_data_list: List of dictionaries containing file hash data
            output_format: Output format ('txt', 'csv', 'html', 'json')
            case_info: Optional case information dictionary
            operator_info: Optional operator information dictionary
            
        Returns:
            str: Generated report content
            
        Raises:
            ValueError: If output_format is not supported
        """
        # Validate output format
        supported_formats = ['txt', 'csv', 'html', 'json']
        if output_format.lower() not in supported_formats:
            raise ValueError(f"Unsupported format: {output_format}. Supported formats: {supported_formats}")
        
        # Prepare comprehensive report data
        report_data = self._prepare_report_data(file_data_list, case_info, operator_info)
        
        # Generate report based on format
        format_method_map = {
            'txt': self.create_txt_report,
            'csv': self.create_csv_report,
            'html': self.create_html_report,
            'json': self.create_json_report
        }
        
        return format_method_map[output_format.lower()](report_data)
    
    def _prepare_report_data(self, file_data_list: List[Dict], 
                           case_info: Optional[Dict] = None, 
                           operator_info: Optional[Dict] = None) -> Dict[str, Any]:
        """
        Prepare comprehensive report data with forensic metadata.
        
        Args:
            file_data_list: List of file hash data
            case_info: Optional case information
            operator_info: Optional operator information
            
        Returns:
            Dict containing all report data
        """
        # Generate unique report ID
        report_id = str(uuid.uuid4())
        generation_time = datetime.now()
        
        # Calculate summary statistics
        total_files = len(file_data_list)
        total_size = sum(file_data.get('file_size', 0) for file_data in file_data_list)
        successful_files = len([f for f in file_data_list if f.get('status') == 'completed'])
        failed_files = total_files - successful_files
        
        # Calculate hash statistics
        hash_stats = self._calculate_hash_statistics(file_data_list)
        
        # Format total size
        total_size_formatted = self._format_file_size(total_size)
        
        # Prepare case information
        case_info = case_info or {}
        operator_info = operator_info or {}
        
        # Get system integrity information
        system_integrity = self._get_system_integrity_info()
        
        return {
            'report_metadata': {
                'report_id': report_id,
                'generation_time': generation_time,
                'generation_time_iso': generation_time.isoformat(),
                'generation_time_formatted': generation_time.strftime('%Y-%m-%d %H:%M:%S UTC'),
                'software_name': self.software_name,
                'software_version': self.software_version,
                'build_info': self.build_info,
                'system_info': self.system_info.copy(),
                'system_integrity': system_integrity
            },
            'case_info': {
                'case_number': case_info.get('case_number', ''),
                'case_name': case_info.get('case_name', ''),
                'investigator': case_info.get('investigator', ''),
                'organization': case_info.get('organization', ''),
                'evidence_item': case_info.get('evidence_item', ''),
                'evidence_type': case_info.get('evidence_type', ''),
                'evidence_notes': case_info.get('evidence_notes', ''),
                'chain_of_custody': case_info.get('chain_of_custody', []),
                'notes': case_info.get('notes', '')
            },
            'operator_info': {
                'operator_name': operator_info.get('name', ''),
                'operator_id': operator_info.get('id', ''),
                'department': operator_info.get('department', ''),
                'certification': operator_info.get('certification', ''),
                'contact_info': operator_info.get('contact_info', ''),
                'supervisor': operator_info.get('supervisor', '')
            },
            'file_data': file_data_list,
            'summary_statistics': {
                'total_files': total_files,
                'successful_files': successful_files,
                'failed_files': failed_files,
                'total_size_bytes': total_size,
                'total_size_formatted': total_size_formatted,
                'processing_time': self._calculate_processing_time(file_data_list),
                'hash_statistics': hash_stats
            },
            'disclaimers': {
                'evidential_validation': (
                    "IMPORTANT DISCLAIMER: This tool provides preliminary hash analysis for "
                    "documentation assistance only. Results must be independently verified by "
                    "other means if to be used evidentially. This is not a replacement for "
                    "established forensic workflows and verification procedures. Users are "
                    "responsible for validation in their specific legal jurisdiction."
                ),
                'software_limitation': (
                    "This software is provided as-is without warranty. Results should be "
                    "validated through independent means and proper forensic procedures."
                ),
                'chain_of_custody': (
                    "Ensure proper chain of custody documentation is maintained for all "
                    "evidence items processed with this tool."
                ),
                'system_integrity': (
                    "System integrity information is provided for reference only. "
                    "Users should verify system state through independent means."
                )
            }
        }
    
    def _calculate_hash_statistics(self, file_data_list: List[Dict]) -> Dict[str, Any]:
        """Calculate detailed hash statistics for the report."""
        stats = {
            'algorithms_used': set(),
            'hash_distribution': {},
            'file_types': {},
            'size_distribution': {
                'small': 0,    # < 1MB
                'medium': 0,   # 1MB - 100MB
                'large': 0,    # 100MB - 1GB
                'xlarge': 0    # > 1GB
            }
        }
        
        for file_data in file_data_list:
            if file_data.get('status') != 'completed':
                continue
                
            # Track algorithms used
            if 'hashes' in file_data:
                stats['algorithms_used'].update(file_data['hashes'].keys())
            
            # Track file types
            file_ext = os.path.splitext(file_data.get('file_name', ''))[1].lower()
            stats['file_types'][file_ext] = stats['file_types'].get(file_ext, 0) + 1
            
            # Track size distribution
            size = file_data.get('file_size', 0)
            if size < 1024 * 1024:  # < 1MB
                stats['size_distribution']['small'] += 1
            elif size < 100 * 1024 * 1024:  # < 100MB
                stats['size_distribution']['medium'] += 1
            elif size < 1024 * 1024 * 1024:  # < 1GB
                stats['size_distribution']['large'] += 1
            else:
                stats['size_distribution']['xlarge'] += 1
        
        # Convert sets to lists for JSON serialization
        stats['algorithms_used'] = list(stats['algorithms_used'])
        
        return stats
    
    def _get_system_integrity_info(self) -> Dict[str, Any]:
        """Get system integrity information for forensic context."""
        try:
            return {
                'timestamp': datetime.now().isoformat(),
                'system_uptime': self._get_system_uptime(),
                'memory_status': self._get_memory_status(),
                'disk_status': self._get_disk_status(),
                'network_status': self._get_network_status(),
                'security_status': self._get_security_status()
            }
        except Exception as e:
            return {'error': str(e)}
    
    def _get_system_uptime(self) -> Dict[str, Any]:
        """Get system uptime information."""
        try:
            uptime = psutil.boot_time()
            return {
                'boot_time': datetime.fromtimestamp(uptime).isoformat(),
                'uptime_seconds': time.time() - uptime,
                'uptime_formatted': str(timedelta(seconds=int(time.time() - uptime)))
            }
        except Exception:
            return {'error': 'Unable to get uptime information'}
    
    def _get_memory_status(self) -> Dict[str, Any]:
        """Get memory status information."""
        try:
            mem = psutil.virtual_memory()
            return {
                'total': mem.total,
                'available': mem.available,
                'used': mem.used,
                'percent': mem.percent,
                'swap_total': psutil.swap_memory().total,
                'swap_used': psutil.swap_memory().used
            }
        except Exception:
            return {'error': 'Unable to get memory information'}
    
    def _get_disk_status(self) -> Dict[str, Any]:
        """Get disk status information."""
        try:
            disk = psutil.disk_usage('/')
            return {
                'total': disk.total,
                'used': disk.used,
                'free': disk.free,
                'percent': disk.percent
            }
        except Exception:
            return {'error': 'Unable to get disk information'}
    
    def _get_network_status(self) -> Dict[str, Any]:
        """Get network status information."""
        try:
            net = psutil.net_io_counters()
            return {
                'bytes_sent': net.bytes_sent,
                'bytes_recv': net.bytes_recv,
                'packets_sent': net.packets_sent,
                'packets_recv': net.packets_recv
            }
        except Exception:
            return {'error': 'Unable to get network information'}
    
    def _get_security_status(self) -> Dict[str, Any]:
        """Get basic security status information."""
        try:
            return {
                'user_privileges': os.getuid() == 0 if hasattr(os, 'getuid') else None,
                'process_privileges': self._get_process_privileges(),
                'system_services': self._get_system_services()
            }
        except Exception:
            return {'error': 'Unable to get security information'}
    
    def _get_process_privileges(self) -> Dict[str, Any]:
        """Get process privilege information."""
        try:
            return {
                'elevated': self._is_process_elevated(),
                'integrity_level': self._get_process_integrity_level()
            }
        except Exception:
            return {'error': 'Unable to get process privilege information'}
    
    def _is_process_elevated(self) -> bool:
        """Check if the current process has elevated privileges."""
        try:
            if sys.platform == 'win32':
                import ctypes
                return ctypes.windll.shell32.IsUserAnAdmin() != 0
            else:
                return os.geteuid() == 0
        except Exception:
            return False
    
    def _get_process_integrity_level(self) -> str:
        """Get process integrity level (Windows only)."""
        if sys.platform != 'win32':
            return 'N/A'
        try:
            import ctypes
            from ctypes import wintypes
            
            class TOKEN_MANDATORY_LABEL(ctypes.Structure):
                _fields_ = [
                    ('Label', wintypes.SID_AND_ATTRIBUTES)
                ]
            
            # Get process token
            token = wintypes.HANDLE()
            if not ctypes.windll.advapi32.OpenProcessToken(
                ctypes.windll.kernel32.GetCurrentProcess(),
                0x0008,  # TOKEN_QUERY
                ctypes.byref(token)
            ):
                return 'Unknown'
            
            # Get integrity level
            size = wintypes.DWORD()
            if not ctypes.windll.advapi32.GetTokenInformation(
                token,
                25,  # TokenIntegrityLevel
                None,
                0,
                ctypes.byref(size)
            ):
                return 'Unknown'
            
            buffer = ctypes.create_string_buffer(size.value)
            if not ctypes.windll.advapi32.GetTokenInformation(
                token,
                25,  # TokenIntegrityLevel
                buffer,
                size,
                ctypes.byref(size)
            ):
                return 'Unknown'
            
            # Parse integrity level
            label = ctypes.cast(buffer, ctypes.POINTER(TOKEN_MANDATORY_LABEL)).contents
            sid = label.Label.Sid
            sub_authority = ctypes.windll.advapi32.GetSidSubAuthority(sid, 0)
            
            integrity_levels = {
                0x0000: 'Untrusted',
                0x1000: 'Low',
                0x2000: 'Medium',
                0x3000: 'High',
                0x4000: 'System'
            }
            
            return integrity_levels.get(sub_authority, 'Unknown')
            
        except Exception:
            return 'Unknown'
    
    def _get_system_services(self) -> Dict[str, Any]:
        """Get basic system service information."""
        try:
            if sys.platform == 'win32':
                import win32serviceutil
                import win32service
                
                services = {}
                for service in win32serviceutil.EnumServices(None, None, win32service.SERVICE_WIN32):
                    name, desc, status = service
                    services[name] = {
                        'status': status,
                        'description': desc
                    }
                return services
            else:
                return {'error': 'Service information not available on this platform'}
        except Exception:
            return {'error': 'Unable to get service information'}
    
    def create_txt_report(self, data: Dict[str, Any]) -> str:
        """
        Create a professional formatted text report.
        
        Args:
            data: Comprehensive report data dictionary
            
        Returns:
            str: Formatted text report
        """
        lines = []
        metadata = data['report_metadata']
        case_info = data['case_info']
        operator_info = data['operator_info']
        file_data = data['file_data']
        summary = data['summary_statistics']
        disclaimers = data['disclaimers']
        
        # Report Header
        lines.extend([
            "=" * 80,
            f"{metadata['software_name']} - {metadata['build_info']}".center(80),
            "FORENSIC HASH CALCULATION REPORT".center(80),
            "=" * 80,
            "",
            f"Report ID: {metadata['report_id']}",
            f"Generated: {metadata['generation_time_formatted']}",
            f"Software Version: {metadata['software_version']}",
            ""
        ])
        
        # Prominent Disclaimer
        lines.extend([
            "⚠️  IMPORTANT EVIDENTIAL DISCLAIMER".center(80),
            "-" * 80,
            self._wrap_text(disclaimers['evidential_validation'], 80),
            "-" * 80,
            ""
        ])
        
        # Case Information
        if any(case_info.values()):
            lines.extend([
                "CASE INFORMATION",
                "-" * 40,
                f"Case Number:    {case_info['case_number'] or 'Not specified'}",
                f"Case Name:      {case_info['case_name'] or 'Not specified'}",
                f"Investigator:   {case_info['investigator'] or 'Not specified'}",
                f"Organization:   {case_info['organization'] or 'Not specified'}",
                f"Evidence Item:  {case_info['evidence_item'] or 'Not specified'}",
                ""
            ])
            
            if case_info['notes']:
                lines.extend([
                    "Case Notes:",
                    self._wrap_text(case_info['notes'], 76, "    "),
                    ""
                ])
        
        # Operator Information
        if any(operator_info.values()):
            lines.extend([
                "OPERATOR INFORMATION",
                "-" * 40,
                f"Operator:       {operator_info['operator_name'] or 'Not specified'}",
                f"Operator ID:    {operator_info['operator_id'] or 'Not specified'}",
                f"Department:     {operator_info['department'] or 'Not specified'}",
                f"Certification:  {operator_info['certification'] or 'Not specified'}",
                ""
            ])
        
        # System Information
        sys_info = metadata['system_info']
        lines.extend([
            "SYSTEM INFORMATION",
            "-" * 40,
            f"Operating System: {sys_info['operating_system']} {sys_info['os_release']}",
            f"Platform:         {sys_info['platform']}",
            f"Python Version:   {sys_info['python_version'].split()[0]}",
            f"Hostname:         {sys_info['hostname']}",
            ""
        ])
        
        # Summary Statistics
        lines.extend([
            "PROCESSING SUMMARY",
            "-" * 40,
            f"Total Files Processed:    {summary['total_files']}",
            f"Successfully Processed:   {summary['successful_files']}",
            f"Failed Processing:        {summary['failed_files']}",
            f"Total Data Size:          {summary['total_size_formatted']} ({summary['total_size_bytes']:,} bytes)",
            f"Processing Time:          {summary['processing_time']}",
            ""
        ])
        
        # File Hash Results
        lines.extend([
            "HASH CALCULATION RESULTS",
            "=" * 80
        ])
        
        if not file_data:
            lines.extend([
                "No files were processed.",
                ""
            ])
        else:
            # Table header
            lines.extend([
                "",
                f"{'File Name':<30} {'Size':<12} {'Status':<10} {'MD5':<32}",
                f"{'Full Path':<30} {'SHA1':<40} {'SHA256':<64}",
                "-" * 140,
            ])
            
            # File entries
            for i, file_entry in enumerate(file_data, 1):
                file_name = file_entry.get('file_name', 'Unknown')
                full_path = file_entry.get('full_path', 'Unknown')
                file_size = self._format_file_size(file_entry.get('file_size', 0))
                status = file_entry.get('status', 'Unknown')
                
                # Get hash values
                hashes = file_entry.get('hashes', {})
                md5_hash = hashes.get('md5', 'N/A') if status == 'completed' else 'ERROR'
                sha1_hash = hashes.get('sha1', 'N/A') if status == 'completed' else 'ERROR'
                sha256_hash = hashes.get('sha256', 'N/A') if status == 'completed' else 'ERROR'
                
                # Status indicator
                status_display = "✓ OK" if status == 'completed' else f"✗ {status.upper()}"
                
                lines.extend([
                    f"{i:3}. {file_name[:26]:<26} {file_size:<12} {status_display:<10} {md5_hash}",
                    f"     {full_path[:26]:<26} {sha1_hash:<40} {sha256_hash}",
                    ""
                ])
        
        # Verification Instructions
        lines.extend([
            "",
            "VERIFICATION INSTRUCTIONS",
            "-" * 40,
            "To independently verify these hash values:",
            "",
            "1. Using built-in OS tools:",
            "   Windows: certutil -hashfile <filename> MD5|SHA1|SHA256",
            "   Linux:   md5sum|sha1sum|sha256sum <filename>",
            "   macOS:   md5|shasum -a 1|shasum -a 256 <filename>",
            "",
            "2. Using OpenSSL:",
            "   openssl dgst -md5|-sha1|-sha256 <filename>",
            "",
            "3. Compare calculated values with those in this report",
            "4. Any discrepancies indicate potential file modification",
            ""
        ])
        
        # Additional Disclaimers
        lines.extend([
            "ADDITIONAL DISCLAIMERS",
            "-" * 40,
            self._wrap_text(disclaimers['software_limitation'], 80),
            "",
            self._wrap_text(disclaimers['chain_of_custody'], 80),
            ""
        ])
        
        # Report Footer
        lines.extend([
            "=" * 80,
            f"End of Report - Generated by {metadata['software_name']} v{metadata['software_version']}",
            f"Report Generation Complete: {metadata['generation_time_formatted']}",
            "=" * 80
        ])
        
        return "\n".join(lines)
    
    def create_csv_report(self, data: Dict[str, Any]) -> str:
        """
        Create a comma-separated values report for database import.
        
        Args:
            data: Comprehensive report data dictionary
            
        Returns:
            str: CSV formatted report
        """
        import io
        
        output = io.StringIO()
        writer = csv.writer(output, quoting=csv.QUOTE_ALL)
        
        metadata = data['report_metadata']
        file_data = data['file_data']
        
        # Header comments (as CSV comments)
        header_lines = [
            f"# {metadata['software_name']} - Forensic Hash Report",
            f"# Generated: {metadata['generation_time_formatted']}",
            f"# Report ID: {metadata['report_id']}",
            f"# Software Version: {metadata['software_version']}",
            "#",
            f"# DISCLAIMER: {data['disclaimers']['evidential_validation'][:100]}...",
            "#"
        ]
        
        # Write header comments
        for line in header_lines:
            output.write(line + "\n")
        
        # CSV Headers
        headers = [
            'Filename',
            'Full_Path', 
            'Size_Bytes',
            'Size_Formatted',
            'MD5',
            'SHA1', 
            'SHA256',
            'Status',
            'Processing_Timestamp',
            'Error_Message'
        ]
        
        writer.writerow(headers)
        
        # File data rows
        for file_entry in file_data:
            hashes = file_entry.get('hashes', {})
            status = file_entry.get('status', 'Unknown')
            
            row = [
                file_entry.get('file_name', ''),
                file_entry.get('full_path', ''),
                file_entry.get('file_size', 0),
                self._format_file_size(file_entry.get('file_size', 0)),
                hashes.get('md5', '') if status == 'completed' else '',
                hashes.get('sha1', '') if status == 'completed' else '',
                hashes.get('sha256', '') if status == 'completed' else '',
                status,
                file_entry.get('processing_timestamp', ''),
                file_entry.get('error', '') if status != 'completed' else ''
            ]
            
            writer.writerow(row)
        
        return output.getvalue()
    
    def create_html_report(self, data: Dict[str, Any]) -> str:
        """
        Create a professional HTML report with embedded CSS.
        
        Args:
            data: Comprehensive report data dictionary
            
        Returns:
            str: HTML formatted report
        """
        metadata = data['report_metadata']
        case_info = data['case_info']
        operator_info = data['operator_info']
        file_data = data['file_data']
        summary = data['summary_statistics']
        disclaimers = data['disclaimers']
        
        # HTML structure with embedded CSS
        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Forensic Hash Report - {metadata['report_id']}</title>
    <style>
        * {{ 
            margin: 0; 
            padding: 0; 
            box-sizing: border-box; 
        }}
        
        body {{ 
            font-family: 'Segoe UI', Arial, sans-serif; 
            line-height: 1.6; 
            color: #333; 
            background: #fff;
            margin: 20px;
            font-size: 12px;
        }}
        
        @media print {{
            body {{ margin: 0; font-size: 10px; }}
            .no-print {{ display: none; }}
        }}
        
        .header {{ 
            text-align: center; 
            border-bottom: 3px solid #2c5aa0; 
            padding-bottom: 20px; 
            margin-bottom: 30px; 
        }}
        
        .header h1 {{ 
            color: #2c5aa0; 
            font-size: 24px; 
            margin-bottom: 10px; 
        }}
        
        .header h2 {{ 
            color: #555; 
            font-size: 18px; 
            font-weight: normal; 
        }}
        
        .disclaimer {{ 
            background: #fff3cd; 
            border: 2px solid #ffc107; 
            border-radius: 5px; 
            padding: 15px; 
            margin: 20px 0; 
            text-align: center; 
        }}
        
        .disclaimer h3 {{ 
            color: #856404; 
            margin-bottom: 10px; 
        }}
        
        .info-section {{ 
            margin: 20px 0; 
            padding: 15px; 
            background: #f8f9fa; 
            border-radius: 5px; 
        }}
        
        .info-section h3 {{ 
            color: #2c5aa0; 
            border-bottom: 2px solid #2c5aa0; 
            padding-bottom: 5px; 
            margin-bottom: 15px; 
        }}
        
        .info-grid {{ 
            display: grid; 
            grid-template-columns: 1fr 1fr; 
            gap: 10px; 
        }}
        
        .info-item {{ 
            display: flex; 
        }}
        
        .info-label {{ 
            font-weight: bold; 
            min-width: 120px; 
        }}
        
        .results-table {{ 
            width: 100%; 
            border-collapse: collapse; 
            margin: 20px 0; 
        }}
        
        .results-table th {{ 
            background: #2c5aa0; 
            color: white; 
            padding: 12px 8px; 
            text-align: left; 
            font-weight: bold; 
            font-size: 11px;
        }}
        
        .results-table td {{ 
            padding: 8px; 
            border-bottom: 1px solid #ddd; 
            font-family: 'Consolas', monospace; 
            font-size: 10px;
        }}
        
        .results-table tr:nth-child(even) {{ 
            background: #f8f9fa; 
        }}
        
        .results-table tr:hover {{ 
            background: #e9ecef; 
        }}
        
        .status-success {{ 
            color: #28a745; 
            font-weight: bold; 
        }}
        
        .status-error {{ 
            color: #dc3545; 
            font-weight: bold; 
        }}
        
        .hash-value {{ 
            word-break: break-all; 
            font-family: 'Consolas', monospace; 
        }}
        
        .summary-stats {{ 
            display: grid; 
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); 
            gap: 15px; 
            margin: 20px 0; 
        }}
        
        .stat-card {{ 
            background: white; 
            border: 1px solid #ddd; 
            border-radius: 5px; 
            padding: 15px; 
            text-align: center; 
        }}
        
        .stat-number {{ 
            font-size: 24px; 
            font-weight: bold; 
            color: #2c5aa0; 
        }}
        
        .stat-label {{ 
            color: #666; 
            margin-top: 5px; 
        }}
        
        .footer {{ 
            text-align: center; 
            margin-top: 40px; 
            padding-top: 20px; 
            border-top: 2px solid #2c5aa0; 
            color: #666; 
        }}
        
        .sort-button {{ 
            cursor: pointer; 
            user-select: none; 
        }}
        
        .sort-button:hover {{ 
            background: #1e4a8c; 
        }}
    </style>
    <script>
        function sortTable(columnIndex) {{
            const table = document.getElementById('resultsTable');
            const tbody = table.tBodies[0];
            const rows = Array.from(tbody.rows);
            
            rows.sort((a, b) => {{
                const aText = a.cells[columnIndex].textContent.trim();
                const bText = b.cells[columnIndex].textContent.trim();
                
                // Try numeric comparison first
                const aNum = parseFloat(aText);
                const bNum = parseFloat(bText);
                
                if (!isNaN(aNum) && !isNaN(bNum)) {{
                    return aNum - bNum;
                }}
                
                return aText.localeCompare(bText);
            }});
            
            rows.forEach(row => tbody.appendChild(row));
        }}
        
        window.onload = function() {{
            console.log('Forensic Hash Report Loaded - {metadata["report_id"]}');
        }};
    </script>
</head>
<body>
    <div class="header">
        <h1>{html.escape(metadata['software_name'])}</h1>
        <h2>Forensic Hash Calculation Report</h2>
        <p><strong>Report ID:</strong> {html.escape(metadata['report_id'])}</p>
        <p><strong>Generated:</strong> {html.escape(metadata['generation_time_formatted'])}</p>
    </div>
    
    <div class="disclaimer">
        <h3>⚠️ IMPORTANT EVIDENTIAL DISCLAIMER</h3>
        <p>{html.escape(disclaimers['evidential_validation'])}</p>
    </div>"""
        
        # Case Information Section
        if any(case_info.values()):
            html_content += f"""
    <div class="info-section">
        <h3>Case Information</h3>
        <div class="info-grid">
            <div class="info-item">
                <span class="info-label">Case Number:</span>
                <span>{html.escape(case_info['case_number'] or 'Not specified')}</span>
            </div>
            <div class="info-item">
                <span class="info-label">Case Name:</span>
                <span>{html.escape(case_info['case_name'] or 'Not specified')}</span>
            </div>
            <div class="info-item">
                <span class="info-label">Investigator:</span>
                <span>{html.escape(case_info['investigator'] or 'Not specified')}</span>
            </div>
            <div class="info-item">
                <span class="info-label">Organization:</span>
                <span>{html.escape(case_info['organization'] or 'Not specified')}</span>
            </div>
            <div class="info-item">
                <span class="info-label">Evidence Item:</span>
                <span>{html.escape(case_info['evidence_item'] or 'Not specified')}</span>
            </div>
        </div>"""
            
            if case_info['notes']:
                html_content += f"""
        <div style="margin-top: 15px;">
            <span class="info-label">Notes:</span>
            <p style="margin-top: 5px; padding: 10px; background: white; border-radius: 3px;">
                {html.escape(case_info['notes'])}
            </p>
        </div>"""
            
            html_content += """
    </div>"""
        
        # System Information
        sys_info = metadata['system_info']
        html_content += f"""
    <div class="info-section">
        <h3>System Information</h3>
        <div class="info-grid">
            <div class="info-item">
                <span class="info-label">Operating System:</span>
                <span>{html.escape(sys_info['operating_system'])} {html.escape(sys_info['os_release'])}</span>
            </div>
            <div class="info-item">
                <span class="info-label">Platform:</span>
                <span>{html.escape(sys_info['platform'])}</span>
            </div>
            <div class="info-item">
                <span class="info-label">Python Version:</span>
                <span>{html.escape(sys_info['python_version'].split()[0])}</span>
            </div>
            <div class="info-item">
                <span class="info-label">Software Version:</span>
                <span>{html.escape(metadata['software_version'])}</span>
            </div>
        </div>
    </div>
    
    <div class="info-section">
        <h3>Processing Summary</h3>
        <div class="summary-stats">
            <div class="stat-card">
                <div class="stat-number">{summary['total_files']}</div>
                <div class="stat-label">Total Files</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{summary['successful_files']}</div>
                <div class="stat-label">Successful</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{summary['failed_files']}</div>
                <div class="stat-label">Failed</div>
            </div>
            <div class="stat-card">
                <div class="stat-number">{html.escape(summary['total_size_formatted'])}</div>
                <div class="stat-label">Total Size</div>
            </div>
        </div>
    </div>
    
    <div class="info-section">
        <h3>Hash Calculation Results</h3>"""
        
        if not file_data:
            html_content += """
        <p>No files were processed.</p>"""
        else:
            html_content += """
        <table class="results-table" id="resultsTable">
            <thead>
                <tr>
                    <th class="sort-button" onclick="sortTable(0)">File Name ↕</th>
                    <th class="sort-button" onclick="sortTable(1)">Size ↕</th>
                    <th class="sort-button" onclick="sortTable(2)">MD5 ↕</th>
                    <th class="sort-button" onclick="sortTable(3)">SHA1 ↕</th>
                    <th class="sort-button" onclick="sortTable(4)">SHA256 ↕</th>
                    <th class="sort-button" onclick="sortTable(5)">Status ↕</th>
                </tr>
            </thead>
            <tbody>"""
            
            for file_entry in file_data:
                file_name = html.escape(file_entry.get('file_name', 'Unknown'))
                file_size = html.escape(self._format_file_size(file_entry.get('file_size', 0)))
                status = file_entry.get('status', 'Unknown')
                
                hashes = file_entry.get('hashes', {})
                md5_hash = html.escape(hashes.get('md5', 'N/A')) if status == 'completed' else 'ERROR'
                sha1_hash = html.escape(hashes.get('sha1', 'N/A')) if status == 'completed' else 'ERROR'
                sha256_hash = html.escape(hashes.get('sha256', 'N/A')) if status == 'completed' else 'ERROR'
                
                status_class = "status-success" if status == 'completed' else "status-error"
                status_display = "✓ Success" if status == 'completed' else f"✗ {status.title()}"
                
                html_content += f"""
                <tr>
                    <td title="{html.escape(file_entry.get('full_path', ''))}">{file_name}</td>
                    <td>{file_size}</td>
                    <td class="hash-value">{md5_hash}</td>
                    <td class="hash-value">{sha1_hash}</td>
                    <td class="hash-value">{sha256_hash}</td>
                    <td class="{status_class}">{status_display}</td>
                </tr>"""
            
            html_content += """
            </tbody>
        </table>"""
        
        html_content += """
    </div>
    
    <div class="info-section">
        <h3>Verification Instructions</h3>
        <p><strong>To independently verify these hash values:</strong></p>
        <ol style="margin: 15px 0 0 20px; line-height: 1.8;">
            <li><strong>Windows:</strong> <code>certutil -hashfile &lt;filename&gt; MD5|SHA1|SHA256</code></li>
            <li><strong>Linux:</strong> <code>md5sum|sha1sum|sha256sum &lt;filename&gt;</code></li>
            <li><strong>macOS:</strong> <code>md5|shasum -a 1|shasum -a 256 &lt;filename&gt;</code></li>
            <li><strong>OpenSSL:</strong> <code>openssl dgst -md5|-sha1|-sha256 &lt;filename&gt;</code></li>
        </ol>
        <p style="margin-top: 15px; font-style: italic; color: #666;">
            Compare calculated values with those in this report. Any discrepancies indicate potential file modification.
        </p>
    </div>
    
    <div class="footer">
        <p><strong>""" + html.escape(metadata['software_name']) + f""" v{html.escape(metadata['software_version'])}</strong></p>
        <p>Report generated: {html.escape(metadata['generation_time_formatted'])}</p>
        <p style="margin-top: 10px; font-size: 10px; color: #999;">
            {html.escape(disclaimers['software_limitation'])}
        </p>
    </div>
</body>
</html>"""
        
        return html_content
    
    def create_json_report(self, data: Dict[str, Any]) -> str:
        """
        Create a structured JSON report for programmatic use.
        
        Args:
            data: Comprehensive report data dictionary
            
        Returns:
            str: JSON formatted report
        """
        # Create a clean JSON structure
        json_report = {
            'forensic_hash_report': {
                'report_metadata': data['report_metadata'],
                'case_information': data['case_info'],
                'operator_information': data['operator_info'],
                'processing_summary': data['summary_statistics'],
                'file_results': [],
                'disclaimers': data['disclaimers'],
                'verification_methods': {
                    'windows': 'certutil -hashfile <filename> MD5|SHA1|SHA256',
                    'linux': 'md5sum|sha1sum|sha256sum <filename>',
                    'macos': 'md5|shasum -a 1|shasum -a 256 <filename>',
                    'openssl': 'openssl dgst -md5|-sha1|-sha256 <filename>'
                }
            }
        }
        
        # Process file data
        for file_entry in data['file_data']:
            json_file_entry = {
                'file_information': {
                    'filename': file_entry.get('file_name', ''),
                    'full_path': file_entry.get('full_path', ''),
                    'size_bytes': file_entry.get('file_size', 0),
                    'size_formatted': self._format_file_size(file_entry.get('file_size', 0))
                },
                'hash_results': {
                    'md5': file_entry.get('hashes', {}).get('md5', None),
                    'sha1': file_entry.get('hashes', {}).get('sha1', None),
                    'sha256': file_entry.get('hashes', {}).get('sha256', None)
                },
                'processing_status': {
                    'status': file_entry.get('status', 'unknown'),
                    'error_message': file_entry.get('error', None),
                    'processing_timestamp': file_entry.get('processing_timestamp', None)
                }
            }
            
            json_report['forensic_hash_report']['file_results'].append(json_file_entry)
        
        return json.dumps(json_report, indent=2, ensure_ascii=False, default=str)
    
    def _format_file_size(self, size_bytes: int) -> str:
        """
        Format file size in human-readable format.
        
        Args:
            size_bytes: Size in bytes
            
        Returns:
            str: Formatted size string
        """
        if size_bytes == 0:
            return "0 B"
        
        size_names = ["B", "KB", "MB", "GB", "TB", "PB"]
        i = 0
        size = float(size_bytes)
        
        while size >= 1024.0 and i < len(size_names) - 1:
            size /= 1024.0
            i += 1
        
        return f"{size:.1f} {size_names[i]}"
    
    def _calculate_processing_time(self, file_data: List[Dict]) -> str:
        """
        Calculate total processing time from file data.
        
        Args:
            file_data: List of file processing data
            
        Returns:
            str: Formatted processing time
        """
        # This would typically be calculated during actual processing
        # For now, return a placeholder
        return "Not available"
    
    def _wrap_text(self, text: str, width: int, indent: str = "") -> str:
        """
        Wrap text to specified width with optional indentation.
        
        Args:
            text: Text to wrap
            width: Maximum line width
            indent: Optional indentation string
            
        Returns:
            str: Wrapped text
        """
        import textwrap
        return textwrap.fill(text, width=width, initial_indent=indent, subsequent_indent=indent)
    
    def get_suggested_filename(self, output_format: str, case_info: Optional[Dict] = None) -> str:
        """
        Generate a suggested filename for the report.
        
        Args:
            output_format: Output format extension
            case_info: Optional case information
            
        Returns:
            str: Suggested filename
        """
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if case_info and case_info.get('case_number'):
            case_num = case_info['case_number'].replace(' ', '_').replace('/', '_')
            base_name = f"forensic_hash_report_{case_num}_{timestamp}"
        else:
            base_name = f"forensic_hash_report_{timestamp}"
        
        return f"{base_name}.{output_format.lower()}"