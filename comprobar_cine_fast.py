#!/usr/bin/env python3
"""Comprueba accesibilidad HTTP de una lista pequeña; no garantiza reproducción.

Para evitar falsos negativos, NO modifica las listas principales ni elimina
canales de la selección original. Solo publica un informe y una selección
'HTTP accesible' cuando hay resultados positivos.
"""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

from actualizar import parse, render

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "cine-fast-espana.m3u"
REPORT = ROOT / "salud-cine-fast.json"
OUTPUT = ROOT / "cine-fast-accesible.m3u"
TIMEOUT = 8
USER_AGENT = "Mozilla/5.0 (compatible; EspanaPremiumHealthCheck/1.0)"
# Solo https y http; never follow file:// and similar schemes.
ALLOWED_SCHEMES = {"https", "http"}


def check(ch):
    url = ch["url"]
    parsed = urlparse(url)
    if parsed.scheme not in ALLOWED_SCHEMES or not parsed.hostname:
        return {"name": ch["name"], "state": "no_comprobado", "reason": "esquema_no_soportado"}

    # Muchos proveedores FAST rechazan HEAD. Usamos GET con Range limitada
    # y leemos un máximo de 512 bytes, sin descargar el vídeo completo.
    req = urllib.request.Request(
        url, headers={"User-Agent": USER_AGENT, "Range": "bytes=0-511"},
        method="GET"
    )
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as response:
            status = response.status
            final = urlparse(response.geturl())
            if final.scheme not in ALLOWED_SCHEMES:
                return {"name": ch["name"], "state": "no_comprobado", "reason": "redireccion_no_http"}
            sample = response.read(512)
            content_type = response.headers.get("Content-Type", "").lower()
            # Un HTTP 200 puede ser una página HTML de error del proxy.
            if "text/html" in content_type or sample.lstrip().lower().startswith((b"<!doctype html", b"<html")):
                return {"name": ch["name"], "state": "dudoso", "reason": "respuesta_html", "http": status}
            return {"name": ch["name"], "state": "http_accesible", "http": status}
    except urllib.error.HTTPError as exc:
        # Puede indicar restricciones geográficas o necesidad de app oficial.
        return {"name": ch["name"], "state": "no_accesible_desde_github", "http": exc.code}
    except Exception as exc:
        # No publicar URLs/tokens en los informes ni registros.
        return {"name": ch["name"], "state": "dudoso", "reason": type(exc).__name__}


def main():
    if not SOURCE.exists():
        raise SystemExit("Falta cine-fast-espana.m3u; no se cambia nada")

    entries = list(parse(SOURCE.read_text(encoding="utf-8-sig"), "Cine FAST España"))
    for entry in entries:
        entry["category"] = entry["attrs"].get("group-title", "Cine FAST España")
    if not entries:
        raise SystemExit("Lista vacía; no se cambia nada")

    with ThreadPoolExecutor(max_workers=5) as pool:
        results = list(pool.map(check, entries))
    passed = [ch for ch, outcome in zip(entries, results) if outcome["state"] == "http_accesible"]
    data = {
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "total": len(entries),
        "http_accessible": len(passed),
        "needs_review": sum(x["state"] == "dudoso" for x in results),
        "not_accessible_from_github": sum(x["state"] == "no_accesible_desde_github" for x in results),
        "results": results,
        "limitations": ("Solo comprueba respuesta HTTP desde GitHub Actions. No verifica imagen, audio, "
                        "idioma, reproducción en Android ni derechos de uso. Un fallo desde GitHub "
                        "no demuestra que el canal falle desde España.")
    }
    REPORT.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if passed:
        OUTPUT.write_text(render(passed), encoding="utf-8")
    else:
        # Evitar conservar una antigua lista de accesibles como si fuera actual.
        OUTPUT.write_text("#EXTM3U\n", encoding="utf-8")
    print(f"Chequeo HTTP: {len(passed)}/{len(entries)} accesibles; informe guardado.")


if __name__ == "__main__":
    main()
