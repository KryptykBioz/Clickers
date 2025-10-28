"""
Desktop Auto-Clicker with Keyboard Support
A safe and easy-to-use auto-clicker that works across all desktop applications.
Now supports both mouse clicking and keyboard input!

Requirements:
pip install pyautogui pynput

Usage:
Run this script and use the GUI to control the auto-clicker.
Press F6 to start/stop, or use the GUI buttons.
"""

import tkinter as tk
from tkinter import ttk
import pyautogui
import threading
import time
import random
from pynput import keyboard

class AutoClicker:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Desktop Auto-Clicker")
        self.window.geometry("400x950")
        self.window.resizable(False, False)
        
        # Dark theme colors
        self.bg_color = "#1e1e1e"
        self.fg_color = "#e0e0e0"
        self.frame_bg = "#2d2d2d"
        self.accent_color = "#667eea"
        self.window.configure(bg=self.bg_color)
        
        # Auto-clicker state
        self.mouse_active = False
        self.key1_active = False
        self.key2_active = False
        self.key3_active = False
        self.click_count = 0
        self.key1_count = 0
        self.key2_count = 0
        self.key3_count = 0
        self.mouse_thread = None
        self.key1_thread = None
        self.key2_thread = None
        self.key3_thread = None
        
        # Set up PyAutoGUI safety
        pyautogui.FAILSAFE = True  # Move mouse to corner to stop
        
        # Create GUI
        self.create_widgets()
        
        # Set up keyboard listener for hotkey
        self.setup_hotkey()
        
        # Center window on screen
        self.center_window()
        
    def center_window(self):
        self.window.update_idletasks()
        width = self.window.winfo_width()
        height = self.window.winfo_height()
        x = (self.window.winfo_screenwidth() // 2) - (width // 2)
        y = (self.window.winfo_screenheight() // 2) - (height // 2)
        self.window.geometry(f'{width}x{height}+{x}+{y}')
        
    def create_widgets(self):
        # Configure ttk style for dark theme
        style = ttk.Style()
        style.theme_use('clam')
        style.configure('Dark.TSpinbox', 
                       fieldbackground=self.frame_bg,
                       background=self.frame_bg,
                       foreground=self.fg_color,
                       bordercolor=self.accent_color,
                       arrowcolor=self.fg_color)
        style.configure('Dark.TCombobox',
                       fieldbackground=self.frame_bg,
                       background=self.frame_bg,
                       foreground=self.fg_color,
                       bordercolor=self.accent_color,
                       arrowcolor=self.fg_color)
        style.map('Dark.TCombobox',
                 fieldbackground=[('readonly', self.frame_bg)],
                 selectbackground=[('readonly', self.accent_color)],
                 selectforeground=[('readonly', 'white')])
        
        # Title
        title_frame = tk.Frame(self.window, bg=self.bg_color)
        title_frame.pack(pady=20)
        
        title_label = tk.Label(
            title_frame,
            text="🖱️ Desktop Auto-Clicker",
            font=("Arial", 20, "bold"),
            bg=self.bg_color,
            fg=self.fg_color
        )
        title_label.pack()
        
        # Settings Frame
        settings_frame = tk.LabelFrame(
            self.window,
            text="Settings",
            font=("Arial", 12, "bold"),
            bg=self.frame_bg,
            fg=self.fg_color,
            padx=20,
            pady=15
        )
        settings_frame.pack(padx=20, pady=10, fill="x")
        
        # === MOUSE SETTINGS ===
        mouse_header = tk.Label(
            settings_frame,
            text="🖱️ Mouse Clicking",
            font=("Arial", 11, "bold"),
            bg=self.frame_bg,
            fg=self.accent_color
        )
        mouse_header.grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 5))
        
        # Enable mouse clicking checkbox
        self.enable_mouse_var = tk.BooleanVar(value=True)
        enable_mouse_check = tk.Checkbutton(
            settings_frame,
            text="Enable Mouse Clicking",
            variable=self.enable_mouse_var,
            font=("Arial", 10, "bold"),
            bg=self.frame_bg,
            fg=self.fg_color,
            activebackground=self.frame_bg,
            activeforeground=self.fg_color,
            selectcolor=self.frame_bg,
            cursor="hand2"
        )
        enable_mouse_check.grid(row=1, column=0, columnspan=2, sticky="w", pady=5)
        
        # Mouse interval setting
        mouse_interval_label = tk.Label(
            settings_frame,
            text="Click Interval (seconds):",
            font=("Arial", 10),
            bg=self.frame_bg,
            fg=self.fg_color
        )
        mouse_interval_label.grid(row=2, column=0, sticky="w", pady=5, padx=(20, 0))
        
        self.mouse_interval_var = tk.StringVar(value="1.0")
        self.mouse_interval_spinbox = ttk.Spinbox(
            settings_frame,
            from_=0.1,
            to=10.0,
            increment=0.1,
            textvariable=self.mouse_interval_var,
            width=10,
            font=("Arial", 10),
            style='Dark.TSpinbox'
        )
        self.mouse_interval_spinbox.grid(row=2, column=1, sticky="e", pady=5)
        
        # Mouse button setting
        button_label = tk.Label(
            settings_frame,
            text="Mouse Button:",
            font=("Arial", 10),
            bg=self.frame_bg,
            fg=self.fg_color
        )
        button_label.grid(row=3, column=0, sticky="w", pady=5, padx=(20, 0))
        
        self.button_var = tk.StringVar(value="left")
        button_combo = ttk.Combobox(
            settings_frame,
            textvariable=self.button_var,
            values=["left", "right", "middle"],
            state="readonly",
            width=8,
            font=("Arial", 10),
            style='Dark.TCombobox'
        )
        button_combo.grid(row=3, column=1, sticky="e", pady=5)
        
        # Coordinates setting
        coords_label = tk.Label(
            settings_frame,
            text="Click Coordinates:",
            font=("Arial", 10),
            bg=self.frame_bg,
            fg=self.fg_color
        )
        coords_label.grid(row=4, column=0, sticky="w", pady=5, padx=(20, 0))
        
        self.coords_var = tk.StringVar(value="Not set")
        coords_display = tk.Label(
            settings_frame,
            textvariable=self.coords_var,
            font=("Arial", 10),
            bg=self.frame_bg,
            fg=self.accent_color
        )
        coords_display.grid(row=4, column=1, sticky="e", pady=5)
        
        # Choose coordinates button
        choose_coords_btn = tk.Button(
            settings_frame,
            text="Choose Coordinates",
            command=self.choose_coordinates,
            font=("Arial", 9),
            bg=self.accent_color,
            fg="white",
            cursor="hand2",
            padx=10,
            pady=5,
            relief="flat",
            activebackground="#5568d3",
            activeforeground="white"
        )
        choose_coords_btn.grid(row=5, column=0, columnspan=2, pady=10, padx=(20, 0))
        
        # Randomize location checkbox and input
        location_frame = tk.Frame(settings_frame, bg=self.frame_bg)
        location_frame.grid(row=6, column=0, columnspan=2, pady=5, sticky="w", padx=(20, 0))
        
        self.randomize_location_var = tk.BooleanVar(value=False)
        randomize_location_check = tk.Checkbutton(
            location_frame,
            text="Randomize Location (±pixels):",
            variable=self.randomize_location_var,
            font=("Arial", 10),
            bg=self.frame_bg,
            fg=self.fg_color,
            activebackground=self.frame_bg,
            activeforeground=self.fg_color,
            selectcolor=self.frame_bg,
            cursor="hand2"
        )
        randomize_location_check.pack(side="left")
        
        self.location_radius_var = tk.StringVar(value="200")
        location_entry = tk.Entry(
            location_frame,
            textvariable=self.location_radius_var,
            width=6,
            font=("Arial", 10),
            bg=self.frame_bg,
            fg=self.fg_color,
            insertbackground=self.fg_color,
            relief="solid",
            borderwidth=1
        )
        location_entry.pack(side="left", padx=5)
        
        # === KEYBOARD SETTINGS ===
        keyboard_header = tk.Label(
            settings_frame,
            text="⌨️ Keyboard Pressing",
            font=("Arial", 11, "bold"),
            bg=self.frame_bg,
            fg=self.accent_color
        )
        keyboard_header.grid(row=7, column=0, columnspan=2, sticky="w", pady=(15, 5))
        
        # Enable keyboard pressing checkbox
        self.enable_keyboard_var = tk.BooleanVar(value=False)
        enable_keyboard_check = tk.Checkbutton(
            settings_frame,
            text="Enable Keyboard Pressing",
            variable=self.enable_keyboard_var,
            font=("Arial", 10, "bold"),
            bg=self.frame_bg,
            fg=self.fg_color,
            activebackground=self.frame_bg,
            activeforeground=self.fg_color,
            selectcolor=self.frame_bg,
            cursor="hand2"
        )
        enable_keyboard_check.grid(row=8, column=0, columnspan=2, sticky="w", pady=5)
        
        # Keyboard key setting
        key_label = tk.Label(
            settings_frame,
            text="Keyboard Keys (each with own interval):",
            font=("Arial", 10),
            bg=self.frame_bg,
            fg=self.fg_color
        )
        key_label.grid(row=9, column=0, columnspan=2, sticky="w", pady=(5, 2), padx=(20, 0))
        
        # Key selection frame
        key_selection_frame = tk.Frame(settings_frame, bg=self.frame_bg)
        key_selection_frame.grid(row=10, column=0, columnspan=2, sticky="w", padx=(20, 0))
        
        # Available keys
        available_keys = ["(none)", "space", "enter", "tab", "a", "b", "c", "d", "e", "f", "g", "h", "i", "j", "k", "l", "m", "n", "o", "p", "q", "r", "s", "t", "u", "v", "w", "x", "y", "z", "0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "up", "down", "left", "right", "esc", "shift", "ctrl", "alt"]
        
        # Key 1
        key1_frame = tk.Frame(key_selection_frame, bg=self.frame_bg)
        key1_frame.pack(anchor="w", pady=3)
        
        key1_label = tk.Label(
            key1_frame,
            text="Key 1:",
            font=("Arial", 9),
            bg=self.frame_bg,
            fg=self.fg_color,
            width=5,
            anchor="w"
        )
        key1_label.pack(side="left")
        
        self.key1_var = tk.StringVar(value="space")
        key1_combo = ttk.Combobox(
            key1_frame,
            textvariable=self.key1_var,
            values=available_keys,
            state="readonly",
            width=8,
            font=("Arial", 9),
            style='Dark.TCombobox'
        )
        key1_combo.pack(side="left", padx=(0, 10))
        
        interval1_label = tk.Label(
            key1_frame,
            text="Interval:",
            font=("Arial", 9),
            bg=self.frame_bg,
            fg=self.fg_color
        )
        interval1_label.pack(side="left")
        
        self.key1_interval_var = tk.StringVar(value="1.0")
        self.key1_interval_spinbox = ttk.Spinbox(
            key1_frame,
            from_=0.1,
            to=10.0,
            increment=0.1,
            textvariable=self.key1_interval_var,
            width=6,
            font=("Arial", 9),
            style='Dark.TSpinbox'
        )
        self.key1_interval_spinbox.pack(side="left", padx=5)
        
        sec1_label = tk.Label(
            key1_frame,
            text="s",
            font=("Arial", 9),
            bg=self.frame_bg,
            fg=self.fg_color
        )
        sec1_label.pack(side="left")
        
        # Key 2
        key2_frame = tk.Frame(key_selection_frame, bg=self.frame_bg)
        key2_frame.pack(anchor="w", pady=3)
        
        key2_label = tk.Label(
            key2_frame,
            text="Key 2:",
            font=("Arial", 9),
            bg=self.frame_bg,
            fg=self.fg_color,
            width=5,
            anchor="w"
        )
        key2_label.pack(side="left")
        
        self.key2_var = tk.StringVar(value="(none)")
        key2_combo = ttk.Combobox(
            key2_frame,
            textvariable=self.key2_var,
            values=available_keys,
            state="readonly",
            width=8,
            font=("Arial", 9),
            style='Dark.TCombobox'
        )
        key2_combo.pack(side="left", padx=(0, 10))
        
        interval2_label = tk.Label(
            key2_frame,
            text="Interval:",
            font=("Arial", 9),
            bg=self.frame_bg,
            fg=self.fg_color
        )
        interval2_label.pack(side="left")
        
        self.key2_interval_var = tk.StringVar(value="1.5")
        self.key2_interval_spinbox = ttk.Spinbox(
            key2_frame,
            from_=0.1,
            to=10.0,
            increment=0.1,
            textvariable=self.key2_interval_var,
            width=6,
            font=("Arial", 9),
            style='Dark.TSpinbox'
        )
        self.key2_interval_spinbox.pack(side="left", padx=5)
        
        sec2_label = tk.Label(
            key2_frame,
            text="s",
            font=("Arial", 9),
            bg=self.frame_bg,
            fg=self.fg_color
        )
        sec2_label.pack(side="left")
        
        # Key 3
        key3_frame = tk.Frame(key_selection_frame, bg=self.frame_bg)
        key3_frame.pack(anchor="w", pady=3)
        
        key3_label = tk.Label(
            key3_frame,
            text="Key 3:",
            font=("Arial", 9),
            bg=self.frame_bg,
            fg=self.fg_color,
            width=5,
            anchor="w"
        )
        key3_label.pack(side="left")
        
        self.key3_var = tk.StringVar(value="(none)")
        key3_combo = ttk.Combobox(
            key3_frame,
            textvariable=self.key3_var,
            values=available_keys,
            state="readonly",
            width=8,
            font=("Arial", 9),
            style='Dark.TCombobox'
        )
        key3_combo.pack(side="left", padx=(0, 10))
        
        interval3_label = tk.Label(
            key3_frame,
            text="Interval:",
            font=("Arial", 9),
            bg=self.frame_bg,
            fg=self.fg_color
        )
        interval3_label.pack(side="left")
        
        self.key3_interval_var = tk.StringVar(value="2.0")
        self.key3_interval_spinbox = ttk.Spinbox(
            key3_frame,
            from_=0.1,
            to=10.0,
            increment=0.1,
            textvariable=self.key3_interval_var,
            width=6,
            font=("Arial", 9),
            style='Dark.TSpinbox'
        )
        self.key3_interval_spinbox.pack(side="left", padx=5)
        
        sec3_label = tk.Label(
            key3_frame,
            text="s",
            font=("Arial", 9),
            bg=self.frame_bg,
            fg=self.fg_color
        )
        sec3_label.pack(side="left")
        
        # === COMMON SETTINGS ===
        common_header = tk.Label(
            settings_frame,
            text="⚙️ Common Options",
            font=("Arial", 11, "bold"),
            bg=self.frame_bg,
            fg=self.accent_color
        )
        common_header.grid(row=11, column=0, columnspan=2, sticky="w", pady=(15, 5))
        
        # Randomize interval checkbox
        self.randomize_var = tk.BooleanVar(value=False)
        randomize_check = tk.Checkbutton(
            settings_frame,
            text="Randomize Intervals (±20%)",
            variable=self.randomize_var,
            font=("Arial", 10),
            bg=self.frame_bg,
            fg=self.fg_color,
            activebackground=self.frame_bg,
            activeforeground=self.fg_color,
            selectcolor=self.frame_bg,
            cursor="hand2"
        )
        randomize_check.grid(row=12, column=0, columnspan=2, pady=5)
        
        settings_frame.columnconfigure(1, weight=1)
        
        # Store coordinates
        self.click_x = None
        self.click_y = None
        
        # Status Frame
        status_frame = tk.Frame(self.window, bg=self.bg_color)
        status_frame.pack(pady=10)
        
        self.status_label = tk.Label(
            status_frame,
            text="Status: Inactive",
            font=("Arial", 12, "bold"),
            bg="#3d3d3d",
            fg="#999",
            padx=20,
            pady=10,
            relief="flat"
        )
        self.status_label.pack()
        
        # Click counter
        counter_frame = tk.Frame(self.window, bg=self.bg_color)
        counter_frame.pack(pady=10)
        
        self.click_counter_label = tk.Label(
            counter_frame,
            text="Clicks: 0",
            font=("Arial", 11, "bold"),
            bg=self.bg_color,
            fg=self.accent_color
        )
        self.click_counter_label.pack(side="left", padx=8)
        
        self.key1_counter_label = tk.Label(
            counter_frame,
            text="Key1: 0",
            font=("Arial", 11, "bold"),
            bg=self.bg_color,
            fg="#f39c12"
        )
        self.key1_counter_label.pack(side="left", padx=8)
        
        self.key2_counter_label = tk.Label(
            counter_frame,
            text="Key2: 0",
            font=("Arial", 11, "bold"),
            bg=self.bg_color,
            fg="#e74c3c"
        )
        self.key2_counter_label.pack(side="left", padx=8)
        
        self.key3_counter_label = tk.Label(
            counter_frame,
            text="Key3: 0",
            font=("Arial", 11, "bold"),
            bg=self.bg_color,
            fg="#9b59b6"
        )
        self.key3_counter_label.pack(side="left", padx=8)
        
        # Control Buttons
        button_frame = tk.Frame(self.window, bg=self.bg_color)
        button_frame.pack(pady=15)
        
        self.start_button = tk.Button(
            button_frame,
            text="START",
            command=self.start_actions,
            font=("Arial", 12, "bold"),
            bg="#4CAF50",
            fg="white",
            width=12,
            height=2,
            relief="flat",
            cursor="hand2",
            activebackground="#45a049",
            activeforeground="white"
        )
        self.start_button.pack(side="left", padx=5)
        
        self.stop_button = tk.Button(
            button_frame,
            text="STOP",
            command=self.stop_actions,
            font=("Arial", 12, "bold"),
            bg="#f44336",
            fg="white",
            width=12,
            height=2,
            relief="flat",
            cursor="hand2",
            state="disabled",
            activebackground="#da190b",
            activeforeground="white"
        )
        self.stop_button.pack(side="left", padx=5)
        
        # Info Frame
        info_frame = tk.LabelFrame(
            self.window,
            text="ℹ️ Information",
            font=("Arial", 10, "bold"),
            bg=self.frame_bg,
            fg=self.fg_color,
            padx=15,
            pady=10
        )
        info_frame.pack(padx=20, pady=10, fill="x")
        
        self.info_text = tk.Label(
            info_frame,
            text="• Press F6 to start/stop all actions\n"
                 "• Move mouse to screen corner to emergency stop\n"
                 "• Enable one or both action types\n"
                 "• Each key runs independently on its own interval\n"
                 "• Mouse and all 3 keys can run simultaneously",
            font=("Arial", 9),
            bg=self.frame_bg,
            fg="#aaa",
            justify="left"
        )
        self.info_text.pack(anchor="w")
        
        # Initialize UI state
        self.update_status()
        
    def update_status(self):
        """Update status label based on active actions"""
        active_count = sum([self.mouse_active, self.key1_active, self.key2_active, self.key3_active])
        
        if active_count == 0:
            status_text = "Status: Inactive"
            bg_color = "#3d3d3d"
            fg_color = "#999"
        else:
            active_parts = []
            if self.mouse_active:
                active_parts.append("Mouse")
            if self.key1_active:
                active_parts.append("Key1")
            if self.key2_active:
                active_parts.append("Key2")
            if self.key3_active:
                active_parts.append("Key3")
            
            status_text = f"Status: Active - {', '.join(active_parts)}"
            bg_color = "#4CAF50"
            fg_color = "white"
        
        self.status_label.config(text=status_text, bg=bg_color, fg=fg_color)
    
    def setup_hotkey(self):
        def on_press(key):
            try:
                if key == keyboard.Key.f6:
                    self.toggle_actions()
            except:
                pass
        
        # Start keyboard listener in background
        listener = keyboard.Listener(on_press=on_press)
        listener.daemon = True
        listener.start()
    
    def choose_coordinates(self):
        # Create a transparent overlay window
        overlay = tk.Toplevel(self.window)
        overlay.attributes('-fullscreen', True)
        overlay.attributes('-alpha', 0.3)
        overlay.configure(bg='black')
        overlay.attributes('-topmost', True)
        
        # Instruction label
        instruction = tk.Label(
            overlay,
            text="Click anywhere on the screen to set coordinates\nPress ESC to cancel",
            font=("Arial", 20, "bold"),
            bg='black',
            fg='white'
        )
        instruction.place(relx=0.5, rely=0.5, anchor="center")
        
        def on_click(event):
            self.click_x = event.x_root
            self.click_y = event.y_root
            self.coords_var.set(f"({self.click_x}, {self.click_y})")
            overlay.destroy()
        
        def on_escape(event):
            overlay.destroy()
        
        overlay.bind('<Button-1>', on_click)
        overlay.bind('<Escape>', on_escape)
        overlay.focus_force()
        
    def mouse_loop(self):
        """Main loop for mouse clicking"""
        while self.mouse_active:
            try:
                interval = float(self.mouse_interval_var.get())
                if interval < 0.1:
                    interval = 0.1
                
                # Apply randomization if enabled
                if self.randomize_var.get():
                    variation = interval * 0.2
                    random_offset = random.uniform(-variation, variation)
                    interval = max(0.1, interval + random_offset)
                
                # Perform mouse click
                self.perform_mouse_action()
                
                # Update counter
                self.click_count += 1
                self.window.after(0, self.update_click_counter)
                
                # Wait for the interval
                time.sleep(interval)
                
            except pyautogui.FailSafeException:
                # User moved mouse to corner - emergency stop
                self.window.after(0, self.stop_actions)
                break
            except Exception as e:
                print(f"Mouse error: {e}")
                self.window.after(0, self.stop_actions)
                break
    
    def key1_loop(self):
        """Main loop for key 1 pressing"""
        while self.key1_active:
            try:
                interval = float(self.key1_interval_var.get())
                if interval < 0.1:
                    interval = 0.1
                
                # Apply randomization if enabled
                if self.randomize_var.get():
                    variation = interval * 0.2
                    random_offset = random.uniform(-variation, variation)
                    interval = max(0.1, interval + random_offset)
                
                # Perform keyboard press
                key = self.key1_var.get()
                if key != "(none)":
                    pyautogui.press(key)
                    
                    # Update counter
                    self.key1_count += 1
                    self.window.after(0, self.update_key1_counter)
                
                # Wait for the interval
                time.sleep(interval)
                
            except Exception as e:
                print(f"Key1 error: {e}")
                self.window.after(0, self.stop_actions)
                break
    
    def key2_loop(self):
        """Main loop for key 2 pressing"""
        while self.key2_active:
            try:
                interval = float(self.key2_interval_var.get())
                if interval < 0.1:
                    interval = 0.1
                
                # Apply randomization if enabled
                if self.randomize_var.get():
                    variation = interval * 0.2
                    random_offset = random.uniform(-variation, variation)
                    interval = max(0.1, interval + random_offset)
                
                # Perform keyboard press
                key = self.key2_var.get()
                if key != "(none)":
                    pyautogui.press(key)
                    
                    # Update counter
                    self.key2_count += 1
                    self.window.after(0, self.update_key2_counter)
                
                # Wait for the interval
                time.sleep(interval)
                
            except Exception as e:
                print(f"Key2 error: {e}")
                self.window.after(0, self.stop_actions)
                break
    
    def key3_loop(self):
        """Main loop for key 3 pressing"""
        while self.key3_active:
            try:
                interval = float(self.key3_interval_var.get())
                if interval < 0.1:
                    interval = 0.1
                
                # Apply randomization if enabled
                if self.randomize_var.get():
                    variation = interval * 0.2
                    random_offset = random.uniform(-variation, variation)
                    interval = max(0.1, interval + random_offset)
                
                # Perform keyboard press
                key = self.key3_var.get()
                if key != "(none)":
                    pyautogui.press(key)
                    
                    # Update counter
                    self.key3_count += 1
                    self.window.after(0, self.update_key3_counter)
                
                # Wait for the interval
                time.sleep(interval)
                
            except Exception as e:
                print(f"Key3 error: {e}")
                self.window.after(0, self.stop_actions)
                break
    
    def perform_mouse_action(self):
        """Perform mouse click action"""
        button = self.button_var.get()
        
        # Get base position (either set coordinates or current cursor)
        if self.click_x is not None and self.click_y is not None:
            base_x, base_y = self.click_x, self.click_y
        else:
            base_x, base_y = pyautogui.position()
        
        # Apply location randomization if enabled
        if self.randomize_location_var.get():
            try:
                radius = int(self.location_radius_var.get())
                if radius < 0:
                    radius = 0
                
                # Generate random offset within radius
                distance = random.uniform(0, radius)
                offset_x = int(distance * random.uniform(-1, 1))
                offset_y = int(distance * random.uniform(-1, 1))
                
                click_x = base_x + offset_x
                click_y = base_y + offset_y
            except ValueError:
                click_x, click_y = base_x, base_y
        else:
            click_x, click_y = base_x, base_y
        
        # Perform the click
        if self.click_x is not None and self.click_y is not None:
            # Save current mouse position if coordinates are set
            original_x, original_y = pyautogui.position()
            pyautogui.click(x=click_x, y=click_y, button=button)
            pyautogui.moveTo(original_x, original_y, duration=0)
        else:
            # Click at randomized position around cursor
            pyautogui.click(x=click_x, y=click_y, button=button)
    
    
    def update_click_counter(self):
        self.click_counter_label.config(text=f"Clicks: {self.click_count}")
    
    def update_key1_counter(self):
        self.key1_counter_label.config(text=f"Key1: {self.key1_count}")
    
    def update_key2_counter(self):
        self.key2_counter_label.config(text=f"Key2: {self.key2_count}")
    
    def update_key3_counter(self):
        self.key3_counter_label.config(text=f"Key3: {self.key3_count}")
        
    def toggle_actions(self):
        if self.mouse_active or self.key1_active or self.key2_active or self.key3_active:
            self.stop_actions()
        else:
            self.start_actions()
            
    def start_actions(self):
        # Check what's enabled
        enable_mouse = self.enable_mouse_var.get()
        enable_keyboard = self.enable_keyboard_var.get()
        
        if not enable_mouse and not enable_keyboard:
            # Nothing to start
            return
        
        # Reset mouse counter if starting
        if enable_mouse and not self.mouse_active:
            self.click_count = 0
            self.update_click_counter()
        
        # Reset key counters for keys that will start
        if enable_keyboard:
            if self.key1_var.get() != "(none)" and not self.key1_active:
                self.key1_count = 0
                self.update_key1_counter()
            
            if self.key2_var.get() != "(none)" and not self.key2_active:
                self.key2_count = 0
                self.update_key2_counter()
            
            if self.key3_var.get() != "(none)" and not self.key3_active:
                self.key3_count = 0
                self.update_key3_counter()
        
        # Start mouse clicking if enabled
        if enable_mouse and not self.mouse_active:
            self.mouse_active = True
            self.mouse_thread = threading.Thread(target=self.mouse_loop, daemon=True)
            self.mouse_thread.start()
        
        # Start keyboard pressing for each enabled key
        if enable_keyboard:
            if self.key1_var.get() != "(none)" and not self.key1_active:
                self.key1_active = True
                self.key1_thread = threading.Thread(target=self.key1_loop, daemon=True)
                self.key1_thread.start()
            
            if self.key2_var.get() != "(none)" and not self.key2_active:
                self.key2_active = True
                self.key2_thread = threading.Thread(target=self.key2_loop, daemon=True)
                self.key2_thread.start()
            
            if self.key3_var.get() != "(none)" and not self.key3_active:
                self.key3_active = True
                self.key3_thread = threading.Thread(target=self.key3_loop, daemon=True)
                self.key3_thread.start()
        
        # Update UI
        self.update_status()
        self.start_button.config(state="disabled")
        self.stop_button.config(state="normal")
        self.mouse_interval_spinbox.config(state="disabled")
        self.key1_interval_spinbox.config(state="disabled")
        self.key2_interval_spinbox.config(state="disabled")
        self.key3_interval_spinbox.config(state="disabled")
            
    def stop_actions(self):
        # Stop all actions
        self.mouse_active = False
        self.key1_active = False
        self.key2_active = False
        self.key3_active = False
        
        # Update UI
        self.update_status()
        self.start_button.config(state="normal")
        self.stop_button.config(state="disabled")
        self.mouse_interval_spinbox.config(state="readonly")
        self.key1_interval_spinbox.config(state="readonly")
        self.key2_interval_spinbox.config(state="readonly")
        self.key3_interval_spinbox.config(state="readonly")
            
    def run(self):
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.window.mainloop()
        
    def on_closing(self):
        self.mouse_active = False
        self.key1_active = False
        self.key2_active = False
        self.key3_active = False
        self.window.destroy()

if __name__ == "__main__":
    app = AutoClicker()
    app.run()