import tkinter as tk
from tkinter import ttk, messagebox
import pandas as pd

DARK = {
    "bg":      "#1e1e2e",
    "surface": "#313244",
    "text":    "#cdd6f4",
    "subtext": "#a6adc8",
    "green":   "#a6e3a1",
    "red":     "#f38ba8",
    "blue":    "#89b4fa",
    "yellow":  "#f9e2af",
}

CATEGORIES = ["All", "Food", "Transport", "Shopping", "Entertainment",
              "Health", "Education", "Utilities", "Rent", "Other"]


class ViewExpensesWindow(tk.Toplevel):
    def __init__(self, parent, collection):
        super().__init__(parent)
        self.collection = collection
        self.title("📋 View & Manage Expenses")
        self.geometry("860x540")
        self.configure(bg=DARK["bg"])
        self._build_ui()
        self._load_data()

    def _build_ui(self):
        # Top bar
        top = tk.Frame(self, bg=DARK["bg"])
        top.pack(fill="x", padx=15, pady=10)

        tk.Label(top, text="Filter by Category:", font=("Segoe UI", 10),
                 fg=DARK["subtext"], bg=DARK["bg"]).pack(side="left")

        self.cat_filter = tk.StringVar(value="All")
        cb = ttk.Combobox(top, textvariable=self.cat_filter,
                          values=CATEGORIES, state="readonly", width=16)
        cb.pack(side="left", padx=8)
        cb.bind("<<ComboboxSelected>>", lambda e: self._load_data())

        tk.Button(top, text="🗑 Delete Selected", font=("Segoe UI", 10, "bold"),
                  bg=DARK["red"], fg="#1e1e2e", relief="flat",
                  cursor="hand2", command=self._delete_selected).pack(side="right", padx=5)

        tk.Button(top, text="✏ Edit Selected", font=("Segoe UI", 10, "bold"),
                  bg=DARK["yellow"], fg="#1e1e2e", relief="flat",
                  cursor="hand2", command=self._edit_selected).pack(side="right", padx=5)

        # Treeview
        cols = ("Title", "Amount (₹)", "Category", "Date", "Note")
        self.tree = ttk.Treeview(self, columns=cols, show="headings", height=20)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Treeview", background=DARK["surface"],
                        foreground=DARK["text"], rowheight=28,
                        fieldbackground=DARK["surface"], font=("Segoe UI", 10))
        style.configure("Treeview.Heading", background=DARK["bg"],
                        foreground=DARK["blue"], font=("Segoe UI", 10, "bold"))
        style.map("Treeview", background=[("selected", "#45475a")])

        widths = [200, 110, 120, 100, 200]
        for col, w in zip(cols, widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=w, anchor="center")

        scroll = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scroll.set)
        self.tree.pack(side="left", fill="both", expand=True, padx=(15, 0), pady=5)
        scroll.pack(side="left", fill="y", pady=5)

        # Status bar
        self.status_var = tk.StringVar()
        tk.Label(self, textvariable=self.status_var, font=("Segoe UI", 9),
                 fg=DARK["subtext"], bg=DARK["bg"]).pack(pady=4)

    def _load_data(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        query = {}
        if self.cat_filter.get() != "All":
            query["category"] = self.cat_filter.get()

        docs = list(self.collection.find(query, {"_id": 1, "title": 1,
                                                  "amount": 1, "category": 1,
                                                  "date": 1, "note": 1}))
        # Sort by date descending
        docs.sort(key=lambda x: x.get("date", ""), reverse=True)

        total = 0
        for doc in docs:
            amt = doc.get("amount", 0)
            total += amt
            self.tree.insert("", "end", iid=str(doc["_id"]),
                             values=(doc.get("title", ""),
                                     f"₹{amt:,.2f}",
                                     doc.get("category", ""),
                                     doc.get("date", ""),
                                     doc.get("note", "")))

        self.status_var.set(f"{len(docs)} records  |  Total: ₹{total:,.2f}")

    def _delete_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Select a row to delete.", parent=self)
            return
        if not messagebox.askyesno("Confirm", f"Delete {len(sel)} record(s)?", parent=self):
            return
        for iid in sel:
            self.collection.delete_one({"_id": iid})
        self._load_data()
        messagebox.showinfo("Done", "Record(s) deleted.", parent=self)

    def _edit_selected(self):
        sel = self.tree.selection()
        if not sel:
            messagebox.showwarning("No Selection", "Select a row to edit.", parent=self)
            return
        if len(sel) > 1:
            messagebox.showwarning("Too Many", "Select only one row to edit.", parent=self)
            return
        iid = sel[0]
        doc = self.collection.find_one({"_id": iid})
        if not doc:
            # Fallback for InMemoryCollection (stored without typed _id)
            docs = list(self.collection.find())
            doc = next((d for d in docs if str(d.get("_id")) == iid), None)
        if doc:
            EditWindow(self, self.collection, doc, self._load_data)


class EditWindow(tk.Toplevel):
    def __init__(self, parent, collection, doc, on_save_cb):
        super().__init__(parent)
        self.collection = collection
        self.doc = doc
        self.on_save_cb = on_save_cb
        self.title("✏ Edit Expense")
        self.geometry("400x420")
        self.resizable(False, False)
        self.configure(bg=DARK["bg"])
        self.grab_set()
        self._build_ui()

    def _field(self, label, initial):
        tk.Label(self, text=label, font=("Segoe UI", 10),
                 fg=DARK["subtext"], bg=DARK["bg"]).pack(fill="x", padx=25, pady=(8, 2))
        var = tk.StringVar(value=str(initial))
        tk.Entry(self, textvariable=var, font=("Segoe UI", 12),
                 bg=DARK["surface"], fg=DARK["text"],
                 insertbackground=DARK["text"], relief="flat"
                 ).pack(fill="x", padx=25, ipady=5)
        return var

    def _build_ui(self):
        tk.Label(self, text="✏ Edit Expense", font=("Segoe UI", 14, "bold"),
                 fg=DARK["text"], bg=DARK["bg"]).pack(pady=(16, 5))

        self.title_var  = self._field("Title",    self.doc.get("title", ""))
        self.amount_var = self._field("Amount",   self.doc.get("amount", ""))
        self.date_var   = self._field("Date",     self.doc.get("date", ""))
        self.note_var   = self._field("Note",     self.doc.get("note", ""))

        tk.Label(self, text="Category", font=("Segoe UI", 10),
                 fg=DARK["subtext"], bg=DARK["bg"]).pack(fill="x", padx=25, pady=(8, 2))
        cats = ["Food","Transport","Shopping","Entertainment","Health",
                "Education","Utilities","Rent","Other"]
        self.cat_var = tk.StringVar(value=self.doc.get("category", cats[0]))
        ttk.Combobox(self, textvariable=self.cat_var, values=cats,
                     state="readonly", font=("Segoe UI", 12)).pack(fill="x", padx=25, ipady=4)

        btn_row = tk.Frame(self, bg=DARK["bg"])
        btn_row.pack(pady=18)
        tk.Button(btn_row, text=" Update ", font=("Segoe UI", 11, "bold"),
                  bg=DARK["green"], fg="#1e1e2e", relief="flat",
                  cursor="hand2", command=self._update).pack(side="left", padx=8)
        tk.Button(btn_row, text=" Cancel ", font=("Segoe UI", 11, "bold"),
                  bg=DARK["red"], fg="#1e1e2e", relief="flat",
                  cursor="hand2", command=self.destroy).pack(side="left", padx=8)

    def _update(self):
        try:
            amount = float(self.amount_var.get())
        except ValueError:
            messagebox.showerror("Error", "Invalid amount.", parent=self)
            return

        self.collection.update_one(
            {"_id": self.doc["_id"]},
            {"$set": {
                "title":    self.title_var.get().strip(),
                "amount":   amount,
                "date":     self.date_var.get().strip(),
                "note":     self.note_var.get().strip(),
                "category": self.cat_var.get(),
            }}
        )
        messagebox.showinfo("Updated", "Expense updated!", parent=self)
        self.on_save_cb()
        self.destroy()
