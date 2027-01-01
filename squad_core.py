import json
import os
import re
import ssl
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from datetime import datetime
from typing import Callable, Optional

APP_NAME = "Squad FC27"
APP_VERSION = "1.0.0"
AUTHOR_HANDLE = "Hamidrezatonm"
TELEGRAM_URL = "https://t.me/Hamidrezatonm"
INSTAGRAM_URL = "https://www.instagram.com/Hamidrezatonm/"
CONTENT_URL = (
    "https://eafc27.content.easports.com/fc/fltOnlineAssets/"
    "27A3C9F1-6B2E-4D7A-8C1F-2E9B5A4D6C7E/2027/"
)
ROSTERUPDATE_URL = f"{CONTENT_URL}fc/fclive/genxtitle/rosterupdate.xml"

# Binary signatures (preserved from original FIFASquadFileDownloader)
T3DB = b"\x44\x42\x00\x08"
FBCHUNKS = b"\x46\x42\x43\x48\x55\x4E\x4B\x53\x01\x00"
BNRY = (
    b"\x42\x4E\x52\x59\x00\x00\x00\x02\x4C\x54\x4C\x45\x01\x01\x03\x00"
    b"\x00\x00\x63\x64\x73\x01\x00\x00\x00\x00\x01\x03\x00\x00\x00\x63\x64\x73"
)

EA_SQUAD_PATTERN = re.compile(r"^Squads(\d{8})000000$")
USER_AGENT = "SquadFC27/1.0 (Windows NT 10.0; Win64; x64)"
REQUEST_TIMEOUT = 25


def get_default_settings_dir() -> str:
    local_app_data = os.environ.get("LOCALAPPDATA")
    if not local_app_data:
        local_app_data = os.path.join(os.path.expanduser("~"), "AppData", "Local")
    return os.path.join(local_app_data, "EA SPORTS FC 27", "settings")


def get_config_path() -> str:
    local_app_data = os.environ.get("LOCALAPPDATA")
    if not local_app_data:
        local_app_data = os.path.join(os.path.expanduser("~"), "AppData", "Local")
    return os.path.join(local_app_data, APP_NAME, "config.json")


@dataclass
class AppConfig:
    dest_dir: str
    clean_old_ea_squads: bool = False
    auto_check: bool = True
    language: str = "fa"


def load_config() -> AppConfig:
    default_dir = get_default_settings_dir()
    cfg_path = get_config_path()
    try:
        with open(cfg_path, "r", encoding="utf-8-sig") as f:
            raw = json.load(f)
        dest_dir = str(raw.get("dest_dir") or default_dir).strip()
        lang = str(raw.get("language") or "fa").lower()
        if lang not in ("fa", "en"):
            lang = "fa"
        return AppConfig(
            dest_dir=dest_dir,
            clean_old_ea_squads=bool(raw.get("clean_old_ea_squads", False)),
            auto_check=bool(raw.get("auto_check", True)),
            language=lang,
        )
    except Exception:
        return AppConfig(
            dest_dir=default_dir,
            clean_old_ea_squads=False,
            auto_check=True,
            language="fa",
        )


def save_config(cfg: AppConfig) -> None:
    cfg_path = get_config_path()
    os.makedirs(os.path.dirname(cfg_path), exist_ok=True)
    with open(cfg_path, "w", encoding="utf-8") as f:
        json.dump(
            {
                "dest_dir": cfg.dest_dir,
                "clean_old_ea_squads": cfg.clean_old_ea_squads,
                "auto_check": cfg.auto_check,
                "language": cfg.language,
            },
            f,
            indent=2,
        )


@dataclass
class RemoteSquadInfo:
    platform: str
    version: str
    date_str: str
    bin_filename: str
    squad_filename: str
    download_url: str
    archive_size: Optional[int] = None


@dataclass
class LocalSquadFile:
    filename: str
    full_path: str
    date_str: str
    size_bytes: int
    modified_ts: float
    is_ea_official: bool


@dataclass
class LocalFolderState:
    dest_dir: str
    exists: bool
    latest_ea: Optional[LocalSquadFile]
    ea_files: list
    custom_count: int


