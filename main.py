import tkinter as tk
from tkinter import ttk, messagebox
import subprocess
import sys
 
# Auto-install required packages
def install(pkg):
    subprocess.check_call([sys.executable, "-m", "pip", "install", pkg, "-q"])
 
for pkg in ["pymongo", "pandas", "matplotlib", "numpy"]:
    try:
        __import__(pkg if pkg != "pymongo" else "pymongo")
    except ImportError:
        install(pkg)
 
from db import get_collection
from add_expense import AddExpenseWindow
from view_expenses import ViewExpensesWindow
from charts import ChartsWindow
from stats import StatsWindow
 
class ExpenseTrackerApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Personal Expense Tracker")
        self.geometry("700x500")
        self.resizable(False, False)
        self.configure(bg="#1e1e2e")
 
        self.collection = get_collection()
 
        self._build_ui()
 
    def _build_ui(self):
        # Header
        header = tk.Frame(self, bg="#313244", pady=15)
        header.pack(fill="x")
        tk.Label(header, text=" Personal Expense Tracker",
                 font=("Segoe UI", 20, "bold"),
                 fg="#cdd6f4", bg="#313244").pack()
        tk.Label(header, text="Track • Analyze • Save",
                 font=("Segoe UI", 10),
                 fg="#a6adc8", bg="#313244").pack()
 
        # Summary bar
        self.summary_frame = tk.Frame(self, bg="#1e1e2e", pady=10)
        self.summary_frame.pack(fill="x", padx=30)
        self._refresh_summary()
 
        # Menu buttons
        btn_frame = tk.Frame(self, bg="#1e1e2e")
        btn_frame.pack(expand=True)
 
        buttons = [
            ("  Add Expense",     "#a6e3a1", self.open_add),
            ("  View / Edit",     "#89b4fa", self.open_view),
            ("  Charts",          "#cba6f7", self.open_charts),
            ("  Statistics",      "#fab387", self.open_stats),
            ("  Exit",            "#f38ba8", self.quit),
        ]
 
        for idx, (text, color, cmd) in enumerate(buttons):
            r, c = divmod(idx, 2)
            btn = tk.Button(btn_frame, text=text, font=("Segoe UI", 12, "bold"),
                            bg=color, fg="#1e1e2e", activebackground=color,
                            width=22, height=2, relief="flat", cursor="hand2",
                            command=cmd)
            btn.grid(row=r, column=c, padx=12, pady=8)
 
        # Exit button spans both columns if odd count
        if len(buttons) % 2 != 0:
            last_btn = btn_frame.grid_slaves(row=(len(buttons)-1)//2)[0]
            last_btn.grid(columnspan=2)
 
        # Footer
        tk.Label(self, text="B.Tech CSEG1021 – Python Programming Project",
                 font=("Segoe UI", 8), fg="#585b70", bg="#1e1e2e").pack(side="bottom", pady=6)
 
    def _refresh_summary(self):
        for w in self.summary_frame.winfo_children():
            w.destroy()
 
        import pandas as pd
        import numpy as np
 
        docs = list(self.collection.find({}, {"_id": 0, "amount": 1}))
        amounts = np.array([d["amount"] for d in docs]) if docs else np.array([0])
        total = float(np.sum(amounts))
        count = len(docs)
 
        stats = [
            ("Total Spent", f"₹{total:,.2f}", "#a6e3a1"),
            ("Transactions", str(count), "#89b4fa"),
            ("Average", f"₹{float(np.mean(amounts)):,.2f}", "#cba6f7"),
        ]
        for label, val, color in stats:
            box = tk.Frame(self.summary_frame, bg="#313244", padx=20, pady=8)
            box.pack(side="left", expand=True, fill="x", padx=8)
            tk.Label(box, text=val, font=("Segoe UI", 16, "bold"),
                     fg=color, bg="#313244").pack()
            tk.Label(box, text=label, font=("Segoe UI", 9),
                     fg="#a6adc8", bg="#313244").pack()
 
    def open_add(self):
        win = AddExpenseWindow(self, self.collection)
        self.wait_window(win)
        self._refresh_summary()
 
    def open_view(self):
        ViewExpensesWindow(self, self.collection)
 
    def open_charts(self):
        ChartsWindow(self, self.collection)
 
    def open_stats(self):
        StatsWindow(self, self.collection)
 
 
if __name__ == "__main__":
    app = ExpenseTrackerApp()
    app.mainloop()