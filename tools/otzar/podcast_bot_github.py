#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PODCAST BOT con los audios en GITHUB (1/12/2026, plan B de David Cohen).

archive.org marcó como spam las subidas de rab-davidcohen. Este bot hace lo mismo que
podcast_bot.py pero guarda cada mp3 en el repo del show (carpeta audios/, servida por GitHub
Pages) en vez de archive.org. El instalador (paso 65, --github-hosting=<show>) lo pone como
podcast_bot.py del show (el original queda en podcast_bot.py.archive) y mantenimiento.py lo
corre igual que a los demás.

  python podcast_bot.py            -> audios nuevos (audios_whatsapp\\, los del correo) a mp3 en
                                      episodios\\ -> sube a GitHub lo que falte -> feed.xml
  python podcast_bot.py subir      -> solo sube a GitHub lo que falte
  python podcast_bot.py feed       -> solo arma y sube feed.xml
  python podcast_bot.py rescatar   -> no hace nada (ya se rescató con el bot original)

Los guids, títulos fijos y el encabezado los vuelve a poner mantenimiento.py (ids_spotify,
titulos_fijos, canal_feed) como en los demás shows.
"""
import base64
import json
import shutil
import subprocess
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime
from email.utils import format_datetime
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape

CARPETA = Path("episodios")
ENTRADA = Path("audios_whatsapp")
FEED = "feed.xml"
CFG = json.loads(Path("config.json").read_text(encoding="utf-8"))
USUARIO, REPO = CFG.get("github_user", "rabmeireliyahu"), CFG["github_repo"]
URL_FEED_BASE = f"https://{USUARIO}.github.io/{REPO}"
URL_AUDIO_BASE = f"{URL_FEED_BASE}/audios"
API = f"https://api.github.com/repos/{USUARIO}/{REPO}/contents"
AUDIO_EXT = {".mp3", ".m4a", ".ogg", ".opus", ".wav", ".aac", ".mp4", ".mpeg", ".mpga"}


def log(msg):
    print(f"[{datetime.now():%d/%m %H:%M}] {msg}", flush=True)


def _cab():
    tok = Path("github_token.txt").read_text(encoding="utf-8").strip()
    return {"Authorization": f"token {tok}", "User-Agent": "robot-podcast", "Accept": "application/vnd.github+json"}


def _api(metodo, ruta, cuerpo=None):
    req = urllib.request.Request(f"{API}/{quote(ruta)}", headers=_cab(), method=metodo,
                                 data=json.dumps(cuerpo).encode() if cuerpo is not None else None)
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return r.status, json.loads(r.read().decode() or "null")
    except urllib.error.HTTPError as e:
        return e.code, None


def duracion(ruta):
    try:
        from mutagen.mp3 import MP3
        seg = int(MP3(ruta).info.length)
    except Exception:
        try:
            out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(ruta)],
                                 capture_output=True, text=True, timeout=60).stdout.strip()
            seg = int(float(out))
        except Exception:
            return ""
    return f"{seg // 3600:02}:{(seg % 3600) // 60:02}:{seg % 60:02}"


def entrada():
    """Audios nuevos (correo / WhatsApp) -> mp3 en episodios\\, con la misma fecha del archivo."""
    if not ENTRADA.exists():
        return
    CARPETA.mkdir(exist_ok=True)
    hechos = ENTRADA / "procesados"
    for f in sorted(ENTRADA.iterdir(), key=lambda p: p.stat().st_mtime):
        if not f.is_file() or f.suffix.lower() not in AUDIO_EXT:
            continue
        destino = CARPETA / (f.stem + ".mp3")
        if not destino.exists():
            if f.suffix.lower() == ".mp3":
                shutil.copy2(f, destino)
            else:
                r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(f), "-vn", "-ac", "1",
                                    "-b:a", "64k", str(destino)], capture_output=True, text=True)
                if r.returncode != 0 or not destino.exists():
                    log(f"ERROR subiendo: no pude convertir {f.name} ({r.stderr[-200:]})")
                    continue
            t = f.stat().st_mtime
            import os
            os.utime(destino, (t, t))
            log(f"nuevo: {destino.name}")
        hechos.mkdir(exist_ok=True)
        try:
            shutil.move(str(f), str(hechos / f.name))
        except Exception:
            pass


def subir():
    st, lista = _api("GET", "audios")
    ya = {x["name"] for x in lista} if st == 200 and isinstance(lista, list) else set()
    pend = [p for p in sorted(CARPETA.glob("*.mp3"), key=lambda p: p.stat().st_mtime) if p.name not in ya]
    log(f"Locales: {len(list(CARPETA.glob('*.mp3')))} | En GitHub: {len(ya)} | Pendientes: {len(pend)}")
    bien = True
    for i, p in enumerate(pend, 1):
        if p.stat().st_size > 95 * 1048576:
            log(f"ERROR subiendo {p.name}: pesa más de 95 MB (GitHub no lo acepta)")
            bien = False
            continue
        print(f"[{i}/{len(pend)}] Subiendo {p.name} ({p.stat().st_size / 1048576:.1f} MB)...", flush=True)
        for intento in range(3):
            st, _ = _api("PUT", f"audios/{p.name}", {"message": f"audio {p.name}",
                                                     "content": base64.b64encode(p.read_bytes()).decode()})
            if st in (200, 201):
                print("   OK", flush=True)
                break
            time.sleep(20 * (intento + 1))
        else:
            log(f"ERROR subiendo {p.name} a GitHub (código {st})")
            bien = False
        time.sleep(2)
    return bien


def feed():
    mp3s = sorted(CARPETA.glob("*.mp3"), key=lambda p: p.stat().st_mtime)
    if not mp3s:
        log("No hay MP3s, no genero feed.")
        return False
    items = []
    for mp3 in reversed(mp3s):                    # del más nuevo al más viejo
        titulo = mp3.stem.replace("_", " ").strip()
        dur = duracion(mp3)
        items.append(f"""    <item>
      <title>{escape(titulo)}</title>
      <description>{escape(titulo)}</description>
      <enclosure url="https://op3.dev/e/{URL_AUDIO_BASE}/{quote(mp3.name)}" length="{mp3.stat().st_size}" type="audio/mpeg"/>
      <guid isPermaLink="false">{escape(mp3.name)}</guid>
      <pubDate>{format_datetime(datetime.fromtimestamp(mp3.stat().st_mtime).astimezone())}</pubDate>""" +
                     (f"\n      <itunes:duration>{dur}</itunes:duration>" if dur else "") + """
      <itunes:explicit>false</itunes:explicit>
    </item>""")
    xml = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:itunes="http://www.itunes.com/dtds/podcast-1.0.dtd">
  <channel>
    <title>{escape(CFG.get("titulo", REPO))}</title>
    <description>{escape(CFG.get("descripcion", ""))}</description>
    <link>{URL_FEED_BASE}</link>
    <language>{CFG.get("idioma", "es")}</language>
    <itunes:author>{escape(CFG.get("autor", ""))}</itunes:author>
    <itunes:owner><itunes:name>{escape(CFG.get("autor", ""))}</itunes:name><itunes:email>{CFG.get("email", "")}</itunes:email></itunes:owner>
    <itunes:image href="{URL_FEED_BASE}/portada.jpg"/>
    <itunes:category text="Religion &amp; Spirituality"/>
    <itunes:explicit>false</itunes:explicit>
{chr(10).join(items)}
  </channel>
</rss>
"""
    Path(FEED).write_text(xml, encoding="utf-8")
    st, actual = _api("GET", "feed.xml")
    cuerpo = {"message": f"Robot: feed {datetime.now():%d/%m/%Y %H:%M}", "content": base64.b64encode(xml.encode()).decode()}
    if st == 200 and actual:
        cuerpo["sha"] = actual["sha"]
    st, _ = _api("PUT", "feed.xml", cuerpo)
    if st in (200, 201):
        log(f"feed.xml subido a GitHub: OK ({len(mp3s)} episodios)")
        return True
    log(f"ERROR subiendo feed.xml a GitHub (código {st})")
    return False


if __name__ == "__main__":
    cmd = sys.argv[1].lower() if len(sys.argv) > 1 else "robot"
    if cmd == "rescatar":
        log("rescatar: los episodios ya están en episodios\\ (nada que hacer)")
    elif cmd == "subir":
        subir()
    elif cmd == "feed":
        feed()
    else:
        entrada()
        if subir():
            feed()
