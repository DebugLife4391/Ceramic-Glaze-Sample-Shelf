"""
Filter Panel — finish checkbuttons and color-family dropdown.
Calls `on_change()` whenever any filter state changes.
"""
import tkinter as tk
from tkinter import ttk
from app.data import ALL_FINISHES, ALL_COLOR_FAMILIES


# Finish badge accent colours (background, foreground)
_FINISH_COLORS = {
    "Matte":   ("#D5CCB8", "#443322"),
    "Glossy":  ("#C8E0F4", "#1A4070"),
    "Crackle": ("#E8D4B8", "#6B3010"),
    "Raku":    ("#2A2020", "#E8B860"),
}


class FilterPanel(tk.LabelFrame):
    """Left-side panel containing finish checkboxes and colour-family dropdown."""

    def __init__(self, parent, on_change, **kwargs):
        super().__init__(
            parent,
            text="  Filter Glazes  ",
            font=("Segoe UI", 10, "bold"),
            fg="#4A3F35",
            bg="#EDE8DF",
            relief="flat",
            bd=2,
            padx=10,
            pady=10,
            **kwargs,
        )
        self._on_change = on_change
        self._finish_vars: dict[str, tk.BooleanVar] = {}
        self._color_var = tk.StringVar(value="All")

        self._build_ui()

    def _build_ui(self):
        self.configure(bg="#EDE8DF")

        # ── Finish section ────────────────────────────────────────────────
        finish_label = tk.Label(
            self, text="FINISH", bg="#EDE8DF", fg="#888070",
            font=("Segoe UI", 8, "bold")
        )
        finish_label.pack(anchor="w", pady=(0, 4))

        for finish in ALL_FINISHES:
            var = tk.BooleanVar(value=True)
            self._finish_vars[finish] = var

            bg_f, fg_f = _FINISH_COLORS.get(finish, ("#EEEEEE", "#333333"))

            row = tk.Frame(self, bg="#EDE8DF")
            row.pack(fill="x", pady=2)

            badge = tk.Label(row, text=finish, bg=bg_f, fg=fg_f,
                             font=("Segoe UI", 8, "bold"),
                             width=8, relief="flat", padx=4, pady=2)
            badge.pack(side="left", padx=(0, 6))

            cb = tk.Checkbutton(
                row,
                variable=var,
                bg="#EDE8DF",
                activebackground="#EDE8DF",
                highlightthickness=0,
                command=self._on_change,
            )
            cb.pack(side="left")

        # Divider
        tk.Frame(self, height=1, bg="#C8C0B0").pack(fill="x", pady=(12, 8))

        # ── Color family section ──────────────────────────────────────────
        color_label = tk.Label(
            self, text="COLOR FAMILY", bg="#EDE8DF", fg="#888070",
            font=("Segoe UI", 8, "bold")
        )
        color_label.pack(anchor="w", pady=(0, 6))

        options = ["All"] + ALL_COLOR_FAMILIES
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Glaze.TCombobox",
            fieldbackground="#F5F0E8",
            background="#F5F0E8",
            foreground="#3A3228",
            arrowcolor="#7A6A5A",
            selectbackground="#F5F0E8",
            selectforeground="#3A3228",
        )

        self._combo = ttk.Combobox(
            self,
            textvariable=self._color_var,
            values=options,
            state="readonly",
            style="Glaze.TCombobox",
            width=14,
        )
        self._combo.pack(fill="x")
        self._combo.bind("<<ComboboxSelected>>", lambda _e: self._on_change())

        # ── Select-all / none shortcuts ───────────────────────────────────
        tk.Frame(self, height=1, bg="#C8C0B0").pack(fill="x", pady=(12, 6))

        btn_row = tk.Frame(self, bg="#EDE8DF")
        btn_row.pack(fill="x")

        self._make_tiny_btn(btn_row, "All Finishes", self._select_all).pack(side="left", padx=(0, 4))
        self._make_tiny_btn(btn_row, "None", self._select_none).pack(side="left")

    def _make_tiny_btn(self, parent, text, cmd):
        return tk.Button(
            parent, text=text, command=cmd,
            bg="#D8D0C0", fg="#3A3228", relief="flat",
            font=("Segoe UI", 8), padx=6, pady=2,
            activebackground="#C8C0B0", cursor="hand2",
        )

    # ── Mutators ──────────────────────────────────────────────────────────

    def _select_all(self):
        for var in self._finish_vars.values():
            var.set(True)
        self._on_change()

    def _select_none(self):
        for var in self._finish_vars.values():
            var.set(False)
        self._on_change()

    def reset(self):
        """Restore all filters to default (all finishes on, color = All)."""
        self._select_all()
        self._color_var.set("All")
        self._on_change()

    # ── Accessors ─────────────────────────────────────────────────────────

    @property
    def active_finishes(self) -> set[str]:
        return {f for f, v in self._finish_vars.items() if v.get()}

    @property
    def selected_color_family(self) -> str:
        return self._color_var.get()
