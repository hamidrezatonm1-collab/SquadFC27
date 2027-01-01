import ctypes
import os
import queue
import subprocess
import sys
import threading
import time
import tkinter as tk
import webbrowser
from tkinter import filedialog, messagebox
from typing import Optional

from PIL import Image, ImageDraw, ImageFilter, ImageTk

import squad_core

# ─────────────────────────────────────────────────────────────────────────────
# FC 27 "Volt Night" Visual Palette
# ─────────────────────────────────────────────────────────────────────────────
BG_DARK = "#06090C"
BG_BOTTOM = "#0B1218"
CARD_BG = "#0E161E"
CARD_BORDER = "#1F2E3B"
CARD_BORDER_ACTIVE = "#276B45"

VOLT = "#39FF7A"
VOLT_HOVER = "#63FF99"
VOLT_PRESS = "#22D462"
VOLT_DARK_TEXT = "#051108"

CYAN = "#38BDF8"
AMBER = "#FBBF24"
RED = "#FF5A6E"
EMERALD = "#2EE580"

TEXT_PRIMARY = "#F3F8FB"
TEXT_SECONDARY = "#8EA4B8"
TEXT_MUTED = "#55687A"

BTN_SEC_BG = "#14202B"
BTN_SEC_HOVER = "#1C2C3B"
BTN_SEC_BORDER = "#243748"

WIN_W = 800
WIN_H = 628
WIN_H_OFFLINE = 692

# ─────────────────────────────────────────────────────────────────────────────
# Localization Strings (Persian default + English)
# ─────────────────────────────────────────────────────────────────────────────
STRINGS = {
    "fa": {
        "subtitle": "همگام‌سازی رسمی اسکواد پی‌سی  •  انتقال مستقیم به تنظیمات",
        "server_title": "آخرین نسخه روی سرور",
        "server_tag": "سرور رسمی",
        "local_title": "نصب‌شده در تنظیمات",
        "local_badge_idle": "محلی",
        "local_badge_matched": "هماهنگ ✓",
        "local_badge_outdated": "قدیمی",
        "local_badge_missing": "موجود نیست",
        "local_not_found": "پیدا نشد",
        "local_no_file": "فایل اسکوادی پیدا نشد",
        "local_folder_missing": "پوشه تنظیمات وجود ندارد",
        "local_ready": "آماده برای نصب",
        "archive_size": "حجم دانلود: {size}",
        "archive_err": "ارتباط با سرور برقرار نشد",
        "local_size": "حجم فایل: {size}",
        "extra_ea": "({n} فایل)",
        "custom_saves": "سیو شخصی: {n}",
        "clean": "مرتب",
        "btn_dl_idle": "دانلود و نصب اسکواد",
        "btn_dl_update": "نصب آخرین اسکواد",
        "btn_dl_redl": "دانلود مجدد آخرین اسکواد",
        "btn_check": "↻  بررسی",
        "btn_open": "باز کردن پوشه",
        "btn_change": "تغییر مسیر",
        "btn_reset": "خودکار",
        "made_by": "ساخت",
        "offline_hint": "فیکس آفلاین: سرورهای EA برای ما ایرانی‌ها فیلتر است؛ پس مطمئن شوید که DNS یا فیلترشکن شما روشن است و مجدداً روی بررسی بزنید.",
        "target_label": "پوشه مقصد",
        "opt_clean": "حذف اسکوادهای قدیمی (سیو شخصی حفظ می‌شود)",
        "opt_auto": "بررسی خودکار هنگام اجرا",
        "status_ready": "آماده",
        "status_checking": "در حال بررسی...",
        "status_uptodate": "به‌روز است",
        "status_update": "آپدیت جدید",
        "status_installing": "در حال نصب...",
        "status_installed": "نصب شد ✓",
        "status_error": "خطا",
        "progress_idle": "آماده انجام عملیات...",
        "progress_check": "در حال ارتباط با سرور رسمی...",
        "progress_connecting": "در حال اتصال به سرور...",
        "progress_downloading_total": "در حال دانلود اسکواد... ({done} از {total})",
        "progress_downloading": "در حال دانلود اسکواد... ({done})",
        "progress_unpacking": "در حال استخراج دیتابیس اسکواد...",
        "progress_building": "در حال آماده‌سازی فایل نهایی...",
        "progress_installing": "در حال نصب مستقیم در پوشه تنظیمات...",
        "progress_cleaning": "در حال پاکسازی فایل‌های قدیمی...",
        "progress_installed": "فایل با موفقیت نصب شد ({size})",
        "progress_uptodate": "نسخه فعلی همین الان به‌روز است",
        "progress_new_ready": "نسخه جدید آماده نصب است",
        "progress_check_err": "بررسی اتصال به سرور ناموفق بود",
        "progress_install_err": "نصب ناموفق بود. پیام پایین را ببینید.",
        "checking_big": "در حال بررسی...",
        "offline_big": "آفلاین",
        "build_badge": "نسخه {ver}",
        "log_ready": "آماده دریافت آخرین فایل اسکواد رسمی پی‌سی",
        "log_checking": "در حال بررسی آخرین آپدیت از سرور",
        "log_uptodate": "به‌روز است — نسخه {ver} نصب است",
        "log_new": "آپدیت جدید پیدا شد — نسخه {ver} آماده نصب است",
        "log_check_err": "خطا در بررسی: {err}",
        "log_start_install": "شروع دانلود و نصب مستقیم اسکواد",
        "log_installed": "با موفقیت در پوشه تنظیمات نصب شد",
        "log_installed_removed": "نصب شد — {n} فایل قدیمی هم حذف شد",
        "log_install_err": "خطا در نصب: {err}",
        "log_clean_on": "حذف اسکوادهای قدیمی فعال شد",
        "log_clean_off": "حذف اسکوادهای قدیمی غیرفعال شد",
        "log_auto_on": "بررسی خودکار هنگام اجرا فعال شد",
        "log_auto_off": "بررسی خودکار هنگام اجرا غیرفعال شد",
        "log_folder_updated": "پوشه مقصد تغییر کرد",
        "log_folder_reset": "مسیر خودکار سیستم بازیابی شد",
        "log_opened_folder": "پوشه تنظیمات بازی باز شد",
        "log_opened_tg": "لینک تلگرام باز شد",
        "log_opened_ig": "لینک اینستاگرام باز شد",
        "log_open_err": "خطا در باز کردن پوشه: {err}",
        "log_lang": "زبان برنامه روی فارسی تنظیم شد",
        "dialog_pick_folder": "پوشه تنظیمات بازی EA SPORTS FC 27 را انتخاب کنید",
        "dialog_err_title": "خطا در Squad FC27",
        "dialog_err_body": "دانلود یا نصب فایل اسکواد انجام نشد:\n\n{err}",
        "dialog_folder_err": "دسترسی به پوشه امکان‌پذیر نیست:\n{path}\n\n{err}",
    },
    "en": {
        "subtitle": "PC64 OFFICIAL ROSTER SYNC  •  DIRECT TO SETTINGS",
        "server_title": "LATEST ON EA SERVERS",
        "server_tag": "OFFICIAL EA",
        "local_title": "INSTALLED IN SETTINGS",
        "local_badge_idle": "LOCAL",
        "local_badge_matched": "MATCHED ✓",
        "local_badge_outdated": "OUTDATED",
        "local_badge_missing": "MISSING",
        "local_not_found": "NOT FOUND",
        "local_no_file": "No Squads*000000 file yet",
        "local_folder_missing": "Folder missing",
        "local_ready": "Ready to install",
        "archive_size": "Archive size: {size}",
        "archive_err": "Could not reach EA server",
        "local_size": "Size: {size}",
        "extra_ea": "• {n} EA files",
        "custom_saves": "+{n} CUSTOM SAVE(S)",
        "clean": "CLEAN",
        "btn_dl_idle": "DOWNLOAD & INSTALL SQUAD",
        "btn_dl_update": "INSTALL LATEST SQUAD NOW",
        "btn_dl_redl": "RE-DOWNLOAD LATEST SQUAD",
        "btn_check": "↻  CHECK",
        "btn_open": "OPEN FOLDER",
        "btn_change": "CHANGE",
        "btn_reset": "AUTO",
        "made_by": "Made by",
        "offline_hint": "Offline fix: EA servers may be blocked in Iran.\nMake sure your DNS or VPN is turned on, then click CHECK again.",
        "target_label": "TARGET FOLDER",
        "opt_clean": "Clean old EA squads (*000000)  •  keeps custom saves",
        "opt_auto": "Auto-check on launch",
        "status_ready": "READY",
        "status_checking": "CHECKING...",
        "status_uptodate": "UP TO DATE",
        "status_update": "UPDATE AVAILABLE",
        "status_installing": "INSTALLING",
        "status_installed": "INSTALLED ✓",
        "status_error": "ERROR",
        "progress_idle": "Waiting for action...",
        "progress_check": "Contacting EA SPORTS FC 27 servers...",
        "progress_connecting": "Connecting to EA servers...",
        "progress_downloading_total": "Downloading squad data... {done} / {total}",
        "progress_downloading": "Downloading squad data... {done}",
        "progress_unpacking": "Unpacking T3DB squad database...",
        "progress_building": "Building {filename}...",
        "progress_installing": "Installing directly into FC 27 settings...",
        "progress_cleaning": "Cleaning older EA squad files...",
        "progress_installed": "Installed ({size})",
        "progress_uptodate": "Already up to date",
        "progress_new_ready": "New squad update ready to install",
        "progress_check_err": "Connection check failed.",
        "progress_install_err": "Installation failed. See log below.",
        "checking_big": "CHECKING...",
        "offline_big": "OFFLINE",
        "build_badge": "BUILD #{ver}",
        "log_ready": "Ready. Targeting PC64 official squad file only.",
        "log_checking": "Checking latest PC64 rosterupdate.xml from EA servers...",
        "log_uptodate": "Up to date — Build #{ver} installed.",
        "log_new": "New squad available — Build #{ver} ready to install.",
        "log_check_err": "Check failed: {err}",
        "log_start_install": "Starting PC64 squad download & direct install...",
        "log_installed": "Success! Saved directly to FC 27 settings.",
        "log_installed_removed": "Installed! Removed {n} old EA squad file(s).",
        "log_install_err": "Install failed: {err}",
        "log_clean_on": "Clean old EA squad files (*000000) enabled.",
        "log_clean_off": "Clean old EA squad files (*000000) disabled.",
        "log_auto_on": "Auto-check on launch enabled.",
        "log_auto_off": "Auto-check on launch disabled.",
        "log_folder_updated": "Target folder updated.",
        "log_folder_reset": "Reset to auto-detected system folder.",
        "log_opened_folder": "Opened FC 27 settings folder in Explorer.",
        "log_opened_tg": "Opened Telegram profile.",
        "log_opened_ig": "Opened Instagram profile.",
        "log_open_err": "Failed to open Explorer: {err}",
        "log_lang": "Language switched to English.",
        "dialog_pick_folder": "Select EA SPORTS FC 27 settings folder",
        "dialog_err_title": "Squad FC27 — Error",
        "dialog_err_body": "Could not download or install the squad file:\n\n{err}",
        "dialog_folder_err": "Could not access folder:\n{path}\n\n{err}",
    },
}


