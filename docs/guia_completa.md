# Guia Completa - Device Backup

## Indice

1. [Inicio](#inicio)
2. [Deteccion de dispositivos](#deteccion)
3. [Backup completo](#backup-completo)
4. [Backup selectivo](#backup-selectivo)
5. [Backup con filtro](#backup-filtro)
6. [Historial](#historial)
7. [Configuracion](#configuracion)

---

## 1. Inicio <a id="inicio"></a>

Al ejecutar `python src/main.py`, veras los banners de entrada y el menu principal.

## 2. Deteccion de dispositivos <a id="deteccion"></a>

**Opcion 1 del menu**

Detecta automaticamente todos los dispositivos extraibles conectados:

- **Windows:** Detecta unidades con tipo DRIVE_REMOVABLE
- **Linux:** Busca en `/media/` y `/mnt/`
- **macOS:** Busca en `/Volumes/`

Muestra: unidad, etiqueta, sistema de archivos, espacio total, libre y porcentaje de uso.

## 3. Backup completo <a id="backup-completo"></a>

**Opcion 2 del menu**

1. Selecciona el dispositivo a respaldar
2. Elige o crea el directorio de destino
3. El sistema escanea todos los archivos (maximo 5 niveles de profundidad)
4. Valida espacio disponible en destino
5. Copia todos los archivos manteniendo la estructura de carpetas
6. Muestra barra de progreso con velocidad y tiempo estimado

**Destino por defecto:** `~/DeviceBackup/backups/<dispositivo>/<fecha>/`

## 4. Backup selectivo <a id="backup-selectivo"></a>

**Opcion 3 del menu**

1. Selecciona el dispositivo
2. Se escanean y muestran los archivos encontrados
3. Ingresa los numeros de los archivos a respaldar (separados por coma)
4. Si dejas vacio, se copian todos

## 5. Backup con filtro <a id="backup-filtro"></a>

**Opcion 4 del menu**

Filtra por tipo de archivo:

| Opcion | Tipo          | Extensiones                      |
|--------|---------------|----------------------------------|
| 1      | Imagenes      | jpg, png, gif, bmp, tiff, webp   |
| 2      | Videos        | mp4, avi, mkv, mov, wmv, flv     |
| 3      | Audio         | mp3, wav, flac, aac, m4a, ogg    |
| 4      | Documentos    | pdf, doc, xlsx, ppt, txt, csv    |
| 5      | Comprimidos   | zip, rar, 7z, tar, gz            |
| 6      | Codigo        | py, js, ts, html, css, java      |

## 6. Historial <a id="historial"></a>

**Opcion 5:** Muestra las ultimas 20 sesiones de backup
**Opcion 6:** Exporta el historial a Markdown o TXT

## 7. Configuracion <a id="configuracion"></a`

**Opcion 7 del menu**

| Setting         | Descripcion                          |
|-----------------|--------------------------------------|
| Directorio      | Ruta de destino para backups         |
| Usuario         | Nombre del usuario                   |
| Profundidad     | Max. niveles de carpetas a escanear  |
| Verificar copia | Validar integridad con checksum      |
