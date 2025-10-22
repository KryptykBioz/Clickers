"""
Simple Desktop Auto-Clicker
A safe and easy-to-use auto-clicker that works across all desktop applications.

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
        self.window.geometry("400x550")
        self.window.resizable(False, False)
        
        # Dark theme colors
        self.bg_color = "#1e1e1e"
        self.fg_color = "#e0e0e0"
        self.frame_bg = "#2d2d2d"
        self.accent_color = "#667eea"
        self.window.configure(bg=self.bg_color)
        
        # Auto-clicker state
        self.clicking = False
        self.click_count = 0
        self.click_thread = None
        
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
        
        # Interval setting
        interval_label = tk.Label(
            settings_frame,
            text="Click Interval (seconds):",
            font=("Arial", 10),
            bg=self.frame_bg,
            fg=self.fg_color
        )
        interval_label.grid(row=0, column=0, sticky="w", pady=5)
        
        self.interval_var = tk.StringVar(value="1.0")
        self.interval_spinbox = ttk.Spinbox(
            settings_frame,
            from_=0.1,
            to=10.0,
            increment=0.1,
            textvariable=self.interval_var,
            width=10,
            font=("Arial", 10),
            style='Dark.TSpinbox'
        )
        self.interval_spinbox.grid(row=0, column=1, sticky="e", pady=5)
        
        # Button type setting
        button_label = tk.Label(
            settings_frame,
            text="Mouse Button:",
            font=("Arial", 10),
            bg=self.frame_bg,
            fg=self.fg_color
        )
        button_label.grid(row=1, column=0, sticky="w", pady=5)
        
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
        button_combo.grid(row=1, column=1, sticky="e", pady=5)
        
        # Coordinates setting
        coords_label = tk.Label(
            settings_frame,
            text="Click Coordinates:",
            font=("Arial", 10),
            bg=self.frame_bg,
            fg=self.fg_color
        )
        coords_label.grid(row=2, column=0, sticky="w", pady=5)
        
        self.coords_var = tk.StringVar(value="Not set")
        coords_display = tk.Label(
            settings_frame,
            textvariable=self.coords_var,
            font=("Arial", 10),
            bg=self.frame_bg,
            fg=self.accent_color
        )
        coords_display.grid(row=2, column=1, sticky="e", pady=5)
        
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
        choose_coords_btn.grid(row=3, column=0, columnspan=2, pady=10)
        
        # Randomize interval checkbox
        self.randomize_var = tk.BooleanVar(value=False)
        randomize_check = tk.Checkbutton(
            settings_frame,
            text="Randomize Interval (±20%)",
            variable=self.randomize_var,
            font=("Arial", 10),
            bg=self.frame_bg,
            fg=self.fg_color,
            activebackground=self.frame_bg,
            activeforeground=self.fg_color,
            selectcolor=self.frame_bg,
            cursor="hand2"
        )
        randomize_check.grid(row=4, column=0, columnspan=2, pady=5)
        
        # Randomize location checkbox and input
        location_frame = tk.Frame(settings_frame, bg=self.frame_bg)
        location_frame.grid(row=5, column=0, columnspan=2, pady=5, sticky="w")
        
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
        self.counter_label = tk.Label(
            self.window,
            text="Clicks: 0",
            font=("Arial", 14, "bold"),
            bg=self.bg_color,
            fg=self.accent_color
        )
        self.counter_label.pack(pady=10)
        
        # Control Buttons
        button_frame = tk.Frame(self.window, bg=self.bg_color)
        button_frame.pack(pady=15)
        
        self.start_button = tk.Button(
            button_frame,
            text="START",
            command=self.toggle_clicking,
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
            command=self.stop_clicking,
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
        
        info_text = tk.Label(
            info_frame,
            text="• Press F6 to start/stop clicking\n"
                 "• Move mouse to screen corner to emergency stop\n"
                 "• Set coordinates to click at specific location\n"
                 "• Leave coordinates unset to click at cursor\n"
                 "• Randomize location clicks within radius of target",
            font=("Arial", 9),
            bg=self.frame_bg,
            fg="#aaa",
            justify="left"
        )
        info_text.pack(anchor="w")
        
    def setup_hotkey(self):
        def on_press(key):
            try:
                if key == keyboard.Key.f6:
                    self.toggle_clicking()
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
        
    def click_loop(self):
        while self.clicking:
            try:
                interval = float(self.interval_var.get())
                if interval < 0.1:
                    interval = 0.1
                
                # Apply randomization if enabled
                if self.randomize_var.get():
                    # Add random variation of ±20%
                    variation = interval * 0.2
                    random_offset = random.uniform(-variation, variation)
                    interval = max(0.1, interval + random_offset)
                
                # Determine click position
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
                        angle = random.uniform(0, 2 * 3.14159)
                        distance = random.uniform(0, radius)
                        offset_x = int(distance * random.uniform(-1, 1))
                        offset_y = int(distance * random.uniform(-1, 1))
                        
                        click_x = base_x + offset_x
                        click_y = base_y + offset_y
                    except ValueError:
                        # If invalid radius, use base position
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
                
                # Update counter
                self.click_count += 1
                self.window.after(0, self.update_counter)
                
                # Wait for the interval
                time.sleep(interval)
                
            except pyautogui.FailSafeException:
                # User moved mouse to corner - emergency stop
                self.window.after(0, self.stop_clicking)
                break
            except Exception as e:
                print(f"Error: {e}")
                self.window.after(0, self.stop_clicking)
                break
                
    def update_counter(self):
        self.counter_label.config(text=f"Clicks: {self.click_count}")
        
    def toggle_clicking(self):
        if self.clicking:
            self.stop_clicking()
        else:
            self.start_clicking()
            
    def start_clicking(self):
        if not self.clicking:
            self.clicking = True
            self.click_count = 0
            self.update_counter()
            
            # Update UI
            self.status_label.config(
                text="Status: Active - Clicking...",
                bg="#4CAF50",
                fg="white"
            )
            self.start_button.config(state="disabled")
            self.stop_button.config(state="normal")
            self.interval_spinbox.config(state="disabled")
            
            # Start clicking in a separate thread
            self.click_thread = threading.Thread(target=self.click_loop, daemon=True)
            self.click_thread.start()
            
    def stop_clicking(self):
        if self.clicking:
            self.clicking = False
            
            # Update UI
            self.status_label.config(
                text="Status: Inactive",
                bg="#3d3d3d",
                fg="#999"
            )
            self.start_button.config(state="normal")
            self.stop_button.config(state="disabled")
            self.interval_spinbox.config(state="readonly")
            
    def run(self):
        self.window.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.window.mainloop()
        
    def on_closing(self):
        self.clicking = False
        self.window.destroy()

if __name__ == "__main__":
    app = AutoClicker()
    app.run()