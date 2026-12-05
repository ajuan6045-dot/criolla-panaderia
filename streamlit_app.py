"""Criolla Panadería · sitio web en Streamlit (frontend y backend en Python).

Local:   streamlit run streamlit_app.py
Galería: copia las fotos a static/galeria/ (jpg, png, webp) y aparecen solas.
Domicilios: cambia DOMICILIOS_ACTIVO en backend.py cuando esté listo.
"""
import base64
import html
import re
from functools import cache
from pathlib import Path
from urllib.parse import quote_plus

import streamlit as st

from backend import DOMICILIOS_ACTIVO, cargar_galeria

st.set_page_config(page_title="Criolla Panadería", page_icon="static/img/favicon.png",
                   layout="wide", initial_sidebar_state="collapsed")

S = "/app/static/"  # carpeta static/ servida por Streamlit (enableStaticServing)
IMG_DIR = Path(__file__).parent / "static" / "img"


@cache
def img_uri(name: str) -> str:
    """Incrusta la imagen como data URI (no depende del servidor de estáticos).
    A los SVG sin width/height les agrega esas medidas desde el viewBox para que se vean igual en todos los navegadores."""
    f = IMG_DIR / name
    if not f.exists():
        return S + "img/" + name
    data = f.read_bytes()
    if f.suffix == ".svg":
        t = data.decode("utf-8")
        m = re.search(r'viewBox="[-\d.]+ [-\d.]+ ([\d.]+) ([\d.]+)"', t)
        if m and "width=" not in t[: t.index(">")]:
            t = t.replace("<svg ", f'<svg width="{float(m[1]):.0f}" height="{float(m[2]):.0f}" ', 1)
        data = t.encode("utf-8")
    mime = {".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg"}[f.suffix]
    return f"data:{mime};base64," + base64.b64encode(data).decode()


LOGO_H, LOGO = img_uri("logo-horizontal-crema.svg"), img_uri("logo-crema.svg")
ISO_AZUL, ISO_CREMA, MOGOLLA = img_uri("isotipo-azul.svg"), img_uri("isotipo-crema.svg"), img_uri("mogolla.png")

IG_SVG = (
    '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<rect x="2" y="2" width="20" height="20" rx="5" ry="5"></rect>'
    '<path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"></path>'
    '<line x1="17.5" y1="6.5" x2="17.51" y2="6.5"></line></svg>'
)

# Manual de marca: Flesh #FFEDD1 · Khaki #BFAB8C · Shadow Blue #6E90AA · Water #D1EBFF
# Títulos: Berlin Sans FB Demi (si está instalada, si no Cabin Bold) · Texto: Century Gothic (si no, Didact Gothic)
CSS = """
@font-face{font-family:'Criolla Display';font-weight:700;
  src:local('Berlin Sans FB Demi'),local('BerlinSansFB-Demi'),url(/app/static/fonts/cabin-latin-700-normal.woff2) format('woff2')}
@font-face{font-family:'Criolla Texto';font-weight:400;
  src:local('Century Gothic'),local('CenturyGothic'),url(/app/static/fonts/didact-gothic-latin-400-normal.woff2) format('woff2')}
:root{--flesh:#FFEDD1;--khaki:#BFAB8C;--blue:#6E90AA;--water:#D1EBFF;--ink:#2b2b2b;
  --disp:'Criolla Display','Cabin',sans-serif;--txt:'Criolla Texto','Century Gothic','Didact Gothic',sans-serif}
#MainMenu,footer,[data-testid="stHeader"],[data-testid="stToolbar"],[data-testid="stDecoration"]{display:none!important}
.stApp{background:var(--flesh);font-family:var(--txt);color:var(--ink)}
.block-container{padding:0!important;max-width:100%!important}
[data-testid="stVerticalBlock"]{gap:0!important}
[role="tabpanel"]{padding:0!important}
.hdr{background:var(--blue);text-align:center;padding:28px 0 28px}
.hdr img{height:54px}
[role="tablist"]{background:var(--blue)!important;justify-content:center;gap:10px;padding:6px 16px 26px!important;border:0!important;box-shadow:none!important}
[role="tablist"]::after,[data-baseweb="tab-highlight"],[data-baseweb="tab-border"]{display:none!important}
[role="tab"]{height:42px;border-radius:999px!important;padding:0 24px!important;background:transparent;color:var(--flesh)!important;border:0!important;box-shadow:none!important}
[role="tab"]:hover{background:rgba(255,237,209,.2)!important}
[role="tab"]::after{display:none!important}
[role="tab"] *{font-family:var(--disp)!important;font-weight:700!important;font-size:1.05rem!important;color:inherit!important}
[role="tab"][aria-selected="true"]{background:var(--flesh)!important;color:var(--blue)!important}
.cx{width:100%;max-width:1120px;margin:0 auto;padding:0 clamp(18px,4vw,40px);box-sizing:border-box}
.h1{font-family:var(--disp);font-weight:700;color:var
