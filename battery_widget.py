import os
import subprocess
import threading
import time
import tkinter as tk

KEY = "#010203"        # لون شفاف (بيختفي من الويندوز)
CARD = "#0f1a2e"
BORDER = "#1f3558"
ACCENT = "#3b82f6"
TEXT = "#eef4ff"
MUTED = "#7f93b2"
OK = "#34d399"
WARN = "#fbbf24"
BAD = "#f87171"
REFRESH_MS = 60_000

LOGO_B64 = (
    "iVBORw0KGgoAAAANSUhEUgAAABsAAAAWCAYAAAAxSueLAAACpUlEQVR4nK3V24vVVRQH8M/5zRmE0VFL9GVMKrwg+FaGFCiIiA8DMhVEVChi1H8QmUUwySAJIb54IQRFMH0QHyayl6imqDQ1UhASK1AGLwleSmzOpYe9fpztODNn1Bb8+O3L2uu711rftXZl/YF/N2MPLqOKOpr+H6miFuOlVUzHr3gdX8ZGgcYjgBTxr+ExfILuAltxEcewGzMDqBLfg0olzjewHn9iHQYK/IVn0Y83cRYLpFA2pVC0Ay0yb5pYgm+xF1/hSZwowlAnPgilEbwfILOlUDQzY6OlmnkyDVPwI57GKqwN74oiDE3HftyOW3wXh3ZgE7q0QjtaapgX51/BE9iOHvyAd/E4GgU6cBWzpBC+hV34G59hC06hN4x3aOWzWwr/LxLBhnE+LrgBl8Lb66iWYSSRYyp24ms8gyP4GQvxnlYeO+K/CpslUt3A91iDM/gUN/FhYNTLuoLjOIi5WI5v8LlElgYWSzm8GmAiZOX5uxHKXvyOAVyQONBRgpUFPIxXI75DYfzl2KtjBp7DYByu4alsPCeA/sGLOC2RqlJeKGdYQ2LWdYlB10Ip7ygrMvAmlsa8Eh6Qauu0xPBGdvY+OtcC8Df0hdGcgStiXsNKvKBF+04pf4fDxohRMlbtlIBDeMP9xdoT4/5YHwmgfRJz8354j1THWgzlThySaujjMNqF+RKJno+1KVJdbhREGMfmuGDljavYJiV8Waz3YZFWCfyBl0K/bBJjyngtqJSmlKP++DfxNlZn+69pPU8TvhTtwEqCfIGfYq1szKVn9Ww+obQDkxn6KBuXABekAmYS799kwOqhN4iTkjdlU96IK9rk6kHASr2G5B2JqTuktypveRPKRGzMpRaAR3FOKoF3tKH6w4LR6nEDuIU7Wt1/UvIfIqK0EGIYy+oAAAAASUVORK5CYII="
)

W = 310
PAD = 18
HEADER = 46
ROW = 56
FOOTER = 14

PS = r"""
Get-PnpDevice -PresentOnly | Where-Object { $_.InstanceId -like 'BTH*' } | ForEach-Object {
  $id = $_.InstanceId
  $b = Get-PnpDeviceProperty -InstanceId $id -KeyName '{104EA319-6EE2-4701-BD47-8DDBF425BBE5} 2' -ErrorAction SilentlyContinue
  if ($b -and $b.Data) { "B|$($_.FriendlyName)|$($b.Data)" }
  if ($id -match '^BTH(ENUM|LE)\\DEV_') {
    $c = Get-PnpDeviceProperty -InstanceId $id -KeyName '{83DA6326-97A6-4088-9453-A1923F573B29} 15' -ErrorAction SilentlyContinue
    if ($c -and $c.Data -eq $true) { "C|$($_.FriendlyName)|1" }
  }
}
"""


