#!/usr/bin/env python3
"""
Cheatsheet Manager - CRUD operations for cheatsheet entries
Provides a GUI for managing the local knowledge base
"""

import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from typing import List, Dict, Optional
import re

class CheatsheetManager:
    def __init__(self, offline_mode):
        self.offline_mode = offline_mode
        self.window = None
        self.tree = None
        self.search_var = None
        self.category_var = None
        self.entries = []
        
        self.create_window()
        
    def create_window(self):
        """Create the cheatsheet manager window"""
        self.window = tk.Toplevel()
        self.window.title("Cheatsheet Manager")
        self.window.geometry("1000x700")
        self.window.configure(bg='#2b2b2b')
        
        # Make window stay on top
        self.window.attributes('-topmost', True)
        
        # Center window
        self.window.update_idletasks()
        x = (self.window.winfo_screenwidth() // 2) - (500)
        y = (self.window.winfo_screenheight() // 2) - (350)
        self.window.geometry(f"1000x700+{x}+{y}")
        
        self.setup_ui()
        self.load_entries()
        
    def setup_ui(self):
        """Setup the user interface"""
        # Main frame
        main_frame = tk.Frame(self.window, bg='#2b2b2b')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Header frame
        header_frame = tk.Frame(main_frame, bg='#2b2b2b')
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Title
        title_label = tk.Label(
            header_frame,
            text="📚 Cheatsheet Manager",
            font=('Arial', 16, 'bold'),
            bg='#2b2b2b',
            fg='#ffffff'
        )
        title_label.pack(side=tk.LEFT)
        
        # Controls frame
        controls_frame = tk.Frame(header_frame, bg='#2b2b2b')
        controls_frame.pack(side=tk.RIGHT)
        
        # Add button
        add_button = tk.Button(
            controls_frame,
            text="➕ Add Entry",
            command=self.add_entry,
            bg='#28a745',
            fg='#ffffff',
            relief=tk.FLAT,
            padx=10
        )
        add_button.pack(side=tk.LEFT, padx=(0, 5))
        
        # Search frame
        search_frame = tk.Frame(main_frame, bg='#2b2b2b')
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        # Search entry
        self.search_var = tk.StringVar()
        self.search_var.trace('w', self.filter_entries)
        search_entry = tk.Entry(
            search_frame,
            textvariable=self.search_var,
            font=('Arial', 10),
            bg='#404040',
            fg='#ffffff',
            insertbackground='#ffffff',
            relief=tk.FLAT
        )
        search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        # Search label
        search_label = tk.Label(
            search_frame,
            text="🔍 Search:",
            font=('Arial', 10),
            bg='#2b2b2b',
            fg='#ffffff'
        )
        search_label.pack(side=tk.LEFT)
        
        # Category filter
        category_frame = tk.Frame(search_frame, bg='#2b2b2b')
        category_frame.pack(side=tk.RIGHT)
        
        category_label = tk.Label(
            category_frame,
            text="Category:",
            font=('Arial', 10),
            bg='#2b2b2b',
            fg='#ffffff'
        )
        category_label.pack(side=tk.LEFT, padx=(0, 5))
        
        self.category_var = tk.StringVar()
        self.category_var.set("All")
        self.category_var.trace('w', self.filter_entries)
        category_combo = ttk.Combobox(
            category_frame,
            textvariable=self.category_var,
            values=["All", "General", "Python", "JavaScript", "Git", "SQL", "HTML", "CSS"],
            state="readonly",
            width=10
        )
        category_combo.pack(side=tk.LEFT)
        
        # Treeview frame
        tree_frame = tk.Frame(main_frame, bg='#2b2b2b')
        tree_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Create treeview
        columns = ('ID', 'Question', 'Category', 'Created')
        self.tree = ttk.Treeview(tree_frame, columns=columns, show='headings', height=15)
        
        # Configure columns
        self.tree.heading('ID', text='ID')
        self.tree.heading('Question', text='Question')
        self.tree.heading('Category', text='Category')
        self.tree.heading('Created', text='Created')
        
        self.tree.column('ID', width=50, minwidth=50)
        self.tree.column('Question', width=400, minwidth=200)
        self.tree.column('Category', width=100, minwidth=80)
        self.tree.column('Created', width=120, minwidth=100)
        
        # Scrollbars
        v_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.VERTICAL, command=self.tree.yview)
        h_scrollbar = ttk.Scrollbar(tree_frame, orient=tk.HORIZONTAL, command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)
        
        # Pack treeview and scrollbars
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        v_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        h_scrollbar.pack(side=tk.BOTTOM, fill=tk.X)
        
        # Bind double-click event
        self.tree.bind('<Double-1>', self.edit_entry)
        
        # Action buttons frame
        actions_frame = tk.Frame(main_frame, bg='#2b2b2b')
        actions_frame.pack(fill=tk.X)
        
        # Edit button
        edit_button = tk.Button(
            actions_frame,
            text="✏️ Edit",
            command=self.edit_selected_entry,
            bg='#0078d4',
            fg='#ffffff',
            relief=tk.FLAT,
            padx=15
        )
        edit_button.pack(side=tk.LEFT, padx=(0, 5))
        
        # Delete button
        delete_button = tk.Button(
            actions_frame,
            text="🗑️ Delete",
            command=self.delete_selected_entry,
            bg='#dc3545',
            fg='#ffffff',
            relief=tk.FLAT,
            padx=15
        )
        delete_button.pack(side=tk.LEFT, padx=(0, 5))
        
        # View button
        view_button = tk.Button(
            actions_frame,
            text="👁️ View",
            command=self.view_selected_entry,
            bg='#6c757d',
            fg='#ffffff',
            relief=tk.FLAT,
            padx=15
        )
        view_button.pack(side=tk.LEFT, padx=(0, 5))
        
        # Refresh button
        refresh_button = tk.Button(
            actions_frame,
            text="🔄 Refresh",
            command=self.load_entries,
            bg='#17a2b8',
            fg='#ffffff',
            relief=tk.FLAT,
            padx=15
        )
        refresh_button.pack(side=tk.RIGHT)
        
        # Status label
        self.status_var = tk.StringVar()
        self.status_var.set("Ready")
        status_label = tk.Label(
            main_frame,
            textvariable=self.status_var,
            font=('Arial', 9),
            bg='#2b2b2b',
            fg='#888888',
            anchor=tk.W
        )
        status_label.pack(fill=tk.X, pady=(10, 0))
        
    def load_entries(self):
        """Load entries from offline mode"""
        try:
            self.entries = self.offline_mode.get_cheatsheet_data()
            self.update_tree()
            self.update_category_filter()
            self.status_var.set(f"Loaded {len(self.entries)} entries")
        except Exception as e:
            self.status_var.set(f"Error loading entries: {str(e)}")
            
    def update_tree(self):
        """Update the treeview with current entries"""
        # Clear existing items
        for item in self.tree.get_children():
            self.tree.delete(item)
            
        # Add filtered entries
        filtered_entries = self.get_filtered_entries()
        for entry in filtered_entries:
            created_date = entry.get('created_at', 'Unknown')
            if created_date != 'Unknown':
                try:
                    from datetime import datetime
                    dt = datetime.fromisoformat(created_date.replace('Z', '+00:00'))
                    created_date = dt.strftime('%Y-%m-%d')
                except:
                    pass
                    
            self.tree.insert('', 'end', values=(
                entry.get('id', ''),
                entry.get('question', '')[:100] + ('...' if len(entry.get('question', '')) > 100 else ''),
                entry.get('category', 'General'),
                created_date
            ))
            
    def get_filtered_entries(self) -> List[Dict]:
        """Get entries filtered by search and category"""
        search_text = self.search_var.get().lower()
        category_filter = self.category_var.get()
        
        filtered = []
        for entry in self.entries:
            # Search filter
            if search_text:
                question = entry.get('question', '').lower()
                answer = entry.get('answer', '').lower()
                if not (search_text in question or search_text in answer):
                    continue
                    
            # Category filter
            if category_filter != "All":
                if entry.get('category', 'General') != category_filter:
                    continue
                    
            filtered.append(entry)
            
        return filtered
        
    def filter_entries(self, *args):
        """Filter entries based on search and category"""
        self.update_tree()
        
    def update_category_filter(self):
        """Update category filter options"""
        categories = set()
        for entry in self.entries:
            categories.add(entry.get('category', 'General'))
            
        categories = sorted(list(categories))
        categories.insert(0, "All")
        
        # Update combobox values
        category_combo = None
        for child in self.window.winfo_children():
            if isinstance(child, tk.Frame):
                for grandchild in child.winfo_children():
                    if isinstance(grandchild, tk.Frame):
                        for great_grandchild in grandchild.winfo_children():
                            if isinstance(great_grandchild, ttk.Combobox):
                                category_combo = great_grandchild
                                break
                                
        if category_combo:
            category_combo['values'] = categories
            
    def add_entry(self):
        """Add a new entry"""
        dialog = EntryDialog(self.window, "Add New Entry")
        if dialog.result:
            question, answer, category = dialog.result
            if self.offline_mode.save_to_cheatsheet(question, answer, category):
                self.load_entries()
                self.status_var.set("Entry added successfully")
            else:
                messagebox.showerror("Error", "Failed to add entry")
                
    def edit_selected_entry(self):
        """Edit the selected entry"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select an entry to edit")
            return
            
        item = self.tree.item(selection[0])
        entry_id = int(item['values'][0])
        
        # Find the entry
        entry = None
        for e in self.entries:
            if e.get('id') == entry_id:
                entry = e
                break
                
        if entry:
            dialog = EntryDialog(
                self.window, 
                "Edit Entry",
                entry.get('question', ''),
                entry.get('answer', ''),
                entry.get('category', 'General')
            )
            if dialog.result:
                question, answer, category = dialog.result
                if self.offline_mode.update_entry(entry_id, question, answer, category):
                    self.load_entries()
                    self.status_var.set("Entry updated successfully")
                else:
                    messagebox.showerror("Error", "Failed to update entry")
                    
    def edit_entry(self, event):
        """Edit entry on double-click"""
        self.edit_selected_entry()
        
    def delete_selected_entry(self):
        """Delete the selected entry"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select an entry to delete")
            return
            
        item = self.tree.item(selection[0])
        entry_id = int(item['values'][0])
        question = item['values'][1]
        
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete this entry?\n\n{question}"):
            if self.offline_mode.delete_entry(entry_id):
                self.load_entries()
                self.status_var.set("Entry deleted successfully")
            else:
                messagebox.showerror("Error", "Failed to delete entry")
                
    def view_selected_entry(self):
        """View the selected entry in detail"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select an entry to view")
            return
            
        item = self.tree.item(selection[0])
        entry_id = int(item['values'][0])
        
        # Find the entry
        entry = None
        for e in self.entries:
            if e.get('id') == entry_id:
                entry = e
                break
                
        if entry:
            ViewDialog(self.window, entry)

class EntryDialog:
    def __init__(self, parent, title, question="", answer="", category="General"):
        self.result = None
        
        # Create dialog window
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(title)
        self.dialog.geometry("600x500")
        self.dialog.configure(bg='#2b2b2b')
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Center dialog
        self.dialog.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - (300)
        y = parent.winfo_y() + (parent.winfo_height() // 2) - (250)
        self.dialog.geometry(f"600x500+{x}+{y}")
        
        self.setup_ui(question, answer, category)
        
    def setup_ui(self, question, answer, category):
        """Setup dialog UI"""
        # Main frame
        main_frame = tk.Frame(self.dialog, bg='#2b2b2b')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Question label and entry
        question_label = tk.Label(
            main_frame,
            text="Question:",
            font=('Arial', 12, 'bold'),
            bg='#2b2b2b',
            fg='#ffffff'
        )
        question_label.pack(anchor=tk.W, pady=(0, 5))
        
        self.question_text = tk.Text(
            main_frame,
            height=3,
            font=('Arial', 10),
            bg='#404040',
            fg='#ffffff',
            insertbackground='#ffffff',
            relief=tk.FLAT,
            wrap=tk.WORD
        )
        self.question_text.pack(fill=tk.X, pady=(0, 15))
        self.question_text.insert(1.0, question)
        
        # Answer label and entry
        answer_label = tk.Label(
            main_frame,
            text="Answer:",
            font=('Arial', 12, 'bold'),
            bg='#2b2b2b',
            fg='#ffffff'
        )
        answer_label.pack(anchor=tk.W, pady=(0, 5))
        
        self.answer_text = tk.Text(
            main_frame,
            height=10,
            font=('Consolas', 10),
            bg='#404040',
            fg='#ffffff',
            insertbackground='#ffffff',
            relief=tk.FLAT,
            wrap=tk.WORD
        )
        self.answer_text.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        self.answer_text.insert(1.0, answer)
        
        # Category frame
        category_frame = tk.Frame(main_frame, bg='#2b2b2b')
        category_frame.pack(fill=tk.X, pady=(0, 15))
        
        category_label = tk.Label(
            category_frame,
            text="Category:",
            font=('Arial', 12, 'bold'),
            bg='#2b2b2b',
            fg='#ffffff'
        )
        category_label.pack(side=tk.LEFT, padx=(0, 10))
        
        self.category_var = tk.StringVar(value=category)
        category_combo = ttk.Combobox(
            category_frame,
            textvariable=self.category_var,
            values=["General", "Python", "JavaScript", "Git", "SQL", "HTML", "CSS", "React", "Node.js", "API"],
            state="readonly",
            width=15
        )
        category_combo.pack(side=tk.LEFT)
        
        # Buttons frame
        buttons_frame = tk.Frame(main_frame, bg='#2b2b2b')
        buttons_frame.pack(fill=tk.X)
        
        # Cancel button
        cancel_button = tk.Button(
            buttons_frame,
            text="Cancel",
            command=self.cancel,
            bg='#6c757d',
            fg='#ffffff',
            relief=tk.FLAT,
            padx=20
        )
        cancel_button.pack(side=tk.RIGHT, padx=(10, 0))
        
        # Save button
        save_button = tk.Button(
            buttons_frame,
            text="Save",
            command=self.save,
            bg='#28a745',
            fg='#ffffff',
            relief=tk.FLAT,
            padx=20
        )
        save_button.pack(side=tk.RIGHT)
        
        # Focus on question text
        self.question_text.focus()
        
    def save(self):
        """Save the entry"""
        question = self.question_text.get(1.0, tk.END).strip()
        answer = self.answer_text.get(1.0, tk.END).strip()
        category = self.category_var.get()
        
        if not question or not answer:
            messagebox.showwarning("Warning", "Please fill in both question and answer")
            return
            
        self.result = (question, answer, category)
        self.dialog.destroy()
        
    def cancel(self):
        """Cancel the dialog"""
        self.dialog.destroy()

class ViewDialog:
    def __init__(self, parent, entry):
        self.dialog = tk.Toplevel(parent)
        self.dialog.title(f"View Entry - {entry.get('id', 'Unknown')}")
        self.dialog.geometry("700x600")
        self.dialog.configure(bg='#2b2b2b')
        self.dialog.transient(parent)
        self.dialog.grab_set()
        
        # Center dialog
        self.dialog.update_idletasks()
        x = parent.winfo_x() + (parent.winfo_width() // 2) - (350)
        y = parent.winfo_y() + (parent.winfo_height() // 2) - (300)
        self.dialog.geometry(f"700x600+{x}+{y}")
        
        self.setup_ui(entry)
        
    def setup_ui(self, entry):
        """Setup view dialog UI"""
        # Main frame
        main_frame = tk.Frame(self.dialog, bg='#2b2b2b')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Header frame
        header_frame = tk.Frame(main_frame, bg='#2b2b2b')
        header_frame.pack(fill=tk.X, pady=(0, 15))
        
        # ID and category
        info_frame = tk.Frame(header_frame, bg='#2b2b2b')
        info_frame.pack(side=tk.LEFT)
        
        id_label = tk.Label(
            info_frame,
            text=f"ID: {entry.get('id', 'Unknown')}",
            font=('Arial', 10),
            bg='#2b2b2b',
            fg='#888888'
        )
        id_label.pack(anchor=tk.W)
        
        category_label = tk.Label(
            info_frame,
            text=f"Category: {entry.get('category', 'General')}",
            font=('Arial', 10),
            bg='#2b2b2b',
            fg='#888888'
        )
        category_label.pack(anchor=tk.W)
        
        # Created date
        created_date = entry.get('created_at', 'Unknown')
        if created_date != 'Unknown':
            try:
                from datetime import datetime
                dt = datetime.fromisoformat(created_date.replace('Z', '+00:00'))
                created_date = dt.strftime('%Y-%m-%d %H:%M:%S')
            except:
                pass
                
        date_label = tk.Label(
            header_frame,
            text=f"Created: {created_date}",
            font=('Arial', 10),
            bg='#2b2b2b',
            fg='#888888'
        )
        date_label.pack(side=tk.RIGHT)
        
        # Question
        question_label = tk.Label(
            main_frame,
            text="Question:",
            font=('Arial', 12, 'bold'),
            bg='#2b2b2b',
            fg='#ffffff'
        )
        question_label.pack(anchor=tk.W, pady=(0, 5))
        
        question_text = tk.Text(
            main_frame,
            height=3,
            font=('Arial', 11),
            bg='#404040',
            fg='#ffffff',
            relief=tk.FLAT,
            wrap=tk.WORD,
            state=tk.DISABLED
        )
        question_text.pack(fill=tk.X, pady=(0, 15))
        question_text.config(state=tk.NORMAL)
        question_text.insert(1.0, entry.get('question', ''))
        question_text.config(state=tk.DISABLED)
        
        # Answer
        answer_label = tk.Label(
            main_frame,
            text="Answer:",
            font=('Arial', 12, 'bold'),
            bg='#2b2b2b',
            fg='#ffffff'
        )
        answer_label.pack(anchor=tk.W, pady=(0, 5))
        
        answer_text = tk.Text(
            main_frame,
            font=('Consolas', 10),
            bg='#404040',
            fg='#ffffff',
            relief=tk.FLAT,
            wrap=tk.WORD,
            state=tk.DISABLED
        )
        answer_text.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        answer_text.config(state=tk.NORMAL)
        answer_text.insert(1.0, entry.get('answer', ''))
        answer_text.config(state=tk.DISABLED)
        
        # Tags
        tags = entry.get('tags', [])
        if tags:
            tags_label = tk.Label(
                main_frame,
                text=f"Tags: {', '.join(tags)}",
                font=('Arial', 10),
                bg='#2b2b2b',
                fg='#888888'
            )
            tags_label.pack(anchor=tk.W, pady=(0, 15))
        
        # Close button
        close_button = tk.Button(
            main_frame,
            text="Close",
            command=self.dialog.destroy,
            bg='#6c757d',
            fg='#ffffff',
            relief=tk.FLAT,
            padx=20
        )
        close_button.pack()
