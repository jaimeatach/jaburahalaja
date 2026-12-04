"""Arma YA la página propia del examen de Tawil de esta semana (calificación al instante) y le
manda el link al chat de !reporte. Lo corre una orden a distancia; usa las funciones del piloto
(C:\\OTZAR\\jabura\\piloto.py, que el piloto actualiza solo desde la rama)."""
import importlib.util
import sys
import urllib.request
from pathlib import Path

JAB = Path(r"C:\OTZAR\jabura")
# baja el piloto nuevo a un archivo aparte, para no depender de que ya se haya actualizado
nuevo = JAB / "piloto_examen_tmp.py"
with urllib.request.urlopen("https://raw.githubusercontent.com/jaimeatach/jaburahalaja/claude/shiurim-halachot-shabbat-vriig5/tools/otzar/piloto.py", timeout=120) as r:
    nuevo.write_bytes(r.read())
spec = importlib.util.spec_from_file_location("piloto_examen_tmp", nuevo)
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)
a = p.ajustes()
url = str(a.get("examen_url") or "").strip()
if not url:
    sys.exit("no hay examen_url en piloto.json")
r = p._pedir_json(url)
print("script:", {k: r.get(k) for k in ("ok", "examen", "dias", "preguntas", "link")})
link = p.pagina_examen(r, {})
print("página:", link or "(falló)")
if link:
    p.avisar("examen_pagina", f"📝 Examen de Tawil de esta semana (días {r.get('dias')}), YA con calificación al instante:\n{link}\n\n"
             "Al terminar, cada quien ve su calificación, cuáles tuvo mal, la respuesta correcta y la explicación. "
             "Las respuestas se siguen guardando en tu hoja de resultados. Este es el link que sale al grupo el sábado.", 0)
try:
    nuevo.unlink()
except Exception:
    pass
