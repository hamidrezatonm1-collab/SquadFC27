<div align="center">
  <img src="assets/app_icon.png" width="110" alt="Squad FC27 Icon" />
  <h1>Squad FC27</h1>
  <p><strong>دانلود و آنپک مستقیم فایل اسکواد از سرور رسمی EA با یک کلیک برای EA SPORTS FC 27 (نسخه PC)</strong></p>
  <p>Directly downloads &amp; unpacks the official EA SPORTS FC 27 PC squad file and installs it with one click.</p>
  <p>
    <img src="https://img.shields.io/badge/Version-1.0.0-39FF7A?style=flat-square&labelColor=0E161E" alt="Version" />
    <img src="https://img.shields.io/badge/Platform-Windows%20PC-38BDF8?style=flat-square&labelColor=0E161E" alt="Platform" />
    <img src="https://img.shields.io/badge/Language-فارسی%20%7C%20English-2EE580?style=flat-square&labelColor=0E161E" alt="Languages" />
    <img src="https://img.shields.io/badge/License-MIT-8EA4B8?style=flat-square&labelColor=0E161E" alt="License" />
  </p>
</div>

---

## Screenshots | تصاویر برنامه

| فارسی (پیش‌فرض) | English |
| :---: | :---: |
| ![Squad FC27 Persian UI](docs/preview_fa.png) | ![Squad FC27 English UI](docs/preview_en.png) |

---

## معرفی و ویژگی‌ها

این برنامه **فایل اسکواد را مستقیم از سرور رسمی EA دانلود و آنپک می‌کند** و با یک کلیک می‌توانید آن را به بازی خود اضافه کنید.

- **تشخیص خودکار تاریخ و نسخه:** با هر آپدیت، تاریخ و نسخه جدید خودکار شناسایی می‌شود.
- **نصب راحت با یک کلیک:** مستقیم در پوشه `settings` بازی قرار می‌گیرد (بدون فایل یا پوشه اضافه).
- **حفظ سیوهای شخصی:** فایل‌های سیو و اسکوادهای شخصی شما دست‌نخورده می‌مانند.
- **دوزبانه (فارسی و انگلیسی):** همراه با رابط کاربری اختصاصی و آیکون FC 27.
- **تشخیص خودکار مسیر کاربر:** نیازی به تنظیم دستی نیست، و در صورت نیاز دکمه تغییر مسیر و بازگشت به حالت خودکار هم دارد.
- **راهنمای آفلاین هوشمند:** اگر اینترنت یا DNS مشکل داشته باشد، راهنمای رفع آن فقط در حالت آفلاین نمایش داده می‌شود.

## Features (English)

This app **downloads and unpacks the official PC squad file directly from EA's servers**, so you can add it to your game with a single click.

- **Automatic date & version detection:** Whenever EA releases an update, the new date and version are detected automatically.
- **Easy one-click install:** Installs directly into your FC 27 `settings` folder with no extra clutter.
- **Safe for personal saves:** Your custom saves and edited squads are never touched.
- **Bilingual UI (Persian & English):** Sleek FC 27-inspired dark UI with instant `FA | EN` switching.
- **Auto path detection:** Automatically detects your Windows folder, with `CHANGE` & `AUTO` buttons.
- **Smart offline hint:** Shows a clear DNS/VPN reminder only when EA servers are unreachable.

---

## دانلود و نصب | Download & Install

1. فایل **`Squad-FC27-Setup-v1.0.0.exe`** را از بخش **[Releases](https://github.com/hamidrezatonm1-collab/SquadFC27/releases/tag/v1.0.0)** دانلود کنید.
2. نصاب را اجرا کنید (بدون نیاز به دسترسی Administrator) و روی **شروع نصب برنامه** بزنید.
3. میانبر برنامه خودکار روی دسکتاپ و منوی استارت ساخته می‌شود.

> هر زمان خواستید می‌توانید از **Windows Settings → Apps → Installed apps → Squad FC27** برنامه را حذف کنید بدون اینکه سیوهای بازی آسیب ببینند.

> **نکته آفلاین:** اگر برنامه وضعیت آفلاین نشان داد، مطمئن شوید DNS یا فیلترشکن شما روشن است و مجدد روی **بررسی** بزنید.

---

## اجرا از سورس | Run from Source

```powershell
git clone https://github.com/hamidrezatonm1-collab/SquadFC27.git
cd SquadFC27
pip install -r requirements.txt
python app.py
```

## ساخت و نصب از سورس | Build & Install

```powershell
# Build main app: dist\Squad FC27\Squad FC27.exe
powershell -ExecutionPolicy Bypass -File .\scripts\build.ps1

# Build standalone Setup installer: release\Squad-FC27-Setup-v1.0.0.exe
powershell -ExecutionPolicy Bypass -File .\scripts\build_installer.ps1

# Or install directly to %LOCALAPPDATA%\Programs\Squad FC27
powershell -ExecutionPolicy Bypass -File .\scripts\install.ps1
```

---

## Author & Social | سازنده

ساخت **Hamidrezatonm**
- Telegram: [@Hamidrezatonm](https://t.me/Hamidrezatonm)
- Instagram: [@Hamidrezatonm](https://www.instagram.com/Hamidrezatonm/)

## Credits & Disclaimer

- Squad download endpoint and T3DB/FBCHUNKS save format based on the open-source **FIFASquadFileDownloader** project and community research by **Aranaktu**.
- **Squad FC27** is an unofficial fan-made utility and is **not** affiliated with, endorsed by, or sponsored by Electronic Arts Inc.
