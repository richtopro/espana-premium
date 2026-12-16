#!/usr/bin/env python3
"""Genera listas FAST públicas a partir de listas M3U comunitarias.

No descarga, descifra, retransmite ni aloja contenido audiovisual.
No intenta eludir DRM o autenticación.
"""
from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from actualizar import fetch, parse, render, normalized

ROOT = Path(__file__).resolve().parent
BASE = "https://raw.githubusercontent.com/BuddyChewChew/app-m3u-generator/main/playlists/"
SERVICES = (
    ("Pluto TV", "plutotv_es.m3u", "pluto.m3u"),
    ("Samsung TV Plus", "samsungtvplus_es.m3u", "samsung.m3u"),
    ("Plex TV", "plex_es.m3u", "plex.m3u"),
)
BLOCKED_OPTIONS = ("license_key", "license_type", "inputstream.adaptive.license", "drm")
OUTPUTS = ("fast.m3u", "pluto.m3u", "samsung.m3u", "plex.m3u", "todo.m3u")


def clean(ch, platform):
    # No incluir flujos que indican necesidad de licencias DRM.
    if any(any(word in h.lower() for word in BLOCKED_OPTIONS)
           for h in ch.get("headers", [])):
        return None
    if not ch["url"].startswith(("https://", "http://")):
        return None
    ch["category"] = "FAST | " + platform
    return ch


def unique(channels):
    result, urls, names = [], set(), set()
    for ch in channels:
        url = ch["url"]
        # La misma emisión con nombres distintos se considera duplicada.
        key = (ch["category"], normalized(ch["name"]))
        if url in urls or key in names:
            continue
        urls.add(url)
        names.add(key)
        result.append(ch)
    return result


def main():
    all_items = []
    state = {"updated_at_utc": datetime.now(timezone.utc).isoformat(),
             "platforms": {}, "errors": []}
    ready = {}
    for platform, remote, local in SERVICES:
        try:
            data = list(parse(fetch(BASE + remote), platform))
            items = unique([c for ch in data if (c := clean(ch, platform)) is not None])
            if not items:
                raise ValueError("Sin canales compatibles")
            ready[local] = items
            all_items.extend(items)
            state["platforms"][platform] = len(items)
            print(f"{platform}: {len(items)} canales")
        except Exception as exc:
            state["errors"].append(f"{platform}: {type(exc).__name__}: {exc}")
            print(f"AVISO: {state['errors'][-1]}", file=sys.stderr)

    if not ready:
        print("AVISO: fuentes FAST no disponibles; se conservan listas publicadas.", file=sys.stderr)
        return

    # Solo se actualizan los archivos de las plataformas descargadas correctamente.
    for filename, items in ready.items():
        (ROOT / filename).write_text(render(items), encoding="utf-8")
    all_items = unique(all_items)
    (ROOT / "fast.m3u").write_text(render(all_items), encoding="utf-8")
    state["total_fast"] = len(all_items)
    (ROOT / "estado-fast.json").write_text(
        json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    # Lista combinada: conserva las emisiones de España de la versión anterior.
    existing = ROOT / "lista.m3u"
    if existing.exists():
        tdt = list(parse(existing.read_text(encoding="utf-8-sig"), "España"))
        for ch in tdt:
            # Recuperar categoría original del archivo TDT.
            ch["category"] = ch["attrs"].get("group-title", "TDT | España")
        combined = unique(tdt + all_items)
        (ROOT / "todo.m3u").write_text(render(combined), encoding="utf-8")
        print(f"Lista combinada: {len(combined)} canales")


if __name__ == "__main__":
    main()
