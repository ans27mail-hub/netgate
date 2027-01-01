"""Backups of the whole database. The `backup` container (postgres:16 tools) makes them; this module reads its
settings and results, which both sides keep in app_settings:
  backups          {"enabled", "time" "HH:MM", "keep_days"}   (set on Settings → Backups)
  backups.request  {"at": ...}                                (Back Up Now; the container picks it up within a minute)
  backups.status   {"last_ok_at", "last_file", "last_size", "last_error", "last_try_at"}  (written by the container)
Files: <BACKUP_DIR>/netgate-YYYYMMDD-HHMM.dump (pg_dump custom format). Restore with `netgate restore` on the server."""
import os
from datetime import datetime, timedelta

from .db import get_setting, set_setting

BACKUP_DIR = os.environ.get("BACKUP_DIR", "/backups")
DEFAULTS = {"enabled": True, "time": "02:30", "keep_days": 14}


def settings(s) -> dict:
    return {**DEFAULTS, **(get_setting(s, "backups", {}) or {})}


def status(s) -> dict:
    return get_setting(s, "backups.status", {}) or {}


def request_now(s):
    set_setting(s, "backups.request", {"at": datetime.utcnow().isoformat(timespec="seconds")})


def pending(s) -> bool:
    req = get_setting(s, "backups.request", {}) or {}
    st = status(s)
    return bool(req.get("at") and (not st.get("last_try_at") or st["last_try_at"] < req["at"]))


def files() -> list[dict]:
    """Backup files, newest first."""
    out = []
    try:
        names = os.listdir(BACKUP_DIR)
    except OSError:
        return out
    for n in names:
        if n.startswith("netgate-") and n.endswith(".dump"):
            p = os.path.join(BACKUP_DIR, n)
            try:
                st = os.stat(p)
            except OSError:
                continue
            out.append({"name": n, "size": st.st_size, "at": datetime.utcfromtimestamp(st.st_mtime)})
    return sorted(out, key=lambda f: f["name"], reverse=True)


def folder_ok() -> bool:
    return os.path.isdir(BACKUP_DIR)


def can_upload() -> bool:
    """Uploading needs a backup folder NetGate may write to (without Docker, v1.1). With Docker the website sees
    the folder read-only, so the Upload button is not shown there."""
    return os.path.isdir(BACKUP_DIR) and os.access(BACKUP_DIR, os.W_OK)


MAX_UPLOAD = 20 * 1024 ** 3  # 20 GB


async def save_upload(upload) -> str:
    """Saves an uploaded backup file (pg_dump custom format, starts with PGDMP) as netgate-uploaded-….dump.
    Returns the new file name. Raises ValueError with a plain-English message."""
    if not can_upload():
        raise ValueError("The backup folder can't be written here.")
    name = f"netgate-uploaded-{datetime.now().strftime('%Y%m%d-%H%M%S')}.dump"
    part = os.path.join(BACKUP_DIR, name + ".part")
    size = 0
    first = b""
    try:
        with open(part, "wb") as out:
            while True:
                chunk = await upload.read(1024 * 1024)
                if not chunk:
                    break
                if not first:
                    first = chunk[:5]
                    if first != b"PGDMP":
                        raise ValueError("That is not a NetGate backup file (it should be a .dump file made by NetGate).")
                size += len(chunk)
                if size > MAX_UPLOAD:
                    raise ValueError("The file is too big.")
                out.write(chunk)
        if size == 0:
            raise ValueError("The file is empty.")
        os.replace(part, os.path.join(BACKUP_DIR, name))
    except Exception:
        if os.path.exists(part):
            os.remove(part)
        raise
    return name


def safe_path(name: str) -> str | None:
    if not (name.startswith("netgate-") and name.endswith(".dump")) or "/" in name or ".." in name:
        return None
    p = os.path.join(BACKUP_DIR, name)
    return p if os.path.isfile(p) else None


def last_ok(s) -> datetime | None:
    v = status(s).get("last_ok_at")
    try:
        return datetime.fromisoformat(v) if v else None
    except ValueError:
        return None


def warning(s) -> str:
    """Plain-English warning for the Dashboard, or ''."""
    cfg = settings(s)
    if not cfg.get("enabled"):
        return "Automatic backups are switched off"
    ok = last_ok(s)
    if not ok:
        return "No backup has been made yet"
    if datetime.utcnow() - ok > timedelta(days=2):
        return f"The last backup is {(datetime.utcnow() - ok).days} days old"
    return ""


def size_text(n: int) -> str:
    for unit in ("bytes", "KB", "MB", "GB"):
        if n < 1024 or unit == "GB":
            return f"{n:.0f} {unit}" if unit == "bytes" else f"{n:.1f} {unit}"
        n /= 1024
    return f"{n} bytes"