def resource_path(rel_path: str) -> str:
    if hasattr(sys, "_MEIPASS"):
        return os.path.join(sys._MEIPASS, rel_path)
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), rel_path)


def enable_windows_polish() -> None:
    if sys.platform != "win32":
        return
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(
            "SquadFC27.Desktop.App.1"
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
        hwnd = ctypes.windll.user32.GetParent(window.winfo_id())
        if not hwnd:
            hwnd = window.winfo_id()
        value = ctypes.c_int(1)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            hwnd, 20, ctypes.byref(value), ctypes.sizeof(value)
        )
        caption_color = ctypes.c_int(0x000C0906)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            hwnd, 35, ctypes.byref(caption_color), ctypes.sizeof(caption_color)
        )
        text_color = ctypes.c_int(0x00FBF8F3)
        ctypes.windll.dwmapi.DwmSetWindowAttribute(
            hwnd, 36, ctypes.byref(text_color), ctypes.sizeof(text_color)
        )
    except Exception:
        pass


def hex_to_rgba(h: str, alpha: int = 255) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def render_stadium_background(w: int, h: int) -> Image.Image:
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
    gd.ellipse((-120, -140, 420, 260), fill=(57, 255, 122, 34))
    gd.ellipse((w - 280, -120, w + 180, 260), fill=(56, 189, 248, 22))
    gd.ellipse((w // 2 - 280, h - 130, w // 2 + 280, h + 210), fill=(57, 255, 122, 20))
    glow = glow.filter(ImageFilter.GaussianBlur(75))
    base = Image.alpha_composite(base, glow)

    ss = 2
    geom = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(geom)

    stripe_color = (57, 255, 122, 9)
    for i in range(-1, 6):
        x0 = (440 + i * 74) * ss
        pts = [
            (x0, 0),
            (x0 + 26 * ss, 0),
            (x0 - 155 * ss, h * ss),
            (x0 - 181 * ss, h * ss),
        ]
        d.polygon(pts, fill=stripe_color)

    cx = int(w * 0.84 * ss)
    cy = int(h * 0.30 * ss)
    rad_outer = 155 * ss
    rad_inner = 108 * ss
    d.ellipse(
        (cx - rad_outer, cy - rad_outer, cx + rad_outer, cy + rad_outer),
        outline=(255, 255, 255, 10),
        width=2 * ss,
    )
    d.ellipse(
        (cx - rad_inner, cy - rad_inner, cx + rad_inner, cy + rad_inner),
        outline=(57, 255, 122, 12),
        width=2 * ss,
    )
    d.line((cx, 0, cx, h * ss), fill=(255, 255, 255, 7), width=2 * ss)

    for i in range(w * ss):
        t = i / (w * ss)
        a = int(170 * (1.0 - abs(t - 0.18) * 1.4))
        if a > 0:
            d.line((i, 0, i, 3 * ss), fill=(57, 255, 122, min(255, a)))

    geom = geom.resize((w, h), Image.Resampling.LANCZOS)
    return Image.alpha_composite(base, geom)


def make_rounded_card(
    w: int,
    h: int,
    radius: int = 16,
    fill: str = CARD_BG,
    fill_alpha: int = 238,
    border: str = CARD_BORDER,
    accent_top: Optional[str] = None,
) -> Image.Image:
    ss = 3
    img = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rect = (ss, ss, (w - 1) * ss, (h - 1) * ss)
    d.rounded_rectangle(
        rect,
        radius=radius * ss,
        fill=hex_to_rgba(fill, fill_alpha),
        outline=hex_to_rgba(border, 255),
        width=ss,
    )
    if accent_top:
        bar_w = int(w * 0.44)
        bx0 = 20 * ss
        bx1 = (20 + bar_w) * ss
        d.rounded_rectangle(
            (bx0, ss, bx1, 4 * ss),
            radius=2 * ss,
            fill=hex_to_rgba(accent_top, 255),
        )
    return img.resize((w, h), Image.Resampling.LANCZOS)


def make_chamfer_button(
    w: int,
    h: int,
    fill: str,
    border: Optional[str] = None,
    cut: int = 12,
    glow: bool = False,
) -> Image.Image:
    ss = 3
    img = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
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
        g_layer = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
        gd = ImageDraw.Draw(g_layer)
        gd.polygon(pts, fill=hex_to_rgba(fill, 95))
        g_layer = g_layer.filter(ImageFilter.GaussianBlur(7 * ss))
        img = Image.alpha_composite(img, g_layer)
        d = ImageDraw.Draw(img)
    d.polygon(pts, fill=hex_to_rgba(fill, 255))
    if border:
        d.line(pts + [pts[0]], fill=hex_to_rgba(border, 255), width=ss)
    return img.resize((w, h), Image.Resampling.LANCZOS)


def make_pill(
    w: int, h: int, fill: str, border: str, dot_color: Optional[str] = None
) -> Image.Image:
    ss = 3
    img = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle(
        (ss, ss, (w - 1) * ss, (h - 1) * ss),
        radius=(h * ss) // 2,
        fill=hex_to_rgba(fill, 240),
        outline=hex_to_rgba(border, 255),
        width=ss,
    )
    if dot_color:
        r = 4 * ss
        cx = 15 * ss
        cy = (h * ss) // 2
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=hex_to_rgba(dot_color, 255))
    return img.resize((w, h), Image.Resampling.LANCZOS)


def make_lang_switcher(w: int, h: int, lang: str) -> Image.Image:
    """Create a sleek FA | EN pill switcher."""
    ss = 3
    img = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    r = (h * ss) // 2
    d.rounded_rectangle(
        (ss, ss, (w - 1) * ss, (h - 1) * ss),
        radius=r,
        fill=hex_to_rgba("#101922", 245),
        outline=hex_to_rgba("#243748", 255),
        width=ss,
    )
    mid = (w * ss) // 2
    pad = 3 * ss
    if lang == "fa":
        active_rect = (pad, pad, mid - ss, (h * ss) - pad)
    else:
        active_rect = (mid + ss, pad, (w * ss) - pad, (h * ss) - pad)
    d.rounded_rectangle(
        active_rect,
        radius=((h - 6) * ss) // 2,
        fill=hex_to_rgba(VOLT, 255),
    )
    return img.resize((w, h), Image.Resampling.LANCZOS)


def make_toggle(w: int, h: int, on: bool) -> Image.Image:
    ss = 4
    img = Image.new("RGBA", (w * ss, h * ss), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    track_fill = VOLT if on else "#1B2834"
    track_border = VOLT if on else "#2D4254"
    d.rounded_rectangle(
        (ss, ss, (w - 1) * ss, (h - 1) * ss),
        radius=(h * ss) // 2,
        fill=hex_to_rgba(track_fill, 255),
        outline=hex_to_rgba(track_border, 255),
        width=ss,
    )
    knob_pad = 3 * ss
    knob_d = (h - 6) * ss
    kx = ((w - 3) * ss - knob_d) if on else knob_pad
    knob_color = "#06110A" if on else "#9BB0C2"
    d.ellipse((kx, knob_pad, kx + knob_d, knob_pad + knob_d), fill=hex_to_rgba(knob_color))
    return img.resize((w, h), Image.Resampling.LANCZOS)


def make_progress_bar(w: int, h: int, pct: float, active_color: str = VOLT) -> Image.Image:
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
        fill_w = max(h * ss, int(w * ss * (clamped / 100.0)))
        d.rounded_rectangle(
            (ss, ss, fill_w - ss, h * ss - ss - 1),
            radius=r,
            fill=hex_to_rgba(active_color, 255),
        )
    return img.resize((w, h), Image.Resampling.LANCZOS)


def make_social_icon(kind: str, size: int = 24, hover: bool = False) -> Image.Image:
    """Render crisp supersampled Telegram or Instagram circular badge icons."""
    ss = 4
    s = size * ss
    img = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    if kind == "telegram":
        bg = (42, 171, 238, 255) if hover else (24, 38, 50, 255)
        border = (98, 200, 255, 255) if hover else (42, 171, 238, 170)
        fg = (255, 255, 255, 255) if hover else (78, 192, 245, 255)
        d.ellipse((ss, ss, s - ss, s - ss), fill=bg, outline=border, width=ss)
        # Clean Telegram paper-plane glyph
        plane = [
            (s * 0.22, s * 0.50),
            (s * 0.74, s * 0.29),
            (s * 0.65, s * 0.74),
            (s * 0.48, s * 0.60),
            (s * 0.40, s * 0.69),
            (s * 0.39, s * 0.56),
        ]
        d.polygon(plane, fill=fg)
        d.line([(s * 0.39, s * 0.56), (s * 0.66, s * 0.36)], fill=bg, width=max(2, ss))
    else:
        bg = (225, 48, 108, 255) if hover else (38, 26, 38, 255)
        border = (255, 130, 165, 255) if hover else (225, 48, 108, 170)
        fg = (255, 255, 255, 255) if hover else (240, 110, 152, 255)
        d.ellipse((ss, ss, s - ss, s - ss), fill=bg, outline=border, width=ss)
        # Clean Instagram camera outline glyph
        pad = s * 0.26
        d.rounded_rectangle(
            (pad, pad, s - pad, s - pad),
            radius=s * 0.14,
            outline=fg,
            width=max(2, int(ss * 1.45)),
        )
        r_in = s * 0.115
        cx, cy = s * 0.5, s * 0.5
        d.ellipse(
            (cx - r_in, cy - r_in, cx + r_in, cy + r_in),
            outline=fg,
            width=max(2, int(ss * 1.35)),
        )
        fr = s * 0.032
        fx, fy = s * 0.635, s * 0.365
        d.ellipse((fx - fr, fy - fr, fx + fr, fy + fr), fill=fg)

    return img.resize((size, size), Image.Resampling.LANCZOS)


def make_rounded_icon_badge(icon_path: str, size: int = 44) -> Image.Image:
    try:
        raw = Image.open(icon_path).convert("RGBA")
    except Exception:
        raw = Image.new("RGBA", (128, 128), hex_to_rgba("#0D151D"))
        d = ImageDraw.Draw(raw)
        d.polygon([(64, 14), (112, 64), (64, 114), (16, 64)], fill=hex_to_rgba(VOLT))
        d.polygon([(64, 34), (92, 64), (64, 94), (36, 64)], fill=hex_to_rgba("#0A1016"))
    raw = raw.resize((size * 2, size * 2), Image.Resampling.LANCZOS)
    mask = Image.new("L", (size * 2, size * 2), 0)
    ImageDraw.Draw(mask).rounded_rectangle(
        (0, 0, size * 2 - 1, size * 2 - 1), radius=20, fill=255
    )
    out = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0))
    out.paste(raw, (0, 0), mask)
    ImageDraw.Draw(out).rounded_rectangle(
        (1, 1, size * 2 - 2, size * 2 - 2),
        radius=20,
        outline=hex_to_rgba(VOLT, 120),
        width=2,
    )
    return out.resize((size, size), Image.Resampling.LANCZOS)


