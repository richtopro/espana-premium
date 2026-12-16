#!/usr/bin/env python3
"""Selección de canales FAST de cine y series presentes en España.

No son emisiones de Prime Video ni Netflix. Solo se reutilizan fuentes ya
indexadas en el proyecto; no hay credenciales, scraping ni elusión de DRM.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from actualizar import parse, render, normalized

ROOT = Path(__file__).resolve().parent
# Orden: primero Sony One y títulos similares, después cine y series FAST.
PRIORITY = (
    ("01 | Sony One · España", re.compile(r"sony\s*one|the blacklist", re.I)),
    ("02 | Cine gratis · España", re.compile(
        r"cine español|cines verdi|películas top|películas de drama|"
        r"películas románticas|acción - rakuten|comedia - rakuten|"
        r"mytime movie network|sci-fi - rakuten|thrillers - rakuten", re.I)),
    ("03 | Series y otros · España", re.compile(
        r"bbc series|z nation|12 monos|somos cine|cuéntame|"
        r"la promesa|crimen - rakuten", re.I)),
)
# Las emisiones de Samsung TV Plus y Pluto España están orientadas a España.
# Se excluyen flujos de Plex con tokens de sesión incrustados en las URLs.
ALLOWED_GROUP = ("FAST | Samsung TV Plus", "FAST | Pluto TV", "05 | Cine y series", "02 | Nacionales")


def main():
    source = ROOT / "todo.m3u"
    if not source.exists():
        raise SystemExit("Falta todo.m3u: se conserva la lista publicada")
    entries = list(parse(source.read_text(encoding="utf-8-sig"), "Lista original"))
    result, urls, names = [], set(), set()
    for title, pattern in PRIORITY:
        for ch in entries:
            group = ch["attrs"].get("group-title", "")
            if group not in ALLOWED_GROUP or not pattern.search(ch["name"]):
                continue
            if "X-Plex-Token=" in ch["url"]:
                continue
            # Una entrada por nombre en la selección, pero NO cambia todo.m3u.
            name = normalized(ch["name"])
            if ch["url"] in urls or name in names:
                continue
            urls.add(ch["url"])
            names.add(name)
            item = dict(ch)
            item["category"] = title
            result.append(item)

    if len(result) < 5:
        raise SystemExit("Se han encontrado menos de 5 canales; se preserva el archivo anterior")

    target = ROOT / "cine-fast-espana.m3u"
    target.write_text(render(result), encoding="utf-8")
    stats = {
        "updated_at_utc": datetime.now(timezone.utc).isoformat(),
        "total": len(result),
        "groups": dict(Counter(ch["category"] for ch in result)),
        "channels": [ch["name"] for ch in result],
        "note": "La presencia de canales en un índice no implica que funcionen en cada TV Box, sean emisiones propias de Amazon o estén disponibles 24/7."
    }
    (ROOT / "estado-cine-fast.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Cine FAST España: {len(result)} canales")


if __name__ == "__main__":
    main()
