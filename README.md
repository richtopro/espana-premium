# IPTV España Premium 🇪🇸

Lista personalizada de **emisiones públicas** para TV Box y móvil Android, con preferencia por España y Cataluña.

> **Importante:** este repositorio **no aloja ni retransmite contenido audiovisual**. Genera índices M3U a partir de fuentes externas. El acceso a cada emisión depende de la disponibilidad, las condiciones de uso del proveedor y las restricciones geográficas. No incluye canales de pago sin autorización.

## Enlaces de reproducción

**Lista principal — España y Cataluña**

```text
https://raw.githubusercontent.com/richtopro/espana-premium/main/lista.m3u
```

**Lista específica — Cataluña**

```text
https://raw.githubusercontent.com/richtopro/espana-premium/main/cataluna.m3u
```

Estos enlaces empiezan a funcionar cuando se ejecuta con éxito el workflow por primera vez.

## Instalación

En **TiviMate** (TV Box) o **Televizo** (móvil), selecciona *Añadir lista de reproducción por URL* y pega uno de los enlaces anteriores.

## Actualización automática

El workflow `.github/workflows/actualizar.yml` ejecuta `python actualizar.py` diariamente (04:17 UTC), y también permite ejecución manual desde **Actions → Actualizar listas IPTV → Run workflow**.

Si GitHub no ejecuta el workflow programado, se puede lanzar manualmente. GitHub puede retrasar o desactivar tareas programadas bajo determinadas condiciones.

## Fuentes

- [TDTChannels](https://github.com/LaQuay/TDTChannels) — [Lista TV](https://www.tdtchannels.com/lists/tv.m3u8)
- [iptv-org España](https://github.com/iptv-org/iptv) — [M3U España](https://iptv-org.github.io/iptv/countries/es.m3u)
- [iptv-org Cataluña](https://github.com/iptv-org/iptv) — [M3U Cataluña](https://iptv-org.github.io/iptv/subdivisions/es-ct.m3u)

La reutilización de datos y el uso de los servicios originales están sujetos a sus licencias y condiciones de uso. Si una fuente prohíbe su redistribución, debe retirarse del generador.

## Diseño

- Prioridad a TDTChannels cuando aparece un nombre de canal en varias fuentes.
- Conserva metadatos y cabeceras compatibles, incluidos logotipos cuando el origen los facilita.
- Elimina duplicados por nombre normalizado y URL exacta.
- Agrupa por temática y destaca Cataluña.
- Genera `estado.json` con recuentos y posibles errores.
- Si todas las fuentes fallan, se preservan los archivos publicados previamente.

**Limitaciones:** no comprueba que cada stream reproduzca vídeo y la clasificación es aproximada. No se garantiza HD, Full HD ni una guía EPG universal.