class SquadFC27App:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.cfg = squad_core.load_config()
        self.lang = self.cfg.language if self.cfg.language in ("fa", "en") else "fa"
        self.remote_info: Optional[squad_core.RemoteSquadInfo] = None
        self.remote_offline = False
        self.local_state: squad_core.LocalFolderState = squad_core.scan_local_folder(
            self.cfg.dest_dir
        )

        self.busy = False
        self.progress_pct = 0.0
        self.progress_color = VOLT
        self._last_status_spec = ("status_ready", TEXT_SECONDARY, "#121C26", "#233444")
        self._last_progress_spec = ("progress_idle", {})
        self._last_log_spec = ("log_ready", {}, VOLT)
        self._last_log_ts = time.strftime("%H:%M:%S")
        self.events: "queue.Queue[tuple]" = queue.Queue()
        self.imgs: dict[str, ImageTk.PhotoImage] = {}

        # Window setup
        self.root.title("Squad FC27")
        self.root.geometry(f"{WIN_W}x{WIN_H}")
        self.root.resizable(False, False)
        self.root.configure(bg=BG_DARK)

        self.root.update_idletasks()
        sx = (self.root.winfo_screenwidth() - WIN_W) // 2
        sy = max(20, (self.root.winfo_screenheight() - WIN_H) // 2 - 20)
        self.root.geometry(f"{WIN_W}x{WIN_H}+{sx}+{sy}")

        self._load_window_icon()
        apply_dark_titlebar(self.root)

        self.canvas = tk.Canvas(
            self.root,
            width=WIN_W,
            height=WIN_H,
            bg=BG_DARK,
            highlightthickness=0,
            bd=0,
        )
        self.canvas.pack(fill="both", expand=True)

        self._init_static_assets()
        self._build_scene()
        self._apply_language()

        self.root.after(80, self._poll_events)
        if self.cfg.auto_check:
            self.root.after(280, self.start_check_update)

    def t(self, key: str, **kwargs) -> str:
        text = STRINGS.get(self.lang, STRINGS["fa"]).get(key, key)
        if kwargs:
            try:
                return text.format(**kwargs)
            except Exception:
                return text
        return text

    def _font_display(self, size: int, weight: str = "bold") -> tuple:
        return ("Segoe UI", max(8, size - 2), weight) if self.lang == "fa" else ("Bahnschrift", size, weight)

    def _load_window_icon(self) -> None:
        ico_path = resource_path(os.path.join("assets", "app_icon.ico"))
        png_path = resource_path(os.path.join("assets", "app_icon.png"))
        if os.path.isfile(ico_path):
            try:
                self.root.iconbitmap(default=ico_path)
            except Exception:
                pass
        if os.path.isfile(png_path):
            try:
                pil_icon = (
                    Image.open(png_path)
                    .convert("RGBA")
                    .resize((64, 64), Image.Resampling.LANCZOS)
                )
                self._icon_photo = ImageTk.PhotoImage(pil_icon)
                self.root.iconphoto(True, self._icon_photo)
            except Exception:
                pass

    def _init_static_assets(self) -> None:
        bg_pil = render_stadium_background(WIN_W, WIN_H_OFFLINE)
        self.imgs["bg"] = ImageTk.PhotoImage(bg_pil)

        icon_png = resource_path(os.path.join("assets", "app_icon.png"))
        self.imgs["header_icon"] = ImageTk.PhotoImage(make_rounded_icon_badge(icon_png, 44))

        self.imgs["card_server_idle"] = ImageTk.PhotoImage(
            make_rounded_card(362, 166, radius=14, accent_top=CYAN)
        )
        self.imgs["card_server_update"] = ImageTk.PhotoImage(
            make_rounded_card(362, 166, radius=14, border=CARD_BORDER_ACTIVE, accent_top=VOLT)
        )
        self.imgs["card_local"] = ImageTk.PhotoImage(
            make_rounded_card(362, 166, radius=14, accent_top=EMERALD)
        )
        self.imgs["card_action"] = ImageTk.PhotoImage(
            make_rounded_card(744, 146, radius=14)
        )
        self.imgs["card_options"] = ImageTk.PhotoImage(
            make_rounded_card(744, 108, radius=14)
        )
        self.imgs["card_log"] = ImageTk.PhotoImage(
            make_rounded_card(744, 42, radius=10, fill="#0B1117", border="#1B2A38")
        )
        self.imgs["card_offline_hint"] = ImageTk.PhotoImage(
            make_rounded_card(744, 54, radius=10, fill="#1E180B", border="#7A5618")
        )

        self.imgs["btn_primary"] = ImageTk.PhotoImage(
            make_chamfer_button(396, 48, VOLT, glow=True, cut=12)
        )
        self.imgs["btn_primary_hover"] = ImageTk.PhotoImage(
            make_chamfer_button(396, 48, VOLT_HOVER, glow=True, cut=12)
        )
        self.imgs["btn_primary_press"] = ImageTk.PhotoImage(
            make_chamfer_button(396, 48, VOLT_PRESS, glow=False, cut=12)
        )
        self.imgs["btn_primary_disabled"] = ImageTk.PhotoImage(
            make_chamfer_button(396, 48, "#1F3029", border="#2C443A", glow=False, cut=12)
        )

        self.imgs["btn_sec"] = ImageTk.PhotoImage(
            make_chamfer_button(134, 42, BTN_SEC_BG, border=BTN_SEC_BORDER, cut=9)
        )
        self.imgs["btn_sec_hover"] = ImageTk.PhotoImage(
            make_chamfer_button(134, 42, BTN_SEC_HOVER, border="#3A556E", cut=9)
        )
        self.imgs["btn_folder_sm"] = ImageTk.PhotoImage(
            make_chamfer_button(92, 30, BTN_SEC_BG, border=BTN_SEC_BORDER, cut=7)
        )
        self.imgs["btn_folder_sm_hover"] = ImageTk.PhotoImage(
            make_chamfer_button(92, 30, BTN_SEC_HOVER, border="#3A556E", cut=7)
        )
        self.imgs["btn_reset_sm"] = ImageTk.PhotoImage(
            make_chamfer_button(66, 30, BTN_SEC_BG, border=BTN_SEC_BORDER, cut=7)
        )
        self.imgs["btn_reset_sm_hover"] = ImageTk.PhotoImage(
            make_chamfer_button(66, 30, BTN_SEC_HOVER, border="#3A556E", cut=7)
        )

        # Social icons (Telegram & Instagram)
        self.imgs["tg_idle"] = ImageTk.PhotoImage(make_social_icon("telegram", 24, False))
        self.imgs["tg_hover"] = ImageTk.PhotoImage(make_social_icon("telegram", 24, True))
        self.imgs["ig_idle"] = ImageTk.PhotoImage(make_social_icon("instagram", 24, False))
        self.imgs["ig_hover"] = ImageTk.PhotoImage(make_social_icon("instagram", 24, True))

        self.imgs["lang_fa"] = ImageTk.PhotoImage(make_lang_switcher(78, 28, "fa"))
        self.imgs["lang_en"] = ImageTk.PhotoImage(make_lang_switcher(78, 28, "en"))

        self.imgs["toggle_on"] = ImageTk.PhotoImage(make_toggle(42, 22, True))
        self.imgs["toggle_off"] = ImageTk.PhotoImage(make_toggle(42, 22, False))

        self.imgs["progress"] = ImageTk.PhotoImage(make_progress_bar(696, 12, 0.0, VOLT))

    def _build_scene(self) -> None:
        c = self.canvas
        c.create_image(0, 0, anchor="nw", image=self.imgs["bg"])

        # ── Header ──────────────────────────────────────────────────────────
        c.create_image(28, 22, anchor="nw", image=self.imgs["header_icon"])
        squad_word_id = c.create_text(
            84, 33, anchor="w", text="SQUAD", fill=TEXT_PRIMARY, font=("Bahnschrift", 22, "bold")
        )
        sb = c.bbox(squad_word_id)
        c.create_text(
            (sb[2] + 9) if sb else 210,
            33,
            anchor="w",
            text="FC27",
            fill=VOLT,
            font=("Bahnschrift", 22, "bold"),
        )
        self.subtitle_id = c.create_text(
            85,
            58,
            anchor="w",
            text="",
            fill=TEXT_SECONDARY,
            font=("Segoe UI", 8, "bold"),
        )

        # Language switcher (FA | EN) — placed neatly on the top right
        self.lang_bg_id = c.create_image(
            WIN_W - 28, 44, anchor="e", image=self.imgs["lang_fa"]
        )
        self.lang_fa_txt_id = c.create_text(
            WIN_W - 28 - 58,
            44,
            anchor="center",
            text="FA",
            fill=VOLT_DARK_TEXT,
            font=("Bahnschrift", 9, "bold"),
        )
        self.lang_en_txt_id = c.create_text(
            WIN_W - 28 - 20,
            44,
            anchor="center",
            text="EN",
            fill=TEXT_SECONDARY,
            font=("Bahnschrift", 9, "bold"),
        )
        self._bind_button(
            (self.lang_bg_id, self.lang_fa_txt_id, self.lang_en_txt_id),
            self._toggle_language,
        )

        # Status pill (to the left of language switcher)
        self.status_pill_img_id = c.create_image(WIN_W - 118, 44, anchor="e")
        self.status_pill_text_id = c.create_text(
            WIN_W - 134,
            44,
            anchor="e",
            text="",
            fill=TEXT_SECONDARY,
            font=("Segoe UI", 8, "bold"),
        )

        # ── Card 1: EA Server (Left) ────────────────────────────────────────
        self.server_card_bg_id = c.create_image(
            28, 86, anchor="nw", image=self.imgs["card_server_idle"]
        )
        self.server_title_id = c.create_text(
            50, 110, anchor="w", text="", fill=CYAN, font=("Segoe UI", 8, "bold")
        )
        self.server_ver_id = c.create_text(
            368, 110, anchor="e", text="PC64", fill=TEXT_MUTED, font=("Segoe UI", 9, "bold")
        )
        self.server_date_id = c.create_text(
            50, 148, anchor="w", text="", fill=TEXT_PRIMARY, font=("Bahnschrift", 24, "bold")
        )
        self.server_file_id = c.create_text(
            50, 184, anchor="w", text="rosterupdate.xml", fill=TEXT_SECONDARY, font=("Consolas", 10)
        )
        c.create_line(50, 206, 368, 206, fill="#1C2A36", width=1)
        self.server_meta_id = c.create_text(
            50, 224, anchor="w", text="", fill=TEXT_MUTED, font=("Segoe UI", 9)
        )
        self.server_tag_id = c.create_text(
            368, 224, anchor="e", text="", fill=CYAN, font=("Segoe UI", 8, "bold")
        )

        # ── Card 2: Installed Locally (Right) ───────────────────────────────
        c.create_image(410, 86, anchor="nw", image=self.imgs["card_local"])
        self.local_title_id = c.create_text(
            432, 110, anchor="w", text="", fill=EMERALD, font=("Segoe UI", 8, "bold")
        )
        self.local_badge_id = c.create_text(
            750, 110, anchor="e", text="", fill=TEXT_MUTED, font=("Segoe UI", 9, "bold")
        )
        self.local_date_id = c.create_text(
            432, 148, anchor="w", text="—", fill=TEXT_PRIMARY, font=("Bahnschrift", 24, "bold")
        )
        self.local_file_id = c.create_text(
            432, 184, anchor="w", text="", fill=TEXT_SECONDARY, font=("Consolas", 10)
        )
        c.create_line(432, 206, 750, 206, fill="#1C2A36", width=1)
        self.local_meta_id = c.create_text(
            432, 224, anchor="w", text="", fill=TEXT_MUTED, font=("Segoe UI", 9)
        )
        self.local_custom_id = c.create_text(
            750, 224, anchor="e", text="", fill=TEXT_MUTED, font=("Segoe UI", 8, "bold")
        )

        # ── Card 3: Action & Progress Panel ─────────────────────────────────
        c.create_image(28, 268, anchor="nw", image=self.imgs["card_action"])

        self.primary_btn_img = c.create_image(
            52, 288, anchor="nw", image=self.imgs["btn_primary"]
        )
        self.primary_btn_txt = c.create_text(
            250,
            312,
            anchor="center",
            text="",
            fill=VOLT_DARK_TEXT,
            font=("Segoe UI", 11, "bold"),
        )
        self._bind_button(
            (self.primary_btn_img, self.primary_btn_txt),
            self._on_primary_click,
            lambda: self._set_primary_visual("hover"),
            lambda: self._set_primary_visual("idle"),
            lambda: self._set_primary_visual("press"),
        )

        self.chk_btn_img = c.create_image(464, 291, anchor="nw", image=self.imgs["btn_sec"])
        self.chk_btn_txt = c.create_text(
            531, 312, anchor="center", text="", fill=TEXT_PRIMARY, font=("Segoe UI", 9, "bold")
        )
        self._bind_button(
            (self.chk_btn_img, self.chk_btn_txt),
            self.start_check_update,
            lambda: c.itemconfig(self.chk_btn_img, image=self.imgs["btn_sec_hover"]),
            lambda: c.itemconfig(self.chk_btn_img, image=self.imgs["btn_sec"]),
        )

        self.open_btn_img = c.create_image(614, 291, anchor="nw", image=self.imgs["btn_sec"])
        self.open_btn_txt = c.create_text(
            681, 312, anchor="center", text="", fill=TEXT_PRIMARY, font=("Segoe UI", 9, "bold")
        )
        self._bind_button(
            (self.open_btn_img, self.open_btn_txt),
            self._open_settings_folder,
            lambda: c.itemconfig(self.open_btn_img, image=self.imgs["btn_sec_hover"]),
            lambda: c.itemconfig(self.open_btn_img, image=self.imgs["btn_sec"]),
        )

        self.progress_label_id = c.create_text(
            52, 356, anchor="w", text="", fill=TEXT_SECONDARY, font=("Segoe UI", 9)
        )
        self.progress_pct_id = c.create_text(
            748, 356, anchor="e", text="0%", fill=VOLT, font=("Bahnschrift", 11, "bold")
        )
        self.progress_bar_id = c.create_image(
            52, 376, anchor="nw", image=self.imgs["progress"]
        )

        # ── Card 4: Destination & Options ───────────────────────────────────
        c.create_image(28, 430, anchor="nw", image=self.imgs["card_options"])
        self.target_lbl_id = c.create_text(
            52, 452, anchor="w", text="", fill=TEXT_MUTED, font=("Segoe UI", 8, "bold")
        )
        self.dest_path_id = c.create_text(
            180,
            452,
            anchor="w",
            text=self._shorten_path(self.cfg.dest_dir, 54),
            fill=TEXT_PRIMARY,
            font=("Consolas", 9),
        )
        self.browse_btn_img = c.create_image(
            656, 437, anchor="nw", image=self.imgs["btn_folder_sm"]
        )
        self.browse_btn_txt = c.create_text(
            702, 452, anchor="center", text="", fill=TEXT_PRIMARY, font=("Segoe UI", 8, "bold")
        )
        self._bind_button(
            (self.browse_btn_img, self.browse_btn_txt),
            self._choose_folder,
            lambda: c.itemconfig(self.browse_btn_img, image=self.imgs["btn_folder_sm_hover"]),
            lambda: c.itemconfig(self.browse_btn_img, image=self.imgs["btn_folder_sm"]),
        )

        self.reset_btn_img = c.create_image(
            584, 437, anchor="nw", image=self.imgs["btn_reset_sm"]
        )
        self.reset_btn_txt = c.create_text(
            617, 452, anchor="center", text="", fill=TEXT_SECONDARY, font=("Segoe UI", 8, "bold")
        )
        self._bind_button(
            (self.reset_btn_img, self.reset_btn_txt),
            self._reset_folder,
            lambda: c.itemconfig(self.reset_btn_img, image=self.imgs["btn_reset_sm_hover"]),
            lambda: c.itemconfig(self.reset_btn_img, image=self.imgs["btn_reset_sm"]),
        )

        c.create_line(52, 476, 748, 476, fill="#1C2A36", width=1)

        self.t1_img = c.create_image(
            52,
            504,
            anchor="w",
            image=self.imgs["toggle_on"] if self.cfg.clean_old_ea_squads else self.imgs["toggle_off"],
        )
        self.t1_txt = c.create_text(
            106, 504, anchor="w", text="", fill=TEXT_SECONDARY, font=("Segoe UI", 9)
        )
        self._bind_button((self.t1_img, self.t1_txt), self._toggle_clean_old)

        self.t2_img = c.create_image(
            528,
            504,
            anchor="w",
            image=self.imgs["toggle_on"] if self.cfg.auto_check else self.imgs["toggle_off"],
        )
        self.t2_txt = c.create_text(
            582, 504, anchor="w", text="", fill=TEXT_SECONDARY, font=("Segoe UI", 9)
        )
        self._bind_button((self.t2_img, self.t2_txt), self._toggle_auto_check)

        # ── Bottom Activity Log Strip ───────────────────────────────────────
        c.create_image(28, 546, anchor="nw", image=self.imgs["card_log"])
        self.log_dot_id = c.create_oval(44, 563, 52, 571, fill=VOLT, outline="")
        self.log_ts_id = c.create_text(
            62, 567, anchor="w", text="", fill=TEXT_MUTED, font=("Consolas", 9)
        )
        self.log_text_id = c.create_text(
            148, 567, anchor="w", text="", fill=TEXT_SECONDARY, font=("Segoe UI", 9)
        )

        # ── Offline Fix Banner (shown ONLY when offline) ────────────────────
        self.offline_bg_id = c.create_image(
            28, 598, anchor="nw", image=self.imgs["card_offline_hint"], state="hidden"
        )
        self.offline_txt_id = c.create_text(
            WIN_W // 2,
            625,
            anchor="center",
            justify="center",
            text="",
            fill=AMBER,
            font=("Segoe UI", 9, "bold"),
            state="hidden",
        )
        # Dynamic multi-segment items for exact RTL order with Latin EA / DNS tokens
        self.offline_seg_ids: list[int] = []

        # ── Footer Credit & Social Links ────────────────────────────────────
        self.footer_handle_id = c.create_text(
            WIN_W // 2,
            606,
            anchor="center",
            text=squad_core.AUTHOR_HANDLE,
            fill=VOLT,
            font=("Bahnschrift", 10, "bold"),
        )
        self.footer_lbl_id = c.create_text(
            WIN_W // 2 - 58,
            606,
            anchor="e",
            text="",
            fill=TEXT_SECONDARY,
            font=("Segoe UI", 9, "bold"),
        )
        self.tg_btn_id = c.create_image(
            WIN_W // 2 + 64, 606, anchor="w", image=self.imgs["tg_idle"]
        )
        self.ig_btn_id = c.create_image(
            WIN_W // 2 + 96, 606, anchor="w", image=self.imgs["ig_idle"]
        )
        self._bind_button(
            (self.tg_btn_id,),
            self._open_telegram,
            lambda: c.itemconfig(self.tg_btn_id, image=self.imgs["tg_hover"]),
            lambda: c.itemconfig(self.tg_btn_id, image=self.imgs["tg_idle"]),
        )
        self._bind_button(
            (self.ig_btn_id,),
            self._open_instagram,
            lambda: c.itemconfig(self.ig_btn_id, image=self.imgs["ig_hover"]),
            lambda: c.itemconfig(self.ig_btn_id, image=self.imgs["ig_idle"]),
        )

    def _bind_button(
        self,
        items: tuple,
        on_click,
        on_enter=None,
        on_leave=None,
        on_press=None,
    ) -> None:
        c = self.canvas

        def _handle_release(event) -> None:
            # Verify release stayed within the combined button bounds
            bboxes = [c.bbox(i) for i in items if c.bbox(i)]
            if bboxes:
                x0 = min(b[0] for b in bboxes)
                y0 = min(b[1] for b in bboxes)
                x1 = max(b[2] for b in bboxes)
                y1 = max(b[3] for b in bboxes)
                if not (x0 <= event.x <= x1 and y0 <= event.y <= y1):
                    if on_leave:
                        on_leave()
                    return
            on_click()

        for item in items:
            if on_press:
                # Bind press and release separately (in Tkinter, <Button-1> aliases <ButtonPress-1>)
                c.tag_bind(item, "<ButtonPress-1>", lambda _e: on_press())
                c.tag_bind(item, "<ButtonRelease-1>", _handle_release)
            else:
                c.tag_bind(item, "<Button-1>", lambda _e: on_click())
            if on_enter:
                c.tag_bind(item, "<Enter>", lambda _e: (c.config(cursor="hand2"), on_enter()))
            else:
                c.tag_bind(item, "<Enter>", lambda _e: c.config(cursor="hand2"))
            if on_leave:
                c.tag_bind(item, "<Leave>", lambda _e: (c.config(cursor=""), on_leave()))
            else:
                c.tag_bind(item, "<Leave>", lambda _e: c.config(cursor=""))

    def _toggle_language(self) -> None:
        self.lang = "en" if self.lang == "fa" else "fa"
        self.cfg.language = self.lang
        squad_core.save_config(self.cfg)
        self._apply_language()
        self._log_key("log_lang", dot_color=VOLT)

    def _apply_language(self) -> None:
        c = self.canvas
        is_fa = self.lang == "fa"

        # Update switcher visual
        c.itemconfig(self.lang_bg_id, image=self.imgs["lang_fa" if is_fa else "lang_en"])
        c.itemconfig(self.lang_fa_txt_id, fill=VOLT_DARK_TEXT if is_fa else TEXT_SECONDARY)
        c.itemconfig(self.lang_en_txt_id, fill=VOLT_DARK_TEXT if not is_fa else TEXT_SECONDARY)

        # Subtitle
        c.itemconfig(
            self.subtitle_id,
            text=self.t("subtitle"),
            font=("Segoe UI", 9 if is_fa else 8, "bold"),
        )

        # Cards static labels
        c.itemconfig(self.server_title_id, text=self.t("server_title"))
        c.itemconfig(self.server_tag_id, text=self.t("server_tag"))
        c.itemconfig(self.local_title_id, text=self.t("local_title"))

        # Buttons & options
        c.itemconfig(self.chk_btn_txt, text=self.t("btn_check"))
        c.itemconfig(self.open_btn_txt, text=self.t("btn_open"))
        c.itemconfig(self.browse_btn_txt, text=self.t("btn_change"))
        c.itemconfig(self.reset_btn_txt, text=self.t("btn_reset"))
        c.itemconfig(
            self.primary_btn_txt,
            font=("Segoe UI", 11, "bold") if is_fa else ("Bahnschrift", 12, "bold"),
        )

        self._update_offline_banner()

        c.itemconfig(self.target_lbl_id, text=self.t("target_label"))
        tb = c.bbox(self.target_lbl_id)
        dest_x = (tb[2] + 16) if tb else 182
        c.coords(self.dest_path_id, dest_x, 452)
        c.itemconfig(self.dest_path_id, text=self._shorten_path(self.cfg.dest_dir, 50))

        c.itemconfig(self.t1_txt, text=self.t("opt_clean"))
        c.itemconfig(self.t2_txt, text=self.t("opt_auto"))

        # Re-render dynamic displays in active language (digits/ISO date uses crisp Bahnschrift)
        c.itemconfig(
            self.server_date_id,
            font=("Bahnschrift", 24, "bold")
            if (self.remote_info or not is_fa)
            else ("Segoe UI", 21, "bold"),
        )
        c.itemconfig(
            self.local_date_id,
            font=("Bahnschrift", 24, "bold")
            if (self.local_state.latest_ea or not is_fa)
            else ("Segoe UI", 21, "bold"),
        )

        # Log layout: put timestamp cleanly on right in FA mode so no Win32 bidi swap occurs
        if is_fa:
            c.coords(self.log_ts_id, WIN_W - 44, 567)
            c.itemconfig(self.log_ts_id, anchor="e")
            c.coords(self.log_text_id, 62, 567)
            c.itemconfig(self.log_text_id, anchor="w")
        else:
            c.coords(self.log_ts_id, 62, 567)
            c.itemconfig(self.log_ts_id, anchor="w")
            c.coords(self.log_text_id, 148, 567)
            c.itemconfig(self.log_text_id, anchor="w")

        if self.remote_info:
            self._apply_remote_info(self.remote_info)
        elif self.remote_offline:
            c.itemconfig(self.server_date_id, text=self.t("offline_big"))
            c.itemconfig(self.server_meta_id, text=self.t("archive_err"))
        else:
            c.itemconfig(self.server_date_id, text=self.t("checking_big"))
            c.itemconfig(self.server_meta_id, text=self.t("archive_size", size="—"))

        self._refresh_local_display()

        st_key, fg, bg, border = self._last_status_spec
        self._set_status_key(st_key, fg, bg, border)

        p_key, p_kw = self._last_progress_spec
        self._set_progress_key(p_key, self.progress_pct, self.progress_color, **p_kw)

        l_key, l_kw, l_dot = self._last_log_spec
        self._render_log(self.t(l_key, **l_kw), l_dot, self._last_log_ts)

    def _set_primary_visual(self, state: str) -> None:
        if self.busy:
            self.canvas.itemconfig(self.primary_btn_img, image=self.imgs["btn_primary_disabled"])
            self.canvas.itemconfig(self.primary_btn_txt, fill=TEXT_MUTED)
            return
        img_map = {
            "idle": "btn_primary",
            "hover": "btn_primary_hover",
            "press": "btn_primary_press",
        }
        self.canvas.itemconfig(
            self.primary_btn_img, image=self.imgs[img_map.get(state, "btn_primary")]
        )
        self.canvas.itemconfig(self.primary_btn_txt, fill=VOLT_DARK_TEXT)

    def _set_status_key(self, key: str, fg: str, bg: str, border: str) -> None:
        self._last_status_spec = (key, fg, bg, border)
        label = self.t(key)
        self.canvas.itemconfig(self.status_pill_text_id, text=label, fill=fg)
        tb = self.canvas.bbox(self.status_pill_text_id)
        text_w = (tb[2] - tb[0]) if tb else len(label) * 7
        pill_w = max(92, text_w + 42)
        self.imgs["pill"] = ImageTk.PhotoImage(make_pill(pill_w, 28, bg, border, fg))
        self.canvas.itemconfig(self.status_pill_img_id, image=self.imgs["pill"])

    def _set_progress_key(
        self, key: str, pct: float, color: str = VOLT, **kwargs
    ) -> None:
        self._last_progress_spec = (key, kwargs)
        fmt_kw = dict(kwargs)
        if "done_bytes" in fmt_kw:
            fmt_kw["done"] = squad_core.format_bytes(fmt_kw["done_bytes"], self.lang)
        if "total_bytes" in fmt_kw:
            fmt_kw["total"] = squad_core.format_bytes(fmt_kw["total_bytes"], self.lang)
        self._set_progress_raw(pct, self.t(key, **fmt_kw), color)

    def _set_progress_raw(self, pct: float, label: str, color: str = VOLT) -> None:
        self.progress_pct = max(0.0, min(100.0, pct))
        self.progress_color = color
        self.imgs["progress"] = ImageTk.PhotoImage(
            make_progress_bar(696, 12, self.progress_pct, color)
        )
        self.canvas.itemconfig(self.progress_bar_id, image=self.imgs["progress"])
        self.canvas.itemconfig(self.progress_label_id, text=label)
        self.canvas.itemconfig(
            self.progress_pct_id, text=f"{int(round(self.progress_pct))}%", fill=color
        )

    def _log_key(self, key: str, dot_color: str = VOLT, **kwargs) -> None:
        self._last_log_spec = (key, kwargs, dot_color)
        self._last_log_ts = time.strftime("%H:%M:%S")
        self._render_log(self.t(key, **kwargs), dot_color, self._last_log_ts)

    def _render_log(self, msg: str, dot_color: str, ts: str) -> None:
        short = msg if len(msg) <= 78 else msg[:75] + "..."
        self.canvas.itemconfig(self.log_ts_id, text=f"[{ts}]")
        self.canvas.itemconfig(self.log_text_id, text=short)
        self.canvas.itemconfig(self.log_dot_id, fill=dot_color)

    @staticmethod
    def _shorten_path(p: str, max_len: int = 54) -> str:
        if len(p) <= max_len:
            return p
        return p[:20] + "..." + p[-(max_len - 23) :]

    def _refresh_local_display(self) -> None:
        self.local_state = squad_core.scan_local_folder(self.cfg.dest_dir)
        latest = self.local_state.latest_ea
        if latest:
            self.canvas.itemconfig(
                self.local_date_id,
                text=squad_core.format_date_human(latest.date_str, self.lang),
                font=("Bahnschrift", 24, "bold"),
            )
            self.canvas.itemconfig(self.local_file_id, text=latest.filename, fill=TEXT_PRIMARY)
            extra = (
                f"  {self.t('extra_ea', n=len(self.local_state.ea_files))}"
                if len(self.local_state.ea_files) > 1
                else ""
            )
            self.canvas.itemconfig(
                self.local_meta_id,
                text=self.t("local_size", size=squad_core.format_bytes(latest.size_bytes, self.lang))
                + extra,
            )
        else:
            self.canvas.itemconfig(
                self.local_date_id,
                text=self.t("local_not_found"),
                font=self._font_display(24, "bold"),
            )
            self.canvas.itemconfig(
                self.local_file_id, text=self.t("local_no_file"), fill=TEXT_SECONDARY
            )
            self.canvas.itemconfig(
                self.local_meta_id,
                text=self.t("local_folder_missing")
                if not self.local_state.exists
                else self.t("local_ready"),
            )

        if self.local_state.custom_count > 0:
            self.canvas.itemconfig(
                self.local_custom_id,
                text=self.t("custom_saves", n=self.local_state.custom_count),
                fill=AMBER,
            )
        else:
            self.canvas.itemconfig(self.local_custom_id, text=self.t("clean"), fill=TEXT_MUTED)

        self._update_comparison_state()

    def _update_comparison_state(self) -> None:
        if self.busy:
            return
        if not self.remote_info:
            self.canvas.itemconfig(self.local_badge_id, text=self.t("local_badge_idle"), fill=TEXT_MUTED)
            self.canvas.itemconfig(self.primary_btn_txt, text=self.t("btn_dl_idle"))
            return

        local = self.local_state.latest_ea
        if local and local.filename == self.remote_info.squad_filename:
            self.canvas.itemconfig(self.server_card_bg_id, image=self.imgs["card_server_idle"])
            self.canvas.itemconfig(
                self.local_badge_id, text=self.t("local_badge_matched"), fill=EMERALD
            )
            self.canvas.itemconfig(self.primary_btn_txt, text=self.t("btn_dl_redl"))
            self._set_status_key("status_uptodate", EMERALD, "#0D2418", "#1E5939")
        else:
            self.canvas.itemconfig(
                self.server_card_bg_id, image=self.imgs["card_server_update"]
            )
            self.canvas.itemconfig(
                self.local_badge_id,
                text=self.t("local_badge_outdated") if local else self.t("local_badge_missing"),
                fill=AMBER,
            )
            self.canvas.itemconfig(self.primary_btn_txt, text=self.t("btn_dl_update"))
            self._set_status_key("status_update", VOLT, "#0C2515", "#247341")

    def _set_busy(self, busy: bool) -> None:
        self.busy = busy
        self._set_primary_visual("idle")

    def _toggle_clean_old(self) -> None:
        if self.busy:
            return
        self.cfg.clean_old_ea_squads = not self.cfg.clean_old_ea_squads
        self.canvas.itemconfig(
            self.t1_img,
            image=self.imgs["toggle_on"] if self.cfg.clean_old_ea_squads else self.imgs["toggle_off"],
        )
        squad_core.save_config(self.cfg)
        self._log_key("log_clean_on" if self.cfg.clean_old_ea_squads else "log_clean_off")

    def _toggle_auto_check(self) -> None:
        if self.busy:
            return
        self.cfg.auto_check = not self.cfg.auto_check
        self.canvas.itemconfig(
            self.t2_img,
            image=self.imgs["toggle_on"] if self.cfg.auto_check else self.imgs["toggle_off"],
        )
        squad_core.save_config(self.cfg)
        self._log_key("log_auto_on" if self.cfg.auto_check else "log_auto_off")

    def _choose_folder(self) -> None:
        if self.busy:
            return
        initial = self.cfg.dest_dir if os.path.isdir(self.cfg.dest_dir) else os.path.expanduser("~")
        chosen = filedialog.askdirectory(
            parent=self.root,
            initialdir=initial,
            title=self.t("dialog_pick_folder"),
        )
        if chosen:
            chosen = os.path.normpath(chosen)
            self.cfg.dest_dir = chosen
            squad_core.save_config(self.cfg)
            self.canvas.itemconfig(self.dest_path_id, text=self._shorten_path(chosen, 50))
            self._refresh_local_display()
            self._log_key("log_folder_updated")

    def _reset_folder(self) -> None:
        if self.busy:
            return
        default_dir = squad_core.get_default_settings_dir()
        self.cfg.dest_dir = default_dir
        squad_core.save_config(self.cfg)
        self.canvas.itemconfig(self.dest_path_id, text=self._shorten_path(default_dir, 50))
        self._refresh_local_display()
        self._log_key("log_folder_reset")

    def _open_telegram(self) -> None:
        try:
            webbrowser.open(squad_core.TELEGRAM_URL)
            self._log_key("log_opened_tg", dot_color="#2AABEE")
        except Exception:
            pass

    def _open_instagram(self) -> None:
        try:
            webbrowser.open(squad_core.INSTAGRAM_URL)
            self._log_key("log_opened_ig", dot_color="#E1306C")
        except Exception:
            pass

    def _open_settings_folder(self) -> None:
        target = self.cfg.dest_dir
        if not os.path.isdir(target):
            try:
                os.makedirs(target, exist_ok=True)
            except OSError as e:
                messagebox.showerror(
                    self.t("dialog_err_title"),
                    self.t("dialog_folder_err", path=target, err=e),
                )
                return
        try:
            subprocess.Popen(["explorer.exe", os.path.normpath(target)])
            self._log_key("log_opened_folder")
        except Exception as e:
            self._log_key("log_open_err", dot_color=RED, err=e)

    def _on_primary_click(self) -> None:
        if self.busy:
            return
        self.start_download_install()

    def start_check_update(self) -> None:
        if self.busy:
            return
        self.remote_offline = False
        self._set_busy(True)
        self._set_status_key("status_checking", CYAN, "#0D2030", "#1E4D6B")
        self._set_progress_key("progress_check", 15.0, CYAN)
        self._log_key("log_checking", dot_color=CYAN)

        def worker():
            try:
                info = squad_core.fetch_pc64_info()
                self.events.put(("check_ok", info))
            except Exception as e:
                self.events.put(("check_err", str(e)))

        threading.Thread(target=worker, daemon=True).start()

    def start_download_install(self) -> None:
        if self.busy:
            return
        self._set_busy(True)
        self._set_status_key("status_installing", CYAN, "#0D2030", "#1E4D6B")
        self._set_progress_key("progress_connecting", 2.0, VOLT)
        self._log_key("log_start_install", dot_color=CYAN)

        existing_info = self.remote_info
        dest_dir = self.cfg.dest_dir
        clean_old = self.cfg.clean_old_ea_squads

        def worker():
            try:
                info = existing_info or squad_core.fetch_pc64_info()
                self.events.put(("info_update", info))

                def progress(pct: float, code: str, kw: dict) -> None:
                    self.events.put(("progress", pct, code, kw))

                final_path, written, removed = squad_core.download_and_install(
                    info=info,
                    dest_dir=dest_dir,
                    clean_old_ea=clean_old,
                    progress_cb=progress,
                )
                self.events.put(("install_ok", info, final_path, written, removed))
            except Exception as e:
                self.events.put(("install_err", str(e)))

        threading.Thread(target=worker, daemon=True).start()

    def _clear_offline_segments(self) -> None:
        for item_id in self.offline_seg_ids:
            self.canvas.delete(item_id)
        self.offline_seg_ids.clear()

    def _draw_rtl_line(self, y: int, segments: list[tuple[str, str]], color: str = AMBER) -> None:
        """Render mixed Persian + Latin segments strictly right-to-left (immune to Tk LTR bidi bugs)."""
        c = self.canvas
        items = []
        widths = []
        for text, kind in segments:
            font = ("Bahnschrift", 9, "bold") if kind == "en" else ("Segoe UI", 9, "bold")
            tid = c.create_text(0, y, anchor="w", text=text, fill=color, font=font)
            bb = c.bbox(tid)
            w = (bb[2] - bb[0]) if bb else len(text) * 6
            items.append(tid)
            widths.append(w)
            self.offline_seg_ids.append(tid)
        gap = 5
        total_w = sum(widths) + gap * (len(widths) - 1)
        cursor_right = (WIN_W + total_w) // 2
        for tid, w in zip(items, widths):
            cursor_right -= w
            c.coords(tid, cursor_right, y)
            cursor_right -= gap

    def _update_offline_banner(self) -> None:
        c = self.canvas
        is_fa = self.lang == "fa"
        show = bool(self.remote_offline)
        state = "normal" if show else "hidden"
        target_h = WIN_H_OFFLINE if show else WIN_H
        footer_y = 670 if show else 606

        # Smoothly resize window height only when needed
        cur_geo = self.root.geometry()
        if f"{WIN_W}x{target_h}" not in cur_geo:
            self.root.geometry(f"{WIN_W}x{target_h}")
            c.config(width=WIN_W, height=target_h)

        c.itemconfig(self.offline_bg_id, state=state)
        self._clear_offline_segments()
        if show and is_fa:
            c.itemconfig(self.offline_txt_id, state="hidden", text="")
            self._draw_rtl_line(
                615,
                [
                    ("فیکس آفلاین: سرورهای", "fa"),
                    ("EA", "en"),
                    ("برای ما ایرانی‌ها فیلتر است", "fa"),
                ],
                color=AMBER,
            )
            self._draw_rtl_line(
                636,
                [
                    ("پس مطمئن شوید که", "fa"),
                    ("DNS", "en"),
                    ("یا فیلترشکن شما روشن است و مجدد روی بررسی بزنید", "fa"),
                ],
                color="#FDE68A",
            )
        elif show:
            c.itemconfig(self.offline_txt_id, state="normal", text=self.t("offline_hint"))
        else:
            c.itemconfig(self.offline_txt_id, state="hidden", text="")

        # Position footer credit cleanly centered at footer_y
        c.itemconfig(self.footer_lbl_id, text=self.t("made_by"))
        c.itemconfig(self.footer_handle_id, text=squad_core.AUTHOR_HANDLE)
        lb = c.bbox(self.footer_lbl_id)
        hb = c.bbox(self.footer_handle_id)
        lbl_w = (lb[2] - lb[0]) if lb else 52
        hdl_w = (hb[2] - hb[0]) if hb else 104
        social_w = 24 + 8 + 24
        if is_fa:
            total_w = social_w + 14 + hdl_w + 7 + lbl_w
            start_x = (WIN_W - total_w) // 2
            c.coords(self.ig_btn_id, start_x, footer_y)
            c.itemconfig(self.ig_btn_id, anchor="w")
            c.coords(self.tg_btn_id, start_x + 32, footer_y)
            c.itemconfig(self.tg_btn_id, anchor="w")
            c.coords(self.footer_handle_id, start_x + social_w + 14, footer_y)
            c.itemconfig(self.footer_handle_id, anchor="w")
            c.coords(self.footer_lbl_id, start_x + social_w + 14 + hdl_w + 7, footer_y)
            c.itemconfig(self.footer_lbl_id, anchor="w")
        else:
            total_w = lbl_w + 7 + hdl_w + 14 + social_w
            start_x = (WIN_W - total_w) // 2
            c.coords(self.footer_lbl_id, start_x, footer_y)
            c.itemconfig(self.footer_lbl_id, anchor="w")
            c.coords(self.footer_handle_id, start_x + lbl_w + 7, footer_y)
            c.itemconfig(self.footer_handle_id, anchor="w")
            c.coords(self.tg_btn_id, start_x + lbl_w + 7 + hdl_w + 14, footer_y)
            c.itemconfig(self.tg_btn_id, anchor="w")
            c.coords(self.ig_btn_id, start_x + lbl_w + 7 + hdl_w + 14 + 32, footer_y)
            c.itemconfig(self.ig_btn_id, anchor="w")

    def _apply_remote_info(self, info: squad_core.RemoteSquadInfo) -> None:
        self.remote_info = info
        self.remote_offline = False
        self._update_offline_banner()
        self.canvas.itemconfig(
            self.server_date_id,
            text=squad_core.format_date_human(info.date_str, self.lang),
            font=("Bahnschrift", 24, "bold"),
        )
        self.canvas.itemconfig(
            self.server_ver_id, text=self.t("build_badge", ver=info.version), fill=CYAN
        )
        self.canvas.itemconfig(self.server_file_id, text=info.squad_filename, fill=TEXT_PRIMARY)
        size_txt = squad_core.format_bytes(info.archive_size, self.lang)
        self.canvas.itemconfig(self.server_meta_id, text=self.t("archive_size", size=size_txt))

    def _poll_events(self) -> None:
        try:
            while True:
                ev = self.events.get_nowait()
                kind = ev[0]
                if kind == "check_ok":
                    info = ev[1]
                    self._apply_remote_info(info)
                    self._set_busy(False)
                    self._refresh_local_display()
                    is_same = (
                        self.local_state.latest_ea
                        and self.local_state.latest_ea.filename == info.squad_filename
                    )
                    if is_same:
                        self._set_progress_key("progress_uptodate", 100.0, EMERALD)
                        self._log_key("log_uptodate", dot_color=EMERALD, ver=info.version)
                    else:
                        self._set_progress_key("progress_new_ready", 0.0, VOLT)
                        self._log_key("log_new", dot_color=VOLT, ver=info.version)
                elif kind == "check_err":
                    err = ev[1]
                    self.remote_offline = True
                    self._update_offline_banner()
                    self._set_busy(False)
                    self.canvas.itemconfig(self.server_date_id, text=self.t("offline_big"))
                    self.canvas.itemconfig(self.server_meta_id, text=self.t("archive_err"))
                    self._set_status_key("status_error", RED, "#2A1116", "#662834")
                    self._set_progress_key("progress_check_err", 0.0, RED)
                    self._log_key("log_check_err", dot_color=RED, err=err)
                elif kind == "info_update":
                    self._apply_remote_info(ev[1])
                elif kind == "progress":
                    _, pct, code, kw = ev
                    self._set_progress_key(f"progress_{code}", pct, VOLT, **kw)
                elif kind == "install_ok":
                    _, info, final_path, written, removed = ev
                    self._apply_remote_info(info)
                    self._set_busy(False)
                    self._refresh_local_display()
                    self._set_progress_key(
                        "progress_installed",
                        100.0,
                        EMERALD,
                        size=squad_core.format_bytes(written, self.lang),
                    )
                    if removed:
                        self._log_key("log_installed_removed", dot_color=EMERALD, n=len(removed))
                    else:
                        self._log_key("log_installed", dot_color=EMERALD)
                    self._set_status_key("status_installed", EMERALD, "#0D2418", "#1E5939")
                elif kind == "install_err":
                    err = ev[1]
                    self._set_busy(False)
                    self._set_status_key("status_error", RED, "#2A1116", "#662834")
                    self._set_progress_key("progress_install_err", 0.0, RED)
                    self._log_key("log_install_err", dot_color=RED, err=err)
                    messagebox.showerror(
                        self.t("dialog_err_title"),
                        self.t("dialog_err_body", err=err),
                    )
        except queue.Empty:
            pass
        self.root.after(60, self._poll_events)


_SINGLE_INSTANCE_MUTEX = None
MUTEX_NAME = "Local\\SquadFC27_SingleInstance_Mutex_v1"
ERROR_ALREADY_EXISTS = 183


def acquire_single_instance() -> bool:
    """Ensure only one instance runs on Windows; focus existing window if already open."""
    global _SINGLE_INSTANCE_MUTEX
    if sys.platform != "win32":
        return True
    try:
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
        user32 = ctypes.windll.user32
        kernel32.CreateMutexW.restype = ctypes.c_void_p
        kernel32.CreateMutexW.argtypes = [ctypes.c_void_p, ctypes.c_bool, ctypes.c_wchar_p]
        handle = kernel32.CreateMutexW(None, False, MUTEX_NAME)
        last_err = ctypes.get_last_error()
        if not handle:
            return True
        if last_err == ERROR_ALREADY_EXISTS:
            hwnd = user32.FindWindowW(None, "Squad FC27")
            if hwnd:
                if user32.IsIconic(hwnd):
                    user32.ShowWindow(hwnd, 9)  # SW_RESTORE
                user32.SetForegroundWindow(hwnd)
            kernel32.CloseHandle(ctypes.c_void_p(handle))
            return False
        _SINGLE_INSTANCE_MUTEX = handle
        return True
    except Exception:
        return True


def main() -> None:
    enable_windows_polish()
    if not acquire_single_instance():
        return
    root = tk.Tk()
    SquadFC27App(root)
    root.mainloop()


if __name__ == "__main__":
    main()