def get_devices():
    """بيرجّع قايمة (الاسم, النسبة أو None) لكل جهاز بلوتوث متوصل."""
    try:
        out = subprocess.run(
            ["powershell", "-NoProfile", "-Command", PS],
            capture_output=True, text=True, creationflags=0x08000000, timeout=90,
        ).stdout
    except Exception:
        return []
    connected = set()
    battery = {}
    always = set()   # أجهزة BLE (زي الكيبورد) نسبتها نفسها دليل إنها متوصلة
    suffix = " Hands-Free AG"
    for line in out.splitlines():
        parts = line.strip().split("|", 2)
        if len(parts) != 3:
            continue
        kind, name, val = parts
        name = name.strip()
        if kind == "C":
            connected.add(name)
        elif kind == "B" and val.strip().isdigit():
            if name.endswith(suffix):
                name = name[: -len(suffix)]
            else:
                always.add(name)
            battery[name] = int(val.strip())
    devices = {n: battery.get(n) for n in connected | always}
    items = list(devices.items())
    items.sort(key=lambda x: (x[1] is None, x[0]))
    return items


def level_color(p):
    if p >= 50:
        return OK
    if p >= 20:
        return WARN
    return BAD


def icon_for(name):
    n = name.lower()
    if "keyboard" in n:
        return "⌨"
    if "mouse" in n:
        return "🖱"
    if any(k in n for k in ("soundcore", "buds", "airpods", "headset",
                            "headphone", "r50", "u60", "kisonli")):
        return "🎧"
    return "🔵"


def rrect(c, x1, y1, x2, y2, r, **kw):
    pts = [x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r, x2, y2 - r, x2, y2,
           x2 - r, y2, x1 + r, y2, x1, y2, x1, y2 - r, x1, y1 + r, x1, y1]
    return c.create_polygon(pts, smooth=True, **kw)


