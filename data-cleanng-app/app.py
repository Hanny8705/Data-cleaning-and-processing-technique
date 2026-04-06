import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import pandas as pd
import os
from pathlib import Path
import numpy as np
from datetime import datetime
import re

class DebuggedDataCleaner:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🚀 DataClean Pro - DEBUGGED VERSION")
        self.root.geometry("1200x800")
        
        # Colors
        self.colors = {
            'primary': '#6366f1',
            'secondary': '#10b981', 
            'accent': '#f59e0b',
            'error': '#ef4444'
        }
        
        self.original_files = {}
        self.cleaned_files = {}
        self.current_file = None
        
        print("🔧 INIT: Application starting...")
        self.create_ui()
    
    def create_ui(self):
        """Create simple debugged UI"""
        # Header
        header = tk.Frame(self.root, bg=self.colors['primary'], height=70)
        header.pack(fill='x')
        header.pack_propagate(False)
        
        tk.Label(header, text="🧹 DataClean Pro - DEBUG MODE", 
                font=("Arial", 16, "bold"), fg="white", bg=self.colors['primary']).pack(pady=20)
        
        # Main container
        main_frame = tk.Frame(self.root)
        main_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        # Left panel
        left_frame = tk.Frame(main_frame, width=300)
        left_frame.pack(side='left', fill='y')
        left_frame.pack_propagate(False)
        
        # Right panel
        right_frame = tk.Frame(main_frame)
        right_frame.pack(side='right', fill='both', expand=True, padx=(10, 0))
        
        self.create_controls(left_frame)
        self.create_display(right_frame)
    
    def create_controls(self, parent):
        """Create control panel"""
        # Upload section
        upload_frame = tk.LabelFrame(parent, text="📁 FILE UPLOAD", font=("Arial", 10, "bold"), padx=10, pady=10)
        upload_frame.pack(fill='x', pady=(0, 10))
        
        tk.Button(upload_frame, text="UPLOAD CSV FILES", command=self.upload_files,
                 bg=self.colors['primary'], fg='white', font=("Arial", 11, "bold"),
                 pady=8).pack(fill='x')
        
        # File list
        file_list_frame = tk.Frame(upload_frame)
        file_list_frame.pack(fill='both', expand=True, pady=(10, 0))
        
        self.file_listbox = tk.Listbox(file_list_frame, height=6, font=("Arial", 9))
        self.file_listbox.pack(side='left', fill='both', expand=True)
        
        scrollbar = tk.Scrollbar(file_list_frame)
        scrollbar.pack(side='right', fill='y')
        self.file_listbox.config(yscrollcommand=scrollbar.set)
        scrollbar.config(command=self.file_listbox.yview)
        
        self.file_listbox.bind('<<ListboxSelect>>', self.on_file_select)
        
        # Cleaning options
        clean_frame = tk.LabelFrame(parent, text="⚡ CLEANING OPTIONS", font=("Arial", 10, "bold"), padx=10, pady=10)
        clean_frame.pack(fill='x', pady=(0, 10))
        
        self.remove_duplicates = tk.BooleanVar(value=True)
        tk.Checkbutton(clean_frame, text="Remove Duplicate Rows", variable=self.remove_duplicates).pack(anchor='w', pady=2)
        
        self.fill_missing = tk.BooleanVar(value=True)
        tk.Checkbutton(clean_frame, text="Fill Missing Values", variable=self.fill_missing).pack(anchor='w', pady=2)
        
        self.clean_text = tk.BooleanVar(value=True)
        tk.Checkbutton(clean_frame, text="Clean Text Fields", variable=self.clean_text).pack(anchor='w', pady=2)
        
        self.fix_email_case = tk.BooleanVar(value=True)
        tk.Checkbutton(clean_frame, text="Fix Email Case (UPPER → lower)", variable=self.fix_email_case).pack(anchor='w', pady=2)
        
        # Actions
        action_frame = tk.LabelFrame(parent, text="🎯 ACTIONS", font=("Arial", 10, "bold"), padx=10, pady=10)
        action_frame.pack(fill='x', pady=(0, 10))
        
        tk.Button(action_frame, text="CLEAN ALL FILES", command=self.clean_all_files,
                 bg=self.colors['accent'], fg='white', font=("Arial", 11, "bold"), 
                 pady=10).pack(fill='x', pady=2)
        
        tk.Button(action_frame, text="EXPORT TO EXCEL", command=self.export_excel,
                 bg=self.colors['primary'], fg='white', font=("Arial", 11, "bold"), 
                 pady=10).pack(fill='x', pady=2)
        
        # Debug info
        debug_frame = tk.LabelFrame(parent, text="🔧 DEBUG INFO", font=("Arial", 10, "bold"), padx=10, pady=10)
        debug_frame.pack(fill='both', expand=True)
        
        self.debug_text = scrolledtext.ScrolledText(debug_frame, height=8, font=("Arial", 8))
        self.debug_text.pack(fill='both', expand=True)
        self.debug_text.insert('1.0', "Debug information will appear here...\n")
        self.debug_text.see(tk.END)
    
    def create_display(self, parent):
        """Create data display area"""
        # Notebook for tabs
        self.notebook = ttk.Notebook(parent)
        self.notebook.pack(fill='both', expand=True)
        
        # Original data tab
        orig_tab = tk.Frame(self.notebook)
        self.notebook.add(orig_tab, text="📄 ORIGINAL DATA")
        
        tk.Label(orig_tab, text="Original Data - Select a file from the list", 
                font=("Arial", 11), fg='gray').pack(pady=10)
        
        # Frame for treeview with scrollbars
        tree_frame = tk.Frame(orig_tab)
        tree_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        self.original_tree = ttk.Treeview(tree_frame)
        self.original_tree.pack(side='left', fill='both', expand=True)
        
        # Scrollbar for original tree
        scrollbar_orig = tk.Scrollbar(tree_frame, orient='vertical', command=self.original_tree.yview)
        scrollbar_orig.pack(side='right', fill='y')
        self.original_tree.configure(yscrollcommand=scrollbar_orig.set)
        
        # Cleaned data tab  
        clean_tab = tk.Frame(self.notebook)
        self.notebook.add(clean_tab, text="✨ CLEANED DATA")
        
        tk.Label(clean_tab, text="Cleaned Data - Files will appear here after cleaning", 
                font=("Arial", 11), fg='gray').pack(pady=10)
        
        # Frame for cleaned treeview with scrollbars
        tree_frame_clean = tk.Frame(clean_tab)
        tree_frame_clean.pack(fill='both', expand=True, padx=10, pady=5)
        
        self.cleaned_tree = ttk.Treeview(tree_frame_clean)
        self.cleaned_tree.pack(side='left', fill='both', expand=True)
        
        # Scrollbar for cleaned tree
        scrollbar_clean = tk.Scrollbar(tree_frame_clean, orient='vertical', command=self.cleaned_tree.yview)
        scrollbar_clean.pack(side='right', fill='y')
        self.cleaned_tree.configure(yscrollcommand=scrollbar_clean.set)
    
    def log_debug(self, message):
        """Add debug message to debug text"""
        self.debug_text.config(state='normal')
        self.debug_text.insert(tk.END, f"🔧 {message}\n")
        self.debug_text.see(tk.END)
        self.debug_text.config(state='disabled')
        print(f"DEBUG: {message}")
    
    def upload_files(self):
        """Upload CSV files - WITH DEBUG LOGGING"""
        file_paths = filedialog.askopenfilenames(
            title="Select CSV Files",
            filetypes=[("CSV files", "*.csv")]
        )
        
        self.log_debug(f"Upload called. Selected {len(file_paths)} files")
        
        if not file_paths:
            self.log_debug("No files selected")
            return
        
        success_count = 0
        for file_path in file_paths:
            try:
                self.log_debug(f"Reading file: {file_path}")
                df = pd.read_csv(file_path)
                filename = os.path.basename(file_path)
                
                self.log_debug(f"Successfully read {filename}: {len(df)} rows, {len(df.columns)} columns")
                
                # Store original data
                self.original_files[filename] = df
                
                # Add to listbox
                self.file_listbox.insert(tk.END, filename)
                
                success_count += 1
                
            except Exception as e:
                error_msg = f"Failed to load {file_path}: {e}"
                self.log_debug(error_msg)
                messagebox.showerror("Error", error_msg)
        
        if success_count > 0:
            self.log_debug(f"Successfully loaded {success_count} files")
            messagebox.showinfo("Success", f"Loaded {success_count} file(s)!")
        else:
            self.log_debug("No files were successfully loaded")
    
    def on_file_select(self, event):
        """When file is selected from list"""
        selection = self.file_listbox.curselection()
        if selection:
            filename = self.file_listbox.get(selection[0])
            self.current_file = filename
            self.log_debug(f"File selected: {filename}")
            
            # Show original data
            if filename in self.original_files:
                self.log_debug(f"Showing original data for {filename}")
                self.show_data_in_tree(self.original_files[filename], self.original_tree)
            
            # Show cleaned data if available
            if filename in self.cleaned_files:
                self.log_debug(f"Showing cleaned data for {filename}")
                self.show_data_in_tree(self.cleaned_files[filename], self.cleaned_tree)
                self.notebook.select(1)  # Switch to cleaned tab
            else:
                self.log_debug(f"No cleaned data available for {filename}")
    
    def clean_all_files(self):
        """CLEAN ALL FILES - WITH COMPLETE DEBUGGING"""
        self.log_debug("=== STARTING CLEANING PROCESS ===")
        
        if not self.original_files:
            self.log_debug("ERROR: No files to clean!")
            messagebox.showwarning("Warning", "Please upload files first!")
            return
        
        try:
            self.cleaned_files = {}
            total_files = len(self.original_files)
            self.log_debug(f"Processing {total_files} files...")
            
            for filename, original_df in self.original_files.items():
                self.log_debug(f"🔧 Cleaning file: {filename}")
                self.log_debug(f"   Original: {len(original_df)} rows, {len(original_df.columns)} columns")
                
                # Make a copy for cleaning
                cleaned_df = original_df.copy()
                
                # 1. REMOVE DUPLICATES
                if self.remove_duplicates.get():
                    before_dup = len(cleaned_df)
                    cleaned_df = cleaned_df.drop_duplicates()
                    removed_dup = before_dup - len(cleaned_df)
                    if removed_dup > 0:
                        self.log_debug(f"   ✅ Removed {removed_dup} duplicate rows")
                
                # 2. FILL MISSING VALUES
                if self.fill_missing.get():
                    missing_before = cleaned_df.isnull().sum().sum()
                    self.log_debug(f"   Missing values before: {missing_before}")
                    
                    for col in cleaned_df.columns:
                        if cleaned_df[col].isnull().any():
                            missing_count = cleaned_df[col].isnull().sum()
                            
                            if pd.api.types.is_numeric_dtype(cleaned_df[col]):
                                fill_val = cleaned_df[col].median()
                                if pd.notna(fill_val):
                                    cleaned_df[col] = cleaned_df[col].fillna(fill_val)
                                    self.log_debug(f"   ✅ {col}: Filled {missing_count} missing with median {fill_val:.2f}")
                                else:
                                    cleaned_df[col] = cleaned_df[col].fillna(0)
                                    self.log_debug(f"   ✅ {col}: Filled {missing_count} missing with 0")
                            else:
                                cleaned_df[col] = cleaned_df[col].fillna('Unknown')
                                self.log_debug(f"   ✅ {col}: Filled {missing_count} missing with 'Unknown'")
                    
                    missing_after = cleaned_df.isnull().sum().sum()
                    self.log_debug(f"   Missing values after: {missing_after}")
                
                # 3. CLEAN TEXT DATA
                if self.clean_text.get():
                    text_cols = cleaned_df.select_dtypes(include=['object']).columns
                    self.log_debug(f"   Cleaning text columns: {list(text_cols)}")
                    
                    for col in text_cols:
                        # Clean basic text
                        cleaned_df[col] = cleaned_df[col].astype(str).str.strip()
                        
                        # Smart formatting based on column name
                        col_lower = col.lower()
                        if any(word in col_lower for word in ['name', 'first', 'last', 'full']):
                            cleaned_df[col] = cleaned_df[col].str.title()
                            self.log_debug(f"   ✅ {col}: Formatted as Title Case")
                        elif any(word in col_lower for word in ['department', 'category', 'title']):
                            cleaned_df[col] = cleaned_df[col].str.title()
                            self.log_debug(f"   ✅ {col}: Standardized formatting")
                
                # 4. FIX EMAIL CASE
                if self.fix_email_case.get():
                    email_columns = [col for col in cleaned_df.columns if 'email' in col.lower()]
                    self.log_debug(f"   Email columns found: {email_columns}")
                    
                    for col in email_columns:
                        email_fixes = 0
                        for idx, email in enumerate(cleaned_df[col]):
                            if pd.isna(email) or email == 'Unknown':
                                continue
                            
                            original_email = str(email)
                            # Convert to lowercase
                            fixed_email = original_email.lower()
                            
                            if fixed_email != original_email:
                                cleaned_df.at[idx, col] = fixed_email
                                email_fixes += 1
                        
                        if email_fixes > 0:
                            self.log_debug(f"   ✅ {col}: Fixed {email_fixes} email cases")
                
                # Store cleaned data
                self.cleaned_files[filename] = cleaned_df
                self.log_debug(f"   ✅ Finished cleaning {filename}")
                self.log_debug(f"   Final: {len(cleaned_df)} rows, {len(cleaned_df.columns)} columns")
            
            self.log_debug(f"=== CLEANING COMPLETED ===")
            self.log_debug(f"Total files cleaned: {len(self.cleaned_files)}")
            
            # UPDATE DISPLAY - THIS IS THE KEY FIX!
            self.update_display_after_cleaning()
            
            messagebox.showinfo("Success", 
                              f"✅ All files cleaned successfully!\n\n"
                              f"Cleaned files: {len(self.cleaned_files)}\n"
                              f"Check the 'Cleaned Data' tab!")
            
        except Exception as e:
            error_msg = f"Cleaning failed: {str(e)}"
            self.log_debug(f"ERROR: {error_msg}")
            messagebox.showerror("Error", error_msg)
    
    def update_display_after_cleaning(self):
        """UPDATE THE DISPLAY TO SHOW CLEANED FILES - FIXED!"""
        self.log_debug("Updating display after cleaning...")
        
        # Select the first file in the listbox
        if self.file_listbox.size() > 0:
            self.file_listbox.selection_clear(0, tk.END)
            self.file_listbox.selection_set(0)
            first_file = self.file_listbox.get(0)
            self.current_file = first_file
            
            self.log_debug(f"Selected first file: {first_file}")
            
            # Show cleaned data for the first file
            if first_file in self.cleaned_files:
                self.log_debug(f"Showing cleaned data for {first_file}")
                self.show_data_in_tree(self.cleaned_files[first_file], self.cleaned_tree)
                
                # FORCE SWITCH TO CLEANED TAB
                self.notebook.select(1)  # This switches to the cleaned data tab
                self.log_debug("Switched to Cleaned Data tab")
            else:
                self.log_debug(f"ERROR: {first_file} not in cleaned_files!")
        else:
            self.log_debug("ERROR: No files in listbox!")
    
    def show_data_in_tree(self, df, tree_widget):
        """Show dataframe in treeview - DEBUGGED VERSION"""
        self.log_debug(f"Showing data in treeview: {len(df)} rows, {len(df.columns)} columns")
        
        try:
            # Clear existing data
            for item in tree_widget.get_children():
                tree_widget.delete(item)
            
            # Set columns
            tree_widget["columns"] = list(df.columns)
            tree_widget["show"] = "headings"
            
            # Configure columns
            for col in df.columns:
                tree_widget.heading(col, text=col)
                tree_widget.column(col, width=100)
            
            # Add data (first 50 rows for performance)
            preview_data = df.head(50)
            self.log_debug(f"Adding {len(preview_data)} rows to treeview")
            
            row_count = 0
            for _, row in preview_data.iterrows():
                tree_widget.insert("", "end", values=list(row))
                row_count += 1
            
            self.log_debug(f"Successfully added {row_count} rows to treeview")
            
        except Exception as e:
            error_msg = f"Error showing data in tree: {e}"
            self.log_debug(error_msg)
    
    def export_excel(self):
        """Export to multi-sheet Excel"""
        if not self.cleaned_files:
            self.log_debug("ERROR: No cleaned data to export!")
            messagebox.showwarning("Warning", "No cleaned data to export! Please clean files first.")
            return
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
            title="Save Cleaned Data as Excel"
        )
        
        if not file_path:
            return
        
        try:
            with pd.ExcelWriter(file_path, engine='openpyxl') as writer:
                # Export each cleaned file as separate sheet
                sheet_count = 0
                for filename, df in self.cleaned_files.items():
                    sheet_name = filename.replace('.csv', '')[:31]
                    df.to_excel(writer, sheet_name=sheet_name, index=False)
                    sheet_count += 1
                    self.log_debug(f"Exported sheet: {sheet_name}")
                
                # Create summary sheet
                summary_data = []
                for filename in self.cleaned_files:
                    orig_df = self.original_files[filename]
                    clean_df = self.cleaned_files[filename]
                    
                    summary_data.append({
                        'File Name': filename,
                        'Original Rows': len(orig_df),
                        'Cleaned Rows': len(clean_df),
                        'Rows Changed': len(orig_df) - len(clean_df),
                        'Missing Values Fixed': orig_df.isnull().sum().sum() - clean_df.isnull().sum().sum()
                    })
                
                summary_df = pd.DataFrame(summary_data)
                summary_df.to_excel(writer, sheet_name='Summary', index=False)
                sheet_count += 1
            
            self.log_debug(f"Excel export completed: {sheet_count} sheets")
            messagebox.showinfo("Export Successful", 
                              f"✅ Excel file created!\n\n"
                              f"Sheets: {sheet_count}\n"
                              f"File: {os.path.basename(file_path)}")
            
        except Exception as e:
            error_msg = f"Export failed: {e}"
            self.log_debug(error_msg)
            messagebox.showerror("Export Error", error_msg)
    
    def run(self):
        """Start the application"""
        self.log_debug("Application started successfully!")
        self.root.mainloop()
        
        
        

# Create sample data for testing
def create_debug_test_files():
    """Create test CSV files for debugging"""
    test_dir = Path("debug_data")
    test_dir.mkdir(exist_ok=True)
    
    # Simple test file
    employees = {
        'Name': ['JOHN DOE', 'jane smith', 'Bob Johnson'],
        'Email': ['JOHN@COMPANY.COM', 'JANE@COMPANY.COM', 'BOB@COMPANY.COM'],
        'Age': [30, 25, 35],
        'Department': ['ENGINEERING', 'MARKETING', 'SALES']
    }
    
    # Save file
    pd.DataFrame(employees).to_csv(test_dir / "test_employees.csv", index=False)
    
    print("✅ DEBUG TEST FILE CREATED:")
    print("   📁 debug_data/test_employees.csv")
    print("   This file has UPPERCASE emails to test case conversion")

# Run the application
if __name__ == "__main__":
    print("🚀 DEBUGGED DATA CLEAN PRO - FILES WILL APPEAR!")
    print("================================================")
    
    # Create test file
    create_debug_test_files()
    
    print("💡 Upload 'debug_data/test_employees.csv' to test")
    print("💡 Watch the debug console for real-time progress")
    
    app = DebuggedDataCleaner()
    app.run()