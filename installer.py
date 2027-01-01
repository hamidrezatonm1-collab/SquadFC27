import ctypes
import math
import os
import queue
import shutil
import subprocess
import sys
import threading
import tkinter as tk
import winreg
import zipfile
from tkinter import filedialog, messagebox
from typing import Optional

from PIL import Image, ImageDraw, ImageFilter, ImageTk

APP_NAME = "Squad FC27"
APP_VERSION = "1.0.0"
PUBLISHER = "Hamidrezatonm"
REG_PATH = r"Software\Microsoft\Windows\CurrentVersion\Uninstall\SquadFC27"

BG_DARK = "#06090C"
BG_BOTTOM = "#0B1218"
CARD_BG = "#0E161E"
CARD_BORDER = "#1F2E3B"

VOLT = "#39FF7A"
VOLT_HOVER = "#63FF99"
VOLT_PRESS = "#22D462"
VOLT_DARK_TEXT = "#051108"
EMERALD = "#2EE580"
RED = "#FF5A6E"
CYAN = "#38BDF8"

TEXT_PRIMARY = "#F3F8FB"
TEXT_SECONDARY = "#8EA4B8"
TEXT_MUTED = "#55687A"

BTN_SEC_BG = "#14202B"
BTN_SEC_HOVER = "#1C2C3B"
BTN_SEC_BORDER = "#243748"

WIN_W = 620
WIN_H = 470

STRINGS = {
    "fa": {
        "title": "نصب‌کننده Squad FC27",
        "subtitle": "نصب نسخه 1.0.0  •  بدون نیاز به دسترسی ادمین",
        "install_dir": "مسیر نصب",
        "change": "تغییر",
        "opt_desktop": "ایجاد میانبر روی دسکتاپ",
        "opt_startmenu": "ایجاد میانبر در منوی استارت",
        "opt_launch": "اجرای برنامه پس از پایان نصب",
        "btn_install": "شروع نصب برنامه",
        "btn_installing": "در حال نصب...",
        "btn_finish": "پایان و خروج",
        "btn_launch": "اجرای برنامه",
        "status_ready": "آماده برای نصب",
        "status_closing": "بستن نسخه در حال اجرا...",
        "status_extract": "در حال استخراج فایل‌ها...",
        "status_shortcuts": "در حال ساخت میانبرها و ثبت در ویندوز...",
        "status_done": "نصب با موفقیت انجام شد!",
        "status_err": "خطا در نصب برنامه",
        "pick_dir": "پوشه نصب Squad FC27 را انتخاب کنید",
        "made_by": "ساخت",
        "err_title": "خطا در نصب",
        "err_body": "نصب Squad FC27 انجام نشد:\n\n{err}",
    },
    "en": {
        "title": "Squad FC27 Setup",
        "subtitle": "Install v1.0.0  •  No administrator rights required",
        "install_dir": "INSTALL PATH",
        "change": "CHANGE",
        "opt_desktop": "Create Desktop shortcut",
        "opt_startmenu": "Create Start Menu shortcut",
        "opt_launch": "Launch Squad FC27 after install",
        "btn_install": "INSTALL SQUAD FC27",
        "btn_installing": "INSTALLING...",
        "btn_finish": "CLOSE",
        "btn_launch": "LAUNCH APP",
        "status_ready": "Ready to install",
        "status_closing": "Closing running instance...",
        "status_extract": "Extracting application files...",
        "status_shortcuts": "Creating shortcuts & Windows entry...",
        "status_done": "Installation completed successfully!",
        "status_err": "Installation failed",
        "pick_dir": "Choose Squad FC27 installation folder",
        "made_by": "Made by",
        "err_title": "Setup Error",
        "err_body": "Could not install Squad FC27:\n\n{err}",
    },
}


def resource_path(rel_path: str) -> str:
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, rel_path)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), rel_path)


def get_default_install_dir() -> str:
    local_app_data = os.environ.get("LOCALAPPDATA") or os.path.join(
        os.path.expanduser("~"), "AppData", "Local"
    )
    return os.path.join(local_app_data, "Programs", APP_NAME)


