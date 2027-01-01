"""The AdminOS look (v1.2): NetGate shown like an AdminOS desktop - top bar, window, dock - with the colours,
fonts and shapes of the AdminOS server's theme kit (AdminOS 0.15.2, its docs/THEME-KIT.md).

The kit lives on the AdminOS server, so changing the theme in AdminOS changes NetGate too. NetGate keeps a copy
of every kit it used (in app_settings), serves it itself at /aos/kit.css and /aos/fonts/…, and checks for a newer
one every few minutes in the background. If AdminOS can't be reached, the saved copy is used; with no copy at all,
NetGate shows its own look as before.

Setting `adminos_look` (Settings → Themes → AdminOS Look):
    {"on": bool, "url": "http://192.168.33.81:8443", "theme": "glass", "mode": "light|dark|auto",
     "accent": "blue", "personal": true}
Inside an AdminOS window (web app with "Share each person's AdminOS look" on) the first address carries
adminos_theme / adminos_mode / adminos_accent / adminos_frame=1; they are kept in the login session.
"""
import base64
import re
import threading
import time
from urllib.parse import urlparse

import httpx

from .db import SessionLocal, get_setting, set_setting

KEY = "adminos_look"
CACHE = "adminos_look.kits"           # {"glass.dark.blue": {"css": "...", "at": 1735700000}}
FONT_KEY = "adminos_look.font."      # + file name -> base64
FONTS = ("Inter-Regular.woff", "Inter-SemiBold.woff", "Inter-Bold.woff")
DEFAULT = {"on": False, "url": "http://192.168.33.81:8443", "theme": "glass", "mode": "light", "accent": "blue",
           "personal": True}
NAME = re.compile(r"^[a-z0-9][a-z0-9-]{0,29}$")
MODES = ("light", "dark", "auto")
FRESH = 300          # seconds a kit counts as new; older ones are used and checked again in the background
RETRY = 60           # after a failed try, wait this long before asking AdminOS again
MAX_KITS = 24
MAX_CSS = 200_000
MARK = "AdminOS theme kit"

_lock = threading.Lock()
_busy: set = set()
_failed: dict = {}    # combo -> time of last failure
_mem: dict = {}       # combo -> (css, at): saves reading the database for every page


def settings(s) -> dict:
    return {**DEFAULT, **(get_setting(s, KEY, {}) or {})}


def clean_url(url: str) -> str:
    """http(s)://host[:port] of the AdminOS server, or "" when it isn't one."""
    url = (url or "").strip().rstrip("/")
    if url and "://" not in url:
        url = "http://" + url
    try:
        p = urlparse(url)
        p.port   # a port that isn't a number raises here
    except ValueError:
        return ""
    if p.scheme not in ("http", "https") or not p.hostname or p.path not in ("", "/") or p.query or p.username:
        return ""
    if not re.match(r"^[A-Za-z0-9.-]{1,253}$", p.hostname or "") or "[" in p.netloc:
        return ""
    return f"{p.scheme}://{p.netloc}"


def combo(theme: str, mode: str, accent: str) -> str:
    return f"{theme}.{mode}.{accent}"


def _client(url: str) -> httpx.Client:
    # AdminOS's https uses its own certificate authority; the kit is colours only, so plain http is the default
    # (port 8443 answers both). With an https address the certificate isn't checked for the same reason.
    return httpx.Client(timeout=4, verify=False, trust_env=False, follow_redirects=False)


def themes(url: str) -> dict:
    """The AdminOS server's theme list: {"kit": 1, "themes": [...], "adminos": "0.15.2"}. Raises ValueError."""
    url = clean_url(url)
    if not url:
        raise ValueError("That is not an AdminOS address (for example http://192.168.33.81:8443).")
    try:
        with _client(url) as c:
            r = c.get(f"{url}/theme/list.json")
        data = r.json() if r.status_code == 200 else None
    except (httpx.HTTPError, ValueError):
        data = None
    if not isinstance(data, dict) or not isinstance(data.get("themes"), list):
        raise ValueError("AdminOS didn't answer. Check the address, and that AdminOS is 0.15.2 or newer (adminos update).")
    out = []
    for t in data["themes"]:
        if isinstance(t, dict) and NAME.match(str(t.get("id") or "")):
            accents = [{"id": a["id"], "name": str(a.get("name") or a["id"])[:30], "color": str(a.get("color") or "")[:30]}
                       for a in (t.get("accents") or []) if isinstance(a, dict) and NAME.match(str(a.get("id") or ""))]
            out.append({"id": t["id"], "name": str(t.get("name") or t["id"])[:40],
                        "description": str(t.get("description") or "")[:120], "accents": accents,
                        "default_accent": t.get("defaultAccent") if NAME.match(str(t.get("defaultAccent") or "")) else ""})
    return {"kit": data.get("kit"), "themes": out, "adminos": str(data.get("adminos") or "")[:20]}


def _fetch_kit(url: str, theme: str, mode: str, accent: str) -> str:
    with _client(url) as c:
        r = c.get(f"{url}/theme/kit.css", params={"theme": theme, "mode": mode, "accent": accent})
    css = r.text if r.status_code == 200 else ""
    if MARK not in css[:300] or len(css) > MAX_CSS:
        raise ValueError("not a theme kit")
    return css


