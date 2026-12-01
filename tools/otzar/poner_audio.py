"""Audios que el usuario manda por el chat (1/12/2026, David Credi).

    python poner_audio.py <show> <ruta en tools/otzar del repo> "<título>" [--sin-anunciar]
        Baja el archivo del raw de la rama y lo deja en C:\\OTZAR\\<show>\\audios_whatsapp\\<título>.<ext>,
        como si hubiera llegado por WhatsApp: el piloto lo sube a archive.org y lo agrega al feed.
        Con --sin-anunciar el robot NO lo manda a los grupos: el título queda en estado_titulos.json
        del robot como "ya anunciado" ANTES de que el piloto lo vea. No pisa uno que ya exista.

    python poner_audio.py link <show> "<parte del título>" [--sin-anunciar]
        Si ya está en el feed publicado, deja un aviso con el link del audio para el chat de
        "!reporte" (el robot lo manda a ese celular). Si todavía no está, lo dice y no avisa.
"""
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

RAMA_RAW = "https://raw.githubusercontent.com/jaimeatach/jaburahalaja/claude/shiurim-halachot-shabbat-vriig5/tools/otzar/"
BASE = Path(r"C:\OTZAR")
ROBOT = Path(r"C:\robotwhats")


def norm_titulo(t):
    """Igual que normTitulo() del robot."""
    t = re.sub(r"[\u0591-\u05C7]", "", str(t or "").lower())
    return re.sub(r"\s+", " ", re.sub(r"[\W_]+", " ", t)).strip()


def silenciar(show, titulo):
    f = ROBOT / "estado_titulos.json"
    try:
        e = json.loads(f.read_text(encoding="utf-8"))
    except Exception:
        e = {}
    lst = e.setdefault(show, [])
    sin_prefijo = re.sub(r"^[^·]{2,40}·\s*", "", titulo)      # "David Credi · X" -> "X"
    for k in {norm_titulo(titulo), norm_titulo(sin_prefijo)}:
        if k and k not in lst:
            lst.append(k)
    f.write_text(json.dumps(e, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"no se anuncia: «{titulo}» queda como ya anunciado en {show}")


def poner(show, ruta, titulo, sin_anunciar):
    d = BASE / show / "audios_whatsapp"
    if not (BASE / show / "config.json").exists():
        sys.exit(f"no existe el show {show}")
    if ".." in ruta or not re.fullmatch(r"[\w./-]+", ruta):
        sys.exit("ruta inválida")
    titulo = re.sub(r'[<>:"/\\|?*]', "", titulo)[:150].strip()
    destino = d / f"{titulo}{Path(ruta).suffix}"
    if destino.exists():
        sys.exit(f"ya está: {destino}")
    if sin_anunciar:
        silenciar(show, titulo)          # antes de que el piloto lo vea
    d.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(RAMA_RAW + urllib.parse.quote(ruta) + f"?t={int(time.time())}", timeout=120) as r:
        datos = r.read()
    destino.write_bytes(datos)
    print(f"listo: {destino} ({len(datos) / 1024:.0f} KB); el piloto lo sube en unos minutos")


def link(show, parte):
    c = json.loads((BASE / show / "config.json").read_text(encoding="utf-8"))
    url = f"https://{c.get('github_user', 'rabmeireliyahu')}.github.io/{c.get('github_repo', show)}/feed.xml?t={int(time.time())}"
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "otzar"}), timeout=60) as r:
        feed = r.read().decode("utf-8", "replace")
    for it in re.findall(r"<item>([\s\S]*?)</item>", feed):
        tt = re.search(r"<title>([\s\S]*?)</title>", it)
        en = re.search(r'<enclosure[^>]*url="([^"]+)"', it)
        if tt and en and norm_titulo(parte) in norm_titulo(tt.group(1)):
            g = re.search(r"<guid[^>]*>([\s\S]*?)</guid>", it)
            if g and "--sin-anunciar" in sys.argv:       # por si el título del feed salió distinto
                fe = ROBOT / "estado_anuncios.json"
                try:
                    e = json.loads(fe.read_text(encoding="utf-8"))
                except Exception:
                    e = {}
                guid = g.group(1).strip().replace("&amp;", "&")
                if guid not in e.setdefault(show, []):
                    e[show].append(guid)
                    fe.write_text(json.dumps(e, ensure_ascii=False, indent=2), encoding="utf-8")
                silenciar(show, tt.group(1).strip())
            audio = re.sub(r"^https://op3\.dev/e/", "", en.group(1)).replace("&amp;", "&")
            texto = f"🎧 Ya quedó en el podcast:\n*{tt.group(1).strip()}*\n\nAudio:\n{audio}"
            (ROBOT / "avisos").mkdir(parents=True, exist_ok=True)
            (ROBOT / "avisos" / f"{time.strftime('%Y%m%d%H%M%S')}_audio_{show}.txt").write_text(texto, encoding="utf-8")
            print("aviso listo para el chat de !reporte:\n" + texto)
            return
    print(f"todavía no está en el feed de {show}: «{parte}»")


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    if len(a) == 3 and a[0] == "link":
        link(a[1], a[2])
    elif len(a) == 3:
        poner(a[0], a[1], a[2].strip(), "--sin-anunciar" in sys.argv)
    else:
        sys.exit(__doc__)
