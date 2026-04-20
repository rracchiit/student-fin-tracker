import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
import re

CATEGORIES = ["Food", "Transport", "Shopping", "Entertainment",
              "Health", "Education", "Utilities", "Rent", "Other"]

DARK = {
    "bg":      "#1e1e2e",
    "surface": "#313244",
    "text":    "#cdd6f4",
    "subtext": "#a6adc8",
    "green":   "#a6e3a1",
    "red":     "#f38ba8",
    "blue":    "#89b4fa",
}

class AddExpenseWindow(tk.Toplevel):
    def __init__(self, parent, collection):
        super().__init__(parent)
        self.collection = collection
        self.title(" Add New Expense")
        self.geometry("420x520")
        self.resizable(False, False)
        self.configure(bg=DARK["bg"])
        self.grab_set()
        self._build_ui()

    def _label(self, parent, text):
        tk.Label(parent, text=text, font=("Segoe UI", 10),
                 fg=DARK["subtext"], bg=DARK["bg"], anchor="w").pack(fill="x", padx=30, pady=(10, 2))

    def _entry(self, parent, textvariable=None):
        e = tk.Entry(parent, font=("Segoe UI", 12),
                     bg=DARK["surface"], fg=DARK["text"],
                     insertbackground=DARK["text"], relief="flat",
                     textvariable=textvariable)
        e.pack(fill="x", padx=30, ipady=6)
        return e

    def _build_ui(self):
        tk.Label(self, text=" Add Expense", font=("Segoe UI", 15, "bold"),
                 fg=DARK["text"], bg=DARK["bg"]).pack(pady=(20, 5))

        # Title
        self._label(self, "Title / Description")
        self.title_var = tk.StringVar()
        self._entry(self, self.title_var)

        # Amount
        self._label(self, "Amount (₹)")
        self.amount_var = tk.StringVar()
        self._entry(self, self.amount_var)

        # Category
        self._label(self, "Category")
        self.cat_var = tk.StringVar(value=CATEGORIES[0])
        cb = ttk.Combobox(self, textvariable=self.cat_var, values=CATEGORIES,
                          state="readonly", font=("Segoe UI", 12))
        cb.pack(fill="x", padx=30, ipady=4)

        # Date
        self._label(self, "Date (YYYY-MM-DD)")
        self.date_var = tk.StringVar(value=str(date.today()))
        self._entry(self, self.date_var)

        # Note
        self._label(self, "Note (optional)")
        self.note_var = tk.StringVar()
        self._entry(self, self.note_var)

        # Buttons
        btn_row = tk.Frame(self, bg=DARK["bg"])
        btn_row.pack(pady=20)

        tk.Button(btn_row, text="  Save  ", font=("Segoe UI", 12, "bold"),
                  bg=DARK["green"], fg="#1e1e2e", relief="flat",
                  cursor="hand2", command=self._save).pack(side="left", padx=10)

        tk.Button(btn_row, text=" Cancel ", font=("Segoe UI", 12, "bold"),
                  bg=DARK["red"], fg="#1e1e2e", relief="flat",
                  cursor="hand2", command=self.destroy).pack(side="left", padx=10)

    def _save(self):
        title  = self.title_var.get().strip()
        amount = self.amount_var.get().strip()
        cat    = self.cat_var.get()
        dt     = self.date_var.get().strip()
        note   = self.note_var.get().strip()

        # Validate
        if not title:
            messagebox.showerror("Error", "Title cannot be empty.", parent=self)
            return
        try:
            amount = float(amount)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Enter a valid positive amount.", parent=self)
            return
        if not re.match(r"^\d{4}-\d{2}-\d{2}$", dt):
            messagebox.showerror("Error", "Date must be YYYY-MM-DD.", parent=self)
            return

        doc = {
            "title": title,
            "amount": amount,
            "category": cat,
            "date": dt,
            "note": note,
        }
        self.collection.insert_one(doc)
        messagebox.showinfo("Saved", f"Expense '{title}' saved!", parent=self)

        # Clear fields
        self.title_var.set("")
        self.amount_var.set("")
        self.date_var.set(str(date.today()))
        self.note_var.set("")
