# IPTV España Premium 3.0 🇪🇸

Listas IPTV para **TV Box y móvil Android**, priorizando España, Cataluña, plataformas FAST y canales temáticos de cine y series. No alojamos vídeo, no extraemos DRM y no distribuimos contenidos de Netflix o Prime Video de pago.

## Listas para reproducir

| Lista | URL |
| --- | --- |
| 📺 Todo: TDT + FAST + temáticos | https://raw.githubusercontent.com/richtopro/espana-premium/main/todo.m3u |
| 🎬 Cine y series 24/7 (temática) | https://raw.githubusercontent.com/richtopro/espana-premium/main/cine-series-24-7.m3u |
| 🇪🇸 TDT España | https://raw.githubusercontent.com/richtopro/espana-premium/main/lista.m3u |
| 🟨 Cataluña | https://raw.githubusercontent.com/richtopro/espana-premium/main/cataluna.m3u |
| 🌐 FAST España | https://raw.githubusercontent.com/richtopro/espana-premium/main/fast.m3u |
| Pluto TV | https://raw.githubusercontent.com/richtopro/espana-premium/main/pluto.m3u |
| Samsung TV Plus | https://raw.githubusercontent.com/richtopro/espana-premium/main/samsung.m3u |
| Plex TV | https://raw.githubusercontent.com/richtopro/espana-premium/main/plex.m3u |

**Importante:** una lista estará disponible solo después de su primera generación correcta con GitHub Actions.

## Cine y series en español 24/7

El script `actualizar_247.py` filtra por nombres y categorías señales gratuitas de las listas FAST españolas, de la lista TDT española y de las listas públicas de México, Argentina y Colombia publicadas por [iptv-org](https://github.com/iptv-org/iptv). Las agrupa en **Cine**, **Series**, **Acción y suspense**, **Comedia** y **Documentales**.

Las fuentes latinoamericanas se añaden para ampliar las opciones en castellano, aunque el idioma de audio, la emisión continua, los derechos y la reproducción **no se verifican individualmente**; pueden aparecer canales restringidos, duplicados por nombre con diferentes URLs o canales que cambien su programación. «24/7» es una categoría editorial, no una garantía de emisión continua.

## VOD

Las películas y series bajo demanda requieren habitualmente las aplicaciones oficiales: consulta [VOD.md](VOD.md). No se incluyen catálogos pirateados ni flujos privados de Netflix o Amazon.

## Android y TV Box

1. Abrir **TiviMate** (TV Box) o **Televizo** (móvil).
2. Seleccionar *Añadir lista M3U por URL*.
3. Copiar `todo.m3u` para todo, o `cine-series-24-7.m3u` si buscas solo cine y series.
4. Activar la actualización de lista en el reproductor.

## Actualización automática

**Actions → Actualizar listas IPTV → Run workflow** para la primera ejecución o para actualizar manualmente. El workflow se ejecuta diariamente a las 04:17 UTC; GitHub puede retrasar o suspender ejecuciones programadas.

| Script | Resultado |
| --- | --- |
| `actualizar.py` | `lista.m3u`, `cataluna.m3u`, `estado.json` |
| `actualizar_fast.py` | `pluto.m3u`, `plex.m3u`, `samsung.m3u`, `fast.m3u`, `todo.m3u`, `estado-fast.json` |
| `actualizar_247.py` | `cine-series-24-7.m3u`, `estado-24-7.json` y amplía `todo.m3u` |

Las fuentes FAST de España provienen de [BuddyChewChew/app-m3u-generator](https://github.com/BuddyChewChew/app-m3u-generator); TDT de [TDTChannels](https://github.com/LaQuay/TDTChannels) y [iptv-org](https://github.com/iptv-org/iptv).

Cada fuente externa tiene sus propias licencias, restricciones regionales y condiciones de uso. Su reproducción o redistribución no está garantizada.
