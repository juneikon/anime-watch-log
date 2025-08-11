import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3
from datetime import datetime

class AnimeWatchLog:
    def __init__(self, root):
        self.root = root
        self.root.title("Anime & Series Watch Log")
        self.root.geometry("900x600")
        self.root.resizable(True, True)
        
        # Initialize database
        self.initialize_db()
        
        # Create GUI
        self.create_gui()
        
        # Load initial data
        self.load_data()
    
    def initialize_db(self):
        self.conn = sqlite3.connect('anime_watch_log.db')
        self.cursor = self.conn.cursor()
        
        # Create table if it doesn't exist
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS watch_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                type TEXT NOT NULL,
                status TEXT NOT NULL,
                current_episode INTEGER,
                total_episodes INTEGER,
                rating INTEGER,
                last_watched DATE,
                notes TEXT
            )
        ''')
        self.conn.commit()
    
    def create_gui(self):
        # Create main frames
        self.control_frame = ttk.Frame(self.root, padding="10")
        self.control_frame.pack(fill=tk.X)
        
        self.table_frame = ttk.Frame(self.root)
        self.table_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        # Search controls
        ttk.Label(self.control_frame, text="Search:").grid(row=0, column=0, padx=(0, 5))
        self.search_entry = ttk.Entry(self.control_frame, width=30)
        self.search_entry.grid(row=0, column=1, padx=(0, 10))
        self.search_entry.bind('<KeyRelease>', self.load_data)
        
        ttk.Label(self.control_frame, text="Filter by:").grid(row=0, column=2, padx=(0, 5))
        self.filter_type = ttk.Combobox(self.control_frame, values=["All", "Anime", "Series"], state="readonly")
        self.filter_type.set("All")
        self.filter_type.grid(row=0, column=3, padx=(0, 10))
        self.filter_type.bind('<<ComboboxSelected>>', self.load_data)
        
        self.filter_status = ttk.Combobox(self.control_frame, values=["All", "Watching", "Completed", "On Hold", "Dropped", "Plan to Watch"], state="readonly")
        self.filter_status.set("All")
        self.filter_status.grid(row=0, column=4, padx=(0, 10))
        self.filter_status.bind('<<ComboboxSelected>>', self.load_data)
        
        # Buttons
        self.add_btn = ttk.Button(self.control_frame, text="Add New", command=self.show_add_dialog)
        self.add_btn.grid(row=0, column=5, padx=(10, 5))
        
        self.edit_btn = ttk.Button(self.control_frame, text="Edit", command=self.show_edit_dialog)
        self.edit_btn.grid(row=0, column=6, padx=5)
        
        self.delete_btn = ttk.Button(self.control_frame, text="Delete", command=self.delete_entry)
        self.delete_btn.grid(row=0, column=7, padx=5)
        
        # Treeview for data display
        self.tree = ttk.Treeview(self.table_frame, columns=('ID', 'Title', 'Type', 'Status', 'Current', 'Total', 'Rating', 'Last Watched', 'Notes'), show='headings')
        
        # Configure columns
        self.tree.heading('ID', text='ID', anchor=tk.W)
        self.tree.heading('Title', text='Title', anchor=tk.W)
        self.tree.heading('Type', text='Type', anchor=tk.W)
        self.tree.heading('Status', text='Status', anchor=tk.W)
        self.tree.heading('Current', text='Current Ep', anchor=tk.W)
        self.tree.heading('Total', text='Total Eps', anchor=tk.W)
        self.tree.heading('Rating', text='Rating', anchor=tk.W)
        self.tree.heading('Last Watched', text='Last Watched', anchor=tk.W)
        self.tree.heading('Notes', text='Notes', anchor=tk.W)
        
        self.tree.column('ID', width=40, stretch=tk.NO)
        self.tree.column('Title', width=150, stretch=tk.YES)
        self.tree.column('Type', width=60, stretch=tk.NO)
        self.tree.column('Status', width=100, stretch=tk.NO)
        self.tree.column('Current', width=80, stretch=tk.NO)
        self.tree.column('Total', width=80, stretch=tk.NO)
        self.tree.column('Rating', width=60, stretch=tk.NO)
        self.tree.column('Last Watched', width=100, stretch=tk.NO)
        self.tree.column('Notes', width=200, stretch=tk.YES)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(self.table_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscroll=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(fill=tk.BOTH, expand=True)
        
        # Bind double click to edit
        self.tree.bind('<Double-1>', self.show_edit_dialog)
    
    def load_data(self, event=None):
        # Clear existing data
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Get search and filter values
        search_term = self.search_entry.get()
        type_filter = self.filter_type.get()
        status_filter = self.filter_status.get()
        
        # Build query
        query = "SELECT * FROM watch_log WHERE title LIKE ?"
        params = [f'%{search_term}%']
        
        if type_filter != "All":
            query += " AND type = ?"
            params.append(type_filter)
        
        if status_filter != "All":
            query += " AND status = ?"
            params.append(status_filter)
        
        query += " ORDER BY title"
        
        # Execute query
        self.cursor.execute(query, params)
        rows = self.cursor.fetchall()
        
        # Insert data into treeview
        for row in rows:
            self.tree.insert('', tk.END, values=row)
    
    def show_add_dialog(self):
        self.add_dialog = tk.Toplevel(self.root)
        self.add_dialog.title("Add New Entry")
        self.add_dialog.resizable(False, False)
        
        # Form fields
        ttk.Label(self.add_dialog, text="Title:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.E)
        self.add_title = ttk.Entry(self.add_dialog, width=40)
        self.add_title.grid(row=0, column=1, padx=5, pady=5, columnspan=2)
        
        ttk.Label(self.add_dialog, text="Type:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.E)
        self.add_type = ttk.Combobox(self.add_dialog, values=["Anime", "Series"], state="readonly")
        self.add_type.grid(row=1, column=1, padx=5, pady=5, columnspan=2)
        self.add_type.set("Anime")
        
        ttk.Label(self.add_dialog, text="Status:").grid(row=2, column=0, padx=5, pady=5, sticky=tk.E)
        self.add_status = ttk.Combobox(self.add_dialog, values=["Watching", "Completed", "On Hold", "Dropped", "Plan to Watch"], state="readonly")
        self.add_status.grid(row=2, column=1, padx=5, pady=5, columnspan=2)
        self.add_status.set("Watching")
        
        ttk.Label(self.add_dialog, text="Current Episode:").grid(row=3, column=0, padx=5, pady=5, sticky=tk.E)
        self.add_current_ep = ttk.Spinbox(self.add_dialog, from_=0, to=9999, width=10)
        self.add_current_ep.grid(row=3, column=1, padx=5, pady=5)
        self.add_current_ep.set(1)
        
        ttk.Label(self.add_dialog, text="Total Episodes:").grid(row=3, column=2, padx=5, pady=5, sticky=tk.E)
        self.add_total_eps = ttk.Spinbox(self.add_dialog, from_=0, to=9999, width=10)
        self.add_total_eps.grid(row=3, column=3, padx=5, pady=5)
        self.add_total_eps.set(12)
        
        ttk.Label(self.add_dialog, text="Rating (1-10):").grid(row=4, column=0, padx=5, pady=5, sticky=tk.E)
        self.add_rating = ttk.Spinbox(self.add_dialog, from_=1, to=10, width=10)
        self.add_rating.grid(row=4, column=1, padx=5, pady=5)
        self.add_rating.set(5)
        
        ttk.Label(self.add_dialog, text="Last Watched:").grid(row=5, column=0, padx=5, pady=5, sticky=tk.E)
        self.add_last_watched = ttk.Entry(self.add_dialog, width=15)
        self.add_last_watched.grid(row=5, column=1, padx=5, pady=5)
        self.add_last_watched.insert(0, datetime.now().strftime('%Y-%m-%d'))
        
        ttk.Label(self.add_dialog, text="Notes:").grid(row=6, column=0, padx=5, pady=5, sticky=tk.NE)
        self.add_notes = tk.Text(self.add_dialog, width=30, height=5)
        self.add_notes.grid(row=6, column=1, padx=5, pady=5, columnspan=2)
        
        # Buttons
        ttk.Button(self.add_dialog, text="Save", command=self.save_entry).grid(row=7, column=1, padx=5, pady=10)
        ttk.Button(self.add_dialog, text="Cancel", command=self.add_dialog.destroy).grid(row=7, column=2, padx=5, pady=10)
    
    def show_edit_dialog(self, event=None):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select an entry to edit.")
            return
        
        item = self.tree.item(selected[0])
        values = item['values']
        
        self.edit_dialog = tk.Toplevel(self.root)
        self.edit_dialog.title("Edit Entry")
        self.edit_dialog.resizable(False, False)
        
        # Store the ID of the entry being edited
        self.editing_id = values[0]
        
        # Form fields
        ttk.Label(self.edit_dialog, text="Title:").grid(row=0, column=0, padx=5, pady=5, sticky=tk.E)
        self.edit_title = ttk.Entry(self.edit_dialog, width=40)
        self.edit_title.grid(row=0, column=1, padx=5, pady=5, columnspan=2)
        self.edit_title.insert(0, values[1])
        
        ttk.Label(self.edit_dialog, text="Type:").grid(row=1, column=0, padx=5, pady=5, sticky=tk.E)
        self.edit_type = ttk.Combobox(self.edit_dialog, values=["Anime", "Series"], state="readonly")
        self.edit_type.grid(row=1, column=1, padx=5, pady=5, columnspan=2)
        self.edit_type.set(values[2])
        
        ttk.Label(self.edit_dialog, text="Status:").grid(row=2, column=0, padx=5, pady=5, sticky=tk.E)
        self.edit_status = ttk.Combobox(self.edit_dialog, values=["Watching", "Completed", "On Hold", "Dropped", "Plan to Watch"], state="readonly")
        self.edit_status.grid(row=2, column=1, padx=5, pady=5, columnspan=2)
        self.edit_status.set(values[3])
        
        ttk.Label(self.edit_dialog, text="Current Episode:").grid(row=3, column=0, padx=5, pady=5, sticky=tk.E)
        self.edit_current_ep = ttk.Spinbox(self.edit_dialog, from_=0, to=9999, width=10)
        self.edit_current_ep.grid(row=3, column=1, padx=5, pady=5)
        self.edit_current_ep.set(values[4])
        
        ttk.Label(self.edit_dialog, text="Total Episodes:").grid(row=3, column=2, padx=5, pady=5, sticky=tk.E)
        self.edit_total_eps = ttk.Spinbox(self.edit_dialog, from_=0, to=9999, width=10)
        self.edit_total_eps.grid(row=3, column=3, padx=5, pady=5)
        self.edit_total_eps.set(values[5])
        
        ttk.Label(self.edit_dialog, text="Rating (1-10):").grid(row=4, column=0, padx=5, pady=5, sticky=tk.E)
        self.edit_rating = ttk.Spinbox(self.edit_dialog, from_=1, to=10, width=10)
        self.edit_rating.grid(row=4, column=1, padx=5, pady=5)
        self.edit_rating.set(values[6] if values[6] else 5)
        
        ttk.Label(self.edit_dialog, text="Last Watched:").grid(row=5, column=0, padx=5, pady=5, sticky=tk.E)
        self.edit_last_watched = ttk.Entry(self.edit_dialog, width=15)
        self.edit_last_watched.grid(row=5, column=1, padx=5, pady=5)
        self.edit_last_watched.insert(0, values[7] if values[7] else datetime.now().strftime('%Y-%m-%d'))
        
        ttk.Label(self.edit_dialog, text="Notes:").grid(row=6, column=0, padx=5, pady=5, sticky=tk.NE)
        self.edit_notes = tk.Text(self.edit_dialog, width=30, height=5)
        self.edit_notes.grid(row=6, column=1, padx=5, pady=5, columnspan=2)
        self.edit_notes.insert(tk.END, values[8] if values[8] else "")
        
        # Buttons
        ttk.Button(self.edit_dialog, text="Update", command=self.update_entry).grid(row=7, column=1, padx=5, pady=10)
        ttk.Button(self.edit_dialog, text="Cancel", command=self.edit_dialog.destroy).grid(row=7, column=2, padx=5, pady=10)
    
    def save_entry(self):
        # Get values from form
        title = self.add_title.get()
        type_ = self.add_type.get()
        status = self.add_status.get()
        current_ep = self.add_current_ep.get()
        total_eps = self.add_total_eps.get()
        rating = self.add_rating.get()
        last_watched = self.add_last_watched.get()
        notes = self.add_notes.get("1.0", tk.END).strip()
        
        # Validate
        if not title:
            messagebox.showerror("Error", "Title is required!")
            return
        
        try:
            # Insert into database
            self.cursor.execute('''
                INSERT INTO watch_log 
                (title, type, status, current_episode, total_episodes, rating, last_watched, notes)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (title, type_, status, current_ep, total_eps, rating, last_watched, notes))
            self.conn.commit()
            
            # Refresh data and close dialog
            self.load_data()
            self.add_dialog.destroy()
            messagebox.showinfo("Success", "Entry added successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add entry: {str(e)}")
    
    def update_entry(self):
        # Get values from form
        title = self.edit_title.get()
        type_ = self.edit_type.get()
        status = self.edit_status.get()
        current_ep = self.edit_current_ep.get()
        total_eps = self.edit_total_eps.get()
        rating = self.edit_rating.get()
        last_watched = self.edit_last_watched.get()
        notes = self.edit_notes.get("1.0", tk.END).strip()
        
        # Validate
        if not title:
            messagebox.showerror("Error", "Title is required!")
            return
        
        try:
            # Update database
            self.cursor.execute('''
                UPDATE watch_log 
                SET title=?, type=?, status=?, current_episode=?, total_episodes=?, rating=?, last_watched=?, notes=?
                WHERE id=?
            ''', (title, type_, status, current_ep, total_eps, rating, last_watched, notes, self.editing_id))
            self.conn.commit()
            
            # Refresh data and close dialog
            self.load_data()
            self.edit_dialog.destroy()
            messagebox.showinfo("Success", "Entry updated successfully!")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to update entry: {str(e)}")
    
    def delete_entry(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Warning", "Please select an entry to delete.")
            return
        
        item = self.tree.item(selected[0])
        values = item['values']
        
        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{values[1]}'?"):
            try:
                self.cursor.execute("DELETE FROM watch_log WHERE id=?", (values[0],))
                self.conn.commit()
                self.load_data()
                messagebox.showinfo("Success", "Entry deleted successfully!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete entry: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = AnimeWatchLog(root)
    root.mainloop()