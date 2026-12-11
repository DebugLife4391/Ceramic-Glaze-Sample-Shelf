"""
Swatch Shelf — scrollable grid of ceramic glaze tile widgets.
Each tile is rendered on a Canvas with simulated texture overlays.
"""
import tkinter as tk
from tkinter import font as tkfont
import math


# ── Texture rendering helpers ─────────────────────────────────────────────────

def _hex_to_rgb(hex_color):
    h = hex_color.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def _rgb_to_hex(r, g, b):
    return f"#{int(r):02x}{int(g):02x}{int(b):02x}"


def _darken(hex_color, factor=0.75):
    r, g, b = _hex_to_rgb(hex_color)
    return _rgb_to_hex(r * factor, g * factor, b * factor)


def _lighten(hex_color, factor=1.25):
    r, g, b = _hex_to_rgb(hex_color)
    return _rgb_to_hex(min(255, r * factor), min(255, g * factor), min(255, b * factor))


def _blend(hex_a, hex_b, t=0.5):
    ra, ga, ba = _hex_to_rgb(hex_a)
    rb, gb, bb = _hex_to_rgb(hex_b)
    return _rgb_to_hex(ra + (rb - ra) * t, ga + (gb - ga) * t, ba + (bb - ba) * t)


# ── Tile dimensions ───────────────────────────────────────────────────────────

TILE_W = 148
TILE_H = 148
TILE_PAD = 12
COLS = 4


