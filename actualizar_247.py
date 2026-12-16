#!/usr/bin/env python3
"""Lista temática 24/7 en español: televisión lineal gratuita, NO VOD.

No extrae contenido de Netflix, Prime Video ni servicios protegidos. 
No modifica la lista TDT original. Conserva los enlaces originales.
"""
from __future__ import annotations

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

from actualizar import fetch, parse, render, normalized

ROOT = Path(__file__).resolve().parent

# Los archivos FAST anteriores provienen de feeds configurados para España.
LOCAL_LISTS = (
    ("Pluto TV España", "pluto.m3u"),
    ("Samsung TV Plus España", "samsung.m3u"),
    ("Plex España", "plex.m3u"),
    ("TDT España", "lista.m3u"),
)
# Nuevos canales públicos de países hispanohablantes, si están disponibles.
REMOTE_LISTS = (
    ("México", "https://iptv-org.github.io/iptv/countries/mx.m3u"),
    ("Argentina", "https://iptv-org.github.io/iptv/countries/ar.m3u"),
    ("Colombia", "https://iptv-org.github.io/iptv/countries/co.m3u"),
)
# Coincidencia explícita con programación de ficción/entretenimiento.
THEMES = (
    ("Cine", re.compile(r"\bcine\b|\bcinema\b|\bmovie(?:s)?\b|\bpel[ií]cul|\bfilm(?:s)?\b|\bcortometraje", re.I)),
    ("Series", re.compile(r"\bseries?\b|\btelenovela|\bnovela\b|\bsitcom\b|\bficci[oó]n|\bdrama\b|\bsoap\b", re.I)),
    ("Acción, suspense y terror", re.compile(r"\bacci[oó]n\b|\baction\b|\bthriller\b|\bterror\b|\bmisterio\b|\bcrimen\b|\bpoliciac|\bsuspense\b", re.I)),
    ("Comedia", re.compile(r"\bcomedia\b|\bcomedy\b|\bhumor\b|\bchistes\b", re.I)),
    ("Documentales", re.compile(r"\bdocumental|\bdocumentary\b|\bhistoria\b|\bnaturaleza\b|\bciencia\b", re.I)),
)
SKIP = re.compile(r"\[not 24/7\]|\[offline\]", re.I)
DRM = re.compile(r"license_key|license_type|inputstream\.adaptive\.license|widevine|playready", re.I)


def classify(ch):
    desc = " ".join((ch["name"], ch["attrs"].get("group-title", "")))
    for title, pattern in THEMES:
        if pattern.search(desc):
            return title
    return None


def main():
    channels = []
    errors = []
    source_counts = {}
    for origin, filename in LOCAL_LISTS:
        path = ROOT / filename
        if not path.exists():
            errors.append(f"{origin}: archivo no generado")
            continue
        try:
            parsed = list(parse(path.read_text(encoding="utf-8-sig"), origin))
            source_counts[origin] = len(parsed)
            channels.extend(parsed)
        except Exception as exc:
            errors.append(f"{origin}: {exc}")
    for origin, url in REMOTE_LISTS:
        try:
            parsed = list(parse(fetch(url), origin))
            source_counts[origin] = len(parsed)
            channels.extend(parsed)
        except Exception as exc:
            errors.append(f"{origin}: {type(exc).__name__}: {exc}")

    result = []
    seen = set()
    for ch in channels:
        theme = classify(ch)
        if not theme or SKIP.search(ch["name"]):
            continue
        if any(DRM.search(h) for h in ch.get("headers", [])):
            continue
        key = ch["url"]
        if key in seen:
            continue
        seen.add(key)
        # Reutilizar información sin atribuir licencias o idiomas que no conocemos.
        region = "02 | Latinoamérica" if ch["origin"] in {"México", "Argentina", "Colombia"} else "01 | España"
        ch["category"] = f"{region} | {theme}"
        result.append(ch)

    result.sort(key=lambda c: (c["category"], c["name"].casefold()))
    if not result:
        print("AVISO: no hay canales temáticos; se conserva la lista publicada.", file=sys.stderr)
        return
    (ROOT / "cine-series-24-7.m3u").write_text(render(result), encoding="utf-8")

    # El archivo todo.m3u de v2 sigue existiendo; ampliarlo solo con los
    # nuevos canales, sin modificar lista.m3u ni cataluna.m3u.
    existing = ROOT / "todo.m3u"
    if existing.exists():
        base = list(parse(existing.read_text(encoding="utf-8-sig"), "Todo v2"))
        for ch in base:
            ch["category"] = ch["attrs"].get("group-title", "Televisión")
        known = {ch["url"] for ch in base}
        extras = [ch for ch in result if ch["url"] not in known]
        if extras:
            (ROOT / "todo.m3u").write_text(render(base + extras), encoding="utf-8")
    stats = {
        "updated_at_utc": datetime.now(timezone.utc).isoformat(),
        "total_thematic_streams": len(result),
        "sources_considered": source_counts,
        "categories": {name: sum(ch["category"].endswith(" | " + name) for ch in result) for name, _ in THEMES},
        "regions": {"España": sum(ch["category"].startswith("01 | España") for ch in result),
                    "Latinoamérica": sum(ch["category"].startswith("02 | Latinoamérica") for ch in result)},
        "warnings": errors,
        "limitations": "Clasificación por nombres/grupos; idioma, derechos, horario 24/7 y reproducción no verificados individualmente.",
    }
    (ROOT / "estado-24-7.json").write_text(
        json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Lista temática generada: {len(result)} emisiones")


if __name__ == "__main__":
    main()