def get_windows_shell_folder(kind: str) -> str:
    """Resolve user's Desktop or Start Menu Programs folder accurately (supports OneDrive redirection)."""
    flags = 0x08000000  # CREATE_NO_WINDOW
    try:
        out = subprocess.check_output(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                f"[Environment]::GetFolderPath('{kind}')",
            ],
            creationflags=flags,
            text=True,
            timeout=10,
        ).strip()
        if out:
            return out
    except Exception:
        pass
    if kind == "Desktop":
        return os.path.join(os.path.expanduser("~"), "Desktop")
    appdata = os.environ.get("APPDATA") or os.path.join(
        os.path.expanduser("~"), "AppData", "Roaming"
    )
    return os.path.join(appdata, "Microsoft", "Windows", "Start Menu", "Programs")


def enable_windows_polish() -> None:
    if sys.platform != "win32":
        return
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
            "SquadFC27.Installer.Setup.1"
        )
    except Exception:
        pass
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def apply_dark_titlebar(window: tk.Tk) -> None:
    if sys.platform != "win32":
        return
    try:
        window.update_idletasks()
        hwnd = ctypes.windll.user32.GetParent(window.winfo_id()) or window.winfo_id()
        val = ctypes.c_int(1)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            hwnd, 20, ctypes.byref(val), ctypes.sizeof(val)
        )
        caption = ctypes.c_int(0x000C0906)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            hwnd, 35, ctypes.byref(caption), ctypes.sizeof(caption)
        )
        text_col = ctypes.c_int(0x00FBF8F3)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            hwnd, 36, ctypes.byref(text_col), ctypes.sizeof(text_col)
        )
    except Exception:
        pass