def _fetch_fonts(url: str) -> None:
    with SessionLocal() as s:
        missing = [f for f in FONTS if not get_setting(s, FONT_KEY + f)]
    if not missing:
        return
    with _client(url) as c:
        got = {}
        for f in missing:
            r = c.get(f"{url}/theme/fonts/{f}")
            if r.status_code == 200 and r.content[:4] == b"wOFF" and len(r.content) < 1_000_000:
                got[f] = base64.b64encode(r.content).decode()
    if got:
        with SessionLocal() as s:
            for f, b in got.items():
                set_setting(s, FONT_KEY + f, b)
            s.commit()


def refresh(url: str, theme: str, mode: str, accent: str) -> bool:
    """Get one kit from AdminOS and save it. True when it worked."""
    key = combo(theme, mode, accent)
    try:
        css = _fetch_kit(url, theme, mode, accent)
    except (httpx.HTTPError, ValueError):
        _failed[key] = time.time()
        return False
    now = int(time.time())
    with SessionLocal() as s:
        kits = get_setting(s, CACHE, {}) or {}
        kits[key] = {"css": css, "at": now}
        if len(kits) > MAX_KITS:   # keep the newest
            kits = dict(sorted(kits.items(), key=lambda kv: kv[1].get("at", 0))[-MAX_KITS:])
        set_setting(s, CACHE, kits)
        s.commit()
    _mem[key] = (css, now)
    _failed.pop(key, None)
    try:
        _fetch_fonts(url)
    except httpx.HTTPError:
        pass
    return True


def _background(url, theme, mode, accent):
    key = combo(theme, mode, accent)
    with _lock:
        if key in _busy:
            return
        _busy.add(key)

    def run():
        try:
            refresh(url, theme, mode, accent)
        finally:
            _busy.discard(key)
    threading.Thread(target=run, daemon=True, name=f"aos-{key}").start()


def kit_css(theme: str, mode: str, accent: str, url: str) -> str | None:
    """The saved kit for this theme/mode/accent; fetched now when there is none, refreshed in the background when
    it's older than a few minutes. None when AdminOS was never reached for it."""
    key = combo(theme, mode, accent)
    hit = _mem.get(key)
    if hit is None:
        with SessionLocal() as s:
            saved = (get_setting(s, CACHE, {}) or {}).get(key)
        if saved and saved.get("css"):
            hit = (saved["css"], saved.get("at", 0))
            _mem[key] = hit
    if hit is not None:
        if time.time() - hit[1] > FRESH and time.time() - _failed.get(key, 0) > RETRY:
            _background(url, theme, mode, accent)
        return hit[0]
    if time.time() - _failed.get(key, 0) < RETRY:
        return None
    return _mem[key][0] if refresh(url, theme, mode, accent) else None


def font(name: str) -> bytes | None:
    if name not in FONTS:
        return None
    with SessionLocal() as s:
        b = get_setting(s, FONT_KEY + name)
    return base64.b64decode(b) if b else None


def forget() -> None:
    """Drop the saved kits (after the address or theme changed)."""
    _mem.clear()
    _failed.clear()
    with SessionLocal() as s:
        set_setting(s, CACHE, {})
        s.commit()


def from_address(request) -> None:
    """Keep the look AdminOS sent in the first address (web app with "Share each person's AdminOS look")."""
    q = request.query_params
    if "adminos_theme" not in q:
        return
    theme, accent = q.get("adminos_theme", ""), q.get("adminos_accent", "")
    mode = q.get("adminos_mode", "")
    if NAME.match(theme) and NAME.match(accent) and mode in ("light", "dark"):
        request.session["aos"] = {"theme": theme, "mode": mode, "accent": accent, "frame": q.get("adminos_frame") == "1"}


def look_for(request, user=None) -> dict | None:
    """What base.html needs to draw the AdminOS look, or None for NetGate's own look."""
    with SessionLocal() as s:
        cfg = settings(s)
    if not cfg["on"]:
        return None
    url = clean_url(cfg["url"])
    if not url:
        return None
    sent = {}
    try:
        sent = request.session.get("aos") or {}
    except (AssertionError, AttributeError):
        pass
    theme = sent.get("theme") or cfg["theme"]
    accent = sent.get("accent") or cfg["accent"]
    mode = sent.get("mode") or cfg["mode"]
    if not sent and cfg.get("personal", True) and user is not None:
        mine = ((getattr(user, "prefs", None) or {}).get("aos_mode") or "")
        if mine in MODES:
            mode = mine
    if not (NAME.match(theme) and NAME.match(accent)) or mode not in MODES:
        return None
    modes = ["light", "dark"] if mode == "auto" else [mode]
    kits = {}
    for m in modes:
        if kit_css(theme, m, accent, url) is None:
            return None
        kits[m] = f"/aos/kit.css?k={combo(theme, m, accent)}&v={int(_mem[combo(theme, m, accent)][1])}"
    return {"theme": theme, "mode": mode, "accent": accent, "kits": kits, "frame": bool(sent.get("frame"))}
