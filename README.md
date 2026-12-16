# IPTV España Premium 2.0 🇪🇸

Listas IPTV para **TV Box y móvil Android**, priorizando España, Cataluña y canales FAST gratuitos. El repositorio **no aloja ni retransmite vídeo**.

## Listas para reproducir

| Lista | URL |
| --- | --- |
| 📺 Todo: TDT + FAST | https://raw.githubusercontent.com/richtopro/espana-premium/main/todo.m3u |
| 🇪🇸 TDT España | https://raw.githubusercontent.com/richtopro/espana-premium/main/lista.m3u |
| 🟨 Cataluña | https://raw.githubusercontent.com/richtopro/espana-premium/main/cataluna.m3u |
| 🎬 FAST conjunto | https://raw.githubusercontent.com/richtopro/espana-premium/main/fast.m3u |
| Pluto TV España | https://raw.githubusercontent.com/richtopro/espana-premium/main/pluto.m3u |
| Samsung TV Plus España | https://raw.githubusercontent.com/richtopro/espana-premium/main/samsung.m3u |
| Plex TV España | https://raw.githubusercontent.com/richtopro/espana-premium/main/plex.m3u |

**Importante:** los archivos M3U solo existen después de completar correctamente la primera ejecución de GitHub Actions. No se garantiza que todos los canales reproduzcan: algunos servicios tienen restricciones regionales, publicidad obligatoria o limitaciones de sus aplicaciones.

## VOD: películas y series bajo demanda

Ver [VOD.md](VOD.md) para acceso oficial gratuito a RTVE Play, 3Cat, Pluto TV, Plex, Rakuten TV y ARTE. **No se confunden canales FAST con películas VOD**: para un catálogo bajo demanda normalmente es necesario utilizar la aplicación oficial del servicio.

## Instalar en Android / TV Box

1. Abrir **TiviMate** (TV Box) o **Televizo** (móvil).
2. Seleccionar *Añadir lista M3U por URL*.
3. Pegar uno de los enlaces indicados arriba.
4. Activar la actualización de la lista en los ajustes del reproductor.

## Generación diaria

La tarea `.github/workflows/actualizar.yml` se ejecuta cada día a las **04:17 UTC** o manualmente en **Actions → Actualizar listas IPTV → Run workflow**.

- `actualizar.py` construye `lista.m3u`, `cataluna.m3u`, `estado.json` desde [TDTChannels](https://github.com/LaQuay/TDTChannels) y [iptv-org](https://github.com/iptv-org/iptv).
- `actualizar_fast.py` construye `fast.m3u`, `pluto.m3u`, `samsung.m3u`, `plex.m3u`, `todo.m3u` y `estado-fast.json` a partir de las listas regionales de [BuddyChewChew/app-m3u-generator](https://github.com/BuddyChewChew/app-m3u-generator).
- Se priorizan las fuentes anteriores en orden y se eliminan URLs repetidas; los metadatos de logotipo se conservan cuando están presentes.
- Si todas las fuentes FAST fallan, se mantienen los archivos FAST anteriores y el workflow puede continuar. Si todas las fuentes TDT fallan, el workflow se detiene para conservar la última lista publicada.

## Advertencias

Este proyecto no incluye canales premium de pago, claves DRM ni mecanismos para saltarse protección de contenido. Las listas de terceros pueden utilizar proxies comunitarios y no están garantizadas; comprueba las condiciones de uso de cada plataforma antes de reproducirlas o redistribuirlas.

Las plataformas pueden cambiar sus APIs, restringir el acceso por país o exigir sus propias aplicaciones. El mantenimiento depende de sus proveedores y de GitHub Actions. El EPG no está garantizado para todos los canales.
