# Device Backup (DB)

CLI multiplataforma para crear copias de seguridad de dispositivos extraibles.

**Version estable:** `1.0.0`

## Caracteristicas

- Deteccion automatica de dispositivos extraibles (USB, SD, discos externos)
- Backup completo de dispositivos
- Backup selectivo (elegir archivos especificos)
- Backup con filtro por tipo de archivo
- Historial de backups realizados
- Exportacion de historial (Markdown / TXT)
- Interfaz CLI profesional con Rich
- Multiplataforma: Windows / Linux / macOS

## Tipos de archivo soportados

- **Imagenes:** JPG, PNG, GIF, BMP, TIFF, WebP, HEIC
- **Videos:** MP4, AVI, MKV, MOV, WMV, FLV, WebM
- **Audio:** MP3, WAV, FLAC, AAC, M4A, OGG, OPUS
- **Documentos:** PDF, DOC, DOCX, XLS, XLSX, PPT, TXT, CSV
- **Archivos:** ZIP, RAR, 7Z, TAR, GZ
- **Codigo:** PY, JS, TS, HTML, CSS, Java, C++, Rust, Go

## Requisitos

- Python 3.12+

## Instalacion

```bash
cd device-backup
python -m venv venv
```

Activar entorno virtual:

- Windows (PowerShell): `.\venv\Scripts\Activate.ps1`
- Windows (Git Bash): `source venv/Scripts/activate`
- Linux/macOS: `source venv/bin/activate`

```bash
pip install -r requirements.txt
```

## Uso

```bash
python src/main.py
```

### Menu principal

```
1. Detectar dispositivos extraibles
2. Backup completo de dispositivo
3. Backup selectivo (elegir archivos)
4. Backup con filtro por tipo
5. Ver historial de backups
6. Exportar historial
7. Configuracion
0. Salir
```

## Estructura del proyecto

```
device-backup/
├── docs/
├── exports/
├── tests/
├── src/
│   ├── __init__.py
│   ├── main.py
│   ├── core/
│   │   ├── __init__.py
│   │   ├── detector.py
│   │   ├── scanner.py
│   │   ├── backup.py
│   │   ├── validator.py
│   │   └── history.py
│   ├── ui/
│   │   ├── __init__.py
│   │   ├── menus.py
│   │   └── console.py
│   ├── utils/
│   │   ├── __init__.py
│   │   ├── paths.py
│   │   └── helpers.py
│   └── models/
│       ├── __init__.py
│       └── device.py
├── README.md
├── LICENSE
└── requirements.txt
```

## Carpetas de datos

Por defecto en `~/DeviceBackup/`:

```
DeviceBackup/
├── backups/
├── exports/
├── logs/
│   └── device_backup.log
└── history.json
```

## Tecnologias

- Python 3.12+
- Rich
- Typer
- Pydantic
- platformdirs

## Roadmap

- [x] Fase 1: Estructura, deteccion, backup basico
- [x] Fase 2: Backup selectivo y con filtros
- [x] Fase 3: Historial y exportacion
- [ ] Fase 4: Verificacion de integridad (checksum)
- [ ] Fase 5: Backup programado (cron/tareas)
- [ ] Fase 6: Interfaz web (FastAPI)

## Licencia

MIT (c) JOSE COLOMBIO GONZALEZ PEREZ