def format_date_human(yyyymmdd: str, lang: str = "en") -> str:
    if len(yyyymmdd) == 8 and yyyymmdd.isdigit():
        try:
            dt = datetime.strptime(yyyymmdd, "%Y%m%d")
            if lang == "fa":
                return f"{dt.year}/{dt.month:02d}/{dt.day:02d}"
            return dt.strftime("%d %b %Y").upper()
        except ValueError:
            pass
    return yyyymmdd or ("نامشخص" if lang == "fa" else "UNKNOWN")


def format_bytes(num_bytes: Optional[int], lang: str = "en") -> str:
    if num_bytes is None or num_bytes < 0:
        return "—"
    if num_bytes < 1024:
        return f"{num_bytes} بایت" if lang == "fa" else f"{num_bytes} B"
    kb = num_bytes / 1024.0
    if kb < 1024:
        return f"{kb:.1f} کیلوبایت" if lang == "fa" else f"{kb:.1f} KB"
    mb = kb / 1024.0
    return f"{mb:.2f} مگابایت" if lang == "fa" else f"{mb:.2f} MB"


def _make_ssl_context(verified: bool = True) -> ssl.SSLContext:
    if not verified:
        return ssl._create_unverified_context()
    try:
        import certifi

        return ssl.create_default_context(cafile=certifi.where())
    except Exception:
        return ssl.create_default_context()


def _open_url(url: str, method: str = "GET"):
    req = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Cache-Control": "no-cache"},
        method=method,
    )
    try:
        return urllib.request.urlopen(
            req, timeout=REQUEST_TIMEOUT, context=_make_ssl_context(verified=True)
        )
    except urllib.error.URLError as e:
        if isinstance(e.reason, ssl.SSLError):
            return urllib.request.urlopen(
                req, timeout=REQUEST_TIMEOUT, context=_make_ssl_context(verified=False)
            )
        raise
    except ssl.SSLError:
        return urllib.request.urlopen(
            req, timeout=REQUEST_TIMEOUT, context=_make_ssl_context(verified=False)
        )


def parse_rosterupdate_xml(xml_bytes: bytes) -> RemoteSquadInfo:
    root = ET.fromstring(xml_bytes)
    squadinfoset = root[0]
    pc64_node = None
    for child in squadinfoset:
        if child.attrib.get("platform", "").lower() == "pc64":
            pc64_node = child
            break

    if pc64_node is None:
        raise ValueError("PC64 platform entry was not found in rosterupdate.xml.")

    tags = {}
    for node in pc64_node.iter():
        if node.tag in ("dbMajor", "dbMajorLoc"):
            tags[node.tag] = (node.text or "").strip()

    version = tags.get("dbMajor", "")
    loc = tags.get("dbMajorLoc", "")
    if not version or not loc:
        raise ValueError("Missing dbMajor or dbMajorLoc for PC64 in rosterupdate.xml.")

    bin_filename = os.path.basename(loc)
    date_match = re.search(r"(\d{8})", bin_filename)
    if date_match:
        fdate = date_match.group(1)
    else:
        parts = bin_filename.split("_")
        fdate = parts[1] if len(parts) > 1 else version

    return RemoteSquadInfo(
        platform="pc64",
        version=version,
        date_str=fdate,
        bin_filename=bin_filename,
        squad_filename=f"Squads{fdate}000000",
        download_url=f"{CONTENT_URL}{loc}",
    )


def fetch_pc64_info() -> RemoteSquadInfo:
    with _open_url(ROSTERUPDATE_URL, method="GET") as resp:
        xml_bytes = resp.read()

    info = parse_rosterupdate_xml(xml_bytes)

    # Best-effort HEAD request for compressed file size
    try:
        with _open_url(info.download_url, method="HEAD") as head_resp:
            cl = head_resp.headers.get("Content-Length")
            if cl and cl.isdigit():
                info.archive_size = int(cl)
    except Exception:
        pass

    return info


