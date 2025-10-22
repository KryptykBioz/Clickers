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
from pynput import keyboard

class AutoClicker:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("Desktop Auto-Clicker")
        self.window.geometry("400x450")
        self.window.resizable(False, False)
        
        # Configure colors
        self.bg_color = "#f0f0f0"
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
        # Title
        title_frame = tk.Frame(self.window, bg=self.bg_color)
        title_frame.pack(pady=20)
        
        title_label = tk.Label(
            title_frame,
            text="🖱️ Desktop Auto-Clicker",
            font=("Arial", 20, "bold"),
            bg=self.bg_color,
            fg="#333"
        )
        title_label.pack()
        
        # Settings Frame
        settings_frame = tk.LabelFrame(
            self.window,
            text="Settings",
            font=("Arial", 12, "bold"),
            bg=self.bg_color,
            fg="#333",
            padx=20,
            pady=15
        )
        settings_frame.pack(padx=20, pady=10, fill="x")
        
        # Interval setting
        interval_label = tk.Label(
            settings_frame,
            text="Click Interval (seconds):",
            font=("Arial", 10),
            bg=self.bg_color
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
            font=("Arial", 10)
        )
        self.interval_spinbox.grid(row=0, column=1, sticky="e", pady=5)
        
        # Button type setting
        button_label = tk.Label(
            settings_frame,
            text="Mouse Button:",
            font=("Arial", 10),
            bg=self.bg_color
        )
        button_label.grid(row=1, column=0, sticky="w", pady=5)
        
        self.button_var = tk.StringVar(value="left")
        button_combo = ttk.Combobox(
            settings_frame,
            textvariable=self.button_var,
            values=["left", "right", "middle"],
            state="readonly",
            width=8,
            font=("Arial", 10)
        )
        button_combo.grid(row=1, column=1, sticky="e", pady=5)
        
        settings_frame.columnconfigure(1, weight=1)
        
        # Status Frame
        status_frame = tk.Frame(self.window, bg=self.bg_color)
        status_frame.pack(pady=10)
        
        self.status_label = tk.Label(
            status_frame,
            text="Status: Inactive",
            font=("Arial", 12, "bold"),
            bg="#e0e0e0",
            fg="#666",
            padx=20,
            pady=10,
            relief="solid",
            borderwidth=1
        )
        self.status_label.pack()
        
        # Click counter
        self.counter_label = tk.Label(
            self.window,
            text="Clicks: 0",
            font=("Arial", 14, "bold"),
            bg=self.bg_color,
            fg="#667eea"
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
            relief="raised",
            cursor="hand2"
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
            relief="raised",
            cursor="hand2",
            state="disabled"
        )
        self.stop_button.pack(side="left", padx=5)
        
        # Info Frame
        info_frame = tk.LabelFrame(
            self.window,
            text="ℹ️ Information",
            font=("Arial", 10, "bold"),
            bg=self.bg_color,
            fg="#333",
            padx=15,
            pady=10
        )
        info_frame.pack(padx=20, pady=10, fill="x")
        
        info_text = tk.Label(
            info_frame,
            text="• Press F6 to start/stop clicking\n"
                 "• Move mouse to screen corner to emergency stop\n"
                 "• Works in any application on your desktop\n"
                 "• Clicks at current cursor position",
            font=("Arial", 9),
            bg=self.bg_color,
            fg="#555",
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
        
    def click_loop(self):
        while self.clicking:
            try:
                interval = float(self.interval_var.get())
                if interval < 0.1:
                    interval = 0.1
                    
                # Perform the click
                button = self.button_var.get()
                pyautogui.click(button=button)
                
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
                bg="#e0e0e0",
                fg="#666"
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