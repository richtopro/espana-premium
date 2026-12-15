#!/usr/bin/env python3
"""Generador de listas M3U públicas para España y Cataluña.

No retransmite vídeo. Conserva los enlaces originales y los metadatos
de las fuentes, y elimina duplicados exactos y por nombre.
"""
from __future__ import annotations

import json
import re
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent
SOURCES = [
    ("TDTChannels", "https://www.tdtchannels.com/lists/tv.m3u8"),
    ("IPTV-org España", "https://iptv-org.github.io/iptv/countries/es.m3u"),
    ("IPTV-org Cataluña", "https://iptv-org.github.io/iptv/subdivisions/es-ct.m3u"),
]
EPG_URL = "https://www.tdtchannels.com/epg/TV.xml.gz"
ATTR_RE = re.compile(r'([\w-]+)="([^"]*)"')
CATALAN = re.compile(
    r"catalu(?:n|ñ)a|catalunya|barcelona|barcelon|lleida|girona|"
    r"tarragona|betev[eé]|tv3|3cat|esport3|sx3|super3|"
    r"badalona|hospitalet|terrassa|sabadell|matar[oó]|"
    r"valles|vall[eè]s|pirineus|reus|pened[eè]s|"
    r"empord[aà]|olot|tv3cat",
    re.IGNORECASE,
)
SPORT = re.compile(r"deport|sport|esport|f[uú]tbol|football|"
                   r"baloncesto|basket|padel|tenis|racing|"
                   r"madrid tv|barça|barca|betis tv|sevilla fc|"
                   r"liga|hockey|fiba", re.I)
KIDS = re.compile(r"infantil|kids|ni[nñ]os|clan|boing|"
                  r"pocoyo|pocoy[oó]|sx3|baby|cartoon|"
                  r"junior|doraemon|anime", re.I)
NEWS = re.compile(r"noticia|news|informativ|24h|24 horas|"
                  r"euronews|bloomberg|3catinfo|3/24|cnn|"
                  r"france 24|al jazeera", re.I)
MUSIC = re.compile(r"m[uú]sica|music|radio 3|sol m[uú]sica|"
                   r"hits|dance|k-pop|retro music|tomorrowland", re.I)
CINEMA = re.compile(r"cine|cinema|pel[ií]cula|film|series|"
                    r"comedia|ficci[oó]n|squirrel|bom cine", re.I)
GROUPS = [
    "01 | Cataluña y Barcelona", "02 | Nacionales",
    "03 | Autonómicos y locales", "04 | Deportes",
    "05 | Cine y series", "06 | Noticias",
    "07 | Infantiles", "08 | Música",
    "09 | Internacionales y otros",
]


def fetch(url: str) -> str:
    req = urllib.request.Request(
        url, headers={"User-Agent": "EspanaPremium/1.0 (+GitHub Actions)",
                      "Accept": "application/x-mpegURL,text/plain,*/*"}
    )
    with urllib.request.urlopen(req, timeout=35) as response:
        if response.status != 200:
            raise OSError(f"HTTP {response.status}")
        body = response.read(12_000_001)
    if len(body) > 12_000_000:
        raise ValueError("Fuente demasiado grande")
    content = body.decode("utf-8-sig", errors="replace")
    if not content.lstrip().startswith("#EXTM3U"):
        raise ValueError("La fuente no es una lista M3U")
    return content


def parse(content: str, origin: str):
    pending = None
    headers = []
    for line in content.splitlines():
        line = line.strip()
        if line.startswith("#EXTINF:"):
            attrs = dict(ATTR_RE.findall(line))
            name = line.split(",", 1)[1].strip() if "," in line else ""
            pending = {"name": name, "attrs": attrs, "origin": origin}
            headers = []
        elif line.startswith("#") and pending is not None:
            # VLC/Kodi reconocen opciones adicionales como EXTVLCOPT.
            if line.startswith(("#EXTVLCOPT:", "#KODIPROP:")):
                headers.append(line)
        elif line and not line.startswith("#") and pending is not None:
            if urlparse(line).scheme in {"http", "https"} and pending["name"]:
                pending["url"] = line
                pending["headers"] = headers
                yield pending
            pending, headers = None, []


