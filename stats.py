import tkinter as tk
from tkinter import ttk
import pandas as pd
import numpy as np

DARK = {
    "bg":      "#1e1e2e",
    "surface": "#313244",
    "text":    "#cdd6f4",
    "subtext": "#a6adc8",
    "green":   "#a6e3a1",
    "blue":    "#89b4fa",
    "purple":  "#cba6f7",
    "orange":  "#fab387",
    "red":     "#f38ba8",
    "yellow":  "#f9e2af",
}


class StatsWindow(tk.Toplevel):
    def __init__(self, parent, collection):
        super().__init__(parent)
        self.collection = collection
        self.title(" Statistics")
        self.geometry("680x560")
        self.configure(bg=DARK["bg"])
        self._build_ui()

    def _load_df(self):
        docs = list(self.collection.find({}, {"_id": 0}))
        if not docs:
            return pd.DataFrame()
        df = pd.DataFrame(docs)
        df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0)
        df["date"]   = pd.to_datetime(df["date"], errors="coerce")
        return df

    def _build_ui(self):
        tk.Label(self, text="Expense Statistics",
                 font=("Segoe UI", 15, "bold"),
                 fg=DARK["text"], bg=DARK["bg"]).pack(pady=(18, 5))

        df = self._load_df()

        if df.empty:
            tk.Label(self, text="No data yet. Add some expenses first!",
                     font=("Segoe UI", 12), fg=DARK["subtext"],
                     bg=DARK["bg"]).pack(expand=True)
            return

        amounts = df["amount"].values

        # ── Summary cards ──────────────────────────────────────────────
        cards_frame = tk.Frame(self, bg=DARK["bg"])
        cards_frame.pack(fill="x", padx=20, pady=10)

        stats = [
            ("Total Spent",    f"₹{np.sum(amounts):,.2f}",          DARK["green"]),
            ("Transactions",   str(len(df)),                          DARK["blue"]),
            ("Average",        f"₹{np.mean(amounts):,.2f}",          DARK["purple"]),
            ("Highest",        f"₹{np.max(amounts):,.2f}",           DARK["orange"]),
            ("Lowest",         f"₹{np.min(amounts):,.2f}",           DARK["yellow"]),
            ("Std Deviation",  f"₹{np.std(amounts):,.2f}",           DARK["red"]),
        ]

        for i, (label, val, color) in enumerate(stats):
            r, c = divmod(i, 3)
            box = tk.Frame(cards_frame, bg=DARK["surface"], padx=15, pady=12)
            box.grid(row=r, column=c, padx=8, pady=6, sticky="nsew")
            cards_frame.columnconfigure(c, weight=1)
            tk.Label(box, text=val, font=("Segoe UI", 15, "bold"),
                     fg=color, bg=DARK["surface"]).pack()
            tk.Label(box, text=label, font=("Segoe UI", 9),
                     fg=DARK["subtext"], bg=DARK["surface"]).pack()

        # ── Category breakdown table ────────────────────────────────────
        tk.Label(self, text="Category Breakdown",
                 font=("Segoe UI", 12, "bold"),
                 fg=DARK["text"], bg=DARK["bg"]).pack(anchor="w", padx=25, pady=(10, 2))

        style = ttk.Style()
        style.configure("Stats.Treeview", background=DARK["surface"],
                        foreground=DARK["text"], rowheight=26,
                        fieldbackground=DARK["surface"], font=("Segoe UI", 10))
        style.configure("Stats.Treeview.Heading", background=DARK["bg"],
                        foreground=DARK["blue"], font=("Segoe UI", 10, "bold"))
        style.map("Stats.Treeview", background=[("selected", "#45475a")])

        cols = ("Category", "Count", "Total (₹)", "Average (₹)", "Share (%)")
        tree = ttk.Treeview(self, columns=cols, show="headings",
                            height=8, style="Stats.Treeview")

        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, anchor="center", width=118)

        # Build per-category stats using Pandas + NumPy
        total_all = np.sum(amounts)
        grouped = df.groupby("category")["amount"]
        for cat, grp in grouped:
            grp_arr = grp.values
            tree.insert("", "end", values=(
                cat,
                len(grp_arr),
                f"₹{np.sum(grp_arr):,.2f}",
                f"₹{np.mean(grp_arr):,.2f}",
                f"{np.sum(grp_arr)/total_all*100:.1f}%",
            ))

        tree.pack(fill="x", padx=20, pady=5)

        # ── Recent 5 transactions ───────────────────────────────────────
        tk.Label(self, text="Recent 5 Transactions",
                 font=("Segoe UI", 11, "bold"),
                 fg=DARK["text"], bg=DARK["bg"]).pack(anchor="w", padx=25, pady=(8, 2))

        recent = df.sort_values("date", ascending=False).head(5)
        for _, row in recent.iterrows():
            line = (f"  {str(row['date'])[:10]}  |  "
                    f"{row.get('title','—')[:28]:<28}  |  "
                    f"₹{row['amount']:,.2f}  |  {row.get('category','')}")
            tk.Label(self, text=line, font=("Segoe UI", 9),
                     fg=DARK["subtext"], bg=DARK["surface"],
                     anchor="w", padx=8).pack(fill="x", padx=20, pady=1)