class SwatchTile(tk.Canvas):
    """A single ceramic glaze tile rendered on a Canvas."""

    SEL_BORDER = "#F4A836"
    SEL_WIDTH = 3

    def __init__(self, parent, swatch: dict, on_click, on_save, **kwargs):
        super().__init__(
            parent,
            width=TILE_W,
            height=TILE_H,
            highlightthickness=0,
            cursor="hand2",
            **kwargs,
        )
        self.swatch = swatch
        self._on_click = on_click
        self._on_save = on_save
        self._selected = False

        self._draw()
        self.bind("<Button-1>", self._click)
        self.bind("<Double-Button-1>", self._save)
        self.bind("<Enter>", self._hover_in)
        self.bind("<Leave>", self._hover_out)

    # ── Drawing ───────────────────────────────────────────────────────────

    def _draw(self, hover=False):
        self.delete("all")
        s = self.swatch
        finish = s["finish"]
        base = s["hex"]
        dark = _darken(base, 0.65)
        light = _lighten(base, 1.35)

        border_color = self.SEL_BORDER if self._selected else ("#AAAAAA" if not hover else "#666666")
        border_w = self.SEL_WIDTH if self._selected else (2 if hover else 1)

        # Main tile body
        self.create_rectangle(
            border_w, border_w, TILE_W - border_w, TILE_H - border_w,
            fill=base, outline=border_color, width=border_w, tags="bg"
        )

        # Finish-specific texture
        if finish == "Matte":
            self._draw_matte(base, dark)
        elif finish == "Glossy":
            self._draw_glossy(base, light)
        elif finish == "Crackle":
            self._draw_crackle(base, dark)
        elif finish == "Raku":
            self._draw_raku(base, dark, light)

        # Finish badge
        badge_colors = {
            "Matte":   ("#D5CCB8", "#555544"),
            "Glossy":  ("#D0E8F8", "#1A4A78"),
            "Crackle": ("#E8D8C8", "#6B3A1F"),
            "Raku":    ("#2A2020", "#E8C870"),
        }
        bg_b, fg_b = badge_colors.get(finish, ("#EEEEEE", "#333333"))
        self.create_rectangle(6, 6, 58, 22, fill=bg_b, outline="", tags="badge")
        self.create_text(32, 14, text=finish, fill=fg_b,
                         font=("Segoe UI", 7, "bold"), tags="badge")

        # Name label at bottom
        label_bg = _darken(base, 0.55)
        label_fg = _lighten(base, 2.2) if self._is_dark(base) else _darken(base, 0.25)
        self.create_rectangle(0, TILE_H - 30, TILE_W, TILE_H,
                               fill=label_bg, outline="", tags="label_bg")
        self.create_text(
            TILE_W // 2, TILE_H - 15,
            text=s["name"],
            fill="#FFFFFF",
            font=("Segoe UI", 8, "bold"),
            width=TILE_W - 10,
            tags="label",
        )

        # Star icon hint (double-click to save)
        star_fill = self.SEL_BORDER if self._selected else "#CCCCCC"
        self._draw_star(TILE_W - 16, 16, 7, star_fill)

    def _is_dark(self, hex_color):
        r, g, b = _hex_to_rgb(hex_color)
        return (0.299 * r + 0.587 * g + 0.114 * b) < 128

    def _draw_star(self, cx, cy, r, fill):
        pts = []
        for i in range(10):
            angle = math.pi / 2 + i * math.pi / 5
            radius = r if i % 2 == 0 else r * 0.45
            pts.extend([cx + radius * math.cos(angle),
                         cy - radius * math.sin(angle)])
        self.create_polygon(pts, fill=fill, outline="", tags="star")

    def _draw_matte(self, base, dark):
        """Fine noise stipple simulating dry matte texture."""
        import random
        rng = random.Random(self.swatch["id"] * 7)
        for _ in range(180):
            x = rng.randint(4, TILE_W - 4)
            y = rng.randint(4, TILE_H - 4)
            shade = _blend(base, dark, rng.uniform(0.2, 0.8))
            self.create_oval(x, y, x + 1, y + 1, fill=shade, outline="")

    def _draw_glossy(self, base, light):
        """Diagonal highlight sweep simulating gloss reflection."""
        for i in range(0, TILE_W + TILE_H, 8):
            alpha = max(0.0, 1.0 - abs(i - TILE_W * 0.35) / (TILE_W * 0.5))
            if alpha < 0.02:
                continue
            col = _blend(base, light, alpha * 0.55)
            x0 = max(0, i - TILE_H)
            y0 = max(0, TILE_H - i)
            x1 = min(TILE_W, i)
            y1 = max(0, TILE_H - i + 8)
            self.create_line(x0, y0, x1, TILE_H - x1 + x0,
                             fill=col, width=6, smooth=True)

    def _draw_crackle(self, base, dark):
        """Irregular line network simulating crazing cracks."""
        import random
        rng = random.Random(self.swatch["id"] * 13)
        crack_col = _darken(base, 0.45)
        num_cracks = 18
        for _ in range(num_cracks):
            x, y = rng.randint(10, TILE_W - 10), rng.randint(10, TILE_H - 40)
            for seg in range(rng.randint(3, 8)):
                dx = rng.randint(-22, 22)
                dy = rng.randint(-16, 16)
                nx, ny = x + dx, y + dy
                self.create_line(x, y, nx, ny, fill=crack_col, width=1)
                x, y = nx, ny

    def _draw_raku(self, base, dark, light):
        """Metallic iridescent shimmer + smoke swirl for raku finish."""
        import random
        rng = random.Random(self.swatch["id"] * 19)
        # Smoke wisps
        for _ in range(6):
            x0 = rng.randint(10, TILE_W - 10)
            y0 = rng.randint(20, TILE_H - 40)
            points = [x0, y0]
            for _ in range(8):
                points.extend([points[-2] + rng.randint(-15, 15),
                                points[-1] + rng.randint(-10, 10)])
            self.create_line(*points, fill=_blend(base, dark, 0.7),
                             width=3, smooth=True)
        # Metallic highlight dots
        for _ in range(40):
            x = rng.randint(4, TILE_W - 4)
            y = rng.randint(4, TILE_H - 36)
            sz = rng.randint(1, 3)
            self.create_oval(x, y, x + sz, y + sz,
                             fill=_blend(base, light, 0.75), outline="")

    # ── Interaction ───────────────────────────────────────────────────────

    def _click(self, _event):
        self._on_click(self.swatch)

    def _save(self, _event):
        self._on_save(self.swatch)

    def _hover_in(self, _event):
        self._draw(hover=True)
        self._show_tooltip()

    def _hover_out(self, _event):
        self._draw(hover=False)
        self._hide_tooltip()

    def _show_tooltip(self):
        self._tip = tk.Toplevel(self, bg="#FFFBE6")
        self._tip.wm_overrideredirect(True)
        x = self.winfo_rootx() + TILE_W + 4
        y = self.winfo_rooty() + 10
        self._tip.wm_geometry(f"+{x}+{y}")
        tk.Label(
            self._tip,
            text=f"{self.swatch['name']}\n"
                 f"Finish: {self.swatch['finish']}  •  {self.swatch['color_family']}\n"
                 f"{self.swatch['description']}",
            bg="#FFFBE6",
            fg="#333333",
            font=("Segoe UI", 8),
            justify="left",
            padx=8, pady=6,
        ).pack()

    def _hide_tooltip(self):
        if hasattr(self, "_tip") and self._tip:
            self._tip.destroy()
            self._tip = None

    # ── Public ────────────────────────────────────────────────────────────

    def set_selected(self, selected: bool):
        if self._selected != selected:
            self._selected = selected
            self._draw()


