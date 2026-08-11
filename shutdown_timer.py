import tkinter as tk
from tkinter import messagebox
from tkinter import ttk
import subprocess
import time
import math
import os
import sys


def app_icon():
    here = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    ico = os.path.join(here, "shutdown_timer.ico")
    return ico if os.path.exists(ico) else None


ACCENT = "#4f8cff"
ACCENT_DARK = "#3a6fd8"
ACCENT_SOFT = "#22304f"
BG = "#0f1115"
CARD = "#161a22"
CARD_HOVER = "#1d222c"
FG = "#e8ecf4"
FG_DIM = "#8b93a7"
FG_FAINT = "#5c6478"
RED = "#ff5c6c"
RED_DARK = "#8a2f38"
GREEN = "#3ecf8e"
FONT = "Segoe UI"

DURATIONS = [
    ("1 minute", 60),
    ("5 minutes", 300),
    ("10 minutes", 600),
    ("15 minutes", 900),
    ("30 minutes", 1800),
    ("45 minutes", 2700),
    ("1 hour", 3600),
    ("1 hour 30 min", 5400),
    ("2 hours", 7200),
    ("3 hours", 10800),
    ("4 hours", 14400),
    ("6 hours", 21600),
    ("8 hours", 28800),
    ("12 hours", 43200),
    ("24 hours", 86400),
]


class CanvasButton:
    def __init__(self, canvas, x, y, w, h, text, on_click,
                 bg=CARD, fg=FG, hover_bg=None, radius=10, font=("Segoe UI", 11), tag=None):
        self.c = canvas
        self.x, self.y, self.w, self.h = x, y, w, h
        self.text = text
        self.bg = bg
        self.fg = fg
        self.hover_bg = hover_bg or (bg if bg == CARD else ACCENT_DARK)
        self.base_bg = bg
        self.radius = radius
        self.font = font
        self.on_click = on_click
        self.tag = tag or ("btn_%d" % id(self))
        self._draw()
        self.c.tag_bind(self.tag, "<Button-1>", lambda e: on_click())
        self.c.tag_bind(self.tag, "<Enter>", lambda e: self._set(self.hover_bg))
        self.c.tag_bind(self.tag, "<Leave>", lambda e: self._set(self.base_bg))

    def _draw(self):
        self.c.create_rounded_rect(self.x, self.y, self.x + self.w, self.y + self.h,
                                   self.radius, fill=self.bg, tags=self.tag)
        self.c.create_text(self.x + self.w / 2, self.y + self.h / 2,
                           text=self.text, font=self.font, fill=self.fg, tags=self.tag)

    def _set(self, color):
        items = self.c.find_withtag(self.tag)
        if items:
            self.c.itemconfig(items[0], fill=color)

    def set_enabled(self, enabled):
        items = self.c.find_withtag(self.tag)
        if not items:
            return
        color = self.base_bg if enabled else "#10131a"
        fg = self.fg if enabled else FG_FAINT
        self.c.itemconfig(items[0], fill=color)
        for it in items[1:]:
            self.c.itemconfig(it, fill=fg)
        if enabled:
            self.c.tag_bind(self.tag, "<Button-1>", lambda e: self.on_click())
        else:
            self.c.tag_unbind(self.tag, "<Button-1>")

    def set_text(self, text):
        items = self.c.find_withtag(self.tag)
        if len(items) > 1:
            self.c.itemconfig(items[1], text=text)


