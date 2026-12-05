"""Lógica de datos de Criolla Panadería (backend)."""
import json
from pathlib import Path
from urllib.parse import quote

BASE = Path(__file__).parent
GALERIA = BASE / "static" / "galeria"
META = BASE / "datos" / "productos.json"
EXT = {".jpg", ".jpeg", ".png", ".webp", ".gif"}
DOMICILIOS_ACTIVO = False  # ← cambiar a True cuando se habilite la pestaña


def cargar_galeria() -> list[dict]:
    """Lee las fotos de static/galeria/. Nombre desde el archivo o desde datos/productos.json."""
    meta = json.loads(META.read_text(encoding="utf-8")) if META.exists() else {}
    items = []
    for f in sorted(GALERIA.iterdir()) if GALERIA.exists() else []:
        if f.suffix.lower() in EXT:
            m = meta.get(f.name, {})
            nombre = f.stem.lstrip("0123456789").strip("-_ ") or f.stem
            items.append({
                "src": "/app/static/galeria/" + quote(f.name),
                "nombre": m.get("nombre", nombre.replace("-", " ").replace("_", " ").capitalize()),
                "descripcion": m.get("descripcion", ""),
            })
    return items
