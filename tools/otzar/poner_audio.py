"""Pone un audio que el usuario mandó por el chat en la carpeta de un show, como si hubiera
llegado por WhatsApp: el piloto lo ve, lo sube a archive.org, lo agrega al feed y el robot lo
anuncia como cualquier otro (1/12/2026, David Credi).

    python poner_audio.py <show> <ruta en tools/otzar del repo> "<título>"

Baja el archivo del raw de la rama y lo deja en C:\\OTZAR\\<show>\\audios_whatsapp\\<título>.<ext>.
No pisa uno que ya exista."""
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

RAMA_RAW = "https://raw.githubusercontent.com/jaimeatach/jaburahalaja/claude/shiurim-halachot-shabbat-vriig5/tools/otzar/"
BASE = Path(r"C:\OTZAR")

if len(sys.argv) < 4:
    sys.exit(__doc__)
show, ruta, titulo = sys.argv[1], sys.argv[2], sys.argv[3].strip()
d = BASE / show / "audios_whatsapp"
if not (BASE / show / "config.json").exists():
    sys.exit(f"no existe el show {show}")
if ".." in ruta or not re.fullmatch(r"[\w./-]+", ruta):
    sys.exit("ruta inválida")
titulo = re.sub(r'[<>:"/\\|?*]', "", titulo)[:150].strip()
destino = d / f"{titulo}{Path(ruta).suffix}"
if destino.exists():
    sys.exit(f"ya está: {destino}")
d.mkdir(parents=True, exist_ok=True)
with urllib.request.urlopen(RAMA_RAW + urllib.parse.quote(ruta) + f"?t={int(time.time())}", timeout=120) as r:
    datos = r.read()
destino.write_bytes(datos)
print(f"listo: {destino} ({len(datos) / 1024:.0f} KB); el piloto lo sube y lo anuncia en unos minutos")