class ShutdownTimerApp:
    W, H = 460, 700

    def __init__(self, root):
        self.root = root
        self.root.title("Shutdown Timer")
        self.root.geometry(f"{self.W}x{self.H}")
        self.root.resizable(False, False)
        self.root.configure(bg=BG)
        self.root.eval("tk::PlaceWindow . center")
        ico = app_icon()
        if ico:
            try:
                self.root.iconbitmap(ico)
            except tk.TclError:
                pass

        self.running = False
        self.remaining = 0
        self.total = 0
        self.after_id = None

        self.c = tk.Canvas(self.root, width=self.W, height=self.H, bg=BG,
                           highlightthickness=0, bd=0)
        self.c.pack()
        self.c.create_rounded_rect = self._make_rounded_rect()
        self._style_ttk()

        self.spin_vars = {}
        self._build_ui()
        self._on_menu_select()
        self._preview()

    # ---- rounded rect helper ----
    def _make_rounded_rect(self):
        def rr(x1, y1, x2, y2, r, **kw):
            pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
                   x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
                   x1, y2, x1, y2 - r, x1, y1 + r, x1, y1, x1 + r, y1]
            return self.c.create_polygon(pts, smooth=True, **kw)
        return rr

    def _style_ttk(self):
        style = ttk.Style(self.root)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("Dur.TCombobox",
                        fieldbackground=CARD, background=CARD, foreground=FG,
                        arrowcolor=FG, bordercolor=CARD, lightcolor=CARD,
                        darkcolor=CARD, padding=6, font=(FONT, 11))
        style.map("Dur.TCombobox",
                  fieldbackground=[("readonly", CARD)],
                  selectbackground=[("readonly", CARD)],
                  foreground=[("readonly", FG)])

    # ---- UI ----
    def _build_ui(self):
        c = self.c
        # Header
        c.create_text(self.W / 2, 46, text="Shutdown Timer", font=(FONT, 22, "bold"), fill=FG)
        c.create_text(self.W / 2, 72, text="Pick a time and your PC will turn off automatically",
                      font=(FONT, 10), fill=FG_DIM)

        # Countdown ring
        self.ring_r = 98
        self.ring_cx, self.ring_cy = self.W / 2, 205
        self.ring_bg = self._draw_ring(360, ACCENT_SOFT)
        self.ring_fg = self._draw_ring(0, ACCENT)
        self.time_text = c.create_text(self.ring_cx, self.ring_cy - 12,
                                       text="00:00", font=("Consolas", 34, "bold"), fill=FG)
        self.hint_text = c.create_text(self.ring_cx, self.ring_cy + 30,
                                       text="not scheduled", font=(FONT, 10), fill=FG_DIM)

        # Duration menu card
        menu_y = 320
        c.create_rounded_rect(34, menu_y, self.W - 34, menu_y + 96, 16, fill=CARD)
        c.create_text(40, menu_y + 18, text="CHOOSE DURATION", anchor="w",
                      font=(FONT, 9, "bold"), fill=FG_FAINT)

        self.dur_var = tk.StringVar(value="30 minutes")
        combo = ttk.Combobox(self.root, textvariable=self.dur_var, state="readonly",
                             values=[name for name, _ in DURATIONS],
                             style="Dur.TCombobox", width=22)
        combo.bind("<<ComboboxSelected>>", self._on_menu_select)
        self.c.create_window(self.W / 2, menu_y + 50, window=combo)

        # "Will shut down at" line (live)
        self.will_text = c.create_text(self.W / 2, menu_y + 82,
                                       text="PC will shut down at --:--:--",
                                       font=(FONT, 11, "bold"), fill=ACCENT)

        # Manual entry card
        card_y = menu_y + 118
        c.create_rounded_rect(34, card_y, self.W - 34, card_y + 92, 16, fill=CARD)
        c.create_text(40, card_y + 18, text="OR SET MANUALLY", anchor="w",
                      font=(FONT, 9, "bold"), fill=FG_FAINT)

        labels = [("Hours", "H"), ("Minutes", "M"), ("Seconds", "S")]
        base_x, base_y = 48, card_y + 52
        cell_w = (self.W - 96 - 40) / 3
        for i, (label, short) in enumerate(labels):
            x = base_x + i * (cell_w + 20)
            var = tk.StringVar(value="00")
            self.spin_vars[short] = var
            c.create_rounded_rect(x, base_y - 30, x + cell_w, base_y + 22, 8, fill=BG)
            sp = tk.Spinbox(self.root, from_=0, to=99, textvariable=var, width=3,
                            justify="center", font=("Consolas", 18, "bold"), relief="flat",
                            bd=0, bg=BG, fg=FG, highlightthickness=0, insertbackground=FG,
                            buttonbackground=CARD, readonlybackground=BG,
                            command=self._on_spin)
            self.c.create_window(x + cell_w / 2, base_y - 8, window=sp)
            c.create_text(x + cell_w / 2, base_y + 10, text=label, font=(FONT, 9), fill=FG_FAINT)
            if i < 2:
                dx = x + cell_w + 10
                c.create_text(dx, base_y - 8, text=":", font=("Consolas", 18, "bold"), fill=FG_DIM)

        # Buttons
        btn_y = card_y + 118
        self.btn_start = CanvasButton(self.c, 34, btn_y, self.W - 68, 48,
                                      "Schedule Shutdown", self._start,
                                      bg=ACCENT, fg="#ffffff", hover_bg=ACCENT_DARK,
                                      radius=12, font=(FONT, 13, "bold"))
        self.btn_cancel = CanvasButton(self.c, 34, btn_y + 58, self.W - 68, 44,
                                       "Cancel Shutdown", self._cancel,
                                       bg=CARD, fg=FG_DIM, hover_bg=CARD_HOVER,
                                       radius=12, font=(FONT, 11))

        # Warning
        c.create_text(self.W / 2, btn_y + 128,
                      text="All unsaved work will be lost when the PC shuts down.",
                      font=(FONT, 9), fill=FG_FAINT)

    def _draw_ring(self, extent, color):
        return self.c.create_arc(
            self.ring_cx - self.ring_r, self.ring_cy - self.ring_r,
            self.ring_cx + self.ring_r, self.ring_cy + self.ring_r,
            start=90, extent=extent, style="arc", width=10, outline=color)

    # ---- helpers ----
    def _spin_vals(self):
        def v(k):
            try:
                return int(self.spin_vars[k].get().strip() or 0)
            except ValueError:
                return 0
        return v("H"), v("M"), v("S")

    def _total_from_controls(self):
        h, m, s = self._spin_vals()
        return h * 3600 + m * 60 + s

    def _fmt(self, secs):
        h, rem = divmod(int(secs), 3600)
        m, s = divmod(rem, 60)
        if h:
            return f"{h}:{m:02d}:{s:02d}"
        return f"{m:02d}:{s:02d}"

    def _fmt_clock(self, secs):
        return time.strftime("%H:%M:%S", time.localtime(time.time() + secs))

    def _set_spins(self, total):
        h, rem = divmod(total, 3600)
        m, s = divmod(rem, 60)
        self.spin_vars["H"].set(f"{h:02d}")
        self.spin_vars["M"].set(f"{m:02d}")
        self.spin_vars["S"].set(f"{s:02d}")

    def _on_menu_select(self, _=None):
        if self.running:
            return
        name = self.dur_var.get()
        for n, secs in DURATIONS:
            if n == name:
                self._set_spins(secs)
                break
        self._preview()

    def _on_spin(self):
        if self.running:
            return
        # desync menu when user hand-edits values
        self.dur_var.set("Custom")
        self._preview()

    def _preview(self):
        if self.running:
            return
        total = self._total_from_controls()
        self.c.itemconfig(self.time_text, text=self._fmt(total) if total else "00:00")
        self.c.itemconfig(self.will_text,
                          text=f"PC will shut down at {self._fmt_clock(total)}"
                          if total else "Set a time to see the shutdown time")
        self.c.itemconfig(self.hint_text,
                          text=f"shutdown in {self._fmt(total)}" if total else "not scheduled")

    # ---- state ----
    def _start(self):
        total = self._total_from_controls()
        if total <= 0:
            messagebox.showwarning("No time set", "Please set a time greater than zero.", parent=self.root)
            return

        when = self._fmt_clock(total)
        if not messagebox.askyesno(
                "Confirm",
                f"Force shutdown your PC in {self._fmt(total)}?\n\n"
                f"Your PC will turn off at {when}.\nAll unsaved work will be lost.",
                parent=self.root):
            return

        self.running = True
        self.total = self.remaining = total
        self.btn_start.set_enabled(False)
        self.c.itemconfig(self.hint_text, text="shutdown armed — tap Cancel to abort",
                          fill=GREEN)
        self.c.itemconfig(self.will_text, text=f"turning off at {when}", fill=GREEN)
        self._tick()

    def _tick(self):
        if not self.running:
            return
        self.remaining -= 1
        frac = self.remaining / self.total if self.total else 0
        extent = max(frac, 0.001) * 360
        self.c.itemconfig(self.ring_fg, extent=extent)
        self.c.itemconfig(self.time_text, text=self._fmt(self.remaining))
        if self.remaining <= 0:
            self._do_shutdown()
            return
        self.after_id = self.root.after(1000, self._tick)

    def _do_shutdown(self):
        self.running = False
        self.c.itemconfig(self.time_text, text="00:00")
        self.c.itemconfig(self.hint_text, text="shutting down now...", fill=RED)
        self.root.update()
        subprocess.run(["shutdown", "/s", "/f", "/t", "0"])
        self.root.destroy()

    def _cancel(self):
        if self.running:
            self.root.after_cancel(self.after_id)
            self.running = False
            subprocess.run(["shutdown", "/a"], capture_output=True)
            self.btn_start.set_enabled(True)
            self.c.itemconfig(self.hint_text, text="shutdown cancelled", fill=RED)
            self._preview()


if __name__ == "__main__":
    root = tk.Tk()
    app = ShutdownTimerApp(root)
    root.mainloop()