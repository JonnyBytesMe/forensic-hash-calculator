#!/usr/bin/env python3
"""
Forensic File Hash Calculator
Professional-grade digital forensics tool for file hash calculation and verification.

IMPORTANT DISCLAIMER:
This tool is intended for preliminary analysis and documentation assistance only.
Results should be validated by other means if to be used evidentially.
This is not a replacement for established forensic workflows and verification procedures.
Users are responsible for validation in their specific legal jurisdiction.

Author: Forensic Hash Calculator Team
Version: 1.0.0
License: MIT
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
from tkinterdnd2 import DND_FILES, TkinterDnD
import os
import sys
from datetime import datetime
import threading
from pathlib import Path
from typing import List, Dict, Optional
import time
import queue
import concurrent.futures
import psutil

# Import custom modules
try:
    from hash_calculator import HashCalculator
    from file_handler import FileHandler
    from report_generator import ReportGenerator
    from settings_manager import SettingsManager, SettingsDialog
    from logger import ForensicLogger, get_logger, setup_logging
except ImportError as e:
    print(f"Error importing modules: {e}")
    print("Please ensure all required modules are in the same directory.")
    # Continue without advanced features
    SettingsManager = None
    SettingsDialog = None
    ForensicLogger = None
    get_logger = lambda: None
    setup_logging = lambda x: None


class ForensicHashCalculator:
    """
    Main application class for the Forensic Hash Calculator.
    
    This application provides professional-grade file hash calculation
    capabilities for digital forensics investigations.
    """
    
    def __init__(self):
        """Initialize the forensic hash calculator application."""
        # Initialize settings first
        self.settings_manager = SettingsManager() if SettingsManager else None
        
        # Initialize logging
        self.logger = get_logger() if get_logger else None
        if self.logger and self.settings_manager:
            setup_logging(self.settings_manager.current_settings)
            self.logger.info("Application starting up")
        
        # Initialize drag-and-drop support
        self.root = TkinterDnD.Tk() if 'TkinterDnD' in globals() else tk.Tk()
        
        self.setup_window()
        self.setup_variables()
        self.setup_styling()
        self.setup_menu()
        self.setup_ui()
        self.setup_bindings()
        self.setup_drag_drop()
        
        # Initialize core components
        try:
            self.hash_calculator = HashCalculator()
            self.file_handler = FileHandler()
            self.report_generator = ReportGenerator()
            
            if self.logger:
                self.logger.info("Core components initialized successfully")
                
        except Exception as e:
            error_msg = f"Failed to initialize core components: {e}"
            if self.logger:
                self.logger.error(error_msg, exception=e)
            messagebox.showerror("Initialization Error", error_msg)
            sys.exit(1)
        
        # Application state
        self.current_files = []
        self.hash_results = []
        self.is_processing = False
        self.selected_file_items = {}  # Track file items in thumbnail list
        self.progress_queue = queue.Queue()
        
        # Performance monitoring
        self.start_time = time.time()
        self.memory_monitor = None
        
        # Load settings and apply them
        self.apply_settings()
        
        # Start background tasks
        self.start_background_tasks()
        
    def setup_window(self):
        """Configure the main application window."""
        self.root.title("Forensic File Hash Calculator v1.0.0 - Professional Edition")
        self.root.geometry("1200x900")
        self.root.minsize(1000, 700)
        
        # Professional dark theme configuration
        self.root.configure(bg='#1e1e1e')
        
        # Center the window on screen
        self.root.eval('tk::PlaceWindow . center')
        
        # Configure grid weights for responsive design
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
    def setup_variables(self):
        """Initialize tkinter variables for the application."""
        self.selected_algorithms = {
            'md5': tk.BooleanVar(value=True),
            'sha1': tk.BooleanVar(value=True),
            'sha256': tk.BooleanVar(value=True)
        }
        self.progress_var = tk.DoubleVar()
        self.file_progress_var = tk.DoubleVar()
        self.status_var = tk.StringVar(value="Ready for forensic hash calculation")
        self.file_count_var = tk.StringVar(value="No files selected")
        self.operation_var = tk.StringVar(value="")
        self.time_remaining_var = tk.StringVar(value="")
        
    def setup_styling(self):
        """Setup professional styling for forensic use."""
        style = ttk.Style()
        
        # Configure professional dark theme
        style.theme_use('clam')
        
        # Define professional color scheme
        colors = {
            'bg_primary': '#1e1e1e',      # Dark background
            'bg_secondary': '#2d2d2d',    # Slightly lighter background
            'bg_accent': '#3c3c3c',       # Accent background
            'fg_primary': '#ffffff',      # Primary text
            'fg_secondary': '#cccccc',    # Secondary text
            'accent_blue': '#0078d4',     # Professional blue
            'accent_green': '#107c10',    # Success green
            'accent_red': '#d13438',      # Error red
            'accent_orange': '#ff8c00'    # Warning orange
        }
        
        # Configure styles
        style.configure('Title.TLabel', 
                       font=('Segoe UI', 16, 'bold'),
                       foreground=colors['fg_primary'],
                       background=colors['bg_primary'])
        
        style.configure('Heading.TLabel',
                       font=('Segoe UI', 12, 'bold'),
                       foreground=colors['fg_primary'],
                       background=colors['bg_primary'])
        
        style.configure('Professional.TFrame',
                       background=colors['bg_secondary'],
                       relief='solid',
                       borderwidth=1)
        
        style.configure('Accent.TButton',
                       font=('Segoe UI', 10, 'bold'),
                       foreground='white',
                       background=colors['accent_blue'])
        
        style.map('Accent.TButton',
                 background=[('active', '#106ebe'), ('pressed', '#005a9e')])
        
        style.configure('Success.TButton',
                       background=colors['accent_green'])
        
        style.configure('Warning.TButton',
                       background=colors['accent_orange'])
        
        style.configure('Danger.TButton',
                       background=colors['accent_red'])
        
        # Configure treeview for professional look
        style.configure('Professional.Treeview',
                       background=colors['bg_secondary'],
                       foreground=colors['fg_primary'],
                       fieldbackground=colors['bg_secondary'],
                       font=('Consolas', 9))
        
        style.configure('Professional.Treeview.Heading',
                       background=colors['accent_blue'],
                       foreground='white',
                       font=('Segoe UI', 10, 'bold'))
        
    def setup_menu(self):
        """Create the application menu bar."""
        menubar = tk.Menu(self.root, bg='#2d2d2d', fg='white', activebackground='#0078d4')
        self.root.config(menu=menubar)
        
        # File Menu
        file_menu = tk.Menu(menubar, tearoff=0, bg='#2d2d2d', fg='white', activebackground='#0078d4')
        menubar.add_cascade(label="File", menu=file_menu)
        file_menu.add_command(label="Select File...", command=self.select_single_file, accelerator="Ctrl+O")
        file_menu.add_command(label="Select Multiple Files...", command=self.select_multiple_files, accelerator="Ctrl+Shift+O")
        file_menu.add_separator()
        file_menu.add_command(label="Export Report...", command=self.export_report, accelerator="Ctrl+E")
        file_menu.add_command(label="Save Hash List...", command=self.save_hash_list, accelerator="Ctrl+S")
        file_menu.add_separator()
        file_menu.add_command(label="Clear Results", command=self.clear_results, accelerator="Ctrl+R")
        file_menu.add_command(label="Clear File Selection", command=self.clear_file_selection, accelerator="Delete")
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.on_closing, accelerator="Alt+F4")
        
        # Tools Menu
        tools_menu = tk.Menu(menubar, tearoff=0, bg='#2d2d2d', fg='white', activebackground='#0078d4')
        menubar.add_cascade(label="Tools", menu=tools_menu)
        tools_menu.add_command(label="Verify Hash...", command=self.verify_hash, accelerator="Ctrl+V")
        tools_menu.add_command(label="Enhanced Verification...", command=self.enhanced_verify_hash, accelerator="Ctrl+Shift+V")
        tools_menu.add_command(label="Compare Files...", command=self.compare_files)
        tools_menu.add_separator()
        tools_menu.add_command(label="Batch Processing...", command=self.batch_processing)
        tools_menu.add_command(label="Process Directory...", command=lambda: self.process_directory(""))
        tools_menu.add_separator()
        tools_menu.add_command(label="Settings...", command=self.show_settings)
        
        # Help Menu
        help_menu = tk.Menu(menubar, tearoff=0, bg='#2d2d2d', fg='white', activebackground='#0078d4')
        menubar.add_cascade(label="Help", menu=help_menu)
        help_menu.add_command(label="User Guide", command=self.show_user_guide, accelerator="F1")
        help_menu.add_command(label="Forensic Standards", command=self.show_forensic_standards)
        help_menu.add_separator()
        help_menu.add_command(label="About", command=self.show_about)
        
    def setup_ui(self):
        """Create the main user interface with professional layout."""
        # Main container with dark theme
        main_frame = ttk.Frame(self.root, style='Professional.TFrame', padding="15")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        main_frame.grid_rowconfigure(2, weight=1)  # Results section expands
        main_frame.grid_columnconfigure(0, weight=1)
        
        # Title and disclaimer section
        self.create_header_section(main_frame)
        
        # Top section: File selection controls
        self.create_file_selection_section(main_frame)
        
        # Middle section: Results display (expandable)
        self.create_results_section(main_frame)
        
        # Bottom section: Progress and controls
        self.create_control_section(main_frame)
        
        # Status bar at bottom
        self.create_status_bar(main_frame)
        
    def create_header_section(self, parent):
        """Create the header with title and disclaimer."""
        header_frame = ttk.Frame(parent, style='Professional.TFrame', padding="10")
        header_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        header_frame.grid_columnconfigure(0, weight=1)
        
        # Main title
        title_label = ttk.Label(
            header_frame,
            text="🔒 FORENSIC FILE HASH CALCULATOR",
            style='Title.TLabel'
        )
        title_label.grid(row=0, column=0, pady=(0, 5))
        
        # Subtitle
        subtitle_label = ttk.Label(
            header_frame,
            text="Professional Digital Evidence Hash Calculation & Verification",
            font=('Segoe UI', 10),
            foreground='#cccccc',
            background='#2d2d2d'
        )
        subtitle_label.grid(row=1, column=0, pady=(0, 10))
        
        # Professional disclaimer
        disclaimer_frame = ttk.Frame(header_frame, relief='solid', borderwidth=2, padding="8")
        disclaimer_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(5, 0))
        disclaimer_frame.grid_columnconfigure(0, weight=1)
        
        disclaimer_text = (
            "⚠️ FORENSIC NOTICE: This tool provides preliminary hash analysis. "
            "Results must be independently verified for evidential use. "
            "Ensure proper chain of custody documentation."
        )
        
        disclaimer_label = ttk.Label(
            disclaimer_frame,
            text=disclaimer_text,
            font=('Segoe UI', 9, 'bold'),
            foreground='#ff8c00',
            background='#2d2d2d',
            wraplength=1000,
            justify="center"
        )
        disclaimer_label.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
    def create_file_selection_section(self, parent):
        """Create the enhanced file selection interface."""
        selection_frame = ttk.LabelFrame(parent, text="📁 File Selection", padding="15", style='Professional.TFrame')
        selection_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        selection_frame.grid_columnconfigure(0, weight=1)
        
        # File selection buttons
        button_frame = ttk.Frame(selection_frame)
        button_frame.grid(row=0, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        button_frame.grid_columnconfigure(2, weight=1)
        
        # Large primary selection button
        self.select_file_btn = ttk.Button(
            button_frame,
            text="📂 Select File(s)",
            command=self.select_single_file,
            style='Accent.TButton',
            width=20
        )
        self.select_file_btn.grid(row=0, column=0, padx=(0, 10))
        
        # Multiple files button
        self.select_multiple_btn = ttk.Button(
            button_frame,
            text="📁 Select Multiple Files",
            command=self.select_multiple_files,
            width=20
        )
        self.select_multiple_btn.grid(row=0, column=1, padx=(0, 10))
        
        # Directory selection button
        self.select_directory_btn = ttk.Button(
            button_frame,
            text="📂 Select Directory",
            command=self.select_directory,
            width=18
        )
        self.select_directory_btn.grid(row=0, column=2, padx=(0, 10))
        
        # Clear button
        self.clear_files_btn = ttk.Button(
            button_frame,
            text="🗑️ Clear All",
            command=self.clear_file_selection,
            style='Warning.TButton',
            width=15
        )
        self.clear_files_btn.grid(row=0, column=3, sticky=tk.E)
        
        # File count and size display
        count_frame = ttk.Frame(selection_frame)
        count_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        ttk.Label(count_frame, text="Files Selected:", font=('Segoe UI', 10, 'bold'), 
                 foreground='#cccccc', background='#2d2d2d').grid(row=0, column=0, sticky=tk.W)
        
        file_count_label = ttk.Label(count_frame, textvariable=self.file_count_var, 
                                   font=('Segoe UI', 10), foreground='#0078d4', background='#2d2d2d')
        file_count_label.grid(row=0, column=1, sticky=tk.W, padx=(10, 0))
        
        # Algorithm selection with professional styling
        algo_frame = ttk.LabelFrame(selection_frame, text="Hash Algorithms", padding="10")
        algo_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 10))
        
        algo_inner = ttk.Frame(algo_frame)
        algo_inner.grid(row=0, column=0, sticky=(tk.W, tk.E))
        
        ttk.Checkbutton(
            algo_inner,
            text="MD5",
            variable=self.selected_algorithms['md5'],
            style='Professional.TCheckbutton'
        ).grid(row=0, column=0, padx=(0, 30), sticky=tk.W)
        
        ttk.Checkbutton(
            algo_inner,
            text="SHA-1",
            variable=self.selected_algorithms['sha1'],
            style='Professional.TCheckbutton'
        ).grid(row=0, column=1, padx=(0, 30), sticky=tk.W)
        
        ttk.Checkbutton(
            algo_inner,
            text="SHA-256",
            variable=self.selected_algorithms['sha256'],
            style='Professional.TCheckbutton'
        ).grid(row=0, column=2, sticky=tk.W)
        
        # Thumbnail file list
        self.create_file_thumbnail_list(selection_frame)
        
    def create_file_thumbnail_list(self, parent):
        """Create a thumbnail list of selected files."""
        list_frame = ttk.LabelFrame(parent, text="Selected Files", padding="10")
        list_frame.grid(row=3, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(10, 0))
        list_frame.grid_rowconfigure(0, weight=1)
        list_frame.grid_columnconfigure(0, weight=1)
        
        # Create listbox with scrollbar
        list_container = ttk.Frame(list_frame)
        list_container.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        list_container.grid_rowconfigure(0, weight=1)
        list_container.grid_columnconfigure(0, weight=1)
        
        self.file_listbox = tk.Listbox(
            list_container,
            height=6,
            font=('Consolas', 9),
            bg='#2d2d2d',
            fg='#ffffff',
            selectbackground='#0078d4',
            selectforeground='white',
            borderwidth=0,
            highlightthickness=0
        )
        self.file_listbox.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Scrollbar for listbox
        list_scrollbar = ttk.Scrollbar(list_container, orient="vertical", command=self.file_listbox.yview)
        list_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        self.file_listbox.configure(yscrollcommand=list_scrollbar.set)
        
        # Context menu for file list
        self.create_file_list_context_menu()
        
        # Bind right-click to context menu
        self.file_listbox.bind("<Button-3>", self.show_file_context_menu)
        self.file_listbox.bind("<Double-Button-1>", self.show_file_details)
        
    def create_file_list_context_menu(self):
        """Create context menu for file list."""
        self.file_context_menu = tk.Menu(self.root, tearoff=0, bg='#2d2d2d', fg='white', activebackground='#0078d4')
        self.file_context_menu.add_command(label="📄 View Details", command=self.show_file_details)
        self.file_context_menu.add_command(label="🗑️ Remove File", command=self.remove_selected_file)
        self.file_context_menu.add_separator()
        self.file_context_menu.add_command(label="📂 Open Location", command=self.open_file_location)
        
    def create_results_section(self, parent):
        """Create the professional results display section."""
        results_frame = ttk.LabelFrame(parent, text="🔍 Hash Calculation Results", padding="15", style='Professional.TFrame')
        results_frame.grid(row=2, column=0, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 15))
        results_frame.grid_rowconfigure(0, weight=1)
        results_frame.grid_columnconfigure(0, weight=1)
        
        # Create professional treeview
        tree_frame = ttk.Frame(results_frame)
        tree_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        tree_frame.grid_rowconfigure(0, weight=1)
        tree_frame.grid_columnconfigure(0, weight=1)
        
        # Define columns for results
        columns = ("File", "Size", "MD5", "SHA1", "SHA256", "Status")
        self.results_tree = ttk.Treeview(
            tree_frame,
            columns=columns,
            show="headings",
            height=15,
            style='Professional.Treeview'
        )
        
        # Configure column headings and widths
        column_configs = {
            "File": {"width": 200, "anchor": "w"},
            "Size": {"width": 80, "anchor": "e"},
            "MD5": {"width": 250, "anchor": "w"},
            "SHA1": {"width": 280, "anchor": "w"},
            "SHA256": {"width": 350, "anchor": "w"},
            "Status": {"width": 120, "anchor": "center"}
        }
        
        for col, config in column_configs.items():
            self.results_tree.heading(col, text=col, anchor="w")
            self.results_tree.column(col, width=config["width"], anchor=config["anchor"], minwidth=50)
        
        # Scrollbars for results
        v_scrollbar_results = ttk.Scrollbar(tree_frame, orient="vertical", command=self.results_tree.yview)
        h_scrollbar_results = ttk.Scrollbar(tree_frame, orient="horizontal", command=self.results_tree.xview)
        
        self.results_tree.configure(yscrollcommand=v_scrollbar_results.set, xscrollcommand=h_scrollbar_results.set)
        
        # Grid layout for treeview and scrollbars
        self.results_tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        v_scrollbar_results.grid(row=0, column=1, sticky=(tk.N, tk.S))
        h_scrollbar_results.grid(row=1, column=0, sticky=(tk.W, tk.E))
        
        # Context menu for results
        self.create_results_context_menu()
        self.results_tree.bind("<Button-3>", self.show_results_context_menu)
        
    def create_results_context_menu(self):
        """Create context menu for results tree."""
        self.results_context_menu = tk.Menu(self.root, tearoff=0, bg='#2d2d2d', fg='white', activebackground='#0078d4')
        self.results_context_menu.add_command(label="📋 Copy MD5", command=lambda: self.copy_hash('MD5'))
        self.results_context_menu.add_command(label="📋 Copy SHA1", command=lambda: self.copy_hash('SHA1'))
        self.results_context_menu.add_command(label="📋 Copy SHA256", command=lambda: self.copy_hash('SHA256'))
        self.results_context_menu.add_separator()
        self.results_context_menu.add_command(label="💾 Save Results", command=self.save_selected_results)
        self.results_context_menu.add_command(label="🗑️ Remove Entry", command=self.remove_result_entry)
        
    def create_control_section(self, parent):
        """Create the control section with progress and buttons."""
        control_frame = ttk.Frame(parent, style='Professional.TFrame', padding="10")
        control_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        control_frame.grid_columnconfigure(1, weight=1)
        
        # Control buttons
        button_frame = ttk.Frame(control_frame)
        button_frame.grid(row=0, column=0, sticky=tk.W, padx=(0, 20))
        
        # Primary action button
        self.calculate_button = ttk.Button(
            button_frame,
            text="⚡ Calculate Hashes",
            command=self.calculate_hashes,
            style='Accent.TButton',
            width=20
        )
        self.calculate_button.grid(row=0, column=0, padx=(0, 10))
        
        # Secondary action buttons
        self.verify_button = ttk.Button(
            button_frame,
            text="🔍 Verify Hash",
            command=self.verify_hash,
            width=15
        )
        self.verify_button.grid(row=0, column=1, padx=(0, 10))
        
        self.export_button = ttk.Button(
            button_frame,
            text="📊 Save Report",
            command=self.export_report,
            style='Success.TButton',
            width=15
        )
        self.export_button.grid(row=0, column=2, padx=(0, 10))
        
        self.stop_button = ttk.Button(
            button_frame,
            text="⏹️ Cancel",
            command=self.stop_processing,
            style='Danger.TButton',
            state="disabled",
            width=12
        )
        self.stop_button.grid(row=0, column=3)
        
        # Progress section
        progress_frame = ttk.LabelFrame(control_frame, text="Progress", padding="10")
        progress_frame.grid(row=0, column=1, sticky=(tk.W, tk.E), padx=(20, 0))
        progress_frame.grid_columnconfigure(0, weight=1)
        
        # Overall progress
        ttk.Label(progress_frame, text="Overall Progress:", font=('Segoe UI', 9), 
                 foreground='#cccccc', background='#2d2d2d').grid(row=0, column=0, sticky=tk.W)
        
        self.progress_bar = ttk.Progressbar(
            progress_frame,
            variable=self.progress_var,
            mode='determinate',
            length=300,
            style='Professional.Horizontal.TProgressbar'
        )
        self.progress_bar.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(5, 10))
        
        # File progress
        ttk.Label(progress_frame, text="Current File:", font=('Segoe UI', 9), 
                 foreground='#cccccc', background='#2d2d2d').grid(row=2, column=0, sticky=tk.W)
        
        self.file_progress_bar = ttk.Progressbar(
            progress_frame,
            variable=self.file_progress_var,
            mode='determinate',
            length=300,
            style='Professional.Horizontal.TProgressbar'
        )
        self.file_progress_bar.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(5, 10))
        
        # Operation status
        operation_label = ttk.Label(progress_frame, textvariable=self.operation_var, 
                                   font=('Segoe UI', 9), foreground='#0078d4', background='#2d2d2d')
        operation_label.grid(row=4, column=0, sticky=tk.W)
        
        # Time remaining
        time_label = ttk.Label(progress_frame, textvariable=self.time_remaining_var, 
                              font=('Segoe UI', 9), foreground='#107c10', background='#2d2d2d')
        time_label.grid(row=5, column=0, sticky=tk.W)
        
    def create_status_bar(self, parent):
        """Create the professional status bar."""
        status_frame = ttk.Frame(parent, relief='sunken', borderwidth=1, padding="5")
        status_frame.grid(row=4, column=0, sticky=(tk.W, tk.E))
        status_frame.grid_columnconfigure(0, weight=1)
        
        status_label = ttk.Label(
            status_frame,
            textvariable=self.status_var,
            font=('Segoe UI', 9),
            foreground='#cccccc',
            background='#1e1e1e'
        )
        status_label.grid(row=0, column=0, sticky=tk.W)
        
        # Version info on right side
        version_label = ttk.Label(
            status_frame,
            text="v1.0.0 Professional",
            font=('Segoe UI', 9),
            foreground='#666666',
            background='#1e1e1e'
        )
        version_label.grid(row=0, column=1, sticky=tk.E)
        
    def setup_bindings(self):
        """Setup keyboard shortcuts and event bindings."""
        self.root.bind('<Control-o>', lambda e: self.select_single_file())
        self.root.bind('<Control-O>', lambda e: self.select_multiple_files())
        self.root.bind('<Control-d>', lambda e: self.select_directory())
        self.root.bind('<Control-v>', lambda e: self.verify_hash())
        self.root.bind('<Control-Shift-V>', lambda e: self.enhanced_verify_hash())
        self.root.bind('<Control-e>', lambda e: self.export_report())
        self.root.bind('<Control-s>', lambda e: self.save_hash_list())
        self.root.bind('<Control-r>', lambda e: self.clear_results())
        self.root.bind('<Control-comma>', lambda e: self.show_settings())
        self.root.bind('<Delete>', lambda e: self.clear_file_selection())
        self.root.bind('<F1>', lambda e: self.show_user_guide())
        self.root.bind('<F5>', lambda e: self.calculate_hashes())
        self.root.bind('<Escape>', lambda e: self.stop_processing())
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        
    # File selection methods
    def select_single_file(self):
        """Select a single file for hash calculation."""
        try:
            file_path = self.file_handler.select_single_file()
            if file_path:
                self.current_files = [file_path]
                self.update_file_display()
                self.status_var.set(f"Selected file: {Path(file_path).name}")
            else:
                self.status_var.set("File selection cancelled")
        except Exception as e:
            messagebox.showerror("Error", f"Error selecting file: {e}")
            self.status_var.set("Error in file selection")
    
    def select_multiple_files(self):
        """Select multiple files for hash calculation."""
        try:
            file_paths = self.file_handler.select_multiple_files()
            if file_paths:
                self.current_files = file_paths
                self.update_file_display()
                self.status_var.set(f"Selected {len(file_paths)} files")
            else:
                self.status_var.set("File selection cancelled")
        except Exception as e:
            messagebox.showerror("Error", f"Error selecting files: {e}")
            self.status_var.set("Error in file selection")
    
    def select_directory(self):
        """Select a directory for processing."""
        directory = filedialog.askdirectory(
            title="Select Directory to Process",
            mustexist=True
        )
        if directory:
            self.process_directory(directory)
    
    def clear_file_selection(self):
        """Clear all selected files."""
        self.current_files.clear()
        self.update_file_display()
        self.clear_results()
        self.status_var.set("File selection cleared")
    
    def clear_results(self):
        """Clear the results display."""
        try:
            for item in self.results_tree.get_children():
                self.results_tree.delete(item)
            self.hash_results.clear()
            self.status_var.set("Results cleared")
        except Exception as e:
            if self.logger:
                self.logger.debug(f"Error clearing results: {e}")
    
    def update_file_display(self):
        """Update the file display with thumbnail list."""
        # Clear existing listbox items
        self.file_listbox.delete(0, tk.END)
        self.selected_file_items.clear()
        
        if not self.current_files:
            self.file_count_var.set("No files selected")
            return
        
        file_count = len(self.current_files)
        total_size = 0
        
        # Add files to listbox and calculate total size
        for i, file_path in enumerate(self.current_files):
            try:
                file_size = Path(file_path).stat().st_size
                total_size += file_size
                
                # Format display text
                file_name = Path(file_path).name
                size_formatted = self.file_handler.format_file_size(file_size)
                display_text = f"{file_name} ({size_formatted})"
                
                self.file_listbox.insert(tk.END, display_text)
                self.selected_file_items[i] = file_path
                
            except Exception as e:
                display_text = f"{Path(file_path).name} (Error: {e})"
                self.file_listbox.insert(tk.END, display_text)
                self.selected_file_items[i] = file_path
        
        total_size_formatted = self.file_handler.format_file_size(total_size)
        self.file_count_var.set(f"{file_count} file{'s' if file_count != 1 else ''} ({total_size_formatted})")
        
    # Context menu handlers
    def show_file_context_menu(self, event):
        """Show context menu for file list."""
        try:
            selection = self.file_listbox.curselection()
            if selection:
                self.file_context_menu.post(event.x_root, event.y_root)
        except Exception:
            pass
    
    def show_results_context_menu(self, event):
        """Show context menu for results tree."""
        try:
            item = self.results_tree.identify_row(event.y)
            if item:
                self.results_tree.selection_set(item)
                self.results_context_menu.post(event.x_root, event.y_root)
        except Exception:
            pass
    
    def show_file_details(self, event=None):
        """Show detailed file information."""
        selection = self.file_listbox.curselection()
        if selection:
            index = selection[0]
            if index in self.selected_file_items:
                file_path = self.selected_file_items[index]
                file_info = self.file_handler.get_file_info(file_path)
                
                # Create details dialog
                details_dialog = tk.Toplevel(self.root)
                details_dialog.title(f"File Details - {file_info['file_name']}")
                details_dialog.geometry("500x400")
                details_dialog.configure(bg='#2d2d2d')
                
                # Add file details here (implementation can be expanded)
                ttk.Label(details_dialog, text=f"File: {file_info['file_name']}", 
                         font=('Segoe UI', 12, 'bold')).pack(pady=10)
                
    def remove_selected_file(self):
        """Remove selected file from list."""
        selection = self.file_listbox.curselection()
        if selection:
            index = selection[0]
            if index in self.selected_file_items:
                file_path = self.selected_file_items[index]
                self.current_files.remove(file_path)
                self.update_file_display()
                self.status_var.set("File removed from selection")
    
    def open_file_location(self):
        """Open file location in explorer."""
        selection = self.file_listbox.curselection()
        if selection:
            index = selection[0]
            if index in self.selected_file_items:
                file_path = self.selected_file_items[index]
                try:
                    if os.name == 'nt':  # Windows
                        os.startfile(os.path.dirname(file_path))
                    else:  # macOS/Linux
                        os.system(f'open "{os.path.dirname(file_path)}"')
                except Exception as e:
                    messagebox.showerror("Error", f"Cannot open location: {e}")
    
    def copy_hash(self, algorithm):
        """Copy hash value to clipboard."""
        selection = self.results_tree.selection()
        if selection:
            item = selection[0]
            values = self.results_tree.item(item, 'values')
            if algorithm == 'MD5' and len(values) > 2:
                hash_value = values[2]
            elif algorithm == 'SHA1' and len(values) > 3:
                hash_value = values[3]
            elif algorithm == 'SHA256' and len(values) > 4:
                hash_value = values[4]
            else:
                return
            
            self.root.clipboard_clear()
            self.root.clipboard_append(hash_value)
            self.status_var.set(f"{algorithm} hash copied to clipboard")
    
    def save_selected_results(self):
        """Save selected results to file."""
        # Implementation for saving selected results
        self.status_var.set("Save selected results functionality to be implemented")
    
    def remove_result_entry(self):
        """Remove selected result entry."""
        selection = self.results_tree.selection()
        if selection:
            for item in selection:
                self.results_tree.delete(item)
            self.status_var.set("Result entry removed")
    
    def calculate_hashes(self):
        """Calculate hashes for selected files."""
        if not self.current_files:
            messagebox.showwarning("No Files", "Please select files to process first.")
            return
        
        # Check which algorithms are selected
        selected_algos = []
        for algo, var in self.selected_algorithms.items():
            if var.get():
                selected_algos.append(algo)
        
        if not selected_algos:
            messagebox.showwarning("No Algorithms", "Please select at least one hash algorithm.")
            return
        
        self.status_var.set(f"Starting hash calculation for {len(self.current_files)} files...")
        
    def stop_processing(self):
        """Stop the current processing operation."""
        if self.is_processing:
            self.status_var.set("Stopping operation...")
    
    def verify_hash(self):
        """Verify a hash against a file."""
        # Create verification dialog
        verify_dialog = tk.Toplevel(self.root)
        verify_dialog.title("Hash Verification")
        verify_dialog.geometry("600x500")
        verify_dialog.configure(bg='#2d2d2d')
        verify_dialog.resizable(True, True)
        verify_dialog.grab_set()  # Make dialog modal
        
        # Center the dialog
        verify_dialog.transient(self.root)
        
        main_frame = ttk.Frame(verify_dialog, style='Professional.TFrame', padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        verify_dialog.grid_rowconfigure(0, weight=1)
        verify_dialog.grid_columnconfigure(0, weight=1)
        main_frame.grid_columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="🔍 Hash Verification Tool", style='Heading.TLabel')
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # File selection
        ttk.Label(main_frame, text="File to verify:", foreground='#cccccc', background='#2d2d2d').grid(row=1, column=0, sticky=tk.W, pady=(0, 5))
        
        file_frame = ttk.Frame(main_frame)
        file_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 15))
        file_frame.grid_columnconfigure(0, weight=1)
        
        file_path_var = tk.StringVar()
        file_entry = ttk.Entry(file_frame, textvariable=file_path_var, state="readonly", width=50)
        file_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 10))
        
        def select_verify_file():
            file_path = self.file_handler.select_single_file()
            if file_path:
                file_path_var.set(file_path)
        
        ttk.Button(file_frame, text="Browse...", command=select_verify_file).grid(row=0, column=1)
        
        # Algorithm selection
        ttk.Label(main_frame, text="Hash Algorithm:", foreground='#cccccc', background='#2d2d2d').grid(row=3, column=0, sticky=tk.W, pady=(0, 5))
        
        algorithm_var = tk.StringVar(value="sha256")
        algorithm_combo = ttk.Combobox(main_frame, textvariable=algorithm_var, values=["md5", "sha1", "sha256"], state="readonly", width=20)
        algorithm_combo.grid(row=4, column=0, sticky=tk.W, pady=(0, 15))
        
        # Expected hash input
        ttk.Label(main_frame, text="Expected Hash Value:", foreground='#cccccc', background='#2d2d2d').grid(row=5, column=0, sticky=tk.W, pady=(0, 5))
        
        expected_hash_var = tk.StringVar()
        hash_entry = ttk.Entry(main_frame, textvariable=expected_hash_var, width=70, font=('Consolas', 9))
        hash_entry.grid(row=6, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 15))
        
        # Results area
        ttk.Label(main_frame, text="Verification Results:", foreground='#cccccc', background='#2d2d2d').grid(row=7, column=0, sticky=tk.W, pady=(0, 5))
        
        result_text = tk.Text(main_frame, height=12, width=70, state=tk.DISABLED, 
                             bg='#3c3c3c', fg='#ffffff', font=('Consolas', 9),
                             wrap=tk.WORD, borderwidth=0, highlightthickness=0)
        result_scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=result_text.yview)
        result_text.configure(yscrollcommand=result_scrollbar.set)
        
        result_text.grid(row=8, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 15))
        result_scrollbar.grid(row=8, column=2, sticky=(tk.N, tk.S), pady=(0, 15))
        main_frame.grid_rowconfigure(8, weight=1)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=9, column=0, columnspan=2, sticky=(tk.W, tk.E))
        
        def perform_verification():
            file_path = file_path_var.get()
            algorithm = algorithm_var.get()
            expected_hash = expected_hash_var.get().strip()
            
            if not file_path:
                messagebox.showwarning("Missing File", "Please select a file to verify.")
                return
            
            if not expected_hash:
                messagebox.showwarning("Missing Hash", "Please enter the expected hash value.")
                return
            
            # Clear previous results
            result_text.config(state=tk.NORMAL)
            result_text.delete(1.0, tk.END)
            
            try:
                result_text.insert(tk.END, f"🔍 Verifying {algorithm.upper()} hash for:\n")
                result_text.insert(tk.END, f"File: {Path(file_path).name}\n")
                result_text.insert(tk.END, f"Expected: {expected_hash.upper()}\n\n")
                result_text.insert(tk.END, "Calculating hash...\n")
                result_text.update()
                
                is_match, message = self.hash_calculator.verify_hash(file_path, expected_hash, algorithm)
                
                result_text.insert(tk.END, f"\n{message}\n\n")
                
                if is_match:
                    result_text.insert(tk.END, "✅ VERIFICATION PASSED: Hash values match!\n")
                    result_text.insert(tk.END, "The file integrity has been verified.\n")
                else:
                    result_text.insert(tk.END, "❌ VERIFICATION FAILED: Hash values do not match!\n")
                    result_text.insert(tk.END, "The file may have been modified or corrupted.\n")
                
                # Add timestamp
                result_text.insert(tk.END, f"\nVerification completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                
            except Exception as e:
                result_text.insert(tk.END, f"\nError during verification: {e}\n")
            
            result_text.config(state=tk.DISABLED)
        
        ttk.Button(button_frame, text="🔍 Verify Hash", command=perform_verification, style="Accent.TButton").grid(row=0, column=0, padx=(0, 10))
        ttk.Button(button_frame, text="Close", command=verify_dialog.destroy).grid(row=0, column=1)
        
        # Focus on hash entry
        hash_entry.focus()
        
    def export_report(self):
        """Export comprehensive forensic report with format selection."""
        if not self.hash_results:
            messagebox.showwarning("No Results", "No hash calculation results to export. Please calculate hashes first.")
            return
        
        # Create export dialog
        export_dialog = tk.Toplevel(self.root)
        export_dialog.title("Export Forensic Report")
        export_dialog.geometry("500x600")
        export_dialog.configure(bg='#2d2d2d')
        export_dialog.resizable(False, False)
        export_dialog.grab_set()
        export_dialog.transient(self.root)
        
        main_frame = ttk.Frame(export_dialog, style='Professional.TFrame', padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        main_frame.grid_columnconfigure(0, weight=1)
        
        # Title
        ttk.Label(main_frame, text="📊 Export Forensic Report", style='Heading.TLabel').grid(row=0, column=0, pady=(0, 20))
        
        # Format selection
        format_frame = ttk.LabelFrame(main_frame, text="Report Format", padding="10")
        format_frame.grid(row=1, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        
        format_var = tk.StringVar(value="html")
        formats = [
            ("HTML (Professional Web Report)", "html"),
            ("Text (Plain Text Document)", "txt"),
            ("CSV (Database Import)", "csv"),
            ("JSON (Programmatic Use)", "json")
        ]
        
        for i, (label, value) in enumerate(formats):
            ttk.Radiobutton(format_frame, text=label, variable=format_var, value=value).grid(row=i, column=0, sticky=tk.W, pady=2)
        
        # Case information
        case_frame = ttk.LabelFrame(main_frame, text="Case Information (Optional)", padding="10")
        case_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        case_frame.grid_columnconfigure(1, weight=1)
        
        case_vars = {}
        case_fields = [
            ("Case Number:", "case_number"),
            ("Case Name:", "case_name"),
            ("Investigator:", "investigator"),
            ("Organization:", "organization"),
            ("Evidence Item:", "evidence_item")
        ]
        
        for i, (label, field) in enumerate(case_fields):
            ttk.Label(case_frame, text=label, foreground='#cccccc', background='#2d2d2d').grid(row=i, column=0, sticky=tk.W, pady=2, padx=(0, 10))
            case_vars[field] = tk.StringVar()
            ttk.Entry(case_frame, textvariable=case_vars[field], width=30).grid(row=i, column=1, sticky=(tk.W, tk.E), pady=2)
        
        # Notes field
        ttk.Label(case_frame, text="Notes:", foreground='#cccccc', background='#2d2d2d').grid(row=len(case_fields), column=0, sticky=(tk.W, tk.N), pady=(5, 0), padx=(0, 10))
        notes_text = tk.Text(case_frame, height=3, width=30, bg='#3c3c3c', fg='#ffffff', 
                            font=('Segoe UI', 9), wrap=tk.WORD, borderwidth=1, relief='solid')
        notes_text.grid(row=len(case_fields), column=1, sticky=(tk.W, tk.E), pady=(5, 0))
        
        # Operator information
        operator_frame = ttk.LabelFrame(main_frame, text="Operator Information (Optional)", padding="10")
        operator_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
        operator_frame.grid_columnconfigure(1, weight=1)
        
        operator_vars = {}
        operator_fields = [
            ("Operator Name:", "name"),
            ("Operator ID:", "id"),
            ("Department:", "department"),
            ("Certification:", "certification")
        ]
        
        for i, (label, field) in enumerate(operator_fields):
            ttk.Label(operator_frame, text=label, foreground='#cccccc', background='#2d2d2d').grid(row=i, column=0, sticky=tk.W, pady=2, padx=(0, 10))
            operator_vars[field] = tk.StringVar()
            ttk.Entry(operator_frame, textvariable=operator_vars[field], width=30).grid(row=i, column=1, sticky=(tk.W, tk.E), pady=2)
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, pady=(15, 0))
        
        def preview_report():
            """Show a preview of the report before saving."""
            try:
                # Collect case and operator information
                case_info = {field: var.get().strip() for field, var in case_vars.items()}
                case_info['notes'] = notes_text.get(1.0, tk.END).strip()
                
                operator_info = {field: var.get().strip() for field, var in operator_vars.items()}
                
                # Generate preview report (text format for preview)
                preview_content = self.report_generator.generate_hash_report(
                    self.hash_results, 'txt', case_info, operator_info
                )
                
                # Create preview window
                preview_window = tk.Toplevel(export_dialog)
                preview_window.title("Report Preview")
                preview_window.geometry("800x600")
                preview_window.configure(bg='#2d2d2d')
                
                preview_text = scrolledtext.ScrolledText(
                    preview_window, 
                    font=('Consolas', 9),
                    bg='#3c3c3c',
                    fg='#ffffff',
                    wrap=tk.WORD,
                    state=tk.DISABLED
                )
                preview_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
                
                preview_text.config(state=tk.NORMAL)
                preview_text.insert(tk.END, preview_content)
                preview_text.config(state=tk.DISABLED)
                
            except Exception as e:
                messagebox.showerror("Preview Error", f"Error generating preview: {e}")
        
        def save_report():
            """Save the report to a file."""
            try:
                # Get selected format
                selected_format = format_var.get()
                
                # Collect case and operator information
                case_info = {field: var.get().strip() for field, var in case_vars.items()}
                case_info['notes'] = notes_text.get(1.0, tk.END).strip()
                
                operator_info = {field: var.get().strip() for field, var in operator_vars.items()}
                
                # Generate suggested filename
                suggested_filename = self.report_generator.get_suggested_filename(selected_format, case_info)
                
                # File save dialog
                file_extensions = {
                    'html': [('HTML files', '*.html'), ('All files', '*.*')],
                    'txt': [('Text files', '*.txt'), ('All files', '*.*')],
                    'csv': [('CSV files', '*.csv'), ('All files', '*.*')],
                    'json': [('JSON files', '*.json'), ('All files', '*.*')]
                }
                
                file_path = filedialog.asksaveasfilename(
                    title=f"Save {selected_format.upper()} Report",
                    defaultextension=f".{selected_format}",
                    filetypes=file_extensions[selected_format],
                    initialname=suggested_filename
                )
                
                if not file_path:
                    return
                
                # Generate report
                self.status_var.set(f"Generating {selected_format.upper()} report...")
                report_content = self.report_generator.generate_hash_report(
                    self.hash_results, selected_format, case_info, operator_info
                )
                
                # Save to file
                with open(file_path, 'w', encoding='utf-8') as f:
                    f.write(report_content)
                
                export_dialog.destroy()
                self.status_var.set(f"Report exported successfully: {Path(file_path).name}")
                messagebox.showinfo("Export Complete", f"Report exported successfully to:\n{file_path}")
                
            except Exception as e:
                messagebox.showerror("Export Error", f"Error exporting report: {e}")
                self.status_var.set("Report export failed")
        
        ttk.Button(button_frame, text="👁️ Preview", command=preview_report).grid(row=0, column=0, padx=(0, 10))
        ttk.Button(button_frame, text="💾 Save Report", command=save_report, style="Success.TButton").grid(row=0, column=1, padx=(0, 10))
        ttk.Button(button_frame, text="Cancel", command=export_dialog.destroy).grid(row=0, column=2)
        
    def save_hash_list(self):
        """Save hash list to a simple text file."""
        if not self.hash_results:
            messagebox.showwarning("No Results", "No hash results to save. Please calculate hashes first.")
            return
        
        try:
            # File save dialog
            file_path = filedialog.asksaveasfilename(
                title="Save Hash List",
                defaultextension=".txt",
                filetypes=[('Text files', '*.txt'), ('All files', '*.*')],
                initialname=f"hash_list_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            )
            
            if not file_path:
                return
            
            # Generate simple hash list
            lines = []
            lines.append(f"Hash List Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            lines.append(f"Software: {self.report_generator.software_name} v{self.report_generator.software_version}")
            lines.append("")
            lines.append("DISCLAIMER: Results should be validated by other means if used evidentially.")
            lines.append("")
            lines.append("-" * 80)
            
            for result in self.hash_results:
                if result.get('status') == 'completed':
                    hashes = result.get('hashes', {})
                    lines.append(f"File: {result.get('file_name', 'Unknown')}")
                    if 'md5' in hashes:
                        lines.append(f"MD5:    {hashes['md5']}")
                    if 'sha1' in hashes:
                        lines.append(f"SHA1:   {hashes['sha1']}")
                    if 'sha256' in hashes:
                        lines.append(f"SHA256: {hashes['sha256']}")
                    lines.append("")
            
            # Save to file
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write('\n'.join(lines))
            
            self.status_var.set(f"Hash list saved: {Path(file_path).name}")
            messagebox.showinfo("Save Complete", f"Hash list saved to:\n{file_path}")
            
        except Exception as e:
            messagebox.showerror("Save Error", f"Error saving hash list: {e}")
            self.status_var.set("Hash list save failed")
            
    def compare_files(self):
        """Compare hashes of multiple files."""
        self.status_var.set("File comparison functionality to be implemented")
        
    def batch_processing(self):
        """Open batch processing dialog."""
        self.status_var.set("Batch processing dialog to be implemented")
        
    def show_settings(self):
        """Show application settings."""
        if self.settings_manager and SettingsDialog:
            try:
                dialog = SettingsDialog(self.root, self.settings_manager)
                # Settings are automatically saved when dialog closes successfully
                self.apply_settings()  # Reapply settings after potential changes
                if self.logger:
                    self.logger.info("Settings dialog opened")
            except Exception as e:
                error_msg = f"Failed to open settings dialog: {e}"
                if self.logger:
                    self.logger.error(error_msg, exception=e)
                messagebox.showerror("Settings Error", error_msg)
        else:
            self.status_var.set("Settings functionality not available")
        
    def show_user_guide(self):
        """Show user guide."""
        messagebox.showinfo("User Guide", "User guide functionality to be implemented")
        
    def show_forensic_standards(self):
        """Show forensic standards information."""
        messagebox.showinfo("Forensic Standards", "Forensic standards information to be implemented")
        
    def show_about(self):
        """Show about dialog."""
        about_text = """Forensic File Hash Calculator v1.0.0 Professional Edition