# ── Shelf container ───────────────────────────────────────────────────────────

class SwatchShelf(tk.Frame):
    """Scrollable grid of SwatchTile widgets."""

    def __init__(self, parent, on_tile_click, on_tile_save, **kwargs):
        super().__init__(parent, **kwargs)
        self._on_tile_click = on_tile_click
        self._on_tile_save = on_tile_save
        self._tiles: dict[int, SwatchTile] = {}   # swatch_id → tile
        self._selected_ids: set[int] = set()

        self._build_ui()

    def _build_ui(self):
        # Scrollable canvas
        self._canvas = tk.Canvas(self, bg="#F2EFE9", highlightthickness=0)
        vscroll = tk.Scrollbar(self, orient="vertical", command=self._canvas.yview)
        self._canvas.configure(yscrollcommand=vscroll.set)

        vscroll.pack(side="right", fill="y")
        self._canvas.pack(side="left", fill="both", expand=True)

        self._inner = tk.Frame(self._canvas, bg="#F2EFE9")
        self._canvas_window = self._canvas.create_window((0, 0), window=self._inner, anchor="nw")

        self._inner.bind("<Configure>", self._on_inner_configure)
        self._canvas.bind("<Configure>", self._on_canvas_configure)

        # Mouse-wheel scroll (Windows + Linux)
        self._canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        self._canvas.bind_all("<Button-4>", self._on_mousewheel)
        self._canvas.bind_all("<Button-5>", self._on_mousewheel)

    def _on_inner_configure(self, _event):
        self._canvas.configure(scrollregion=self._canvas.bbox("all"))

    def _on_canvas_configure(self, event):
        self._canvas.itemconfigure(self._canvas_window, width=event.width)

    def _on_mousewheel(self, event):
        if event.num == 4:
            self._canvas.yview_scroll(-1, "units")
        elif event.num == 5:
            self._canvas.yview_scroll(1, "units")
        else:
            self._canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    # ── Public API ────────────────────────────────────────────────────────

    def load_swatches(self, swatches: list[dict], selected_ids: set[int]):
        """Re-populate the grid with the given swatch list."""
        self._selected_ids = selected_ids
        # Destroy existing tiles
        for tile in self._tiles.values():
            tile.destroy()
        self._tiles.clear()

        for widget in self._inner.winfo_children():
            widget.destroy()

        if not swatches:
            tk.Label(
                self._inner,
                text="No glazes match the current filters.",
                bg="#F2EFE9",
                fg="#888888",
                font=("Segoe UI", 11),
            ).grid(row=0, column=0, pady=40, padx=40)
            return

        for idx, swatch in enumerate(swatches):
            row, col = divmod(idx, COLS)
            tile = SwatchTile(
                self._inner,
                swatch=swatch,
                on_click=self._on_tile_click,
                on_save=self._on_tile_save,
                bg="#F2EFE9",
            )
            tile.grid(row=row, column=col, padx=TILE_PAD // 2, pady=TILE_PAD // 2)
            tile.set_selected(swatch["id"] in self._selected_ids)
            self._tiles[swatch["id"]] = tile

        # Reset scroll to top
        self._canvas.yview_moveto(0)

    def refresh_selection(self, selected_ids: set[int]):
        """Update tile selection rings without re-drawing the whole grid."""
        self._selected_ids = selected_ids
        for sid, tile in self._tiles.items():
            tile.set_selected(sid in selected_ids)