def scan_local_folder(dest_dir: str) -> LocalFolderState:
    if not dest_dir or not os.path.isdir(dest_dir):
        return LocalFolderState(
            dest_dir=dest_dir,
            exists=False,
            latest_ea=None,
            ea_files=[],
            custom_count=0,
        )

    ea_files = []
    custom_count = 0

    try:
        entries = os.scandir(dest_dir)
    except OSError:
        return LocalFolderState(
            dest_dir=dest_dir,
            exists=False,
            latest_ea=None,
            ea_files=[],
            custom_count=0,
        )

    with entries:
        for entry in entries:
            if not entry.is_file():
                continue
            name = entry.name
            if name.endswith(".tmp"):
                continue
            m = EA_SQUAD_PATTERN.match(name)
            if m:
                try:
                    st = entry.stat()
                    ea_files.append(
                        LocalSquadFile(
                            filename=name,
                            full_path=entry.path,
                            date_str=m.group(1),
                            size_bytes=st.st_size,
                            modified_ts=st.st_mtime,
                            is_ea_official=True,
                        )
                    )
                except OSError:
                    continue
            elif name.startswith("Squads"):
                custom_count += 1

    ea_files.sort(key=lambda item: (item.date_str, item.modified_ts), reverse=True)
    return LocalFolderState(
        dest_dir=dest_dir,
        exists=True,
        latest_ea=ea_files[0] if ea_files else None,
        ea_files=ea_files,
        custom_count=custom_count,
    )


def unpack_bytes(data: bytes) -> tuple[bytes, int]:
    """Unpack EA RefPack-compressed squad database bytes into T3DB format."""
    SHORT_COPY = 0x80
    MEDIUM_COPY = 0x40
    LONG_COPY = 0x20

    if len(data) < 10:
        raise ValueError("Downloaded squad archive is too small or corrupted.")

    size = int.from_bytes(data[2:5], "big")
    outbuf = bytearray(size)
    outbuf[: len(T3DB)] = T3DB

    ipos = 10
    opos = len(T3DB)
    in_len, out_len = len(data), len(outbuf)
    last_control = 0

    while ipos < in_len and opos < out_len:
        control = data[ipos]
        last_control = control
        ipos += 1

        if not (control & SHORT_COPY):
            if ipos >= in_len:
                raise ValueError("Unexpected end of compressed squad archive.")
            b1 = data[ipos]
            ipos += 1
            lit = control & 3
            if lit:
                outbuf[opos : opos + lit] = data[ipos : ipos + lit]
                ipos += lit
                opos += lit
            length = ((control >> 2) & 7) + 3
            offset = b1 + ((control & 0x60) << 3) + 1
            src = opos - offset
            if src < 0:
                raise ValueError("Corrupted back-reference in squad archive.")
            for _ in range(length):
                outbuf[opos] = outbuf[src]
                opos += 1
                src += 1

        elif not (control & MEDIUM_COPY):
            if ipos + 2 > in_len:
                raise ValueError("Unexpected end of compressed squad archive.")
            b2, b3 = data[ipos : ipos + 2]
            ipos += 2
            lit = b2 >> 6
            if lit:
                outbuf[opos : opos + lit] = data[ipos : ipos + lit]
                ipos += lit
                opos += lit
            length = (control & 0x3F) + 4
            offset = ((b2 & 0x3F) << 8 | b3) + 1
            src = opos - offset
            if src < 0:
                raise ValueError("Corrupted back-reference in squad archive.")
            for _ in range(length):
                outbuf[opos] = outbuf[src]
                opos += 1
                src += 1

        elif not (control & LONG_COPY):
            if ipos + 3 > in_len:
                raise ValueError("Unexpected end of compressed squad archive.")
            b2, b3, b4 = data[ipos : ipos + 3]
            ipos += 3
            lit = control & 3
            if lit:
                outbuf[opos : opos + lit] = data[ipos : ipos + lit]
                ipos += lit
                opos += lit
            length = b4 + ((control & 0x0C) << 6) + 5
            offset = (((control & 0x10) << 12) | (b2 << 8) | b3) + 1
            src = opos - offset
            if src < 0:
                raise ValueError("Corrupted back-reference in squad archive.")
            for _ in range(length):
                outbuf[opos] = outbuf[src]
                opos += 1
                src += 1

        else:
            lit = (control & 0x1F) * 4 + 4
            if lit > 0x70:
                break
            outbuf[opos : opos + lit] = data[ipos : ipos + lit]
            ipos += lit
            opos += lit

    trailing = last_control & 3
    if trailing and opos < out_len:
        end_pos = min(opos + trailing, out_len)
        outbuf[opos:end_pos] = data[ipos : ipos + (end_pos - opos)]

    return bytes(outbuf), size


