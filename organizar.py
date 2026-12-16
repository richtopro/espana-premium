#!/usr/bin/env python3
"""Crea listas alternativas cómodas para TV Box sin alterar todo.m3u.

Agrupación editorial aproximada. No realiza pruebas de reproducción.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

from actualizar import parse, render, normalized

ROOT = Path(__file__).resolve().parent
SECTIONS = (
    "01 | Cataluña",
    "02 | España · Generalistas",
    "03 | España · Cine y series",
    "04 | España · Deportes",
    "05 | España · Noticias",
    "06 | España · Infantil",
    "07 | España · Música",
    "08 | España · Otros",
    "09 | FAST · Pluto TV",
    "10 | FAST · Samsung TV Plus",
    "11 | FAST · Plex TV",
    "12 | Latinoamérica · Cine y series",
)
FAVOURITES = re.compile(
    r"^(?:la ?1|la ?2|24 ?horas|24h|teledeporte|clan|"
    r"tv3|3catinfo|3/24|esport3|sx3|33|betev[eé]|"
    r"canal sur|telemadrid|la otra|aragon tv|"
    r"tvg|etb ?[12]|[àa] punt|ib3|rtve play|"
    r"bom cine|squirrel|trece|real madrid tv)$", re.I
)
# Mantenemos variantes GEO originales sin atribuirles idiomas verificados.
QUALITY = re.compile(r"\s*(?:\((?:240|360|480|540|576|720|1080|1440|2160)p\)|\b(?:HD|FHD|SD|4K)\b)\s*", re.I)


def platform(group):
    low = group.casefold()
    if "pluto tv" in low:
        return SECTIONS[8]
    if "samsung" in low:
        return SECTIONS[9]
    if "plex" in low:
        return SECTIONS[10]
    return None


def section(ch):
    group = ch["attrs"].get("group-title", "")
    if group.startswith("02 | Latinoamérica"):
        return SECTIONS[11]
    p = platform(group)
    if p:
        return p
    if "cataluña" in group.casefold() or "barcelona" in group.casefold():
        return SECTIONS[0]
    if "cine" in group.casefold() or "series" in group.casefold() or "24/7" in group:
        return SECTIONS[2]
    if "deporte" in group.casefold():
        return SECTIONS[3]
    if "noticias" in group.casefold():
        return SECTIONS[4]
    if "infantiles" in group.casefold():
        return SECTIONS[5]
    if "música" in group.casefold():
        return SECTIONS[6]
    if "nacionales" in group.casefold():
        return SECTIONS[1]
    return SECTIONS[7]


def prepare(text):
    items = list(parse(text, "Lista combinada"))
    result, urls = [], set()
    for ch in items:
        if ch["url"] in urls:
            continue
        urls.add(ch["url"])
        ch["category"] = section(ch)
        result.append(ch)
    result.sort(key=lambda c: (SECTIONS.index(c["category"]), c["name"].casefold()))
    return result


def preferred(ch):
    label = QUALITY.sub(" ", ch["name"])
    label = re.sub(r"\s+(?:GEO(?: CAT)?|CAT|ES)$", "", label, flags=re.I)
    return normalized(label)


def essentials(items):
    result, seen = [], set()
    for ch in items:
        if ch["category"].startswith(("09", "10", "11", "12")):
            continue
        canonical = QUALITY.sub(" ", ch["name"]).strip()
        canonical = re.sub(r"\s+(?:GEO(?: CAT)?|CAT|ES)$", "", canonical, flags=re.I)
        # Recomendación conservadora de canales generalistas y públicos;
        # el usuario puede mantener su lista completa en paralelo.
        if FAVOURITES.fullmatch(canonical):
            key = preferred(ch)
            if key not in seen:
                seen.add(key)
                result.append(ch)
    return result


def main():
    source = ROOT / "todo.m3u"
    if not source.exists():
        raise SystemExit("ERROR: falta todo.m3u; no se modifican archivos existentes")
    items = prepare(source.read_text(encoding="utf-8-sig"))
    if len(items) < 10:
        raise SystemExit("ERROR: demasiados pocos canales; preservando listas anteriores")

    picks = essentials(items)
    if len(picks) < 5:
        raise SystemExit("ERROR: demasiados pocos canales esenciales; preservando listas anteriores")

    (ROOT / "organizada.m3u").write_text(render(items), encoding="utf-8")
    (ROOT / "esencial.m3u").write_text(render(picks), encoding="utf-8")
    result = {
        "updated_at_utc": datetime.now(timezone.utc).isoformat(),
        "organizada": len(items),
        "esencial": len(picks),
        "groups": dict(Counter(ch["category"] for ch in items)),
        "note": "La clasificación y selección son editoriales; no implican verificación de emisiones, derechos, idiomas ni disponibilidad."
    }
    (ROOT / "estado-v4.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Organizada: {len(items)}; Esencial: {len(picks)}")


if __name__ == "__main__":
    main()