def category(ch):
    name = ch["name"]
    attrs = ch["attrs"]
    grp = attrs.get("group-title", "")
    descr = f"{name} {grp}"
    country = attrs.get("tvg-country", "")
    if CATALAN.search(descr) or "ES-CT" in country.upper():
        return GROUPS[0]
    if SPORT.search(descr):
        return GROUPS[3]
    if KIDS.search(descr):
        return GROUPS[6]
    if NEWS.search(descr):
        return GROUPS[5]
    if MUSIC.search(descr):
        return GROUPS[7]
    if CINEMA.search(descr):
        return GROUPS[4]
    if country.upper() and not country.upper().startswith("ES"):
        return GROUPS[8]
    if re.search(r"local|regional|auton[oó]mic", grp, re.I):
        return GROUPS[2]
    return GROUPS[1]


def normalized(value):
    return re.sub(r"[^a-z0-9]+", "", value.casefold())


def render(channels):
    lines = ["#EXTM3U"]
    for ch in channels:
        attrs = ch["attrs"]
        selected = {
            k: v for k, v in attrs.items()
            if k in {"tvg-id", "tvg-name", "tvg-logo", "tvg-country", "tvg-language"}
        }
        selected["group-title"] = ch["category"]
        suffix = " ".join(
            f'{key}="{str(val).replace(chr(34), "")}"'
            for key, val in selected.items() if val
        )
        lines.append(f'#EXTINF:-1 {suffix},{ch["name"]}')
        lines.extend(ch.get("headers", []))
        lines.append(ch["url"])
    return "\n".join(lines) + "\n"


def main():
    all_items = []
    errors = []
    for name, url in SOURCES:
        try:
            entries = list(parse(fetch(url), name))
            if not entries:
                raise ValueError("No se encontraron emisiones")
            all_items.extend(entries)
            print(f"{name}: {len(entries)} emisiones")
        except Exception as exc:
            errors.append(f"{name}: {type(exc).__name__}: {exc}")
            print(f"AVISO: {errors[-1]}", file=sys.stderr)

    if not all_items:
        raise SystemExit("ERROR: ninguna fuente disponible. No se sobrescriben las listas.")
    # Preferimos las primeras fuentes y eliminamos duplicados de emisión.
    seen_urls = set()
    seen_names = set()
    result = []
    for ch in all_items:
        name_key = normalized(ch["name"])
        if ch["url"] in seen_urls or name_key in seen_names:
            continue
        seen_urls.add(ch["url"])
        seen_names.add(name_key)
        ch["category"] = category(ch)
        result.append(ch)

    result.sort(key=lambda c: (GROUPS.index(c["category"]), c["name"].casefold()))
    if len(result) < 10:
        raise SystemExit("ERROR: menos de diez emisiones. Se conservan las listas existentes.")

    (ROOT / "lista.m3u").write_text(render(result), encoding="utf-8")
    cat = [ch for ch in result if ch["category"] == GROUPS[0]]
    (ROOT / "cataluna.m3u").write_text(render(cat), encoding="utf-8")
    stats = {
        "updated_at_utc": datetime.now(timezone.utc).isoformat(),
        "total": len(result),
        "cataluna": len(cat),
        "categories": {g: sum(ch["category"] == g for ch in result) for g in GROUPS},
        "sources": [{"name": n, "url": u} for n, u in SOURCES],
        "source_errors": errors,
        "note": "La presencia de un canal no garantiza su reproducción o disponibilidad geográfica.",
    }
    (ROOT / "estado.json").write_text(json.dumps(stats, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"Generados: {len(result)} canales; Cataluña: {len(cat)}.")


if __name__ == "__main__":
    main()