def build_squads_bytes(buf: bytes, filename: str) -> bytes:
    """Wrap unpacked T3DB bytes into the PC64 EA SPORTS FC 27 Squads save format."""
    db_size = len(buf)
    save_type = b"SaveType_Squads\x00"
    author_sign = b"Aranaktu"

    prefix_header_size = 1126
    main_header_size = 48
    bnry_size = 45985
    file_size = main_header_size + 4 + db_size + bnry_size

    prefix_header = bytearray(prefix_header_size)
    pos = 0
    prefix_header[pos : pos + len(FBCHUNKS)] = FBCHUNKS
    pos += len(FBCHUNKS)

    main_header_offset = prefix_header_size - pos - 8
    prefix_header[pos : pos + 4] = main_header_offset.to_bytes(4, "little")
    pos += 4

    prefix_header[pos : pos + 4] = file_size.to_bytes(4, "little")
    pos += 4

    ingame_name = f"EA_{filename}".encode("ascii", errors="ignore")[:40]
    prefix_header[pos : pos + len(ingame_name)] = ingame_name
    pos += len(ingame_name)

    pos += 7  # sign_size for Squads
    prefix_header[pos : pos + len(author_sign)] = author_sign

    main_header = bytearray(main_header_size)
    main_header[: len(save_type)] = save_type
    main_header[len(save_type) : len(save_type) + 4] = (0).to_bytes(4, "little")

    data_size = db_size + bnry_size
    remaining_bnry = bnry_size - len(BNRY)

    return (
        bytes(prefix_header)
        + bytes(main_header)
        + data_size.to_bytes(4, "little")
        + buf
        + BNRY
        + (b"\x00" * remaining_bnry)
    )


def download_and_install(
    info: RemoteSquadInfo,
    dest_dir: str,
    clean_old_ea: bool = False,
    progress_cb: Optional[Callable[..., None]] = None,
) -> tuple[str, int, list[str]]:
    """
    Download PC64 squad archive into memory, unpack, and write atomically into dest_dir.
    Returns (final_path, written_bytes, removed_old_filenames).
    """

    def report(pct: float, code: str, **kwargs) -> None:
        if progress_cb:
            progress_cb(max(0.0, min(100.0, pct)), code, kwargs)

    os.makedirs(dest_dir, exist_ok=True)
    report(5.0, "connecting", filename=info.bin_filename)

    chunks = []
    downloaded = 0
    total = info.archive_size or 0

    with _open_url(info.download_url, method="GET") as resp:
        cl = resp.headers.get("Content-Length")
        if cl and cl.isdigit():
            total = int(cl)

        while True:
            chunk = resp.read(65536)
            if not chunk:
                break
            chunks.append(chunk)
            downloaded += len(chunk)
            if total > 0:
                pct = 8.0 + (downloaded / total) * 68.0
                report(
                    pct,
                    "downloading_total",
                    done_bytes=downloaded,
                    total_bytes=total,
                    done=format_bytes(downloaded),
                    total=format_bytes(total),
                )
            else:
                report(
                    45.0,
                    "downloading",
                    done_bytes=downloaded,
                    done=format_bytes(downloaded),
                )

    archive_bytes = b"".join(chunks)
    if not archive_bytes:
        raise ValueError("Server returned an empty squad archive.")

    report(79.0, "unpacking")
    db_bytes, _ = unpack_bytes(archive_bytes)

    report(88.0, "building", filename=info.squad_filename)
    final_bytes = build_squads_bytes(db_bytes, info.squad_filename)

    final_path = os.path.join(dest_dir, info.squad_filename)
    tmp_path = final_path + ".tmp"

    report(93.0, "installing")
    try:
        with open(tmp_path, "wb") as f:
            f.write(final_bytes)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, final_path)
    finally:
        if os.path.exists(tmp_path):
            try:
                os.remove(tmp_path)
            except OSError:
                pass

    removed = []
    if clean_old_ea:
        report(97.0, "cleaning")
        for name in os.listdir(dest_dir):
            if name == info.squad_filename:
                continue
            if EA_SQUAD_PATTERN.match(name):
                old_path = os.path.join(dest_dir, name)
                if os.path.isfile(old_path):
                    try:
                        os.remove(old_path)
                        removed.append(name)
                    except OSError:
                        pass

    report(
        100.0,
        "installed",
        filename=info.squad_filename,
        size=format_bytes(len(final_bytes)),
    )
    return final_path, len(final_bytes), removed
