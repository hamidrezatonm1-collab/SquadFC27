<div align="center">
  <img src="assets/app_icon.png" width="110" alt="Squad FC27 Icon" />
  <h1>Squad FC27</h1>
  <p><strong>One-click PC64 official squad updater for EA SPORTS FC 27</strong></p>
  <p>دانلودر و نصب‌کننده مستقیم آخرین فایل اسکواد رسمی PC64 برای بازی EA SPORTS FC 27</p>
  <p>
    <img src="https://img.shields.io/badge/Version-1.0.0-39FF7A?style=flat-square&labelColor=0E161E" alt="Version" />
    <img src="https://img.shields.io/badge/Platform-Windows%2010%20%7C%2011-38BDF8?style=flat-square&labelColor=0E161E" alt="Platform" />
    <img src="https://img.shields.io/badge/Language-فارسی%20%7C%20English-2EE580?style=flat-square&labelColor=0E161E" alt="Languages" />
    <img src="https://img.shields.io/badge/License-MIT-8EA4B8?style=flat-square&labelColor=0E161E" alt="License" />
  </p>
</div>

---

## Screenshots | تصاویر برنامه

| فارسی (Default) | English |
| :---: | :---: |
| ![Squad FC27 Persian UI](docs/preview_fa.png) | ![Squad FC27 English UI](docs/preview_en.png) |

---

## Features | امکانات

**English**
- **PC64 Squads Only:** Reads `rosterupdate.xml` directly from EA servers and fetches only the official PC64 squad file — skipping consoles, FUT squads, and extra archives.
- **Auto Version & Date Detection:** Automatically picks up new EA builds (e.g. `Squads20261215000000`) whenever EA updates rosters.
- **Direct Atomic Install:** Unpacks the RefPack-compressed T3DB database in memory and writes directly into `%LOCALAPPDATA%\EA SPORTS FC 27\settings` with no clutter folders left behind.
- **Bilingual UI (Persian / English):** Instant `FA | EN` switcher in the top header with saved preference.
- **Custom Save Protection:** Optional cleanup toggle only deletes old official EA files matching `SquadsYYYYMMDD000000` (OFF by default) and never touches your personal saves.
- **Native Windows App:** Standalone PyInstaller build with dark titlebar, custom `.ico` icon, Start Menu & Desktop shortcuts, and clean uninstall support.

**فارسی**
- **فقط فایل اسکواد PC64:** مستقیم از سرور رسمی EA آخرین فایل اسکواد پی‌سی را دانلود و آنپک می‌کند و هیچ فایل اضافه‌ای (`result`، `.bin` یا `rosterupdate.xml`) باقی نمی‌گذارد.
- **تشخیص خودکار تاریخ و نسخه:** با هر آپدیت EA، شماره نسخه و نام فایل جدید خودکار شناسایی می‌شود.
- **نصب مستقیم و امن:** فایل نهایی مستقیم در مسیر `%LOCALAPPDATA%\EA SPORTS FC 27\settings` ذخیره می‌شود (با نوشتن اتمی برای جلوگیری از خراب شدن فایل).
- **دوزبانه (فارسی و انگلیسی):** زبان پیش‌فرض فارسی است و با کلید `FA | EN` بالا سمت راست در لحظه بین فارسی و انگلیسی جابه‌جا می‌شود.
- **حفظ سیوهای شخصی:** گزینه پاکسازی فایل‌های قدیمی به‌صورت پیش‌فرض خاموش است و در صورت فعال‌سازی هم فقط فایل‌های رسمی `SquadsYYYYMMDD000000` را حذف می‌کند.
- **برنامه مستقل ویندوز:** همراه با آیکون اختصاصی، میانبر دسکتاپ و منوی استارت و قابلیت حذف تمیز از Windows Installed Apps.

---

## Download & Install | دانلود و نصب

1. Download **`Squad-FC27-Setup-v1.0.0.exe`** from the **[Releases](../../releases)** page.
2. Run the installer (no administrator rights required) and click **نصب / INSTALL**.
3. Desktop and Start Menu shortcuts will be created automatically.

> You can uninstall anytime from **Windows Settings → Apps → Installed apps → Squad FC27** without affecting your FC 27 squad or save files.

> **Offline note (Iran):** If the app shows **Offline**, make sure your DNS or VPN is enabled, then click **بررسی / CHECK** again.

---

## Run from Source | اجرا از سورس

Requires **Python 3.10+** on Windows.

```powershell
git clone https://github.com/<your-username>/SquadFC27.git
cd SquadFC27
pip install -r requirements.txt
python app.py
```

## Build & Install (Windows) | ساخت و نصب فایل `.exe` و نصاب

```powershell
# Build main app: dist\Squad FC27\Squad FC27.exe
powershell -ExecutionPolicy Bypass -File .\scripts\build.ps1

# Build standalone Setup installer: release\Squad-FC27-Setup-v1.0.0.exe
powershell -ExecutionPolicy Bypass -File .\scripts\build_installer.ps1

# Or install directly to %LOCALAPPDATA%\Programs\Squad FC27
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1
```

> **Note:** On Windows, you can uninstall the app anytime from **Settings → Apps → Installed apps → Squad FC27** without affecting your FC 27 squad or save files.

---

## Project Structure | ساختار پروژه

```text
SquadFC27/
├── app.py                     # Custom FC 27-themed Tkinter + Pillow desktop UI (FA/EN)
├── squad_core.py              # EA rosterupdate.xml parser, RefPack unpacker & atomic installer
├── installer.py               # Standalone FC 27-themed Setup installer (FA/EN)
├── assets/
│   ├── app_icon.png           # App icon (512x512 rounded PNG)
│   └── app_icon.ico           # Multi-resolution Windows icon (16..256 px)
├── docs/
│   ├── preview_fa.png         # Persian UI screenshot
│   └── preview_en.png         # English UI screenshot
├── scripts/
│   ├── build.ps1              # PyInstaller app build script
│   ├── build_installer.ps1    # Standalone Setup EXE builder (outputs release\)
│   └── install.ps1            # Direct local Windows installer
├── Squad FC27.spec            # PyInstaller spec file
├── version_info.txt           # Main EXE version metadata (1.0.0)
├── installer_version_info.txt # Setup EXE version metadata (1.0.0)
├── requirements.txt           # Python dependencies
├── LICENSE                    # MIT License
└── README.md
```

---

## Author & Social | سازنده

Created by **Hamidrezatonm**
- Telegram: [@Hamidrezatonm](https://t.me/Hamidrezatonm)
- Instagram: [@Hamidrezatonm](https://www.instagram.com/Hamidrezatonm/)

## Credits & Disclaimer

- Squad download endpoint and T3DB/FBCHUNKS save format based on the open-source **FIFASquadFileDownloader** project and community research by **Aranaktu**.
- **Squad FC27** is an unofficial fan-made utility and is **not** affiliated with, endorsed by, or sponsored by Electronic Arts Inc.
