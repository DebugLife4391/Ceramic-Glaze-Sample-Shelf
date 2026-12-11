"""
Controls bar — Reset Filters, Clear Selection, Export Swatch List.
"""
import tkinter as tk
from tkinter import filedialog, messagebox
from datetime import datetime


class ControlsBar(tk.Frame):
    """Bottom action bar with Reset, Clear, and Export buttons."""

    def __init__(self, parent, on_reset, on_clear, get_export_data, **kwargs):
        super().__init__(parent, bg="#3A3228", pady=8, padx=14, **kwargs)
        self._on_reset = on_reset
        self._on_clear = on_clear
        self._get_export_data = get_export_data
        self._build_ui()

    def _btn(self, text, cmd, accent=False):
        bg = "#C8A060" if accent else "#5A5048"
        fg = "#1A1208" if accent else "#EDE8DF"
        abg = "#D8B070" if accent else "#6A6058"
        return tk.Button(
            self, text=text, command=cmd,
            bg=bg, fg=fg, activebackground=abg, activeforeground=fg,
            relief="flat", font=("Segoe UI", 9, "bold"),
            padx=14, pady=6, cursor="hand2",
        )

    def _build_ui(self):
        # App title on the left
        tk.Label(
            self, text="🏺  Ceramic Glaze Sample Shelf",
            bg="#3A3228", fg="#C8A860",
            font=("Segoe UI", 11, "bold"),
        ).pack(side="left", padx=(0, 20))

        # Buttons on the right
        self._btn("Export Swatch List", self._export, accent=True).pack(side="right", padx=4)
        self._btn("Clear Selection", self._on_clear).pack(side="right", padx=4)
        self._btn("Reset Filters", self._on_reset).pack(side="right", padx=4)

        # Status var
        self._status_var = tk.StringVar(value="")
        tk.Label(
            self, textvariable=self._status_var,
            bg="#3A3228", fg="#A09080",
            font=("Segoe UI", 8),
        ).pack(side="right", padx=12)

    def _export(self):
        rows = self._get_export_data()
        if not rows:
            messagebox.showinfo("Export", "No swatches in your saved selection to export.")
            return
        path = filedialog.asksaveasfilename(
            title="Export Swatch List",
            defaultextension=".txt",
            filetypes=[("Text file", "*.txt"), ("CSV file", "*.csv"), ("All files", "*.*")],
            initialfile=f"glaze_selection_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
        )
        if not path:
            return
        sep = "," if path.endswith(".csv") else "\t"
        header = sep.join(["ID", "Name", "Finish", "Color Family", "Hex", "Description"])
        lines = [header]
        for s in rows:
            lines.append(sep.join([
                str(s["id"]), s["name"], s["finish"],
                s["color_family"], s["hex"], s["description"],
            ]))
        try:
            with open(path, "w", encoding="utf-8") as f:
                f.write("\n".join(lines))
            self._set_status(f"Exported {len(rows)} swatch(es) ✓")
        except OSError as e:
            messagebox.showerror("Export Failed", str(e))

    def _set_status(self, msg: str):
        self._status_var.set(msg)
        self.after(4000, lambda: self._status_var.set(""))
