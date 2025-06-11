#!/usr/bin/env python3
"""
Settings Manager for Forensic Hash Calculator
Handles application preferences, configuration, and defaults.

This module provides comprehensive settings management for the forensic
hash calculator application, including user preferences, performance
settings, and default configurations.

Author: Forensic Hash Calculator Team
Version: 1.0.0
License: MIT
"""

import json
import os
import sys
from pathlib import Path
from typing import Dict, Any, Optional
from datetime import datetime
import tkinter as tk
from tkinter import ttk, messagebox, filedialog


class SettingsManager:
    """
    Comprehensive settings manager for the forensic hash calculator.
    
    Handles loading, saving, and managing application preferences,
    performance settings, and user defaults.
    """
    
    def __init__(self):
        """Initialize the settings manager with default values."""
        self.settings_file = self._get_settings_file_path()
        self.default_settings = self._get_default_settings()
        self.current_settings = self.default_settings.copy()
        self.load_settings()
    
    def _get_settings_file_path(self) -> Path:
        """Get the appropriate settings file path for the current OS."""
        if sys.platform == "win32":
            # Windows: Use AppData/Local
            appdata = os.environ.get('LOCALAPPDATA', os.path.expanduser('~'))
            settings_dir = Path(appdata) / "ForensicHashCalculator"
        elif sys.platform == "darwin":
            # macOS: Use ~/Library/Preferences
            settings_dir = Path.home() / "Library" / "Preferences" / "ForensicHashCalculator"
        else:
            # Linux: Use ~/.config
            config_home = os.environ.get('XDG_CONFIG_HOME', Path.home() / ".config")
            settings_dir = Path(config_home) / "ForensicHashCalculator"
        
        # Create directory if it doesn't exist
        settings_dir.mkdir(parents=True, exist_ok=True)
        return settings_dir / "settings.json"
    
    def _get_default_settings(self) -> Dict[str, Any]:
        """Get the default application settings."""
        return {
            # Hash Algorithm Settings
            "default_algorithms": {
                "md5": True,
                "sha1": True,
                "sha256": True
            },
            
            # Export Settings
            "default_export_format": "html",
            "auto_generate_filename": True,
            "include_metadata": True,
            
            # Performance Settings
            "buffer_size": 65536,  # 64KB default
            "max_memory_usage": 512,  # MB
            "enable_multithreading": True,
            "max_worker_threads": 4,
            "large_file_threshold": 1073741824,  # 1GB
            
            # File Processing Settings
            "skip_duplicate_files": True,
            "process_hidden_files": False,
            "follow_symlinks": False,
            "max_file_size": 10737418240,  # 10GB
            
            # UI Settings
            "theme": "dark",
            "font_family": "Segoe UI",
            "font_size": 9,
            "hash_font_family": "Consolas",
            "window_geometry": "1200x900",
            "remember_window_position": True,
            
            # Default Case Information
            "default_case_info": {
                "organization": "",
                "investigator": "",
                "department": ""
            },
            
            # Logging Settings
            "enable_logging": True,
            "log_level": "INFO",
            "max_log_size": 10485760,  # 10MB
            "keep_log_days": 30,
            
            # Advanced Settings
            "verify_network_files": True,
            "warn_large_files": True,
            "auto_save_results": False,
            "backup_settings": True,
            
            # Report Settings
            "report_templates": {
                "include_system_info": True,
                "include_processing_stats": True,
                "include_verification_instructions": True,
                "custom_disclaimer": ""
            }
        }
    
    def load_settings(self) -> bool:
        """
        Load settings from file.
        
        Returns:
            bool: True if settings loaded successfully, False otherwise
        """
        try:
            if self.settings_file.exists():
                with open(self.settings_file, 'r', encoding='utf-8') as f:
                    stored_settings = json.load(f)
                
                # Merge with defaults to handle new settings
                self._merge_settings(stored_settings)
                return True
            else:
                # Use defaults and save them
                self.save_settings()
                return True
                
        except Exception as e:
            print(f"Error loading settings: {e}")
            # Fall back to defaults
            self.current_settings = self.default_settings.copy()
            return False
    
    def save_settings(self) -> bool:
        """
        Save current settings to file.
        
        Returns:
            bool: True if settings saved successfully, False otherwise
        """
        try:
            # Create backup if enabled
            if self.current_settings.get("backup_settings", True) and self.settings_file.exists():
                backup_file = self.settings_file.with_suffix('.backup.json')
                backup_file.write_text(self.settings_file.read_text(encoding='utf-8'), encoding='utf-8')
            
            # Save current settings
            with open(self.settings_file, 'w', encoding='utf-8') as f:
                json.dump(self.current_settings, f, indent=2, ensure_ascii=False)
            
            return True
            
        except Exception as e:
            print(f"Error saving settings: {e}")
            return False
    
    def _merge_settings(self, stored_settings: Dict[str, Any]) -> None:
        """Merge stored settings with defaults to handle new settings."""
        def deep_merge(default: Dict, stored: Dict) -> Dict:
            result = default.copy()
            for key, value in stored.items():
                if key in result and isinstance(result[key], dict) and isinstance(value, dict):
                    result[key] = deep_merge(result[key], value)
                else:
                    result[key] = value
            return result
        
        self.current_settings = deep_merge(self.default_settings, stored_settings)
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        Get a setting value using dot notation.
        
        Args:
            key: Setting key (supports dot notation, e.g., 'default_algorithms.md5')
            default: Default value if key not found
            
        Returns:
            Setting value or default
        """
        keys = key.split('.')
        value = self.current_settings
        
        try:
            for k in keys:
                value = value[k]
            return value
        except (KeyError, TypeError):
            return default
    
    def set(self, key: str, value: Any) -> None:
        """
        Set a setting value using dot notation.
        
        Args:
            key: Setting key (supports dot notation)
            value: Value to set
        """
        keys = key.split('.')
        current = self.current_settings
        
        # Navigate to the parent of the target key
        for k in keys[:-1]:
            if k not in current:
                current[k] = {}
            current = current[k]
        
        # Set the value
        current[keys[-1]] = value
    
    def reset_to_defaults(self) -> None:
        """Reset all settings to default values."""
        self.current_settings = self.default_settings.copy()
    
    def export_settings(self, file_path: str) -> bool:
        """
        Export current settings to a file.
        
        Args:
            file_path: Path to export file
            
        Returns:
            bool: True if export successful, False otherwise
        """
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(self.current_settings, f, indent=2, ensure_ascii=False)
            return True
        except Exception:
            return False
    
    def import_settings(self, file_path: str) -> bool:
        """
        Import settings from a file.
        
        Args:
            file_path: Path to import file
            
        Returns:
            bool: True if import successful, False otherwise
        """
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                imported_settings = json.load(f)
            
            self._merge_settings(imported_settings)
            return True
        except Exception:
            return False


class SettingsDialog:
    """
    Professional settings dialog for the forensic hash calculator.
    
    Provides a comprehensive interface for configuring application
    preferences and advanced settings.
    """
    
    def __init__(self, parent, settings_manager: SettingsManager):
        """
        Initialize the settings dialog.
        
        Args:
            parent: Parent window
            settings_manager: Settings manager instance
        """
        self.parent = parent
        self.settings_manager = settings_manager
        self.temp_settings = settings_manager.current_settings.copy()
        
        # Create dialog window
        self.dialog = tk.Toplevel(parent)
        self.dialog.title("Forensic Hash Calculator - Settings")
        self.dialog.geometry("700x600")
        self.dialog.configure(bg='#2d2d2d')
        self.dialog.resizable(True, True)
        self.dialog.grab_set()
        self.dialog.transient(parent)
        
        # Center the dialog
        self.dialog.geometry("+{}+{}".format(
            parent.winfo_rootx() + 50,
            parent.winfo_rooty() + 50
        ))
        
        self.setup_ui()
        
    def setup_ui(self):
        """Setup the settings dialog user interface."""
        main_frame = ttk.Frame(self.dialog, padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.dialog.grid_rowconfigure(0, weight=1)
        self.dialog.grid_columnconfigure(0, weight=1)
        main_frame.grid_rowconfigure(1, weight=1)
        main_frame.grid_columnconfigure(0, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="⚙️ Settings & Preferences", 
                               font=('Segoe UI', 14, 'bold'),
                               foreground='#ffffff', background='#2d2d2d')
        title_label.grid(row=0, column=0, pady=(0, 20))
        
        # Create notebook for tabbed interface
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.grid(row=1, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Create tabs
        self.create_general_tab()
        self.create_performance_tab()
        self.create_export_tab()
        self.create_ui_tab()
        self.create_advanced_tab()
        
        # Buttons frame
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=2, column=0, pady=(20, 0), sticky=(tk.W, tk.E))
        
        # Buttons
        ttk.Button(button_frame, text="💾 Save", command=self.save_settings).grid(row=0, column=0, padx=(0, 10))
        ttk.Button(button_frame, text="🔄 Reset to Defaults", command=self.reset_to_defaults).grid(row=0, column=1, padx=(0, 10))
        ttk.Button(button_frame, text="📤 Export Settings", command=self.export_settings).grid(row=0, column=2, padx=(0, 10))
        ttk.Button(button_frame, text="📥 Import Settings", command=self.import_settings).grid(row=0, column=3, padx=(0, 10))
        ttk.Button(button_frame, text="Cancel", command=self.dialog.destroy).grid(row=0, column=4)
    
    def create_general_tab(self):
        """Create the general settings tab."""
        frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(frame, text="General")
        
        # Default Algorithms
        algo_frame = ttk.LabelFrame(frame, text="Default Hash Algorithms", padding="10")
        algo_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        
        self.algo_vars = {}
        algorithms = [("MD5", "md5"), ("SHA-1", "sha1"), ("SHA-256", "sha256")]
        
        for i, (label, key) in enumerate(algorithms):
            self.algo_vars[key] = tk.BooleanVar(value=self.temp_settings["default_algorithms"][key])
            ttk.Checkbutton(algo_frame, text=label, variable=self.algo_vars[key]).grid(row=i//2, column=i%2, sticky=tk.W, padx=(0, 20), pady=2)
        
        # File Processing
        file_frame = ttk.LabelFrame(frame, text="File Processing", padding="10")
        file_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        
        self.skip_duplicates_var = tk.BooleanVar(value=self.temp_settings["skip_duplicate_files"])
        ttk.Checkbutton(file_frame, text="Skip duplicate files", variable=self.skip_duplicates_var).grid(row=0, column=0, sticky=tk.W, pady=2)
        
        self.process_hidden_var = tk.BooleanVar(value=self.temp_settings["process_hidden_files"])
        ttk.Checkbutton(file_frame, text="Process hidden files", variable=self.process_hidden_var).grid(row=1, column=0, sticky=tk.W, pady=2)
        
        self.follow_symlinks_var = tk.BooleanVar(value=self.temp_settings["follow_symlinks"])
        ttk.Checkbutton(file_frame, text="Follow symbolic links", variable=self.follow_symlinks_var).grid(row=2, column=0, sticky=tk.W, pady=2)
        
        # Default Case Information
        case_frame = ttk.LabelFrame(frame, text="Default Case Information", padding="10")
        case_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        case_frame.grid_columnconfigure(1, weight=1)
        
        self.case_vars = {}
        case_fields = [("Organization:", "organization"), ("Investigator:", "investigator"), ("Department:", "department")]
        
        for i, (label, key) in enumerate(case_fields):
            ttk.Label(case_frame, text=label).grid(row=i, column=0, sticky=tk.W, pady=2, padx=(0, 10))
            self.case_vars[key] = tk.StringVar(value=self.temp_settings["default_case_info"][key])
            ttk.Entry(case_frame, textvariable=self.case_vars[key], width=40).grid(row=i, column=1, sticky=(tk.W, tk.E), pady=2)
    
    def create_performance_tab(self):
        """Create the performance settings tab."""
        frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(frame, text="Performance")
        
        # Buffer Settings
        buffer_frame = ttk.LabelFrame(frame, text="Buffer & Memory Settings", padding="10")
        buffer_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        buffer_frame.grid_columnconfigure(1, weight=1)
        
        # Buffer size
        ttk.Label(buffer_frame, text="Buffer Size (KB):").grid(row=0, column=0, sticky=tk.W, pady=2, padx=(0, 10))
        self.buffer_size_var = tk.StringVar(value=str(self.temp_settings["buffer_size"] // 1024))
        buffer_spin = ttk.Spinbox(buffer_frame, textvariable=self.buffer_size_var, from_=1, to=1024, width=10)
        buffer_spin.grid(row=0, column=1, sticky=tk.W, pady=2)
        
        # Max memory usage
        ttk.Label(buffer_frame, text="Max Memory Usage (MB):").grid(row=1, column=0, sticky=tk.W, pady=2, padx=(0, 10))
        self.max_memory_var = tk.StringVar(value=str(self.temp_settings["max_memory_usage"]))
        memory_spin = ttk.Spinbox(buffer_frame, textvariable=self.max_memory_var, from_=128, to=8192, width=10)
        memory_spin.grid(row=1, column=1, sticky=tk.W, pady=2)
        
        # Threading Settings
        thread_frame = ttk.LabelFrame(frame, text="Threading Settings", padding="10")
        thread_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        
        self.enable_threading_var = tk.BooleanVar(value=self.temp_settings["enable_multithreading"])
        ttk.Checkbutton(thread_frame, text="Enable multi-threading", variable=self.enable_threading_var).grid(row=0, column=0, sticky=tk.W, pady=2)
        
        ttk.Label(thread_frame, text="Max Worker Threads:").grid(row=1, column=0, sticky=tk.W, pady=2, padx=(0, 10))
        self.max_threads_var = tk.StringVar(value=str(self.temp_settings["max_worker_threads"]))
        thread_spin = ttk.Spinbox(thread_frame, textvariable=self.max_threads_var, from_=1, to=16, width=10)
        thread_spin.grid(row=1, column=1, sticky=tk.W, pady=2)
        
        # File Size Limits
        limits_frame = ttk.LabelFrame(frame, text="File Size Limits", padding="10")
        limits_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        
        ttk.Label(limits_frame, text="Large File Threshold (GB):").grid(row=0, column=0, sticky=tk.W, pady=2, padx=(0, 10))
        self.large_file_var = tk.StringVar(value=str(self.temp_settings["large_file_threshold"] // 1073741824))
        large_spin = ttk.Spinbox(limits_frame, textvariable=self.large_file_var, from_=1, to=100, width=10)
        large_spin.grid(row=0, column=1, sticky=tk.W, pady=2)
        
        ttk.Label(limits_frame, text="Max File Size (GB):").grid(row=1, column=0, sticky=tk.W, pady=2, padx=(0, 10))
        self.max_file_var = tk.StringVar(value=str(self.temp_settings["max_file_size"] // 1073741824))
        max_spin = ttk.Spinbox(limits_frame, textvariable=self.max_file_var, from_=1, to=1000, width=10)
        max_spin.grid(row=1, column=1, sticky=tk.W, pady=2)
    
    def create_export_tab(self):
        """Create the export settings tab."""
        frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(frame, text="Export")
        
        # Default Export Format
        format_frame = ttk.LabelFrame(frame, text="Default Export Settings", padding="10")
        format_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        
        ttk.Label(format_frame, text="Default Format:").grid(row=0, column=0, sticky=tk.W, pady=2, padx=(0, 10))
        self.export_format_var = tk.StringVar(value=self.temp_settings["default_export_format"])
        format_combo = ttk.Combobox(format_frame, textvariable=self.export_format_var, 
                                   values=["html", "txt", "csv", "json"], state="readonly", width=15)
        format_combo.grid(row=0, column=1, sticky=tk.W, pady=2)
        
        self.auto_filename_var = tk.BooleanVar(value=self.temp_settings["auto_generate_filename"])
        ttk.Checkbutton(format_frame, text="Auto-generate filenames", variable=self.auto_filename_var).grid(row=1, column=0, columnspan=2, sticky=tk.W, pady=2)
        
        self.include_metadata_var = tk.BooleanVar(value=self.temp_settings["include_metadata"])
        ttk.Checkbutton(format_frame, text="Include system metadata", variable=self.include_metadata_var).grid(row=2, column=0, columnspan=2, sticky=tk.W, pady=2)
        
        # Report Template Settings
        template_frame = ttk.LabelFrame(frame, text="Report Template Settings", padding="10")
        template_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        
        self.include_system_info_var = tk.BooleanVar(value=self.temp_settings["report_templates"]["include_system_info"])
        ttk.Checkbutton(template_frame, text="Include system information", variable=self.include_system_info_var).grid(row=0, column=0, sticky=tk.W, pady=2)
        
        self.include_stats_var = tk.BooleanVar(value=self.temp_settings["report_templates"]["include_processing_stats"])
        ttk.Checkbutton(template_frame, text="Include processing statistics", variable=self.include_stats_var).grid(row=1, column=0, sticky=tk.W, pady=2)
        
        self.include_verification_var = tk.BooleanVar(value=self.temp_settings["report_templates"]["include_verification_instructions"])
        ttk.Checkbutton(template_frame, text="Include verification instructions", variable=self.include_verification_var).grid(row=2, column=0, sticky=tk.W, pady=2)
        
        # Custom Disclaimer
        disclaimer_frame = ttk.LabelFrame(frame, text="Custom Disclaimer", padding="10")
        disclaimer_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 15))
        frame.grid_rowconfigure(2, weight=1)
        
        self.custom_disclaimer_text = tk.Text(disclaimer_frame, height=6, width=60, 
                                            bg='#3c3c3c', fg='#ffffff', font=('Segoe UI', 9),
                                            wrap=tk.WORD, borderwidth=1, relief='solid')
        self.custom_disclaimer_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        disclaimer_frame.grid_rowconfigure(0, weight=1)
        disclaimer_frame.grid_columnconfigure(0, weight=1)
        
        # Insert current custom disclaimer
        self.custom_disclaimer_text.insert(tk.END, self.temp_settings["report_templates"]["custom_disclaimer"])
    
    def create_ui_tab(self):
        """Create the UI settings tab."""
        frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(frame, text="Interface")
        
        # Theme Settings
        theme_frame = ttk.LabelFrame(frame, text="Theme & Appearance", padding="10")
        theme_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        
        ttk.Label(theme_frame, text="Theme:").grid(row=0, column=0, sticky=tk.W, pady=2, padx=(0, 10))
        self.theme_var = tk.StringVar(value=self.temp_settings["theme"])
        theme_combo = ttk.Combobox(theme_frame, textvariable=self.theme_var, 
                                  values=["dark", "light"], state="readonly", width=15)
        theme_combo.grid(row=0, column=1, sticky=tk.W, pady=2)
        
        # Font Settings
        font_frame = ttk.LabelFrame(frame, text="Font Settings", padding="10")
        font_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        
        ttk.Label(font_frame, text="Interface Font:").grid(row=0, column=0, sticky=tk.W, pady=2, padx=(0, 10))
        self.font_family_var = tk.StringVar(value=self.temp_settings["font_family"])
        font_combo = ttk.Combobox(font_frame, textvariable=self.font_family_var, 
                                 values=["Segoe UI", "Arial", "Tahoma"], state="readonly", width=15)
        font_combo.grid(row=0, column=1, sticky=tk.W, pady=2)
        
        ttk.Label(font_frame, text="Hash Font:").grid(row=1, column=0, sticky=tk.W, pady=2, padx=(0, 10))
        self.hash_font_var = tk.StringVar(value=self.temp_settings["hash_font_family"])
        hash_font_combo = ttk.Combobox(font_frame, textvariable=self.hash_font_var, 
                                      values=["Consolas", "Courier New", "Monaco"], state="readonly", width=15)
        hash_font_combo.grid(row=1, column=1, sticky=tk.W, pady=2)
        
        # Window Settings
        window_frame = ttk.LabelFrame(frame, text="Window Settings", padding="10")
        window_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        
        self.remember_position_var = tk.BooleanVar(value=self.temp_settings["remember_window_position"])
        ttk.Checkbutton(window_frame, text="Remember window position", variable=self.remember_position_var).grid(row=0, column=0, sticky=tk.W, pady=2)
    
    def create_advanced_tab(self):
        """Create the advanced settings tab."""
        frame = ttk.Frame(self.notebook, padding="15")
        self.notebook.add(frame, text="Advanced")
        
        # Network & Security
        network_frame = ttk.LabelFrame(frame, text="Network & Security", padding="10")
        network_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        
        self.verify_network_var = tk.BooleanVar(value=self.temp_settings["verify_network_files"])
        ttk.Checkbutton(network_frame, text="Verify network files", variable=self.verify_network_var).grid(row=0, column=0, sticky=tk.W, pady=2)
        
        self.warn_large_var = tk.BooleanVar(value=self.temp_settings["warn_large_files"])
        ttk.Checkbutton(network_frame, text="Warn before processing large files", variable=self.warn_large_var).grid(row=1, column=0, sticky=tk.W, pady=2)
        
        # Logging Settings
        logging_frame = ttk.LabelFrame(frame, text="Logging Settings", padding="10")
        logging_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        
        self.enable_logging_var = tk.BooleanVar(value=self.temp_settings["enable_logging"])
        ttk.Checkbutton(logging_frame, text="Enable logging", variable=self.enable_logging_var).grid(row=0, column=0, sticky=tk.W, pady=2)
        
        ttk.Label(logging_frame, text="Log Level:").grid(row=1, column=0, sticky=tk.W, pady=2, padx=(0, 10))
        self.log_level_var = tk.StringVar(value=self.temp_settings["log_level"])
        log_combo = ttk.Combobox(logging_frame, textvariable=self.log_level_var, 
                                values=["DEBUG", "INFO", "WARNING", "ERROR"], state="readonly", width=15)
        log_combo.grid(row=1, column=1, sticky=tk.W, pady=2)
        
        # Backup Settings
        backup_frame = ttk.LabelFrame(frame, text="Backup & Recovery", padding="10")
        backup_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        
        self.auto_save_var = tk.BooleanVar(value=self.temp_settings["auto_save_results"])
        ttk.Checkbutton(backup_frame, text="Auto-save results", variable=self.auto_save_var).grid(row=0, column=0, sticky=tk.W, pady=2)
        
        self.backup_settings_var = tk.BooleanVar(value=self.temp_settings["backup_settings"])
        ttk.Checkbutton(backup_frame, text="Backup settings", variable=self.backup_settings_var).grid(row=1, column=0, sticky=tk.W, pady=2)
    
    def save_settings(self):
        """Save the current settings."""
        try:
            # Update temporary settings with current values
            # General Tab
            for key, var in self.algo_vars.items():
                self.temp_settings["default_algorithms"][key] = var.get()
            
            self.temp_settings["skip_duplicate_files"] = self.skip_duplicates_var.get()
            self.temp_settings["process_hidden_files"] = self.process_hidden_var.get()
            self.temp_settings["follow_symlinks"] = self.follow_symlinks_var.get()
            
            for key, var in self.case_vars.items():
                self.temp_settings["default_case_info"][key] = var.get()
            
            # Performance Tab
            self.temp_settings["buffer_size"] = int(self.buffer_size_var.get()) * 1024
            self.temp_settings["max_memory_usage"] = int(self.max_memory_var.get())
            self.temp_settings["enable_multithreading"] = self.enable_threading_var.get()
            self.temp_settings["max_worker_threads"] = int(self.max_threads_var.get())
            self.temp_settings["large_file_threshold"] = int(self.large_file_var.get()) * 1073741824
            self.temp_settings["max_file_size"] = int(self.max_file_var.get()) * 1073741824
            
            # Export Tab
            self.temp_settings["default_export_format"] = self.export_format_var.get()
            self.temp_settings["auto_generate_filename"] = self.auto_filename_var.get()
            self.temp_settings["include_metadata"] = self.include_metadata_var.get()
            self.temp_settings["report_templates"]["include_system_info"] = self.include_system_info_var.get()
            self.temp_settings["report_templates"]["include_processing_stats"] = self.include_stats_var.get()
            self.temp_settings["report_templates"]["include_verification_instructions"] = self.include_verification_var.get()
            self.temp_settings["report_templates"]["custom_disclaimer"] = self.custom_disclaimer_text.get(1.0, tk.END).strip()
            
            # UI Tab
            self.temp_settings["theme"] = self.theme_var.get()
            self.temp_settings["font_family"] = self.font_family_var.get()
            self.temp_settings["hash_font_family"] = self.hash_font_var.get()
            self.temp_settings["remember_window_position"] = self.remember_position_var.get()
            
            # Advanced Tab
            self.temp_settings["verify_network_files"] = self.verify_network_var.get()
            self.temp_settings["warn_large_files"] = self.warn_large_var.get()
            self.temp_settings["enable_logging"] = self.enable_logging_var.get()
            self.temp_settings["log_level"] = self.log_level_var.get()
            self.temp_settings["auto_save_results"] = self.auto_save_var.get()
            self.temp_settings["backup_settings"] = self.backup_settings_var.get()
            
            # Apply settings to settings manager
            self.settings_manager.current_settings = self.temp_settings.copy()
            
            # Save to file
            if self.settings_manager.save_settings():
                messagebox.showinfo("Settings Saved", "Settings have been saved successfully.")
                self.dialog.destroy()
            else:
                messagebox.showerror("Save Error", "Failed to save settings to file.")
                
        except ValueError as e:
            messagebox.showerror("Invalid Input", f"Please check your input values: {e}")
        except Exception as e:
            messagebox.showerror("Error", f"Error saving settings: {e}")
    
    def reset_to_defaults(self):
        """Reset all settings to default values."""
        if messagebox.askyesno("Reset Settings", "Are you sure you want to reset all settings to defaults?"):
            self.temp_settings = self.settings_manager.default_settings.copy()
            self.dialog.destroy()
            # Recreate dialog with default values
            new_dialog = SettingsDialog(self.parent, self.settings_manager)
    
    def export_settings(self):
        """Export current settings to a file."""
        file_path = filedialog.asksaveasfilename(
            title="Export Settings",
            defaultextension=".json",
            filetypes=[('JSON files', '*.json'), ('All files', '*.*')],
            initialname=f"forensic_hash_settings_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        )
        
        if file_path:
            if self.settings_manager.export_settings(file_path):
                messagebox.showinfo("Export Complete", f"Settings exported to:\n{file_path}")
            else:
                messagebox.showerror("Export Error", "Failed to export settings.")
    
    def import_settings(self):
        """Import settings from a file."""
        file_path = filedialog.askopenfilename(
            title="Import Settings",
            filetypes=[('JSON files', '*.json'), ('All files', '*.*')]
        )
        
        if file_path:
            if self.settings_manager.import_settings(file_path):
                messagebox.showinfo("Import Complete", "Settings imported successfully. Please restart the application for all changes to take effect.")
                self.dialog.destroy()
            else:
                messagebox.showerror("Import Error", "Failed to import settings. Please check the file format.") 