def hex_to_rgba(h: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def render_bg(w: int, h: int) -> Image.Image:
    base = Image.new("RGBA", (w, h), hex_to_rgba(BG_DARK))
    px = base.load()
    r1, g1, b1, _ = hex_to_rgba(BG_DARK)
    r2, g2, b2, _ = hex_to_rgba(BG_BOTTOM)
    for y in range(h):
        t = y / max(1, h - 1)
        r = int(r1 + (r2 - r1) * t)
        g = int(g1 + (g2 - g1) * t)
        b = int(b1 + (b2 - b1) * t)
        for x in range(w):
            px[x, y] = (r, g, b, 255)

    glow = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((-90, -110, 320, 220), fill=(57, 255, 122, 36))
    gd.ellipse((w - 220, -100, w + 140, 220), fill=(56, 189, 248, 22))
    gd.ellipse((w // 2 - 220, h - 100, w // 2 + 220, h + 150), fill=(57, 255, 122, 22))
    glow = glow.filter(ImageFilter.GaussianBlur(65))
    base = Image.alpha_composite(base, glow)

    ss = 2
    geom = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(geom)
    for i in range(-1, 5):
        x0 = (330 + i * 68) * ss
        pts = [(x0, 0), (x0 + 22 * ss, 0), (x0 - 125 * ss, h * ss), (x0 - 147 * ss, h * ss)]
        d.polygon(pts, fill=(57, 255, 122, 10))
    for i in range(w * ss):
        t = i / (w * ss)
        a = int(170 * (1.0 - abs(t - 0.22) * 1.4))
        if a > 0:
            d.line((i, 0, i, 3 * ss), fill=(57, 255, 122, min(255, a)))
    return Image.alpha_composite(base, geom.resize((w, h), Image.Resampling.LANCZOS))


def make_card(w: int, h: int, radius: int = 14) -> Image.Image:
    ss = 3
    img = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    ImageDraw.Draw(img).rounded_rectangle(
        (ss, ss, (w - 1) * ss, (h - 1) * ss),
        radius=radius * ss,
        fill=hex_to_rgba(CARD_BG, 238),
        outline=hex_to_rgba(CARD_BORDER, 255),
        width=ss,
    )
    return img.resize((w, h), Image.Resampling.LANCZOS)


def make_chamfer(w: int, h: int, fill: str, border: Optional[str] = None, cut: int = 11, glow: bool = False) -> Image.Image:
    ss = 3
    img = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    pad = (3 if glow else 1) * ss
    c = cut * ss
    pts = [
        (pad + c, pad),
        (w * ss - pad, pad),
        (w * ss - pad, h * ss - pad - c),
        (w * ss - pad - c, h * ss - pad),
        (pad, h * ss - pad),
        (pad, pad + c),
    ]
    if glow:
        g = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
        ImageDraw.Draw(g).polygon(pts, fill=hex_to_rgba(fill, 95))
        img = Image.alpha_composite(img, g.filter(ImageFilter.GaussianBlur(7 * ss)))
    d = ImageDraw.Draw(img)
    d.polygon(pts, fill=hex_to_rgba(fill, 255))
    if border:
        d.line(pts + [pts[0]], fill=hex_to_rgba(border, 255), width=ss)
    return img.resize((w, h), Image.Resampling.LANCZOS)


def make_lang_pill(w: int, h: int, lang: str) -> Image.Image:
    ss = 3
    img = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(
        (ss, ss, (w - 1) * ss, (h - 1) * ss),
        radius=(h * ss) // 2,
        fill=hex_to_rgba("#101922", 245),
        outline=hex_to_rgba("#243748", 255),
        width=ss,
    )
    mid = (w * ss) // 2
    pad = 3 * ss
    rect = (pad, pad, mid - ss, (h * ss) - pad) if lang == "fa" else (mid + ss, pad, (w * ss) - pad, (h * ss) - pad)
    d.rounded_rectangle(rect, radius=((h - 6) * ss) // 2, fill=hex_to_rgba(VOLT, 255))
    return img.resize((w, h), Image.Resampling.LANCZOS)


def make_toggle(w: int, h: int, on: bool) -> Image.Image:
    ss = 4
    img = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(
        (ss, ss, (w - 1) * ss, (h - 1) * ss),
        radius=(h * ss) // 2,
        fill=hex_to_rgba(VOLT if on else "#1B2834", 255),
        outline=hex_to_rgba(VOLT if on else "#2D4254", 255),
        width=ss,
    )
    pad = 3 * ss
    kd = (h - 6) * ss
    kx = ((w - 3) * ss - kd) if on else pad
    d.ellipse((kx, pad, kx + kd, pad + kd), fill=hex_to_rgba("#06110A" if on else "#9BB0C2"))
    return img.resize((w, h), Image.Resampling.LANCZOS)


def make_progress(w: int, h: int, pct: float, color: str = VOLT) -> Image.Image:
    ss = 3
    img = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    r = (h * ss) // 2
    d.rounded_rectangle(
        (0, 0, w * ss - 1, h * ss - 1),
        radius=r,
        fill=hex_to_rgba("#0B1117", 255),
        outline=hex_to_rgba("#223445", 255),
        width=ss,
    )
    clamped = max(0.0, min(100.0, pct))
    if clamped > 0.5:
        fw = max(h * ss, int(w * ss * (clamped / 100.0)))
        d.rounded_rectangle((ss, ss, fw - ss, h * ss - ss - 1), radius=r, fill=hex_to_rgba(color, 255))
    return img.resize((w, h), Image.Resampling.LANCZOS)


def make_icon_badge(path: str, size: int = 50) -> Image.Image:
    try:
        raw = Image.open(path).convert("RGBA")
    except Exception:
        raw = Image.new("RGBA", (128, 128), hex_to_rgba("#0D151D"))
    raw = raw.resize((size * 2, size * 2), Image.Resampling.LANCZOS)
    mask = Image.new("L", (size * 2, size * 2), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, size * 2 - 1, size * 2 - 1), radius=22, fill=255)
    out = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0))
    out.paste(raw, (0, 0), mask)
    ImageDraw.Draw(out).rounded_rectangle(
        (1, 1, size * 2 - 2, size * 2 - 2), radius=22, outline=hex_to_rgba(VOLT, 120), width=2
    )
    return out.resize((size, size), Image.Resampling.LANCZOS)


def create_shortcut_ps(lnk_path: str, target_path: str, work_dir: str, icon_path: str, desc: str) -> None:
    def esc(s: str) -> str:
        return s.replace("'", "''")

    script = (
        "$wsh = New-Object -ComObject WScript.Shell; "
        f"$s = $wsh.CreateShortcut('{esc(lnk_path)}'); "
        f"$s.TargetPath = '{esc(target_path)}'; "
        f"$s.WorkingDirectory = '{esc(work_dir)}'; "
        f"$s.Description = '{esc(desc)}'; "
        f"$s.IconLocation = '{esc(icon_path)},0'; "
        "$s.Save()"
    )
    subprocess.run(
        ["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", script],
        creationflags=0x08000000,
        check=True,
        timeout=15,
    )


def perform_install(
    install_dir: str,
    create_desktop: bool,
    create_startmenu: bool,
    progress_cb,
) -> str:
    payload_zip = resource_path(os.path.join("installer_payload", "SquadFC27.zip"))
    if not os.path.isfile(payload_zip):
        raise FileNotFoundError("Embedded Squad FC27 payload was not found.")

    progress_cb(8, "status_closing")
    try:
        subprocess.run(
            ["taskkill", "/F", "/IM", "Squad FC27.exe"],
            creationflags=0x08000000,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=10,
        )
    except Exception:
        pass

    os.makedirs(install_dir, exist_ok=True)
    # Clean old files in install_dir safely (keep user's FC 27 saves untouched)
    for name in os.listdir(install_dir):
        p = os.path.join(install_dir, name)
        try:
            if os.path.isdir(p):
                shutil.rmtree(p, ignore_errors=True)
            else:
                os.remove(p)
        except OSError:
            pass

    progress_cb(15, "status_extract")
    with zipfile.ZipFile(payload_zip, "r") as zf:
        members = zf.infolist()
        total = max(1, len(members))
        for idx, info in enumerate(members, start=1):
            zf.extract(info, install_dir)
            if idx % 3 == 0 or idx == total:
                pct = 15 + (idx / total) * 65
                progress_cb(pct, "status_extract")

    exe_path = os.path.join(install_dir, "Squad FC27.exe")
    icon_src = resource_path(os.path.join("assets", "app_icon.ico"))
    icon_path = os.path.join(install_dir, "app_icon.ico")
    if os.path.isfile(icon_src):
        shutil.copy2(icon_src, icon_path)

    progress_cb(86, "status_shortcuts")
    desktop_lnk = os.path.join(get_windows_shell_folder("Desktop"), f"{APP_NAME}.lnk")
    start_lnk = os.path.join(get_windows_shell_folder("Programs"), f"{APP_NAME}.lnk")
    local_app_data = os.environ.get("LOCALAPPDATA") or os.path.join(
        os.path.expanduser("~"), "AppData", "Local"
    )
    cfg_dir = os.path.join(local_app_data, APP_NAME)
    uninst_cmd = os.path.join(install_dir, f"Uninstall {APP_NAME}.cmd")

    uninst_content = (
        "@echo off\r\n"
        "chcp 65001 >nul\r\n"
        f"title Uninstall {APP_NAME}\r\n"
        f"echo Uninstalling {APP_NAME}...\r\n"
        'taskkill /F /IM "Squad FC27.exe" >nul 2>&1\r\n'
        f'del /F /Q "{desktop_lnk}" >nul 2>&1\r\n'
        f'del /F /Q "{start_lnk}" >nul 2>&1\r\n'
        f'reg delete "HKCU\\{REG_PATH}" /f >nul 2>&1\r\n'
        f'rmdir /S /Q "{cfg_dir}" >nul 2>&1\r\n'
        "echo Squad FC27 has been uninstalled. Your EA SPORTS FC 27 squad files were kept safe.\r\n"
        f'start "" /b cmd /c "timeout /t 1 /nobreak >nul & rmdir /S /Q ""{install_dir}"""\r\n'
        "exit /b 0\r\n"
    )
    with open(uninst_cmd, "w", encoding="utf-8") as f:
        f.write(uninst_content)

    if create_desktop:
        create_shortcut_ps(desktop_lnk, exe_path, install_dir, icon_path, "Squad FC27 - Official Roster Sync")
    if create_startmenu:
        os.makedirs(os.path.dirname(start_lnk), exist_ok=True)
        create_shortcut_ps(start_lnk, exe_path, install_dir, icon_path, "Squad FC27 - Official Roster Sync")

    total_bytes = sum(
        os.path.getsize(os.path.join(r, fn))
        for r, _, fs in os.walk(install_dir)
        for fn in fs
    )
    size_kb = max(1, int(math.ceil(total_bytes / 1024)))

    with winreg.CreateKey(winreg.HKEY_CURRENT_USER, REG_PATH) as key:
        winreg.SetValueEx(key, "DisplayName", 0, winreg.REG_SZ, APP_NAME)
        winreg.SetValueEx(key, "DisplayVersion", 0, winreg.REG_SZ, APP_VERSION)
        winreg.SetValueEx(key, "Publisher", 0, winreg.REG_SZ, PUBLISHER)
        winreg.SetValueEx(key, "InstallLocation", 0, winreg.REG_SZ, install_dir)
        winreg.SetValueEx(key, "DisplayIcon", 0, winreg.REG_SZ, icon_path)
        winreg.SetValueEx(key, "UninstallString", 0, winreg.REG_SZ, f'"{uninst_cmd}"')
        winreg.SetValueEx(key, "NoModify", 0, winreg.REG_DWORD, 1)
        winreg.SetValueEx(key, "NoRepair", 0, winreg.REG_DWORD, 1)
        winreg.SetValueEx(key, "EstimatedSize", 0, winreg.REG_DWORD, size_kb)

    progress_cb(100, "status_done")
    return exe_path


class SetupApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.lang = "fa"
        self.install_dir = get_default_install_dir()
        self.opt_desktop = True
        self.opt_startmenu = True
        self.opt_launch = True
        self.busy = False
        self.done = False
        self.installed_exe: Optional[str] = None
        self.status_key = "status_ready"
        self.status_color = TEXT_SECONDARY
        self.progress_pct = 0.0
        self.progress_color = VOLT
        self.events: "queue.Queue[tuple]" = queue.Queue()
        self.imgs: dict[str, ImageTk.PhotoImage] = {}

        root.title(f"{APP_NAME} Setup v{APP_VERSION}")
        root.geometry(f"{WIN_W}x{WIN_H}")
        root.resizable(False, False)
        root.configure(bg=BG_DARK)
        root.update_idletasks()
        sx = (root.winfo_screenwidth() - WIN_W) // 2
        sy = max(20, (root.winfo_screenheight() - WIN_H) // 2 - 20)
        root.geometry(f"{WIN_W}x{WIN_H}+{sx}+{sy}")

        self._load_icon()
        apply_dark_titlebar(root)

        self.canvas = tk.Canvas(root, width=WIN_W, height=WIN_H, bg=BG_DARK, highlightthickness=0, bd=0)
        self.canvas.pack(fill="both", expand=True)

        self._init_assets()
        self._build_ui()
        self._apply_lang()
        root.after(60, self._poll)

    def t(self, key: str, **kw) -> str:
        s = STRINGS[self.lang].get(key, key)
        return s.format(**kw) if kw else s

    def _load_icon(self) -> None:
        ico = resource_path(os.path.join("assets", "app_icon.ico"))
        png = resource_path(os.path.join("assets", "app_icon.png"))
        if os.path.isfile(ico):
            try:
                self.root.iconbitmap(default=ico)
            except Exception:
                pass
        if os.path.isfile(png):
            try:
                self._icon_ref = ImageTk.PhotoImage(
                    Image.open(png).convert("RGBA").resize((64, 64), Image.Resampling.LANCZOS)
                )
                self.root.iconphoto(True, self._icon_ref)
            except Exception:
                pass

    def _init_assets(self) -> None:
        self.imgs["bg"] = ImageTk.PhotoImage(render_bg(WIN_W, WIN_H))
        self.imgs["icon"] = ImageTk.PhotoImage(make_icon_badge(resource_path(os.path.join("assets", "app_icon.png")), 48))
        self.imgs["card_path"] = ImageTk.PhotoImage(make_card(568, 72, radius=12))
        self.imgs["card_opts"] = ImageTk.PhotoImage(make_card(568, 128, radius=12))
        self.imgs["btn_primary"] = ImageTk.PhotoImage(make_chamfer(290, 48, VOLT, cut=12, glow=True))
        self.imgs["btn_primary_hover"] = ImageTk.PhotoImage(make_chamfer(290, 48, VOLT_HOVER, cut=12, glow=True))
        self.imgs["btn_primary_press"] = ImageTk.PhotoImage(make_chamfer(290, 48, VOLT_PRESS, cut=12, glow=False))
        self.imgs["btn_primary_disabled"] = ImageTk.PhotoImage(make_chamfer(290, 48, "#1F3029", border="#2C443A", cut=12))
        self.imgs["btn_sm"] = ImageTk.PhotoImage(make_chamfer(86, 30, BTN_SEC_BG, border=BTN_SEC_BORDER, cut=7))
        self.imgs["btn_sm_hover"] = ImageTk.PhotoImage(make_chamfer(86, 30, BTN_SEC_HOVER, border="#3A556E", cut=7))
        self.imgs["lang_fa"] = ImageTk.PhotoImage(make_lang_pill(72, 26, "fa"))
        self.imgs["lang_en"] = ImageTk.PhotoImage(make_lang_pill(72, 26, "en"))
        self.imgs["tog_on"] = ImageTk.PhotoImage(make_toggle(40, 21, True))
        self.imgs["tog_off"] = ImageTk.PhotoImage(make_toggle(40, 21, False))
        self.imgs["prog"] = ImageTk.PhotoImage(make_progress(568, 12, 0.0, VOLT))

    def _build_ui(self) -> None:
        c = self.canvas
        c.create_image(0, 0, anchor="nw", image=self.imgs["bg"])

        # Header
        c.create_image(26, 22, anchor="nw", image=self.imgs["icon"])
        w1 = c.create_text(88, 36, anchor="w", text="SQUAD", fill=TEXT_PRIMARY, font=("Bahnschrift", 21, "bold"))
        b1 = c.bbox(w1)
        w2 = c.create_text((b1[2] + 8) if b1 else 196, 36, anchor="w", text="FC27", fill=VOLT, font=("Bahnschrift", 21, "bold"))
        b2 = c.bbox(w2)
        c.create_text((b2[2] + 10) if b2 else 280, 38, anchor="w", text="SETUP", fill=TEXT_MUTED, font=("Bahnschrift", 12, "bold"))
        self.subtitle_id = c.create_text(89, 61, anchor="w", text="", fill=TEXT_SECONDARY, font=("Segoe UI", 9, "bold"))

        # Language switcher
        self.lang_bg_id = c.create_image(WIN_W - 26, 44, anchor="e", image=self.imgs["lang_fa"])
        self.lang_fa_id = c.create_text(WIN_W - 26 - 54, 44, anchor="center", text="FA", fill=VOLT_DARK_TEXT, font=("Bahnschrift", 9, "bold"))
        self.lang_en_id = c.create_text(WIN_W - 26 - 18, 44, anchor="center", text="EN", fill=TEXT_SECONDARY, font=("Bahnschrift", 9, "bold"))
        self._bind((self.lang_bg_id, self.lang_fa_id, self.lang_en_id), self._toggle_lang)

        # Install path card
        c.create_image(26, 94, anchor="nw", image=self.imgs["card_path"])
        self.dir_lbl_id = c.create_text(44, 114, anchor="w", text="", fill=TEXT_MUTED, font=("Segoe UI", 8, "bold"))
        self.dir_val_id = c.create_text(44, 140, anchor="w", text=self._short(self.install_dir, 56), fill=TEXT_PRIMARY, font=("Consolas", 9))
        self.change_img = c.create_image(490, 115, anchor="nw", image=self.imgs["btn_sm"])
        self.change_txt = c.create_text(533, 130, anchor="center", text="", fill=TEXT_PRIMARY, font=("Segoe UI", 8, "bold"))
        self._bind(
            (self.change_img, self.change_txt),
            self._pick_dir,
            lambda: c.itemconfig(self.change_img, image=self.imgs["btn_sm_hover"]),
            lambda: c.itemconfig(self.change_img, image=self.imgs["btn_sm"]),
        )

        # Options card
        c.create_image(26, 182, anchor="nw", image=self.imgs["card_opts"])
        self.t1_img = c.create_image(44, 210, anchor="w", image=self.imgs["tog_on"])
        self.t1_txt = c.create_text(98, 210, anchor="w", text="", fill=TEXT_PRIMARY, font=("Segoe UI", 10))
        self._bind((self.t1_img, self.t1_txt), lambda: self._toggle_opt("opt_desktop", self.t1_img))

        self.t2_img = c.create_image(44, 246, anchor="w", image=self.imgs["tog_on"])
        self.t2_txt = c.create_text(98, 246, anchor="w", text="", fill=TEXT_PRIMARY, font=("Segoe UI", 10))
        self._bind((self.t2_img, self.t2_txt), lambda: self._toggle_opt("opt_startmenu", self.t2_img))

        self.t3_img = c.create_image(44, 282, anchor="w", image=self.imgs["tog_on"])
        self.t3_txt = c.create_text(98, 282, anchor="w", text="", fill=TEXT_PRIMARY, font=("Segoe UI", 10))
        self._bind((self.t3_img, self.t3_txt), lambda: self._toggle_opt("opt_launch", self.t3_img))

        # Status + Progress
        self.status_id = c.create_text(26, 336, anchor="w", text="", fill=TEXT_SECONDARY, font=("Segoe UI", 9, "bold"))
        self.pct_id = c.create_text(WIN_W - 26, 336, anchor="e", text="0%", fill=VOLT, font=("Bahnschrift", 11, "bold"))
        self.prog_id = c.create_image(26, 354, anchor="nw", image=self.imgs["prog"])

        # Primary button
        self.btn_img = c.create_image((WIN_W - 290) // 2, 382, anchor="nw", image=self.imgs["btn_primary"])
        self.btn_txt = c.create_text(WIN_W // 2, 406, anchor="center", text="", fill=VOLT_DARK_TEXT, font=("Segoe UI", 11, "bold"))
        self._bind(
            (self.btn_img, self.btn_txt),
            self._on_primary,
            lambda: self._set_btn("hover"),
            lambda: self._set_btn("idle"),
            lambda: self._set_btn("press"),
        )

        # Footer credit
        self.foot_lbl_id = c.create_text(WIN_W // 2, 448, anchor="w", text="", fill=TEXT_MUTED, font=("Segoe UI", 9, "bold"))
        self.foot_hdl_id = c.create_text(WIN_W // 2, 448, anchor="w", text=PUBLISHER, fill=VOLT, font=("Bahnschrift", 9, "bold"))

    def _bind(self, items: tuple, on_click, on_enter=None, on_leave=None, on_press=None) -> None:
        c = self.canvas

        def on_rel(e):
            bbs = [c.bbox(i) for i in items if c.bbox(i)]
            if bbs:
                if not (min(b[0] for b in bbs) <= e.x <= max(b[2] for b in bbs) and min(b[1] for b in bbs) <= e.y <= max(b[3] for b in bbs)):
                    if on_leave:
                        on_leave()
                    return
            on_click()

        for item in items:
            if on_press:
                c.tag_bind(item, "<ButtonPress-1>", lambda _e: on_press())
                c.tag_bind(item, "<ButtonRelease-1>", on_rel)
            else:
                c.tag_bind(item, "<Button-1>", lambda _e: on_click())
            c.tag_bind(item, "<Enter>", lambda _e: (c.config(cursor="hand2"), on_enter() if on_enter else None))
            c.tag_bind(item, "<Leave>", lambda _e: (c.config(cursor=""), on_leave() if on_leave else None))

    @staticmethod
    def _short(p: str, n: int = 56) -> str:
        return p if len(p) <= n else p[:22] + "..." + p[-(n - 25) :]

    def _set_btn(self, st: str) -> None:
        if self.busy:
            self.canvas.itemconfig(self.btn_img, image=self.imgs["btn_primary_disabled"])
            self.canvas.itemconfig(self.btn_txt, fill=TEXT_MUTED)
            return
        key = {"idle": "btn_primary", "hover": "btn_primary_hover", "press": "btn_primary_press"}.get(st, "btn_primary")
        self.canvas.itemconfig(self.btn_img, image=self.imgs[key])
        self.canvas.itemconfig(self.btn_txt, fill=VOLT_DARK_TEXT)

    def _toggle_lang(self) -> None:
        self.lang = "en" if self.lang == "fa" else "fa"
        self._apply_lang()

    def _apply_lang(self) -> None:
        c = self.canvas
        is_fa = self.lang == "fa"
        self.root.title(self.t("title"))
        c.itemconfig(self.lang_bg_id, image=self.imgs["lang_fa" if is_fa else "lang_en"])
        c.itemconfig(self.lang_fa_id, fill=VOLT_DARK_TEXT if is_fa else TEXT_SECONDARY)
        c.itemconfig(self.lang_en_id, fill=VOLT_DARK_TEXT if not is_fa else TEXT_SECONDARY)
        c.itemconfig(self.subtitle_id, text=self.t("subtitle"))
        c.itemconfig(self.dir_lbl_id, text=self.t("install_dir"))
        c.itemconfig(self.change_txt, text=self.t("change"))
        c.itemconfig(self.t1_txt, text=self.t("opt_desktop"))
        c.itemconfig(self.t2_txt, text=self.t("opt_startmenu"))
        c.itemconfig(self.t3_txt, text=self.t("opt_launch"))
        c.itemconfig(self.status_id, text=self.t(self.status_key), fill=self.status_color)
        if self.done:
            c.itemconfig(self.btn_txt, text=self.t("btn_launch" if self.installed_exe else "btn_finish"))
        elif self.busy:
            c.itemconfig(self.btn_txt, text=self.t("btn_installing"))
        else:
            c.itemconfig(self.btn_txt, text=self.t("btn_install"))

        c.itemconfig(self.foot_lbl_id, text=self.t("made_by"))
        lb, hb = c.bbox(self.foot_lbl_id), c.bbox(self.foot_hdl_id)
        lw = (lb[2] - lb[0]) if lb else 44
        hw = (hb[2] - hb[0]) if hb else 96
        sx = (WIN_W - (lw + 7 + hw)) // 2
        if is_fa:
            c.coords(self.foot_hdl_id, sx, 448)
            c.coords(self.foot_lbl_id, sx + hw + 7, 448)
        else:
            c.coords(self.foot_lbl_id, sx, 448)
            c.coords(self.foot_hdl_id, sx + lw + 7, 448)

    def _toggle_opt(self, attr: str, item_id: int) -> None:
        if self.busy or self.done:
            return
        new_val = not getattr(self, attr)
        setattr(self, attr, new_val)
        self.canvas.itemconfig(item_id, image=self.imgs["tog_on" if new_val else "tog_off"])

    def _pick_dir(self) -> None:
        if self.busy or self.done:
            return
        chosen = filedialog.askdirectory(parent=self.root, initialdir=os.path.dirname(self.install_dir), title=self.t("pick_dir"))
        if chosen:
            chosen = os.path.normpath(chosen)
            if os.path.basename(chosen).lower() != APP_NAME.lower():
                chosen = os.path.join(chosen, APP_NAME)
            self.install_dir = chosen
            self.canvas.itemconfig(self.dir_val_id, text=self._short(chosen, 56))

    def _set_progress(self, pct: float, key: str, color: str = VOLT) -> None:
        self.progress_pct = max(0.0, min(100.0, pct))
        self.progress_color = color
        self.status_key = key
        self.status_color = EMERALD if key == "status_done" else (RED if key == "status_err" else TEXT_SECONDARY)
        self.imgs["prog"] = ImageTk.PhotoImage(make_progress(568, 12, self.progress_pct, color))
        self.canvas.itemconfig(self.prog_id, image=self.imgs["prog"])
        self.canvas.itemconfig(self.status_id, text=self.t(key), fill=self.status_color)
        self.canvas.itemconfig(self.pct_id, text=f"{int(round(self.progress_pct))}%", fill=color)

    def _on_primary(self) -> None:
        if self.busy:
            return
        if self.done:
            if self.installed_exe and os.path.isfile(self.installed_exe):
                subprocess.Popen([self.installed_exe], cwd=os.path.dirname(self.installed_exe))
            self.root.destroy()
            return

        self.busy = True
        self._set_btn("idle")
        self.canvas.itemconfig(self.btn_txt, text=self.t("btn_installing"))
        self._set_progress(4, "status_closing", CYAN)

        args = (self.install_dir, self.opt_desktop, self.opt_startmenu)

        def worker():
            try:
                exe = perform_install(
                    *args,
                    progress_cb=lambda p, k: self.events.put(("prog", p, k)),
                )
                self.events.put(("done", exe))
            except Exception as e:
                self.events.put(("err", str(e)))

        threading.Thread(target=worker, daemon=True).start()

    def _poll(self) -> None:
        try:
            while True:
                ev = self.events.get_nowait()
                if ev[0] == "prog":
                    self._set_progress(ev[1], ev[2], VOLT if ev[1] < 100 else EMERALD)
                elif ev[0] == "done":
                    self.busy = False
                    self.done = True
                    self.installed_exe = ev[1]
                    self._set_progress(100, "status_done", EMERALD)
                    self._set_btn("idle")
                    self.canvas.itemconfig(self.btn_txt, text=self.t("btn_launch"))
                    if self.opt_launch and self.installed_exe and os.path.isfile(self.installed_exe):
                        subprocess.Popen([self.installed_exe], cwd=os.path.dirname(self.installed_exe))
                        self.root.after(700, self.root.destroy)
                elif ev[0] == "err":
                    self.busy = False
                    self._set_progress(0, "status_err", RED)
                    self._set_btn("idle")
                    self.canvas.itemconfig(self.btn_txt, text=self.t("btn_install"))
                    messagebox.showerror(self.t("err_title"), self.t("err_body", err=ev[1]))
        except queue.Empty:
            pass
        self.root.after(50, self._poll)


def main() -> None:
    enable_windows_polish()
    root = tk.Tk()
    SetupApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
