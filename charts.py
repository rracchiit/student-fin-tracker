import tkinter as tk
from tkinter import messagebox
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("TkAgg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.patches as mpatches

DARK_BG   = "#1d1d2e"
SURFACE   = "#313244"
TEXT      = "#cdd6f4"
COLORS    = ["#a6e3a1","#89b4fa","#cba6f7","#f38ba8",
             "#fab387","#f9e2af","#94e2d5","#eba0ac","#b4befe"]


class ChartsWindow(tk.Toplevel):
    def __init__(self, parent, collection):
        super().__init__(parent)
        self.collection = collection
        self.title("Expense Charts")
        self.geometry("950x600")
        self.configure(bg=DARK_BG)
        self._build_ui()

    def _load_df(self):
        docs = list(self.collection.find({}, {"_id": 0, "amount": 1,
                                               "category": 1, "date": 1}))
        if not docs:
            return pd.DataFrame(columns=["amount", "category", "date"])
        df = pd.DataFrame(docs)
        df["amount"] = pd.to_numeric(df["amount"], errors="coerce").fillna(0)
        df["date"]   = pd.to_datetime(df["date"], errors="coerce")
        return df

    def _build_ui(self):
        ctrl = tk.Frame(self, bg=DARK_BG)
        ctrl.pack(pady=10)

        tk.Label(ctrl, text=" Expense Charts", font=("Segoe UI", 14, "bold"),
                 fg=TEXT, bg=DARK_BG).pack(side="left", padx=20)

        for label, cmd in [("Pie – Category", self._show_pie),
                            ("Bar – Monthly",  self._show_bar),
                            ("Line – Trend",   self._show_line)]:
            tk.Button(ctrl, text=label, font=("Segoe UI", 10, "bold"),
                      bg=SURFACE, fg=TEXT, relief="flat", cursor="hand2",
                      padx=10, pady=4, command=cmd).pack(side="left", padx=6)

        self.canvas_frame = tk.Frame(self, bg=DARK_BG)
        self.canvas_frame.pack(fill="both", expand=True, padx=15, pady=5)

        self._show_pie()  # default chart

    def _clear(self):
        for w in self.canvas_frame.winfo_children():
            w.destroy()

    def _embed(self, fig):
        self._clear()
        canvas = FigureCanvasTkAgg(fig, master=self.canvas_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
        plt.close(fig)

    def _show_pie(self):
        df = self._load_df()
        if df.empty:
            messagebox.showinfo("No Data", "No expenses recorded yet.", parent=self)
            return

        grouped = df.groupby("category")["amount"].sum()
        fig, ax = plt.subplots(figsize=(8, 5), facecolor=DARK_BG)
        ax.set_facecolor(DARK_BG)

        wedges, texts, autotexts = ax.pie(
            grouped.values,
            labels=grouped.index,
            autopct="%1.1f%%",
            colors=COLORS[:len(grouped)],
            startangle=140,
            pctdistance=0.8,
            wedgeprops={"edgecolor": DARK_BG, "linewidth": 2}
        )
        for t in texts + autotexts:
            t.set_color(TEXT)
            t.set_fontsize(10)

        ax.set_title("Spending by Category", color=TEXT, fontsize=14, pad=15)
        fig.tight_layout()
        self._embed(fig)

    def _show_bar(self):
        df = self._load_df()
        if df.empty or df["date"].isna().all():
            messagebox.showinfo("No Data", "No expense data with valid dates.", parent=self)
            return

        df["month"] = df["date"].dt.to_period("M").astype(str)
        monthly = df.groupby("month")["amount"].sum().sort_index()

        fig, ax = plt.subplots(figsize=(8, 5), facecolor=DARK_BG)
        ax.set_facecolor(DARK_BG)

        bars = ax.bar(monthly.index, monthly.values,
                      color=COLORS[1], edgecolor=DARK_BG, linewidth=1.5)
        for bar in bars:
            ax.text(bar.get_x() + bar.get_width()/2,
                    bar.get_height() + monthly.max() * 0.01,
                    f"₹{bar.get_height():,.0f}",
                    ha="center", va="bottom", color=TEXT, fontsize=8)

        ax.set_title("Monthly Spending", color=TEXT, fontsize=14)
        ax.set_xlabel("Month", color=TEXT)
        ax.set_ylabel("Amount (₹)", color=TEXT)
        ax.tick_params(colors=TEXT, rotation=30)
        ax.spines[:].set_color(SURFACE)
        ax.yaxis.grid(True, color=SURFACE)
        fig.tight_layout()
        self._embed(fig)

    def _show_line(self):
        df = self._load_df()
        if df.empty or df["date"].isna().all():
            messagebox.showinfo("No Data", "No expense data with valid dates.", parent=self)
            return

        df = df.sort_values("date")
        df["cumulative"] = np.cumsum(df["amount"].values)

        fig, ax = plt.subplots(figsize=(8, 5), facecolor=DARK_BG)
        ax.set_facecolor(DARK_BG)

        ax.plot(df["date"], df["cumulative"],
                color=COLORS[2], linewidth=2.5, marker="o",
                markersize=4, markerfacecolor=COLORS[0])
        ax.fill_between(df["date"], df["cumulative"], alpha=0.15, color=COLORS[2])

        ax.set_title("Cumulative Spending Over Time", color=TEXT, fontsize=14)
        ax.set_xlabel("Date", color=TEXT)
        ax.set_ylabel("Total Spent (₹)", color=TEXT)
        ax.tick_params(colors=TEXT, rotation=20)
        ax.spines[:].set_color(SURFACE)
        ax.yaxis.grid(True, color=SURFACE)
        fig.tight_layout()
        self._embed(fig)