class Widget:
    def __init__(self):
        self.root = tk.Tk()
        r = self.root
        r.overrideredirect(True)
        r.attributes("-topmost", True, "-transparentcolor", KEY)
        r.configure(bg=KEY)
        r.geometry(f"{W}x120+60+60")

        self.cv = tk.Canvas(r, width=W, height=120, bg=KEY,
                            highlightthickness=0)
        self.cv.pack()
        r.protocol("WM_DELETE_WINDOW", self.quit)
        self.cv.bind("<Button-1>", self.start_drag)
        self.cv.bind("<B1-Motion>", self.do_drag)

        self.logo = tk.PhotoImage(data=LOGO_B64)
        self.items = []
        self.stamp = "بيحدّث..."
        self.draw()
        self.refresh()

    def quit(self):
        try:
            self.root.destroy()
        except Exception:
            pass
        os._exit(0)   # خروج فوري، بيتجنب كراش إغلاق Tcl

    # ---------- السحب ----------
    def start_drag(self, e):
        self.drag = "btn" not in self.cv.gettags("current")
        self.dx, self.dy = e.x, e.y

    def do_drag(self, e):
        if getattr(self, "drag", False):
            self.root.geometry(f"+{e.x_root - self.dx}+{e.y_root - self.dy}")

    # ---------- الرسم ----------
    def battery(self, c, x, y, pct):
        """أيقونة بطارية مرسومة، x,y = أعلى يسار."""
        bw, bh = 46, 22
        col = level_color(pct)
        rrect(c, x, y, x + bw, y + bh, 6, fill="", outline=MUTED, width=2)
        c.create_rectangle(x + bw + 1, y + 7, x + bw + 4, y + bh - 7,
                           fill=MUTED, width=0)
        inner = max(2, (bw - 8) * pct / 100)
        rrect(c, x + 4, y + 4, x + 4 + inner, y + bh - 4, 3,
              fill=col, outline=col)

    def draw(self):
        c = self.cv
        c.delete("all")
        n = max(1, len(self.items))
        h = HEADER + ROW * n + FOOTER + 6
        c.config(height=h)
        self.root.geometry(f"{W}x{h}")

        rrect(c, 2, 2, W - 2, h - 2, 22, fill=CARD, outline=BORDER, width=2)

        # الهيدر
        c.create_image(PAD, 25, image=self.logo, anchor="w")
        c.create_text(PAD + self.logo.width() + 8, 25, text="Bluetooth",
                      fill=TEXT, anchor="w", font=("Segoe UI Semibold", 11))
        close = c.create_text(W - PAD, 25, text="✕", fill=MUTED, anchor="e",
                              font=("Segoe UI", 11), tags=("btn", "close"))
        refresh = c.create_text(W - PAD - 26, 25, text="⟳", fill=MUTED,
                                anchor="e", font=("Segoe UI", 14),
                                tags=("btn", "refresh"))
        c.tag_bind("close", "<Button-1>", lambda e: self.quit())
        c.tag_bind("refresh", "<Button-1>", lambda e: self.refresh())
        for tag in ("close", "refresh"):
            c.tag_bind(tag, "<Enter>",
                       lambda e, t=tag: c.itemconfig(t, fill=TEXT))
            c.tag_bind(tag, "<Leave>",
                       lambda e, t=tag: c.itemconfig(t, fill=MUTED))

        if not self.items:
            c.create_text(W / 2, HEADER + ROW / 2, text="مفيش أجهزة متوصلة",
                          fill=MUTED, font=("Segoe UI", 10))

        for i, (name, pct) in enumerate(self.items):
            top = HEADER + i * ROW
            mid = top + ROW / 2
            if i > 0:
                c.create_line(PAD, top, W - PAD, top, fill=BORDER)
            # أيقونة الجهاز داخل دايرة
            c.create_oval(PAD, mid - 17, PAD + 34, mid + 17, fill="#16284a",
                          width=0)
            c.create_text(PAD + 17, mid, text=icon_for(name), fill=TEXT,
                          font=("Segoe UI Emoji", 13))
            # الاسم والحالة
            c.create_text(PAD + 46, mid - 8, text=name[:20], fill=TEXT,
                          anchor="w", font=("Segoe UI Semibold", 10))
            if pct is None:
                status, scol = "متصل", OK
            elif pct < 20:
                status, scol = "شحن منخفض", BAD
            else:
                status, scol = "متصل", MUTED
            c.create_text(PAD + 46, mid + 9, text=status, fill=scol,
                          anchor="w", font=("Segoe UI", 8))
            # البطارية
            if pct is not None:
                self.battery(c, W - PAD - 52, mid - 11, pct)
                c.create_text(W - PAD - 58, mid, text=f"{pct}%",
                              fill=level_color(pct), anchor="e",
                              font=("Segoe UI Semibold", 12))
            else:
                c.create_text(W - PAD, mid, text="●", fill=OK, anchor="e",
                              font=("Segoe UI", 10))

        c.create_text(W - PAD, h - 14, text=self.stamp, fill=MUTED,
                      anchor="e", font=("Segoe UI", 7))

    # ---------- التحديث ----------
    def refresh(self):
        if getattr(self, "busy", False):
            return
        self.busy = True
        self._result = None
        self.stamp = "بيحدّث..."
        self.draw()
        threading.Thread(target=self._work, daemon=True).start()
        self.root.after(300, self.poll)

    def _work(self):
        # مفيش أي استدعاء للواجهة هنا، بس بنحفظ النتيجة
        self._result = get_devices()

    def poll(self):
        if self._result is None:
            self.root.after(300, self.poll)
        else:
            self.busy = False
            self.done(self._result)

    def done(self, data):
        self.items = data
        self.stamp = "آخر تحديث " + time.strftime("%H:%M:%S")
        self.draw()

    def loop(self):
        self.refresh()
        self.root.after(REFRESH_MS, self.loop)

    def run(self):
        self.root.after(REFRESH_MS, self.loop)
        self.root.mainloop()


if __name__ == "__main__":
    Widget().run()
