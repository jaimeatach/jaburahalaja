"""Manda YA al chat de !reporte la vista previa del examen de Tawil de esta semana (link del Form
y si ya muestra la calificación al instante). Lo corre una orden a distancia."""
import importlib.util
import urllib.request
from pathlib import Path

JAB = Path(r"C:\OTZAR\jabura")
tmp = JAB / "piloto_aviso_tmp.py"
with urllib.request.urlopen("https://raw.githubusercontent.com/jaimeatach/jaburahalaja/claude/shiurim-halachot-shabbat-vriig5/tools/otzar/piloto.py", timeout=120) as r:
    tmp.write_bytes(r.read())
spec = importlib.util.spec_from_file_location("piloto_aviso_tmp", tmp)
p = importlib.util.module_from_spec(spec)
spec.loader.exec_module(p)
a = p.ajustes()
r = p._pedir_json(a["examen_url"])
ok = p.calificacion_inmediata(r.get("link"))
sab = p.dt.date.today() + p.dt.timedelta(days=(5 - p.dt.date.today().weekday()) % 7)
hora = p.puesta_sol(sab) + p.dt.timedelta(minutes=72 + int(a.get("examen_despues_min", 30)))
texto = (f"📝 Examen de Tawil de esta semana (días {r.get('dias')}, {r.get('preguntas')} preguntas):\n{r.get('link')}\n\n"
         + ("✅ Probado: al contestarlo cada quien ve su calificación, cuáles tuvo mal y la respuesta correcta."
            if ok else "⚠️ OJO: el Form no muestra la calificación al instante. Avísale a Claude.")
         + f"\n\nQuedó programado: sale solo al grupo el sábado {sab:%d/%m} a las {hora:%H:%M}.")
p.avisar("examen_listo", texto, 0)
print(texto)
tmp.unlink()
