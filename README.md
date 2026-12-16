# IPTV España Premium 4.0 🇪🇸

Listas IPTV para **TV Box y móvil Android**, priorizando España, Cataluña, plataformas FAST y canales temáticos de cine y series. No alojamos vídeo, no extraemos DRM y no distribuimos contenidos de Netflix o Prime Video de pago.

## Listas para reproducir

| Lista | URL |
| --- | --- |
| 📺 Todo: TDT + FAST + temáticos (sin cambios) | https://raw.githubusercontent.com/richtopro/espana-premium/main/todo.m3u |
| ⭐ Esencial — canales seleccionados para TV Box | https://raw.githubusercontent.com/richtopro/espana-premium/main/esencial.m3u |
| 🗂️ Organizada — toda la oferta por categorías | https://raw.githubusercontent.com/richtopro/espana-premium/main/organizada.m3u |
| 🩺 Cine FAST con respuesta HTTP desde GitHub (experimental) | https://raw.githubusercontent.com/richtopro/espana-premium/main/cine-fast-accesible.m3u |
| 🍿 Cine FAST España (Sony One y cine gratis) | https://raw.githubusercontent.com/richtopro/espana-premium/main/cine-fast-espana.m3u |
| 🎬 Cine y series 24/7 (temática) | https://raw.githubusercontent.com/richtopro/espana-premium/main/cine-series-24-7.m3u |
| 🇪🇸 TDT España | https://raw.githubusercontent.com/richtopro/espana-premium/main/lista.m3u |
| 🟨 Cataluña | https://raw.githubusercontent.com/richtopro/espana-premium/main/cataluna.m3u |
| 🌐 FAST España | https://raw.githubusercontent.com/richtopro/espana-premium/main/fast.m3u |
| Pluto TV | https://raw.githubusercontent.com/richtopro/espana-premium/main/pluto.m3u |
| Samsung TV Plus | https://raw.githubusercontent.com/richtopro/espana-premium/main/samsung.m3u |
| Plex TV | https://raw.githubusercontent.com/richtopro/espana-premium/main/plex.m3u |

**Importante:** una lista estará disponible solo después de su primera generación correcta con GitHub Actions.

## Diagnóstico automático FAST

El script `comprobar_cine_fast.py` revisa diariamente la respuesta HTTP de los canales de `cine-fast-espana.m3u`, sin descargar películas ni modificar las listas principales. Produce:

- [`salud-cine-fast.json`](salud-cine-fast.json): estado por canal, sin incluir las URL con tokens.
- `cine-fast-accesible.m3u`: selección de aquellos que respondieron desde los servidores de GitHub. **No es una garantía de que se vean en Android ni de que el audio esté en español.** Si un proveedor bloquea GitHub pero funciona desde España, podría quedar fuera de esta lista auxiliar.

La lista principal `todo.m3u` y `cine-fast-espana.m3u` mantienen todos sus canales. No se elimina ninguna señal por errores de red o geobloqueos.

## Listas v4 para Android TV

- **organizada.m3u**: reagrupa los canales existentes poniendo Cataluña y España primero, las plataformas FAST después y los temáticos latinoamericanos al final. No cambia la URL histórica `todo.m3u`.
- **esencial.m3u**: selección conservadora de canales generalistas y públicos destacados. Evita variantes repetidas por nombre en esta lista corta; no es una lista de canales previamente comprobados.
- **estado-v4.json**: contador por grupo y fecha de generación.

La categoría FAST identifica la fuente, **no garantiza que el audio esté en español**. Tampoco se verifican streaming ni calidad en tiempo real.

## Cine y series en español 24/7

El script `actualizar_247.py` filtra por nombres y categorías señales gratuitas de las listas FAST españolas, de la lista TDT española y de las listas públicas de México, Argentina y Colombia publicadas por [iptv-org](https://github.com/iptv-org/iptv). Las agrupa en **Cine**, **Series**, **Acción y suspense**, **Comedia** y **Documentales**.

Las fuentes latinoamericanas se añaden para ampliar las opciones en castellano, aunque el idioma de audio, la emisión continua, los derechos y la reproducción **no se verifican individualmente**; pueden aparecer canales restringidos, duplicados por nombre con diferentes URLs o canales que cambien su programación. «24/7» es una categoría editorial, no una garantía de emisión continua.

## Selección Sony One y cine FAST España

`cine_fast_espana.py` genera `cine-fast-espana.m3u` y `estado-cine-fast.json` seleccionando los canales públicos ya indexados de Sony One, Rakuten, BBC Series y otros. **No son canales extraídos de Amazon Prime Video ni de Netflix**: algunos nombres coinciden con la oferta gratuita de Amazon porque estos canales FAST se distribuyen en distintas plataformas. La reproducción y el acceso regional no están garantizados. No añade señales protegidas ni usa credenciales. Esta es una lista separada; `todo.m3u` sigue intacta.

## VOD

Las películas y series bajo demanda requieren habitualmente las aplicaciones oficiales: consulta [VOD.md](VOD.md). No se incluyen catálogos pirateados ni flujos privados de Netflix o Amazon.

## Android y TV Box

1. Abrir **TiviMate** (TV Box) o **Televizo** (móvil).
2. Seleccionar *Añadir lista M3U por URL*.
3. Copiar `organizada.m3u` para todo bien agrupado, `esencial.m3u` para una lista corta o `todo.m3u` para conservar exactamente la URL de siempre.
4. Activar la actualización de lista en el reproductor.

## Actualización automática

**Actions → Actualizar listas IPTV → Run workflow** para la primera ejecución o para actualizar manualmente. El workflow se ejecuta diariamente a las 04:17 UTC; GitHub puede retrasar o suspender ejecuciones programadas.

| Script | Resultado |
| --- | --- |
| `actualizar.py` | `lista.m3u`, `cataluna.m3u`, `estado.json` |
| `actualizar_fast.py` | `pluto.m3u`, `plex.m3u`, `samsung.m3u`, `fast.m3u`, `todo.m3u`, `estado-fast.json` |
| `comprobar_cine_fast.py` | `salud-cine-fast.json`, `cine-fast-accesible.m3u` |
| `cine_fast_espana.py` | `cine-fast-espana.m3u`, `estado-cine-fast.json` |
| `organizar.py` | `organizada.m3u`, `esencial.m3u`, `estado-v4.json` |
| `actualizar_247.py` | `cine-series-24-7.m3u`, `estado-24-7.json` y amplía `todo.m3u` |

Las fuentes FAST de España provienen de [BuddyChewChew/app-m3u-generator](https://github.com/BuddyChewChew/app-m3u-generator); TDT de [TDTChannels](https://github.com/LaQuay/TDTChannels) y [iptv-org](https://github.com/iptv-org/iptv).

Cada fuente externa tiene sus propias licencias, restricciones regionales y condiciones de uso. Su reproducción o redistribución no está garantizada.
