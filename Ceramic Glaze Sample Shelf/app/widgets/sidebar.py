"""
Saved Selection Panel — sidebar listing favourite/selected glaze swatches.
"""
import tkinter as tk


class SelectionPanel(tk.LabelFrame):
    """Right-side panel showing the user's saved swatch collection."""

    def __init__(self, parent, on_remove, **kwargs):
        super().__init__(
            parent,
            text="  Saved Selection  ",
            font=("Segoe UI", 10, "bold"),
            fg="#4A3F35",
            bg="#EDE8DF",
            relief="flat",
            bd=2,
            padx=8,
            pady=8,
            **kwargs,
        )
        self._on_remove = on_remove
        self._items: dict[int, tk.Frame] = {}   # swatch_id → row frame
        self._build_ui()

    def _build_ui(self):
        self.configure(bg="#EDE8DF")

        # Counter label
        self._count_var = tk.StringVar(value="0 selected")
        tk.Label(
            self,
            textvariable=self._count_var,
            bg="#EDE8DF",
            fg="#888070",
            font=("Segoe UI", 8),
        ).pack(anchor="w", pady=(0, 6))

        # Scrollable list
        outer = tk.Frame(self, bg="#EDE8DF")
        outer.pack(fill="both", expand=True)

        self._canvas = tk.Canvas(outer, bg="#F5F0E8", highlightthickness=0,
                                 relief="flat", bd=0)
        vscroll = tk.Scrollbar(outer, orient="vertical", command=self._canvas.yview)
        self._canvas.configure(yscrollcommand=vscroll.set)

        vscroll.pack(side="right", fill="y")
        self._canvas.pack(side="left", fill="both", expand=True)

        self._list_frame = tk.Frame(self._canvas, bg="#F5F0E8")
        self._list_win = self._canvas.create_window((0, 0), window=self._list_frame, anchor="nw")

        self._list_frame.bind("<Configure>", self._on_inner_configure)
        self._canvas.bind("<Configure>", self._on_canvas_configure)
        self._canvas.bind_all("<MouseWheel>", self._on_mousewheel)

        # Empty-state label
        self._empty_label = tk.Label(
            self._list_frame,
            text="Double-click a tile\nto save it here.",
            bg="#F5F0E8",
            fg="#AAAAAA",
            font=("Segoe UI", 9),
            justify="center",
        )
        self._empty_label.pack(pady=30)

    def _on_inner_configure(self, _event):
        self._canvas.configure(scrollregion=self._canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        self._canvas.itemconfigure(self._list_win, width=event.width)

    def _on_mousewheel(self, event):
        if event.num == 4:
            self._canvas.yview_scroll(-1, "units")
        elif event.num == 5:
            self._canvas.yview_scroll(1, "units")
        else:
            self._canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    # ── Public API ────────────────────────────────────────────────────────

    def add_swatch(self, swatch: dict):
        """Add a swatch entry. No-op if already present."""
        sid = swatch["id"]
        if sid in self._items:
            return
        if self._empty_label.winfo_ismapped():
            self._empty_label.pack_forget()

        row = tk.Frame(self._list_frame, bg="#F5F0E8", pady=3)
        row.pack(fill="x", padx=4, pady=2)

        # Colour swatch dot
        dot = tk.Canvas(row, width=18, height=18, bg="#F5F0E8",
                        highlightthickness=0)
        dot.create_oval(2, 2, 16, 16, fill=swatch["hex"], outline="#CCCCCC")
        dot.pack(side="left", padx=(0, 6))

        # Name + finish
        info = tk.Frame(row, bg="#F5F0E8")
        info.pack(side="left", fill="x", expand=True)

        tk.Label(info, text=swatch["name"], bg="#F5F0E8", fg="#2A2218",
                 font=("Segoe UI", 9, "bold"), anchor="w").pack(anchor="w")
        tk.Label(info, text=f"{swatch['finish']}  ·  {swatch['color_family']}",
                 bg="#F5F0E8", fg="#888070",
                 font=("Segoe UI", 7), anchor="w").pack(anchor="w")

        # Remove button
        rm_btn = tk.Button(
            row, text="✕", command=lambda s=swatch: self._on_remove(s),
            bg="#F5F0E8", fg="#AA6644", relief="flat",
            font=("Segoe UI", 9, "bold"), padx=4,
            activebackground="#EDE8DF", cursor="hand2",
        )
        rm_btn.pack(side="right")

        self._items[sid] = row
        self._update_count()

    def remove_swatch(self, swatch_id: int):
        """Remove a swatch entry."""
        row = self._items.pop(swatch_id, None)
        if row:
            row.destroy()
        if not self._items:
            self._empty_label.pack(pady=30)
        self._update_count()

    def clear(self):
        """Remove all entries."""
        for row in self._items.values():
            row.destroy()
        self._items.clear()
        self._empty_label.pack(pady=30)
        self._update_count()

    def get_selected_ids(self) -> set[int]:
        return set(self._items.keys())

    def _update_count(self):
        n = len(self._items)
        self._count_var.set(f"{n} swatch{'es' if n != 1 else ''} saved")
