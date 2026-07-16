#!/usr/bin/env python3
"""
AI-Powered Instant Code Helper
Main application entry point with Tkinter overlay UI
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
import keyboard
import json
import os
from datetime import datetime
import webbrowser

from online_mode import OnlineMode
from offline_mode import OfflineMode
from cheatsheet_manager import CheatsheetManager
from utils import check_internet_connection, highlight_keywords, apply_theme

class AICodeHelper:
    def __init__(self):
        self.root = tk.Tk()
        self.setup_window()
        
        # Initialize modes
        self.online_mode = OnlineMode()
        self.offline_mode = OfflineMode()
        self.cheatsheet_manager = None
        
        # App state
        self.current_mode = "online"  # Default to online
        self.last_query = ""
        self.last_answer = ""
        self.is_dark_mode = True
        
        # Setup UI
        self.setup_ui()
        self.setup_hotkey()
        
        # Load initial data
        self.load_initial_data()
        
    def setup_window(self):
        """Configure the main window"""
        self.root.title("AI Code Helper")
        self.root.geometry("800x600")
        self.root.configure(bg='#2b2b2b')
        
        # Make window stay on top
        self.root.attributes('-topmost', True)
        
        # Center window
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() // 2) - (800 // 2)
        y = (self.root.winfo_screenheight() // 2) - (600 // 2)
        self.root.geometry(f"800x600+{x}+{y}")
        
    def setup_ui(self):
        """Setup the user interface"""
        # Main frame
        main_frame = tk.Frame(self.root, bg='#2b2b2b')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Header frame
        header_frame = tk.Frame(main_frame, bg='#2b2b2b')
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Title
        title_label = tk.Label(
            header_frame, 
            text="🤖 AI Code Helper", 
            font=('Arial', 16, 'bold'),
            bg='#2b2b2b',
            fg='#ffffff'
        )
        title_label.pack(side=tk.LEFT)
        
        # Mode indicator and controls
        controls_frame = tk.Frame(header_frame, bg='#2b2b2b')
        controls_frame.pack(side=tk.RIGHT)
        
        # Mode indicator
        self.mode_label = tk.Label(
            controls_frame,
            text="🌐 Online",
            font=('Arial', 12),
            bg='#2b2b2b',
            fg='#00ff00'
        )
        self.mode_label.pack(side=tk.LEFT, padx=(0, 10))
        
        # Toggle mode button
        self.mode_button = tk.Button(
            controls_frame,
            text="Toggle Mode",
            command=self.toggle_mode,
            bg='#404040',
            fg='#ffffff',
            relief=tk.FLAT,
            padx=10
        )
        self.mode_button.pack(side=tk.LEFT, padx=(0, 5))
        
        # Theme toggle
        self.theme_button = tk.Button(
            controls_frame,
            text="🌙",
            command=self.toggle_theme,
            bg='#404040',
            fg='#ffffff',
            relief=tk.FLAT,
            padx=10
        )
        self.theme_button.pack(side=tk.LEFT, padx=(0, 5))
        
        # Cheatsheet manager button
        self.cheatsheet_button = tk.Button(
            controls_frame,
            text="📚",
            command=self.open_cheatsheet_manager,
            bg='#404040',
            fg='#ffffff',
            relief=tk.FLAT,
            padx=10
        )
        self.cheatsheet_button.pack(side=tk.LEFT)
        
        # Search frame
        search_frame = tk.Frame(main_frame, bg='#2b2b2b')
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Search entry
        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(
            search_frame,
            textvariable=self.search_var,
            font=('Arial', 12),
            bg='#404040',
            fg='#ffffff',
            insertbackground='#ffffff',
            relief=tk.FLAT
        )
        self.search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        self.search_entry.bind('<Return>', lambda e: self.search())
        
        # Search button
        self.search_button = tk.Button(
            search_frame,
            text="🔍 Search",
            command=self.search,
            bg='#0078d4',
            fg='#ffffff',
            relief=tk.FLAT,
            padx=15
        )
        self.search_button.pack(side=tk.RIGHT, padx=(0, 5))
        
        # Save to cheatsheet button
        self.save_button = tk.Button(
            search_frame,
            text="💾 Save",
            command=self.save_to_cheatsheet,
            bg='#28a745',
            fg='#ffffff',
            relief=tk.FLAT,
            padx=15
        )
        self.save_button.pack(side=tk.RIGHT)
        
        # Results frame
        results_frame = tk.Frame(main_frame, bg='#2b2b2b')
        results_frame.pack(fill=tk.BOTH, expand=True)
        
        # Results text area
        self.results_text = scrolledtext.ScrolledText(
            results_frame,
            font=('Consolas', 10),
            bg='#1e1e1e',
            fg='#ffffff',
            insertbackground='#ffffff',
            relief=tk.FLAT,
            wrap=tk.WORD
        )
        self.results_text.pack(fill=tk.BOTH, expand=True)
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready - Press Ctrl+Shift+Space to toggle window")
        status_bar = tk.Label(
            main_frame,
            textvariable=self.status_var,
            font=('Arial', 9),
            bg='#2b2b2b',
            fg='#888888',
            anchor=tk.W
        )
        status_bar.pack(fill=tk.X, pady=(10, 0))
        
    def setup_hotkey(self):
        """Setup global hotkey"""
        try:
            keyboard.add_hotkey('ctrl+shift+space', self.toggle_window_visibility)
            self.status_var.set("Ready - Press Ctrl+Shift+Space to toggle window")
        except Exception as e:
            self.status_var.set(f"Hotkey setup failed: {str(e)}")
            
    def toggle_window_visibility(self):
        """Toggle window visibility"""
        if self.root.winfo_viewable():
            self.root.withdraw()
        else:
            self.root.deiconify()
            self.root.lift()
            self.root.focus_force()
            self.search_entry.focus()
            
    def toggle_mode(self):
        """Toggle between online and offline mode"""
        if self.current_mode == "online":
            self.current_mode = "offline"
            self.mode_label.config(text="🔒 Offline", fg='#ff6b6b')
        else:
            self.current_mode = "online"
            self.mode_label.config(text="🌐 Online", fg='#00ff00')
            
        self.status_var.set(f"Switched to {self.current_mode.title()} mode")
        
    def toggle_theme(self):
        """Toggle between dark and light theme"""
        self.is_dark_mode = not self.is_dark_mode
        apply_theme(self.root, self.is_dark_mode)
        
        if self.is_dark_mode:
            self.theme_button.config(text="🌙")
        else:
            self.theme_button.config(text="☀️")
            
    def search(self):
        """Perform search based on current mode"""
        query = self.search_var.get().strip()
        if not query:
            messagebox.showwarning("Warning", "Please enter a search query")
            return
            
        self.last_query = query
        self.status_var.set("Searching...")
        self.search_button.config(state=tk.DISABLED)
        
        # Run search in separate thread to prevent UI freezing
        thread = threading.Thread(target=self._perform_search, args=(query,))
        thread.daemon = True
        thread.start()
        
    def _perform_search(self, query):
        """Perform search in background thread"""
        try:
            if self.current_mode == "online":
                # Check internet connection first
                if not check_internet_connection():
                    self.root.after(0, lambda: self._fallback_to_offline(query))
                    return
                
                # --- START: Debugging statements for online mode
                print(f"Searching online with query: {query}")
                # --- END: Debugging statements
                    
                answer = self.online_mode.get_answer(query)
                
                # --- START: Debugging statements for online mode
                print(f"API Response: {answer}")
                # --- END: Debugging statements
                
                if not answer or "error" in answer.lower():
                    self.root.after(0, lambda: self._fallback_to_offline(query))
                    return
            else:
                answer = self.offline_mode.get_answer(query)
                
            self.last_answer = answer
            
            # Update UI in main thread
            self.root.after(0, lambda: self._display_results(answer))
            
        except Exception as e:
            error_msg = f"Search failed: {str(e)}"
            self.root.after(0, lambda: self._display_error(error_msg))
            
    def _fallback_to_offline(self, query):
        """Fallback to offline mode"""
        self.current_mode = "offline"
        self.mode_label.config(text="🔒 Offline", fg='#ff6b6b')
        self.status_var.set("No internet connection - switched to offline mode")
        
        # Retry search in offline mode
        thread = threading.Thread(target=self._perform_search, args=(query,))
        thread.daemon = True
        thread.start()
        
    def _display_results(self, answer):
        """Display search results"""
        self.results_text.delete(1.0, tk.END)
        
        # Highlight keywords in the answer
        highlighted_answer = highlight_keywords(answer, self.last_query)
        self.results_text.insert(1.0, highlighted_answer)
        
        self.status_var.set(f"Found answer in {self.current_mode} mode")
        self.search_button.config(state=tk.NORMAL)
        
    def _display_error(self, error_msg):
        """Display error message"""
        self.results_text.delete(1.0, tk.END)
        self.results_text.insert(1.0, f"Error: {error_msg}")
        self.status_var.set("Search failed")
        self.search_button.config(state=tk.NORMAL)
        
    def save_to_cheatsheet(self):
        """Save current Q&A to cheatsheet"""
        if not self.last_query or not self.last_answer:
            messagebox.showwarning("Warning", "No search results to save")
            return
            
        try:
            # Save to offline mode's cheatsheet
            self.offline_mode.save_to_cheatsheet(self.last_query, self.last_answer)
            self.status_var.set("Saved to cheatsheet successfully")
            messagebox.showinfo("Success", "Question and answer saved to cheatsheet!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save: {str(e)}")
            
    def open_cheatsheet_manager(self):
        """Open cheatsheet manager window"""
        if self.cheatsheet_manager is None or not self.cheatsheet_manager.window.winfo_exists():
            self.cheatsheet_manager = CheatsheetManager(self.offline_mode)
        else:
            self.cheatsheet_manager.window.lift()
            
    def load_initial_data(self):
        """Load initial data and setup"""
        try:
            # Initialize offline mode (loads cheatsheet and creates FAISS index)
            self.offline_mode.initialize()
            self.status_var.set("Ready - Press Ctrl+Shift+Space to toggle window")
        except Exception as e:
            self.status_var.set(f"Initialization warning: {str(e)}")
            
    def run(self):
        """Start the application"""
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.root.mainloop()
        
    def on_closing(self):
        """Handle application closing"""
        try:
            keyboard.unhook_all()
        except:
            pass
        self.root.destroy()

def main():
    """Main entry point"""
    try:
        app = AICodeHelper()
        app.run()
    except Exception as e:
        print(f"Application failed to start: {e}")
        input("Press Enter to exit...")

if __name__ == "__main__":
    main()