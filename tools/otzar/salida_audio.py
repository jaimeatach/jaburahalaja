"""Manda un AUDIO (y, si se quiere, un texto) a UN grupo de un show, una sola vez (6/12/2026).

    python salida_audio.py <show> "<parte del nombre del grupo>" <url del mp3> "<título>" ["<texto>"]

Deja <robot>\\salida\\<fecha>_<show>.json; el robot (parche "SALIDA CON AUDIO") lo manda en menos
de un minuto con la flechita (reproducible) y lo pasa a salida\\enviados. Nunca en Shabat/Yom Tov.
"""
import json
import sys
import time
from pathlib import Path

ROBOT = Path(r"C:\robotwhats")

if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) < 4:
        sys.exit(__doc__)
    m = {"show": a[0], "grupo": a[1], "audio": a[2], "titulo": a[3]}
    if len(a) > 4 and a[4].strip():
        m["texto"] = a[4]
    d = ROBOT / "salida"
    d.mkdir(parents=True, exist_ok=True)
    f = d / f"{time.strftime('%Y%m%d%H%M%S')}_{a[0]}.json"
    f.write_text(json.dumps(m, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"listo: {f}")
