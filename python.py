import tkinter as tk
from tkinter import ttk, messagebox
import threading, time, queue, random
from datetime import datetime
from dataclasses import dataclass, field
from typing import List, Optional
@dataclass
class Job:
    id: int
    name: str
    priority: int
    duration: int
    status: str = "Pending"
    created_at: datetime = field(default_factory=datetime.now)
    started_at: Optional[datetime] = None
    completed_at: Optional[datetime] = None
class JobScheduler:
    def __init__(self):
        self.jobs: List[Job] = []
        self.running_job: Optional[Job] = None
        self.is_processing = False
        self.job_queue = queue.Queue()
        self.next_job_id = 1
    def add_job(self, name: str, priority: int, duration: int) -> Job:
        job = Job(id=self.next_job_id, name=name, priority=priority, duration=duration)
        self.jobs.append(job)
        self.job_queue.put(job)
        self.next_job_id += 1
        return job
    def remove_job(self, job_id: int) -> bool:
        for i, job in enumerate(self.jobs):
            if job.id == job_id and job.status == "Pending":
                self.jobs.pop(i)
                return True
        return False
    def get_jobs_by_status(self, status: str) -> List[Job]:
        return [job for job in self.jobs if job.status == status]
    def start_processing(self):
        self.is_processing = True
        threading.Thread(target=self._process_jobs, daemon=True).start()
    def stop_processing(self):
        self.is_processing = False
    def _process_jobs(self):
        while self.is_processing:
            try:
                job = self.job_queue.get_nowait()
                if job.status == "Pending":
                    self._execute_job(job)
            except queue.Empty:
                pass
            time.sleep(0.1)
    def _execute_job(self, job: Job):
        job.status, job.started_at, self.running_job = "Running", datetime.now(), job
        time.sleep(job.duration)
        job.status = "Completed" if random.random() < 0.9 else "Failed"
        job.completed_at, self.running_job = datetime.now(), None
