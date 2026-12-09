"""Muestra cómo está un show en el config del robot, sin cambiar nada.

    python ver_config.py <show>

Imprime anunciar.<show> y escuchar.<show> de config_whatsapp.json, cuándo se escribió el config,
sus respaldos más recientes (y qué cambió en ese show entre cada respaldo y el config actual) y
los archivos del robot que cambiaron en las últimas 6 horas. Sirve para saber quién tocó el config.
"""
import json
import sys
import time
from pathlib import Path

ROBOT = Path(r"C:\robotwhats")


def hora(p):
    return time.strftime("%d/%m %H:%M:%S", time.localtime(p.stat().st_mtime))


def main():
    show = sys.argv[1] if len(sys.argv) > 1 else "davidcohen"
    cfg_p = ROBOT / "config_whatsapp.json"
    cfg = json.loads(cfg_p.read_text(encoding="utf-8"))
    print(f"config_whatsapp.json escrito: {hora(cfg_p)}")
    an = (cfg.get("anunciar") or {}).get(show)
    print(f"\n--- anunciar.{show} ---")
    print(json.dumps(an, ensure_ascii=False, indent=2))
    print(f"\n--- escuchar.{show} ---")
    print(json.dumps((cfg.get("escuchar") or {}).get(show), ensure_ascii=False, indent=2))

    print("\n--- respaldos del config (más nuevos primero) ---")
    baks = sorted((p for p in ROBOT.glob("config_whatsapp.json*") if p != cfg_p),
                  key=lambda p: p.stat().st_mtime, reverse=True)[:12]
    for p in baks:
        try:
            viejo = (json.loads(p.read_text(encoding="utf-8")).get("anunciar") or {}).get(show) or {}
        except Exception as ex:                                   # noqa: BLE001
            print(f"  {hora(p)}  {p.name}: no se pudo leer ({ex})")
            continue
        nuevo = an or {}
        dif = [k for k in sorted(set(viejo) | set(nuevo)) if viejo.get(k) != nuevo.get(k)]
        print(f"  {hora(p)}  {p.name}: " + (", ".join(f"{k}: {viejo.get(k)!r} -> {nuevo.get(k)!r}" for k in dif) or "igual"))

    print("\n--- archivos del robot que cambiaron en las últimas 6 h ---")
    lim = time.time() - 6 * 3600
    for p in sorted(ROBOT.glob("*"), key=lambda p: p.stat().st_mtime, reverse=True):
        if p.is_file() and p.stat().st_mtime > lim:
            print(f"  {hora(p)}  {p.name}")


if __name__ == "__main__":
    main()
