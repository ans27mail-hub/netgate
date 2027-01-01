"""The AdminOS look (v1.2): the kit NetGate saved from the AdminOS server, and its settings (Settings → Themes →
AdminOS Look; each person's light/dark in Settings → Display → My Look). See app/adminos_look.py."""
from fastapi import APIRouter, Request
from fastapi.responses import Response

from .. import adminos_look as AOS
from ..auth import can
from ..db import SessionLocal, get_setting, set_setting
from .common import current_user, flash, go, require

router = APIRouter()


@router.get("/aos/kit.css")
def kit(k: str = ""):
    """The saved kit (no sign-in: the login page uses it too; it's colours and shapes only)."""
    parts = k.split(".")
    if len(parts) != 3 or not all(AOS.NAME.match(p) for p in parts[::2]) or parts[1] not in ("light", "dark"):
        return Response(status_code=404)
    hit = AOS._mem.get(k)
    css = hit[0] if hit else None
    if css is None:
        with SessionLocal() as s:
            saved = (get_setting(s, AOS.CACHE, {}) or {}).get(k) or {}
        css = saved.get("css")
    if not css:
        return Response(status_code=404)
    return Response(css, media_type="text/css", headers={"Cache-Control": "public, max-age=86400",
                                                         "X-Content-Type-Options": "nosniff"})


@router.get("/aos/fonts/{name}")
def kit_font(name: str):
    data = AOS.font(name)
    if data is None:
        return Response(status_code=404)
    return Response(data, media_type="font/woff", headers={"Cache-Control": "public, max-age=604800"})


@router.post("/settings/themes/adminos")
async def save(request: Request):
    form = await request.form()
    with SessionLocal() as s:
        user = current_user(s, request)
        require(user, "display_all")
        old = AOS.settings(s)
        url = AOS.clean_url(str(form.get("url") or ""))
        theme = str(form.get("theme") or old["theme"])
        accent = str(form.get("accent") or old["accent"])
        mode = str(form.get("mode") or old["mode"])
        new = {"on": form.get("on") == "on", "url": url or old["url"],
               "theme": theme if AOS.NAME.match(theme) else old["theme"],
               "accent": accent if AOS.NAME.match(accent) else old["accent"],
               "mode": mode if mode in AOS.MODES else "light",
               "personal": form.get("personal") == "on"}
        if form.get("url") and not url:
            flash(request, "That is not an AdminOS address. Use for example http://192.168.33.81:8443", True)
            return go("/settings/themes#adminos")
    if new["on"]:
        # Check before switching on, so nobody gets a broken page.
        try:
            info = AOS.themes(new["url"])
        except ValueError as err:
            flash(request, str(err) + " The AdminOS look stays off.", True)
            new["on"] = False
            info = None
        if info:
            t = next((t for t in info["themes"] if t["id"] == new["theme"]), None) or (info["themes"] or [None])[0]
            if t is None:
                flash(request, "AdminOS sent no themes. The AdminOS look stays off.", True)
                new["on"] = False
            else:
                new["theme"] = t["id"]
                if new["accent"] not in [a["id"] for a in t["accents"]]:
                    new["accent"] = t["default_accent"] or (t["accents"][0]["id"] if t["accents"] else "blue")
                AOS.forget()
                modes = ["light", "dark"] if new["mode"] == "auto" else [new["mode"]]
                if not all(AOS.refresh(new["url"], new["theme"], m, new["accent"]) for m in modes):
                    flash(request, "AdminOS answered but didn't send its look. The AdminOS look stays off.", True)
                    new["on"] = False
    with SessionLocal() as s:
        set_setting(s, AOS.KEY, new)
        s.commit()
    if new["on"]:
        flash(request, "NetGate now uses the AdminOS look.")
    elif not request.session.get("flash"):
        flash(request, "The AdminOS look is off; NetGate uses its own themes.")
    return go("/settings/themes#adminos")


@router.post("/settings/display/aos-mode")
async def my_mode(request: Request):
    form = await request.form()
    with SessionLocal() as s:
        user = current_user(s, request)
        cfg = AOS.settings(s)
        mode = str(form.get("aos_mode") or "")
        if mode not in ("", *AOS.MODES) or not (cfg.get("personal", True) or can(user, "display_all")):
            return go("/settings/display#look")
        user.prefs = {**(user.prefs or {}), "aos_mode": mode}
        s.commit()
    flash(request, "Light or dark changed for you." if mode else "You now follow the light or dark setting for everyone.")
    return go("/settings/display#look")