Professional-grade digital forensics tool for file hash calculation and verification.

Features:
• Forensic-quality hash calculations (MD5, SHA1, SHA256)
• Professional user interface designed for investigators
• Comprehensive error handling and validation
• Court-admissible report generation
• Chain of custody documentation support

⚠️ DISCLAIMER:
This tool is intended for preliminary analysis and documentation assistance only.
Results should be validated by other means if to be used evidentially.

© 2024 Forensic Hash Calculator Team
Licensed under MIT License"""
        
        messagebox.showinfo("About Forensic Hash Calculator", about_text)
        
    def setup_drag_drop(self):
        """Setup drag and drop functionality."""
        try:
            if 'TkinterDnD' in globals():
                # Enable drag and drop on file listbox
                self.file_listbox.drop_target_register(DND_FILES)
                self.file_listbox.dnd_bind('<<Drop>>', self.on_drop_files)
                
                # Enable drag and drop on main window
                self.root.drop_target_register(DND_FILES)
                self.root.dnd_bind('<<Drop>>', self.on_drop_files)
                
                if self.logger:
                    self.logger.info("Drag and drop functionality enabled")
            else:
                if self.logger:
                    self.logger.warning("Drag and drop not available - tkinterdnd2 not installed")
        except Exception as e:
            if self.logger:
                self.logger.error("Failed to setup drag and drop", exception=e)
    
    def on_drop_files(self, event):
        """Handle dropped files."""
        try:
            files = self.root.tk.splitlist(event.data)
            valid_files = []
            
            for file_path in files:
                path = Path(file_path)
                if path.is_file():
                    valid_files.append(str(path))
                elif path.is_dir():
                    # Ask user if they want to process directory
                    if messagebox.askyesno("Directory Dropped", 
                                         f"Process all files in directory:\n{path.name}?"):
                        self.process_directory(str(path))
                        return
            
            if valid_files:
                # Add to current files (or replace based on user preference)
                if messagebox.askyesno("Add Files", 
                                     f"Add {len(valid_files)} files to current selection?"):
                    self.current_files.extend(valid_files)
                else:
                    self.current_files = valid_files
                
                self.update_file_display()
                self.status_var.set(f"Added {len(valid_files)} files via drag and drop")
                
                if self.logger:
                    self.logger.info(f"Files added via drag and drop: {len(valid_files)}")
            
        except Exception as e:
            error_msg = f"Error processing dropped files: {e}"
            if self.logger:
                self.logger.error(error_msg, exception=e)
            messagebox.showerror("Drop Error", error_msg)
    
    def process_directory(self, directory_path: str):
        """Process all files in a directory."""
        try:
            # If no directory path provided, ask user to select one
            if not directory_path:
                directory_path = filedialog.askdirectory(
                    title="Select Directory to Process",
                    mustexist=True
                )
                if not directory_path:
                    return
            
            directory = Path(directory_path)
            
            # Create directory processing dialog
            dialog = tk.Toplevel(self.root)
            dialog.title("Directory Processing Options")
            dialog.geometry("500x400")
            dialog.configure(bg='#2d2d2d')
            dialog.grab_set()
            dialog.transient(self.root)
            
            main_frame = ttk.Frame(dialog, style='Professional.TFrame', padding="20")
            main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
            dialog.grid_rowconfigure(0, weight=1)
            dialog.grid_columnconfigure(0, weight=1)
            
            # Title
            ttk.Label(main_frame, text=f"📁 Process Directory", style='Heading.TLabel').grid(row=0, column=0, pady=(0, 20))
            ttk.Label(main_frame, text=f"Directory: {directory.name}", 
                     foreground='#cccccc', background='#2d2d2d').grid(row=1, column=0, pady=(0, 15))
            
            # Options
            options_frame = ttk.LabelFrame(main_frame, text="Processing Options", padding="10")
            options_frame.grid(row=2, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
            
            recursive_var = tk.BooleanVar(value=True)
            ttk.Checkbutton(options_frame, text="Include subdirectories", variable=recursive_var).grid(row=0, column=0, sticky=tk.W, pady=2)
            
            hidden_var = tk.BooleanVar(value=False)
            ttk.Checkbutton(options_frame, text="Include hidden files", variable=hidden_var).grid(row=1, column=0, sticky=tk.W, pady=2)
            
            # File type filter
            filter_frame = ttk.LabelFrame(main_frame, text="File Type Filter (optional)", padding="10")
            filter_frame.grid(row=3, column=0, sticky=(tk.W, tk.E), pady=(0, 15))
            
            filter_var = tk.StringVar()
            ttk.Label(filter_frame, text="Extensions (e.g., .jpg,.pdf,.doc):", 
                     foreground='#cccccc', background='#2d2d2d').grid(row=0, column=0, sticky=tk.W, pady=2)
            ttk.Entry(filter_frame, textvariable=filter_var, width=40).grid(row=1, column=0, sticky=(tk.W, tk.E), pady=2)
            
            # Buttons
            button_frame = ttk.Frame(main_frame)
            button_frame.grid(row=4, column=0, pady=(15, 0))
            
            def process_dir():
                try:
                    files = self._scan_directory(
                        directory, 
                        recursive=recursive_var.get(),
                        include_hidden=hidden_var.get(),
                        extensions=filter_var.get().strip()
                    )
                    
                    if files:
                        self.current_files = files
                        self.update_file_display()
                        self.status_var.set(f"Loaded {len(files)} files from directory")
                        
                        if self.logger:
                            self.logger.info(f"Directory processed: {len(files)} files found")
                    else:
                        messagebox.showinfo("No Files", "No matching files found in directory.")
                    
                    dialog.destroy()
                    
                except Exception as e:
                    error_msg = f"Error processing directory: {e}"
                    if self.logger:
                        self.logger.error(error_msg, exception=e)
                    messagebox.showerror("Directory Error", error_msg)
            
            ttk.Button(button_frame, text="Process", command=process_dir, style="Accent.TButton").grid(row=0, column=0, padx=(0, 10))
            ttk.Button(button_frame, text="Cancel", command=dialog.destroy).grid(row=0, column=1)
            
        except Exception as e:
            error_msg = f"Error setting up directory processing: {e}"
            if self.logger:
                self.logger.error(error_msg, exception=e)
            messagebox.showerror("Directory Error", error_msg)
    
    def _scan_directory(self, directory: Path, recursive: bool = True, 
                       include_hidden: bool = False, extensions: str = "") -> List[str]:
        """Scan directory for files."""
        files = []
        pattern = "**/*" if recursive else "*"
        
        # Parse extensions
        ext_filter = []
        if extensions:
            ext_filter = [ext.strip().lower() for ext in extensions.split(',') if ext.strip()]
            # Ensure extensions start with dot
            ext_filter = [ext if ext.startswith('.') else f'.{ext}' for ext in ext_filter]
        
        try:
            for path in directory.glob(pattern):
                if path.is_file():
                    # Check hidden files
                    if not include_hidden and path.name.startswith('.'):
                        continue
                    
                    # Check extension filter
                    if ext_filter and path.suffix.lower() not in ext_filter:
                        continue
                    
                    files.append(str(path))
        
        except Exception as e:
            if self.logger:
                self.logger.error(f"Error scanning directory {directory}", exception=e)
            raise
        
        return files
    
    def apply_settings(self):
        """Apply current settings to the application."""
        if not self.settings_manager:
            return
        
        try:
            settings = self.settings_manager.current_settings
            
            # Apply algorithm defaults
            if hasattr(self, 'selected_algorithms'):
                for algo, var in self.selected_algorithms.items():
                    var.set(settings.get(f"default_algorithms.{algo}", True))
            
            # Apply window geometry if remembered
            if settings.get("remember_window_position", True):
                geometry = settings.get("window_geometry", "1200x900")
                self.root.geometry(geometry)
            
            # Apply theme settings (basic implementation)
            if settings.get("theme") == "light":
                # Could implement light theme here
                pass
            
            if self.logger:
                self.logger.info("Settings applied successfully")
                
        except Exception as e:
            if self.logger:
                self.logger.error("Failed to apply settings", exception=e)
    
    def start_background_tasks(self):
        """Start background monitoring tasks."""
        try:
            # Start memory monitoring if enabled
            if self.settings_manager and self.settings_manager.get("enable_logging", True):
                self.start_memory_monitoring()
            
            # Start periodic progress queue processing
            self.process_progress_queue()
            
        except Exception as e:
            if self.logger:
                self.logger.error("Failed to start background tasks", exception=e)
    
    def start_memory_monitoring(self):
        """Start memory usage monitoring."""
        def monitor_memory():
            try:
                if psutil:
                    process = psutil.Process()
                    memory_info = process.memory_info()
                    memory_mb = memory_info.rss / (1024 * 1024)
                    
                    # Log if memory usage is high
                    max_memory = self.settings_manager.get("max_memory_usage", 512)
                    if memory_mb > max_memory:
                        if self.logger:
                            self.logger.warning(f"High memory usage: {memory_mb:.1f}MB")
                
            except Exception as e:
                if self.logger:
                    self.logger.debug(f"Memory monitoring error: {e}")
            
            # Schedule next check
            self.root.after(30000, monitor_memory)  # Check every 30 seconds
        
        # Start monitoring
        self.root.after(5000, monitor_memory)  # Start after 5 seconds
    
    def process_progress_queue(self):
        """Process progress updates from background threads."""
        try:
            while not self.progress_queue.empty():
                try:
                    progress_data = self.progress_queue.get_nowait()
                    self._handle_progress_update(progress_data)
                except queue.Empty:
                    break
        except Exception as e:
            if self.logger:
                self.logger.debug(f"Progress queue processing error: {e}")
        
        # Schedule next processing
        self.root.after(100, self.process_progress_queue)
    
    def _handle_progress_update(self, progress_data: Dict):
        """Handle progress update from background thread."""
        try:
            update_type = progress_data.get('type', 'unknown')
            
            if update_type == 'file_progress':
                self.file_progress_var.set(progress_data.get('progress', 0))
                self.operation_var.set(progress_data.get('message', ''))
            
            elif update_type == 'overall_progress':
                self.progress_var.set(progress_data.get('progress', 0))
                self.status_var.set(progress_data.get('message', ''))
            
            elif update_type == 'time_estimate':
                self.time_remaining_var.set(progress_data.get('estimate', ''))
            
            elif update_type == 'error':
                error_msg = progress_data.get('message', 'Unknown error')
                if self.logger:
                    self.logger.error(f"Background operation error: {error_msg}")
                
        except Exception as e:
            if self.logger:
                self.logger.debug(f"Progress update handling error: {e}")
    
    def enhanced_verify_hash(self):
        """Enhanced hash verification with auto-detection."""
        # Create enhanced verification dialog
        verify_dialog = tk.Toplevel(self.root)
        verify_dialog.title("Enhanced Hash Verification")
        verify_dialog.geometry("700x600")
        verify_dialog.configure(bg='#2d2d2d')
        verify_dialog.resizable(True, True)
        verify_dialog.grab_set()
        verify_dialog.transient(self.root)
        
        main_frame = ttk.Frame(verify_dialog, style='Professional.TFrame', padding="20")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        verify_dialog.grid_rowconfigure(0, weight=1)
        verify_dialog.grid_columnconfigure(0, weight=1)
        main_frame.grid_columnconfigure(1, weight=1)
        main_frame.grid_rowconfigure(5, weight=1)
        
        # Title
        ttk.Label(main_frame, text="🔍 Enhanced Hash Verification", style='Heading.TLabel').grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        # File selection with drag-drop zone
        file_frame = ttk.LabelFrame(main_frame, text="File Selection", padding="10")
        file_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 15))
        file_frame.grid_columnconfigure(0, weight=1)
        
        file_path_var = tk.StringVar()
        file_entry = ttk.Entry(file_frame, textvariable=file_path_var, state="readonly")
        file_entry.grid(row=0, column=0, sticky=(tk.W, tk.E), padx=(0, 10))
        
        def select_verify_file():
            file_path = self.file_handler.select_single_file()
            if file_path:
                file_path_var.set(file_path)
                # Auto-detect hash type if possible
                auto_detect_hash_type()
        
        ttk.Button(file_frame, text="Browse...", command=select_verify_file).grid(row=0, column=1)
        
        # Drag and drop zone
        drop_frame = tk.Frame(file_frame, bg='#3c3c3c', relief='dashed', bd=2, height=50)
        drop_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
        drop_frame.grid_columnconfigure(0, weight=1)
        
        drop_label = tk.Label(drop_frame, text="💾 Drag and drop file here", 
                             bg='#3c3c3c', fg='#cccccc', font=('Segoe UI', 10))
        drop_label.grid(row=0, column=0, pady=15)
        
        # Hash input with auto-detection
        hash_frame = ttk.LabelFrame(main_frame, text="Hash Verification", padding="10")
        hash_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 15))
        hash_frame.grid_columnconfigure(1, weight=1)
        
        ttk.Label(hash_frame, text="Expected Hash:", foreground='#cccccc', background='#2d2d2d').grid(row=0, column=0, sticky=tk.W, pady=2)
        
        expected_hash_var = tk.StringVar()
        hash_entry = ttk.Entry(hash_frame, textvariable=expected_hash_var, font=('Consolas', 9))
        hash_entry.grid(row=0, column=1, sticky=(tk.W, tk.E), pady=2, padx=(10, 0))
        
        # Algorithm selection with auto-detection
        ttk.Label(hash_frame, text="Algorithm:", foreground='#cccccc', background='#2d2d2d').grid(row=1, column=0, sticky=tk.W, pady=2)
        
        algorithm_var = tk.StringVar(value="auto")
        algorithm_combo = ttk.Combobox(hash_frame, textvariable=algorithm_var, 
                                      values=["auto", "md5", "sha1", "sha256"], state="readonly")
        algorithm_combo.grid(row=1, column=1, sticky=tk.W, pady=2, padx=(10, 0))
        
        def auto_detect_hash_type():
            """Auto-detect hash algorithm based on hash length."""
            hash_value = expected_hash_var.get().strip()
            if hash_value:
                hash_length = len(hash_value)
                if hash_length == 32:
                    algorithm_var.set("md5")
                elif hash_length == 40:
                    algorithm_var.set("sha1")
                elif hash_length == 64:
                    algorithm_var.set("sha256")
                else:
                    algorithm_var.set("auto")
        
        # Bind hash entry to auto-detection
        expected_hash_var.trace('w', lambda *args: auto_detect_hash_type())
        
        # Results with visual indicators
        results_frame = ttk.LabelFrame(main_frame, text="Verification Results", padding="10")
        results_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 15))
        results_frame.grid_rowconfigure(0, weight=1)
        results_frame.grid_columnconfigure(0, weight=1)
        
        result_text = tk.Text(results_frame, height=15, bg='#3c3c3c', fg='#ffffff', 
                             font=('Consolas', 9), wrap=tk.WORD, borderwidth=0, highlightthickness=0)
        result_scrollbar = ttk.Scrollbar(results_frame, orient="vertical", command=result_text.yview)
        result_text.configure(yscrollcommand=result_scrollbar.set)
        
        result_text.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        result_scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        
        # Visual result indicator
        result_indicator = tk.Label(results_frame, text="⏳ Ready", font=('Segoe UI', 12, 'bold'), 
                                   bg='#2d2d2d', fg='#cccccc')
        result_indicator.grid(row=1, column=0, pady=(10, 0))
        
        # Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=4, column=0, columnspan=2, pady=(15, 0))
        
        def perform_enhanced_verification():
            file_path = file_path_var.get()
            expected_hash = expected_hash_var.get().strip()
            algorithm = algorithm_var.get()
            
            if not file_path:
                messagebox.showwarning("Missing File", "Please select a file to verify.")
                return
            
            if not expected_hash:
                messagebox.showwarning("Missing Hash", "Please enter the expected hash value.")
                return
            
            # Clear previous results
            result_text.config(state=tk.NORMAL)
            result_text.delete(1.0, tk.END)
            result_indicator.config(text="⏳ Verifying...", fg='#ff8c00')
            
            try:
                # Auto-detect algorithm if needed
                if algorithm == "auto":
                    hash_length = len(expected_hash)
                    if hash_length == 32:
                        algorithm = "md5"
                    elif hash_length == 40:
                        algorithm = "sha1"
                    elif hash_length == 64:
                        algorithm = "sha256"
                    else:
                        result_text.insert(tk.END, "❌ Cannot auto-detect hash algorithm from length\n")
                        result_indicator.config(text="❌ Error", fg='#d13438')
                        result_text.config(state=tk.DISABLED)
                        return
                
                # Perform verification
                result_text.insert(tk.END, f"🔍 Enhanced Hash Verification\n")
                result_text.insert(tk.END, f"{'='*50}\n\n")
                result_text.insert(tk.END, f"File: {Path(file_path).name}\n")
                result_text.insert(tk.END, f"Algorithm: {algorithm.upper()}\n")
                result_text.insert(tk.END, f"Expected: {expected_hash.upper()}\n\n")
                result_text.insert(tk.END, "Calculating hash...\n")
                result_text.update()
                
                # Use hash calculator
                is_match, message = self.hash_calculator.verify_hash(file_path, expected_hash, algorithm)
                
                result_text.insert(tk.END, f"\nCalculated: {message.split()[-1] if ' ' in message else 'Error'}\n\n")
                
                if is_match:
                    result_text.insert(tk.END, "✅ VERIFICATION PASSED\n")
                    result_text.insert(tk.END, "Hash values match perfectly!\n")
                    result_text.insert(tk.END, "File integrity has been verified.\n")
                    result_indicator.config(text="✅ Match", fg='#107c10')
                else:
                    result_text.insert(tk.END, "❌ VERIFICATION FAILED\n")
                    result_text.insert(tk.END, "Hash values do not match!\n")
                    result_text.insert(tk.END, "File may have been modified or corrupted.\n")
                    result_indicator.config(text="❌ No Match", fg='#d13438')
                
                # Add additional context
                try:
                    file_info = self.file_handler.get_file_info(file_path)
                    result_text.insert(tk.END, f"\nFile Information:\n")
                    result_text.insert(tk.END, f"Size: {file_info['file_size_formatted']}\n")
                    result_text.insert(tk.END, f"Modified: {file_info['modification_date']}\n")
                except Exception:
                    pass
                
                result_text.insert(tk.END, f"\nVerification completed: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                
                # Log verification
                if self.logger:
                    self.logger.log_hash_verification(file_path, algorithm, expected_hash, 
                                                     message.split()[-1] if ' ' in message else 'Error', is_match)
                
            except Exception as e:
                result_text.insert(tk.END, f"\n❌ Error during verification: {e}\n")
                result_indicator.config(text="❌ Error", fg='#d13438')
                if self.logger:
                    self.logger.error(f"Hash verification error: {e}", exception=e)
            
            result_text.config(state=tk.DISABLED)
        
        ttk.Button(button_frame, text="🔍 Verify Hash", command=perform_enhanced_verification, style="Accent.TButton").grid(row=0, column=0, padx=(0, 10))
        ttk.Button(button_frame, text="📋 Copy Result", command=lambda: self.copy_to_clipboard(result_text.get(1.0, tk.END))).grid(row=0, column=1, padx=(0, 10))
        ttk.Button(button_frame, text="Close", command=verify_dialog.destroy).grid(row=0, column=2)
    
    def copy_to_clipboard(self, text: str):
        """Copy text to clipboard."""
        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            self.status_var.set("Copied to clipboard")
        except Exception as e:
            if self.logger:
                self.logger.error("Failed to copy to clipboard", exception=e)
    
    def save_window_state(self):
        """Save current window state to settings."""
        if self.settings_manager:
            try:
                geometry = self.root.geometry()
                self.settings_manager.set("window_geometry", geometry)
                self.settings_manager.save_settings()
            except Exception as e:
                if self.logger:
                    self.logger.debug(f"Failed to save window state: {e}")
    
    def on_closing(self):
        """Handle application closing."""
        try:
            if self.logger:
                self.logger.info("Application shutting down")
            
            # Save window state
            self.save_window_state()
            
            # Stop processing if active
            if self.is_processing:
                if messagebox.askquestion("Exit", "Processing is in progress. Are you sure you want to exit?") == "yes":
                    if self.logger:
                        self.logger.warning("Application closed during processing")
                    self.root.destroy()
            else:
                # Log session duration
                if self.logger:
                    session_duration = time.time() - self.start_time
                    self.logger.info(f"Session ended after {session_duration:.1f} seconds")
                
                self.root.destroy()
                
        except Exception as e:
            # Don't let logging errors prevent shutdown
            self.root.destroy()
            
    def run(self):
        """Start the application main loop."""
        try:
            if self.logger:
                self.logger.info("Application main loop starting")
            self.root.mainloop()
        except Exception as e:
            if self.logger:
                self.logger.critical("Critical error in main loop", exception=e)
            raise


def main():
    """Main entry point for the application."""
    try:
        app = ForensicHashCalculator()
        app.run()
    except Exception as e:
        print(f"Error starting application: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main() 