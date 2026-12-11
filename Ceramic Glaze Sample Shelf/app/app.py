"""
CeramicGlazeApp — main application class wiring all widgets together.
"""
import tkinter as tk

from app.data import SWATCHES, filter_swatches
from app.widgets.shelf import SwatchShelf
from app.widgets.filters import FilterPanel
from app.widgets.sidebar import SelectionPanel
from app.widgets.controls import ControlsBar


class CeramicGlazeApp(tk.Tk):
    """Root window and controller for the Ceramic Glaze Sample Shelf."""

    APP_TITLE = "Ceramic Glaze Sample Shelf"
    MIN_W, MIN_H = 1100, 680

    def __init__(self):
        super().__init__()
        self.title(self.APP_TITLE)
        self.minsize(self.MIN_W, self.MIN_H)
        self.configure(bg="#3A3228")
        self._try_set_icon()

        # State
        self._selected: dict[int, dict] = {}   # swatch_id → swatch dict

        self._build_layout()
        self._refresh()

    # ── Layout ────────────────────────────────────────────────────────────

    def _build_layout(self):
        # ── Bottom controls bar (packed first so it doesn't get squeezed)
        self._controls = ControlsBar(
            self,
            on_reset=self._reset_filters,
            on_clear=self._clear_selection,
            get_export_data=self._get_export_data,
        )
        self._controls.pack(side="bottom", fill="x")

        # ── Main body (horizontal split)
        body = tk.Frame(self, bg="#3A3228")
        body.pack(side="top", fill="both", expand=True, padx=10, pady=(10, 6))

        # Left: filter panel (fixed width)
        self._filters = FilterPanel(
            body,
            on_change=self._refresh,
            width=170,
        )
        self._filters.pack(side="left", fill="y", padx=(0, 8))

        # Right: saved selection sidebar (fixed width)
        self._sidebar = SelectionPanel(
            body,
            on_remove=self._remove_from_selection,
            width=210,
        )
        self._sidebar.pack(side="right", fill="y", padx=(8, 0))

        # Centre: scrollable swatch shelf
        self._shelf = SwatchShelf(
            body,
            on_tile_click=self._on_tile_click,
            on_tile_save=self._on_tile_save,
            bg="#F2EFE9",
            relief="flat",
        )
        self._shelf.pack(side="left", fill="both", expand=True)

    # ── Refresh / filter ──────────────────────────────────────────────────

    def _refresh(self):
        visible = filter_swatches(
            SWATCHES,
            active_finishes=self._filters.active_finishes,
            color_family=self._filters.selected_color_family,
        )
        self._shelf.load_swatches(visible, selected_ids=set(self._selected.keys()))

    # ── Tile interaction callbacks ────────────────────────────────────────

    def _on_tile_click(self, swatch: dict):
        """Single-click: toggle visual selection ring without saving."""
        sid = swatch["id"]
        if sid in self._selected:
            # Deselect
            self._selected.pop(sid)
            self._sidebar.remove_swatch(sid)
        else:
            # Select
            self._selected[sid] = swatch
            self._sidebar.add_swatch(swatch)
        self._shelf.refresh_selection(set(self._selected.keys()))

    def _on_tile_save(self, swatch: dict):
        """Double-click: save to sidebar (idempotent)."""
        sid = swatch["id"]
        if sid not in self._selected:
            self._selected[sid] = swatch
            self._sidebar.add_swatch(swatch)
            self._shelf.refresh_selection(set(self._selected.keys()))

    def _remove_from_selection(self, swatch: dict):
        sid = swatch["id"]
        self._selected.pop(sid, None)
        self._sidebar.remove_swatch(sid)
        self._shelf.refresh_selection(set(self._selected.keys()))

    # ── Controls callbacks ────────────────────────────────────────────────

    def _reset_filters(self):
        self._filters.reset()   # filter.reset() calls _refresh internally

    def _clear_selection(self):
        self._selected.clear()
        self._sidebar.clear()
        self._shelf.refresh_selection(set())

    def _get_export_data(self) -> list[dict]:
        return list(self._selected.values())

    # ── Misc ──────────────────────────────────────────────────────────────

    def _try_set_icon(self):
        """Attempt to set a window icon; silently skip if not available."""
        try:
            # Create a simple 32×32 PhotoImage as icon
            icon = tk.PhotoImage(width=32, height=32)
            # Draw a rough pot silhouette using a few pixel rows
            color = "#C8A060"
            for y in range(32):
                for x in range(32):
                    # Simple circle-ish shape
                    if ((x - 16) ** 2 + (y - 18) ** 2) < 130:
                        icon.put(color, (x, y))
            self.iconphoto(True, icon)
        except Exception:
            pass