class JobSchedulerGUI:
    def __init__(self):
        self.root = tk.Tk()
        self.scheduler = JobScheduler()
        self.setup_gui()
        self.update_display()
    def setup_gui(self):
        self.root.title("Job Scheduling System - Colorful Edition")
        self.root.geometry("1200x800")
        self.root.configure(bg='#1e1e2e')
        style = ttk.Style()
        style.theme_use('clam')
        styles = {
            'Title.TLabel': {'font': ('Segoe UI', 18, 'bold'), 'background': '#1e1e2e', 'foreground': '#89b4fa'},
            'Header.TLabel': {'font': ('Segoe UI', 12, 'bold'), 'background': '#1e1e2e', 'foreground': '#cdd6f4'},
            'Success.TLabel': {'foreground': '#a6e3a1', 'font': ('Segoe UI', 10, 'bold'), 'background': '#1e1e2e'},
            'Warning.TLabel': {'foreground': '#f9e2af', 'font': ('Segoe UI', 10, 'bold'), 'background': '#1e1e2e'},
            'Danger.TLabel': {'foreground': '#f38ba8', 'font': ('Segoe UI', 10, 'bold'), 'background': '#1e1e2e'},
            'Info.TLabel': {'foreground': '#89b4fa', 'font': ('Segoe UI', 10, 'bold'), 'background': '#1e1e2e'},
            'Accent.TButton': {'background': '#89b4fa', 'foreground': '#1e1e2e', 'font': ('Segoe UI', 10, 'bold')},
            'Success.TButton': {'background': '#a6e3a1', 'foreground': '#1e1e2e', 'font': ('Segoe UI', 10, 'bold')},
            'Danger.TButton': {'background': '#f38ba8', 'foreground': '#1e1e2e', 'font': ('Segoe UI', 10, 'bold')},
            'Card.TFrame': {'background': '#313244', 'relief': 'raised', 'borderwidth': 1},
            'Dark.TFrame': {'background': '#1e1e2e'},
            'TNotebook': {'background': '#1e1e2e', 'borderwidth': 0},
            'TNotebook.Tab': {'background': '#45475a', 'foreground': '#cdd6f4', 'padding': [20, 10], 'font': ('Segoe UI', 10, 'bold')},
            'Treeview': {'background': '#313244', 'foreground': '#cdd6f4', 'fieldbackground': '#313244', 'font': ('Segoe UI', 9)},
            'Treeview.Heading': {'background': '#45475a', 'foreground': '#89b4fa', 'font': ('Segoe UI', 9, 'bold')},
            'TEntry': {'fieldbackground': '#313244', 'foreground': '#cdd6f4', 'insertcolor': '#cdd6f4'},
            'TCombobox': {'fieldbackground': '#313244', 'foreground': '#cdd6f4', 'background': '#45475a'}
        }
        for style_name, config in styles.items():
            style.configure(style_name, **config)
        style.map('Accent.TButton', background=[('active', '#74c7ec')])
        style.map('Success.TButton', background=[('active', '#94e2d5')])
        style.map('Danger.TButton', background=[('active', '#eba0ac')])
        style.map('TNotebook.Tab', background=[('selected', '#89b4fa'), ('active', '#585b70')])
        style.map('Treeview', background=[('selected', '#89b4fa')])
        main_frame = ttk.Frame(self.root, padding="20", style='Dark.TFrame')
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        title_frame = ttk.Frame(main_frame, style='Dark.TFrame')
        title_frame.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        title_label = ttk.Label(title_frame, text="🚀 Job Scheduling System", style='Title.TLabel')
        title_label.grid(row=0, column=0)
        self.setup_control_panel(main_frame)
        self.setup_job_display(main_frame)
        self.setup_status_bar(main_frame)
    def setup_control_panel(self, parent):
        control_frame = ttk.LabelFrame(parent, text="🎛️ Job Control Panel", padding="15", style='Card.TFrame')
        control_frame.grid(row=1, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(0, 20))
        input_frame = ttk.Frame(control_frame, style='Dark.TFrame')
        input_frame.grid(row=0, column=0, sticky=(tk.W, tk.E))
        labels = ["📝 Job Name:", "⭐ Priority:", "⏱️ Duration (sec):"]
        self.job_name_var = tk.StringVar()
        self.priority_var = tk.StringVar(value="1")
        self.duration_var = tk.StringVar(value="5")
        widgets = [
            ttk.Entry(input_frame, textvariable=self.job_name_var, width=20),
            ttk.Combobox(input_frame, textvariable=self.priority_var, values=["1", "2", "3", "4", "5"], width=5, state="readonly"),
            ttk.Entry(input_frame, textvariable=self.duration_var, width=8)
        ]
        for i, (label, widget) in enumerate(zip(labels, widgets)):
            ttk.Label(input_frame, text=label, style='Header.TLabel').grid(row=0, column=i*2, padx=(0, 10), sticky=tk.W)
            widget.grid(row=0, column=i*2+1, padx=(0, 20))
        button_frame = ttk.Frame(control_frame, style='Dark.TFrame')
        button_frame.grid(row=1, column=0, pady=(15, 0))
        buttons = [
            ("➕ Add Job", self.add_job, 'Accent.TButton'),
            ("▶️ Start Processing", self.start_processing, 'Success.TButton'),
            ("⏹️ Stop Processing", self.stop_processing, 'Danger.TButton'),
            ("🧹 Clear Completed", self.clear_completed, 'Accent.TButton')
        ]
        for i, (text, command, style_name) in enumerate(buttons):
            btn = ttk.Button(button_frame, text=text, command=command, style=style_name)
            btn.grid(row=0, column=i, padx=(0, 10))
            if "Stop" in text:
                self.stop_button = btn
            elif "Start" in text:
                self.start_button = btn
    def setup_job_display(self, parent):
        display_frame = ttk.LabelFrame(parent, text="📊 Job Queue Dashboard", padding="15", style='Card.TFrame')
        display_frame.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=(0, 20))
        display_frame.columnconfigure(0, weight=1)
        display_frame.rowconfigure(0, weight=1)
        self.notebook = ttk.Notebook(display_frame)
        self.notebook.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        tabs = [
            ("📋 All Jobs", ('ID', 'Name', 'Priority', 'Duration', 'Status', 'Created', 'Started', 'Completed'), None),
            ("⏳ Pending Jobs", ('ID', 'Name', 'Priority', 'Duration', 'Created'), "🗑️ Remove Selected"),
            ("🔄 Running Jobs", ('ID', 'Name', 'Priority', 'Duration', 'Started', 'Progress'), None),
            ("✅ Completed Jobs", ('ID', 'Name', 'Priority', 'Duration', 'Status', 'Started', 'Completed', 'Duration'), None)
        ]
        self.trees = {}
        for i, (title, columns, button_text) in enumerate(tabs):
            self.setup_tab(title, columns, button_text, i)
    def setup_tab(self, title, columns, button_text, index):
        frame = ttk.Frame(self.notebook, style='Dark.TFrame')
        self.notebook.add(frame, text=title)
        tree = ttk.Treeview(frame, columns=columns, show='headings', height=15)
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100, anchor='center')
        scrollbar = ttk.Scrollbar(frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        tree.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        scrollbar.grid(row=0, column=1, sticky=(tk.N, tk.S))
        frame.columnconfigure(0, weight=1)
        frame.rowconfigure(0, weight=1)
        if button_text:
            ttk.Button(frame, text=button_text, command=self.remove_selected_job, style='Danger.TButton').grid(row=1, column=0, pady=(10, 0))
        tree_names = ['all_tree', 'pending_tree', 'running_tree', 'completed_tree']
        self.trees[tree_names[index]] = tree
    def setup_status_bar(self, parent):
        status_frame = ttk.Frame(parent, style='Dark.TFrame')
        status_frame.grid(row=3, column=0, columnspan=2, sticky=(tk.W, tk.E))
        self.status_label = ttk.Label(status_frame, text="🟢 Ready", style='Success.TLabel')
        self.status_label.grid(row=0, column=0, sticky=tk.W)
        self.stats_label = ttk.Label(status_frame, text="📊 Jobs: 0 | ⏳ Pending: 0 | 🔄 Running: 0 | ✅ Completed: 0", style='Info.TLabel')
        self.stats_label.grid(row=0, column=1, sticky=tk.E)
    def add_job(self):
        try:
            name = self.job_name_var.get().strip()
            priority = int(self.priority_var.get())
            duration = int(self.duration_var.get())
            if not name:
                messagebox.showerror("Error", "Please enter a job name")
                return
            if duration <= 0:
                messagebox.showerror("Error", "Duration must be positive")
                return
            job = self.scheduler.add_job(name, priority, duration)
            self.update_display()
            self.status_label.configure(text=f"✅ Added job: {name}", style='Success.TLabel')
            self.job_name_var.set("")
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numbers for priority and duration")
    def start_processing(self):
        if not self.scheduler.jobs:
            messagebox.showwarning("Warning", "No jobs to process")
            return
        self.scheduler.start_processing()
        self.start_button.configure(state='disabled')
        self.stop_button.configure(state='normal')
        self.status_label.configure(text="🔄 Processing started...", style='Info.TLabel')
        threading.Thread(target=self.update_loop, daemon=True).start()
    def stop_processing(self):
        self.scheduler.stop_processing()
        self.start_button.configure(state='normal')
        self.stop_button.configure(state='disabled')
        self.status_label.configure(text="⏹️ Processing stopped", style='Warning.TLabel')
    def remove_selected_job(self):
        selection = self.trees['pending_tree'].selection()
        if not selection:
            messagebox.showwarning("Warning", "Please select a job to remove")
            return
        job_id = int(self.trees['pending_tree'].item(selection[0])['values'][0])
        if self.scheduler.remove_job(job_id):
            self.update_display()
            self.status_label.configure(text=f"🗑️ Removed job ID: {job_id}", style='Warning.TLabel')
        else:
            messagebox.showerror("Error", "Could not remove job (may be running or completed)")
    def clear_completed(self):
        completed_jobs = self.scheduler.get_jobs_by_status("Completed")
        failed_jobs = self.scheduler.get_jobs_by_status("Failed")
        for job in completed_jobs + failed_jobs:
            self.scheduler.jobs.remove(job)
        self.update_display()
        self.status_label.configure(text=f"🧹 Cleared {len(completed_jobs + failed_jobs)} completed jobs", style='Success.TLabel')
    def update_display(self):
        for tree in self.trees.values():
            for item in tree.get_children():
                tree.delete(item)
        self.update_all_jobs()
        self.update_pending_jobs()
        self.update_running_jobs()
        self.update_completed_jobs()
        stats = self.get_job_statistics()
        self.stats_label.configure(text=f"📊 Jobs: {stats['total']} | ⏳ Pending: {stats['pending']} | 🔄 Running: {stats['running']} | ✅ Completed: {stats['completed']}")
    def update_all_jobs(self):
        for job in self.scheduler.jobs:
            self.trees['all_tree'].insert('', 'end', values=(
                job.id, job.name, job.priority, f"{job.duration}s", job.status,
                job.created_at.strftime("%H:%M:%S"),
                job.started_at.strftime("%H:%M:%S") if job.started_at else "-",
                job.completed_at.strftime("%H:%M:%S") if job.completed_at else "-"
            ))
    def update_pending_jobs(self):
        for job in self.scheduler.get_jobs_by_status("Pending"):
            self.trees['pending_tree'].insert('', 'end', values=(
                job.id, job.name, job.priority, f"{job.duration}s", job.created_at.strftime("%H:%M:%S")
            ))
    def update_running_jobs(self):
        for job in self.scheduler.get_jobs_by_status("Running"):
            self.trees['running_tree'].insert('', 'end', values=(
                job.id, job.name, job.priority, f"{job.duration}s",
                job.started_at.strftime("%H:%M:%S") if job.started_at else "-", "Running..."
            ))
    def update_completed_jobs(self):
        for job in self.scheduler.get_jobs_by_status("Completed") + self.scheduler.get_jobs_by_status("Failed"):
            actual_duration = "-"
            if job.started_at and job.completed_at:
                duration_seconds = (job.completed_at - job.started_at).total_seconds()
                actual_duration = f"{duration_seconds:.1f}s"          
            self.trees['completed_tree'].insert('', 'end', values=(
                job.id, job.name, job.priority, f"{job.duration}s", job.status,
                job.started_at.strftime("%H:%M:%S") if job.started_at else "-",
                job.completed_at.strftime("%H:%M:%S") if job.completed_at else "-",
                actual_duration
            ))    
    def get_job_statistics(self):
        return {
            'total': len(self.scheduler.jobs),
            'pending': len(self.scheduler.get_jobs_by_status("Pending")),
            'running': len(self.scheduler.get_jobs_by_status("Running")),
            'completed': len(self.scheduler.get_jobs_by_status("Completed")) + len(self.scheduler.get_jobs_by_status("Failed"))
        }
    def update_loop(self):
        while self.scheduler.is_processing:
            self.update_display()
            time.sleep(0.5)
    def run(self):
        self.root.mainloop()
if __name__ == "__main__":
    JobSchedulerGUI().run()
