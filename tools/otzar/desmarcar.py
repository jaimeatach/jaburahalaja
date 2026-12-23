"""Quita episodios de "ya anunciados" para que el robot los mande en su próxima corrida.

    python desmarcar.py <show> "<guid>" ["<guid>" ...]

Antes de tocar nada dice de dónde lee el robot el feed de ese show, los últimos guids que tiene
marcados y si cada guid pedido estaba marcado. Deja respaldo estado_anuncios.json.bak_<fecha>.
"""
import json
import sys
import time
from pathlib import Path

ROBOT = Path(r"C:\robotwhats")


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return
    show, guids = sys.argv[1], sys.argv[2:]
    cfg = json.loads((ROBOT / "config_whatsapp.json").read_text(encoding="utf-8"))
    an = (cfg.get("anunciar") or {}).get(show) or {}
    print(f"feed que lee el robot: {an.get('feed') or f'https://rabmeireliyahu.github.io/{show}/feed.xml'}")
    print("calendario:", an.get("calendario"), "· esperar_fecha:", an.get("esperar_fecha"),
          "· pausado:", an.get("pausado"))
    p = ROBOT / "estado_anuncios.json"
    e = json.loads(p.read_text(encoding="utf-8"))
    lst = e.get(show) or []
    print(f"\núltimos marcados de {show} ({len(lst)} en total):")
    for g in lst[-8:]:
        print("  ", g)
    print()
    quitar = [g for g in guids if g in lst]
    for g in guids:
        print(("  marcado → lo quito: " if g in quitar else "  no estaba marcado:  ") + g)
    if quitar:
        p.with_name(p.name + ".bak_" + time.strftime("%Y%m%d%H%M%S")).write_bytes(p.read_bytes())
        e[show] = [g for g in lst if g not in quitar]
        p.write_text(json.dumps(e, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"\nlisto: {len(quitar)} quitado(s); el robot los manda en la próxima corrida.")


if __name__ == "__main__":
    main()
