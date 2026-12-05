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

st.set_page_config(
    page_title="Criolla Panadería",
    page_icon="static/img/favicon.png",
    layout="wide",
    initial_sidebar_state="collapsed",
)

S = "/app/static/"  # carpeta static/ servida por Streamlit (enableStaticServing)
IMG_DIR = Path(__file__).parent / "static" / "img"
MIME_TYPES = {
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
}


@cache
def img_uri(name: str) -> str:
    """Incrusta la imagen como data URI conservando su proporción exacta."""
    f = IMG_DIR / name
    if not f.exists():
        return S + "img/" + name
    data = f.read_bytes()
    ext = f.suffix.lower()
    if ext == ".svg":
        t = data.decode("utf-8")
        m = re.search(r'viewBox="[-\d.]+ [-\d.]+ ([\d.]+) ([\d.]+)"', t)
        if m and "width=" not in t[: t.index(">")]:
            t = t.replace("<svg ", f'<svg width="{m[1]}" height="{m[2]}" ', 1)
        data = t.encode("utf-8")
    mime = MIME_TYPES.get(ext, "application/octet-stream")
    return f"data:{mime};base64," + base64.b64encode(data).decode()


def buscar_asset(*stems: str) -> str | None:
    """Detecta automáticamente un archivo exportado (svg/png/webp) en static/img/."""
    for stem in stems:
        for ext in (".svg", ".png", ".webp"):
            if (IMG_DIR / f"{stem}{ext}").exists():
                return img_uri(f"{stem}{ext}")
    return None


# Activos oficiales (Manual de imagen Criolla Panadería):
# - Sobre fondos claros (Water #D1EBFF, Flesh #FFEDD1, #FFFFFF): versión positiva en Shadow Blue (#6E90AA)
# - Sobre fondos oscuros (Shadow Blue #6E90AA, Khaki #BFAB8C): versión negativa en Flesh (#FFEDD1)
LOGO_HORIZ_FILE = buscar_asset("logo-horizontal-azul")
LOGO_MASTER_FILE = buscar_asset("logo-master-azul", "logo-master", "logo-vertical-azul", "logo-vertical")
ISO_AZUL = img_uri("isotipo-azul.svg")    # Positivo (contorno #6E90AA)
ISO_CREMA = img_uri("isotipo-crema.svg")  # Negativo (relleno #FFEDD1)
MOGOLLA = img_uri("mogolla.png")

IG_SVG = (
    '<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
    'stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
    '<rect x="2" y="2" width="20" height="20" rx="5" ry="5"></rect>'
    '<path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"></path>'
    '<line x1="17.5" y1="6.5" x2="17.51" y2="6.5"></line></svg>'
)

# Elemento gráfico de espiga (pág. 2 del manual: Khaki #BFAB8C sobre Water #D1EBFF)
ESPIGA_SVG = (
    '<svg class="espiga" viewBox="0 0 120 160" fill="#BFAB8C" aria-hidden="true">'
    '<rect x="56" y="54" width="8" height="106" rx="4"/>'
    '<path d="M60 4 C76 18 76 44 60 58 C44 44 44 18 60 4 Z"/>'
    '<path d="M56 76 C30 78 14 62 10 42 C32 40 50 54 56 76 Z"/>'
    '<path d="M64 76 C90 78 106 62 110 42 C88 40 70 54 64 76 Z"/>'
    '<path d="M56 114 C28 116 10 100 6 78 C30 76 48 92 56 114 Z"/>'
    '<path d="M64 114 C92 116 110 100 114 78 C90 76 72 92 64 114 Z"/>'
    '</svg>'
)

# Manual de marca:
# Principales: Shadow Blue #6E90AA · Flesh #FFEDD1
# Secundarios: Khaki #BFAB8C · Water #D1EBFF
# Tipografías explícitas: Cabin (títulos) · Century Gothic (subtítulos y cuerpos de texto)
CSS = """
@import url('https://fonts.googleapis.com/css2?family=Cabin:ital,wght@0,500;0,600;0,700;1,500&family=Didact+Gothic&display=swap');
@font-face{font-family:'Criolla Cabin';font-weight:700;
  src:url(/app/static/fonts/cabin-latin-700-normal.woff2) format('woff2'),local('Cabin Bold'),local('Cabin')}
@font-face{font-family:'Criolla Gothic';font-weight:400;
  src:local('Century Gothic'),local('CenturyGothic'),url(/app/static/fonts/didact-gothic-latin-400-normal.woff2) format('woff2')}
:root{
  --flesh:#FFEDD1;
  --khaki:#BFAB8C;
  --blue:#6E90AA;
  --water:#D1EBFF;
  --ink:#2B2B2B;
  --disp:'Cabin','Criolla Cabin',sans-serif;
  --txt:'Century Gothic','CenturyGothic','Criolla Gothic','Didact Gothic',sans-serif;
  --brand:'Berlin Sans FB Demi','Berlin Sans FB','Cabin','Criolla Cabin',sans-serif;
}
html{scroll-behavior:smooth}
#MainMenu,footer,[data-testid="stHeader"],[data-testid="stToolbar"],[data-testid="stDecoration"]{display:none!important}
.stApp{background:var(--flesh);font-family:var(--txt);color:var(--ink)}
.block-container{padding:0!important;max-width:100%!important}
[data-testid="stVerticalBlock"]{gap:0!important}

/* ── Encabezado color Water (#D1EBFF) con logo positivo (#6E90AA) y área de respeto ── */
.hdr{background:var(--water);display:flex;justify-content:center;padding:30px 16px 12px}
.logo-horiz{
  display:inline-flex;align-items:center;gap:16px;padding:18px 24px;
  color:var(--blue);filter:none;user-select:none
}
.logo-horiz img.file{height:62px;width:auto;max-width:86vw;object-fit:contain;display:block;filter:none}
.logo-horiz img.iso{height:58px;width:auto;object-fit:contain;display:block;filter:none;flex-shrink:0}
.logo-horiz .stack{display:flex;flex-direction:column;align-items:center;line-height:1}
.logo-horiz .brand{font-family:var(--brand);font-weight:700;font-size:2.4rem;color:var(--blue);line-height:.9;letter-spacing:.01em}
.logo-horiz .sub{font-family:var(--txt);font-style:italic;font-size:1.08rem;color:var(--blue);line-height:1.1;letter-spacing:.08em;margin-top:3px}

/* ── Navegación instantánea sobre el banner Water (#D1EBFF), estética y SIN línea roja ── */
[data-testid="stTabs"],
[data-testid="stTabs"] [data-baseweb="tabs"]{background:var(--water)!important}
[data-testid="stTabs"] [role="tablist"]{
  background:#fff!important;
  width:fit-content!important;
  max-width:calc(100% - 32px)!important;
  margin:18px auto 30px!important;
  padding:6px!important;
  border-radius:999px!important;
  border:1.5px solid rgba(110,144,170,.26)!important;
  box-shadow:0 14px 30px -18px rgba(110,144,170,.55)!important;
  justify-content:center!important;
  align-items:center!important;
  gap:6px!important;
  overflow:visible!important;
}
[data-testid="stTabs"] [role="tablist"]::before,
[data-testid="stTabs"] [role="tablist"]::after,
[data-testid="stTabs"] [role="tablist"] div:empty,
[data-testid="stTabs"] [role="tablist"] [aria-hidden="true"],
[data-testid="stTabs"] [data-baseweb="tabs"] > div:empty,
[data-testid="stTabs"] [data-baseweb="tabs"] > [aria-hidden="true"],
[data-testid="stTabs"] [data-baseweb="tab-highlight"],
[data-testid="stTabs"] [data-baseweb="tab-border"],
[data-baseweb="tab-highlight"],
[data-baseweb="tab-border"]{
  display:none!important;visibility:hidden!important;opacity:0!important;
  height:0!important;width:0!important;background:transparent!important;border:0!important
}
[data-testid="stTabs"] [role="tab"]{
  height:42px!important;
  padding:0 28px!important;
  border-radius:999px!important;
  background:transparent!important;
  color:var(--blue)!important;
  border:0!important;
  border-bottom:0!important;
  box-shadow:none!important;
  outline:none!important;
  transition:background .2s ease,color .2s ease,box-shadow .2s ease!important;
}
[data-testid="stTabs"] [role="tab"]::before,
[data-testid="stTabs"] [role="tab"]::after{display:none!important;content:none!important}
[data-testid="stTabs"] [role="tab"] *{
  font-family:var(--disp)!important;font-weight:700!important;font-size:1.02rem!important;color:inherit!important
}
[data-testid="stTabs"] [role="tab"]:hover{background:var(--flesh)!important;color:var(--blue)!important}
[data-testid="stTabs"] [role="tab"][aria-selected="true"]{
  background:var(--blue)!important;
  color:var(--flesh)!important;
  border:0!important;
  border-bottom:0!important;
  box-shadow:0 8px 18px -10px rgba(110,144,170,.9)!important;
}
@keyframes criollaFade{
  from{opacity:0;transform:translateY(8px)}
  to{opacity:1;transform:translateY(0)}
}
[data-testid="stTabs"] [role="tabpanel"]{
  background:var(--flesh)!important;
  padding:0!important;
  border-top:1.5px solid rgba(110,144,170,.2);
  animation:criollaFade .2s cubic-bezier(.22,1,.36,1);
}

/* ── Contenedor y tipografía: Cabin para títulos, Century Gothic para subtítulos y textos ── */
.cx{width:100%;max-width:1120px;margin:0 auto;padding:0 clamp(18px,4vw,40px);box-sizing:border-box}
.h1{font-family:var(--disp);font-weight:700;color:var(--blue);line-height:1.08}
.eyebrow{font-family:var(--txt);font-weight:700;color:var(--blue);letter-spacing:.14em;text-transform:uppercase;
  font-size:.86rem;margin-bottom:14px;opacity:.9}
.lead,.sub-txt{font-family:var(--txt);font-size:1.08rem;line-height:1.75;max-width:36em;color:var(--ink)}

/* ── Hero + Logo Máster vertical (Shadow Blue #6E90AA, sin recuadro, con área de respeto) ── */
.hero{padding:clamp(38px,7vw,84px) 0}
.hero-grid{display:grid;grid-template-columns:1.08fr .92fr;gap:clamp(28px,5vw,64px);align-items:center}
.hero .h1{font-size:clamp(2.25rem,5.2vw,3.95rem)}
.hero .lead{margin-top:20px}
.chips{display:flex;flex-wrap:wrap;gap:10px;margin-top:26px}
.chip{display:inline-flex;align-items:center;padding:9px 22px;border-radius:999px;font-family:var(--disp);font-weight:700;
  font-size:.96rem;border:2px solid var(--blue);color:var(--blue)!important;text-decoration:none!important;transition:background .2s,color .2s}
.chip.cta{background:var(--blue);color:var(--flesh)!important}
.chip.cta:hover{background:var(--water);color:var(--blue)!important;border-color:var(--blue)}
.chip.off{opacity:.58;cursor:default}

.logo-master{
  display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;
  width:clamp(260px,34vw,380px);margin:0 auto;padding:28px 20px;
  background:transparent;border:0;box-shadow:none;user-select:none
}
.logo-master img.file{display:block;width:100%;height:auto;object-fit:contain;filter:none}
.logo-master img.iso{display:block;width:50%;height:auto;object-fit:contain;filter:none;margin-bottom:10px}
.logo-master .brand{
  font-family:var(--brand);font-weight:700;color:var(--blue);
  font-size:clamp(4rem,6.8vw,5.6rem);line-height:.92;letter-spacing:.005em;white-space:nowrap
}
.logo-master .sub{
  font-family:var(--txt);font-style:italic;font-weight:400;color:var(--blue);
  font-size:clamp(1.75rem,3vw,2.45rem);line-height:1.1;letter-spacing:.05em;margin-top:4px;white-space:nowrap
}

/* ── Sección Mogolla (Secundario Khaki #BFAB8C + Flesh #FFEDD1) ── */
.sec{padding:clamp(46px,7vw,88px) 0}
.mog{background:var(--khaki)}
.mog .eyebrow{color:var(--flesh);opacity:.95}
.mog .h1{color:var(--flesh);font-size:clamp(2rem,4.6vw,3.4rem)}
.mog .sub-txt{color:#2B2B2B;margin-top:14px}
.mog-grid{display:grid;grid-template-columns:1fr 270px;gap:40px;align-items:center}
.mog-ico{background:var(--flesh);border-radius:50%;aspect-ratio:1;display:flex;align-items:center;justify-content:center}
.mog-ico img{display:block;width:62%;height:auto;object-fit:contain}

/* ── Valores / Propósito (Blanco interior con acentos Flesh y Water según manual) ── */
.sec-white{background:#fff}
.vals{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:22px;margin-top:34px}
.val{background:var(--flesh);border-radius:28px;padding:30px 26px}
.val.water{background:var(--water)}
.val img{height:64px;width:auto;object-fit:contain;margin-bottom:18px;display:block}
.val .h3{font-family:var(--disp);font-weight:700;color:var(--blue);font-size:1.35rem;margin-bottom:10px}
.val .p{font-family:var(--txt);line-height:1.65;color:var(--ink)}

/* ── Franja Editorial (Water #D1EBFF + Espiga Khaki #BFAB8C) ── */
.story-strip{background:var(--water);padding:clamp(34px,5vw,56px) 0}
.story-inner{display:grid;grid-template-columns:88px 1fr;gap:28px;align-items:center}
.espiga{width:76px;height:auto;display:block;margin:0 auto}
.story-quote{font-family:var(--disp);font-weight:700;color:var(--blue);font-size:clamp(1.35rem,3vw,2rem);line-height:1.25}
.story-sub{font-family:var(--txt);color:var(--ink);margin-top:8px;font-size:1.02rem;line-height:1.65}

/* ── Sedes con mapas interactivos + Instagram ── */
.sedes-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:24px;margin-top:34px}
.sede{background:#fff;border-radius:28px;overflow:hidden;border:1.5px solid rgba(110,144,170,.18);
  box-shadow:0 16px 36px -24px rgba(110,144,170,.75);display:flex;flex-direction:column}
.sede iframe{width:100%;height:280px;border:0;display:block}
.sede-info{padding:22px 24px 24px;display:flex;flex-direction:column;gap:8px;flex:1}
.sede-info .h3{font-family:var(--disp);font-weight:700;color:var(--blue);font-size:1.3rem;letter-spacing:.02em}
.sede-info .dir{font-family:var(--txt);font-size:1rem;line-height:1.5;color:var(--ink)}
.sede-btn{display:inline-block;align-self:flex-start;margin-top:8px;padding:9px 20px;border-radius:999px;
  font-family:var(--disp);font-weight:700;font-size:.92rem;background:var(--flesh);color:var(--blue)!important;
  text-decoration:none!important;transition:background .2s,color .2s}
.sede-btn:hover{background:var(--blue);color:var(--flesh)!important}

.social-box{background:#fff;border-radius:32px;padding:clamp(30px,5vw,50px);text-align:center;margin-top:42px;
  border:1.5px solid rgba(110,144,170,.18)}
.social-box .h2{font-family:var(--disp);font-weight:700;color:var(--blue);font-size:clamp(1.6rem,3.4vw,2.35rem)}
.social-box .sub-txt{margin:10px auto 18px}
.ig-tags{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;margin-bottom:24px}
.ig-tag{padding:6px 14px;border-radius:999px;background:var(--water);color:var(--blue);
  font-family:var(--txt);font-weight:700;font-size:.86rem}
.ig-btn{display:inline-flex;align-items:center;gap:10px;padding:12px 28px;border-radius:999px;background:var(--blue);
  color:var(--flesh)!important;font-family:var(--disp);font-weight:700;font-size:1.05rem;text-decoration:none!important;
  transition:transform .2s,box-shadow .2s}
.ig-btn:hover{transform:translateY(-2px);box-shadow:0 12px 24px -14px rgba(110,144,170,.95)}

/* ── Banda de cierre con patrón ── */
.band{background:linear-gradient(rgba(110,144,170,.84),rgba(110,144,170,.84)),url(/app/static/img/patron.jpg) center/cover;
  padding:clamp(56px,9vw,110px) 0;text-align:center}
.band .q{font-family:var(--disp);font-weight:700;color:var(--flesh);font-size:clamp(1.6rem,4vw,2.8rem);
  line-height:1.2;max-width:19em;margin:0 auto}
.band .s{color:var(--water);margin-top:16px;font-size:1.08rem;font-family:var(--txt)}

/* ── Galería ── */
.gal-top{padding:clamp(36px,6vw,72px) 0 6px}
.gal-top .h1{font-size:clamp(2rem,4.6vw,3.4rem)}
.gal-top .sub-txt{margin-top:12px}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:22px;padding:28px 0 clamp(48px,7vw,96px)}
.card{display:block;background:#fff;border-radius:28px;overflow:hidden;transition:transform .25s,box-shadow .25s;color:inherit}
a.card,a.card:hover{text-decoration:none!important;color:inherit!important}
a.card:hover{transform:translateY(-4px);box-shadow:0 18px 36px -20px rgba(110,144,170,.9)}
.card img.ph{width:100%;aspect-ratio:4/5;object-fit:cover;display:block}
.card .cap{padding:16px 20px 20px}
.card .n{font-family:var(--disp);font-weight:700;color:var(--blue);font-size:1.2rem}
.card .d{font-family:var(--txt);font-size:.95rem;margin-top:4px;line-height:1.5;color:var(--ink)}
.ico{aspect-ratio:4/5;display:flex;align-items:center;justify-content:center;background:var(--water)}
.ico img{display:block;width:42%;height:auto;object-fit:contain;opacity:.9}

/* ── Domicilios (Isotipo positivo sobre fondo claro Flesh) ── */
.soon{padding:clamp(60px,10vw,120px) 0;text-align:center}
.soon img{height:92px;width:auto;object-fit:contain;margin-bottom:20px;filter:none}
.soon .h1{font-size:clamp(2rem,4.6vw,3.4rem)}
.soon .sub-txt{margin:12px auto}

/* ── Pie de página (Fondo oscuro Shadow Blue + Isotipo negativo Flesh) ── */
.pie{background:var(--blue);color:var(--flesh);padding:38px 0;text-align:center}
.pie img{height:58px;width:auto;object-fit:contain;display:block;margin:0 auto 12px;filter:none}
.pie .t{font-family:var(--disp);font-weight:700;font-size:1.15rem}
.pie .c{font-family:var(--txt);font-size:.9rem;opacity:.9;margin-top:6px}
.pie .ig-pie{display:inline-flex;align-items:center;gap:7px;margin-top:16px;color:var(--flesh)!important;
  font-family:var(--disp);font-weight:700;font-size:.96rem;text-decoration:none!important;opacity:.95}
.pie .ig-pie:hover{opacity:1;text-decoration:underline!important}

/* Regla de cobranding lista para futuros aliados (mismo tamaño, sin superposición) */
.cobrand{display:inline-flex;align-items:center;gap:28px}
.cobrand img{height:48px;width:auto;object-fit:contain}

@media(max-width:820px){
  .hero-grid,.mog-grid,.story-inner{grid-template-columns:1fr;text-align:left}
  .story-inner{text-align:center}
  .logo-master{order:-1;width:min(280px,82vw);padding:16px 12px}
  .mog-ico{max-width:220px;margin:0 auto}
  .logo-horiz img.iso{height:46px}
  .logo-horiz .brand{font-size:1.9rem}
  .logo-horiz .sub{font-size:.92rem}
  [data-testid="stTabs"] [role="tab"]{padding:0 18px!important;height:38px!important}
  [data-testid="stTabs"] [role="tab"] *{font-size:.94rem!important}
}
"""

# La pestaña "Domicilios" (3.ª) queda deshabilitada mientras DOMICILIOS_ACTIVO sea False
OFF = "" if DOMICILIOS_ACTIVO else (
    '[data-testid="stTabs"] [role="tablist"] button[role="tab"]:nth-of-type(3)'
    '{pointer-events:none!important;opacity:.42!important}'
)


def h(*partes: str) -> None:
    """Renderiza HTML en una sola línea (evita que Markdown lo interprete)."""
    st.markdown("".join(partes), unsafe_allow_html=True)


def esc(x: str) -> str:
    return html.escape(x, quote=True)


def render_logo_horizontal() -> str:
    """Logo alineado a la izquierda en positivo (#6E90AA) sobre fondo Water (#D1EBFF)."""
    if LOGO_HORIZ_FILE:
        inner = f'<img class="file" src="{LOGO_HORIZ_FILE}" alt="Criolla panadería">'
    else:
        inner = (
            f'<img class="iso" src="{ISO_AZUL}" alt="">'
            '<span class="stack"><span class="brand">Criolla</span>'
            '<span class="sub">panadería</span></span>'
        )
    return f'<div class="logo-horiz" role="img" aria-label="Criolla panadería">{inner}</div>'


def render_logo_master() -> str:
    """Logo Máster vertical en positivo (#6E90AA) sobre fondo Flesh (#FFEDD1), sin recuadro."""
    if LOGO_MASTER_FILE:
        inner = f'<img class="file" src="{LOGO_MASTER_FILE}" alt="Criolla panadería">'
    else:
        inner = (
            f'<img class="iso" src="{ISO_AZUL}" alt="">'
            '<span class="brand">Criolla</span>'
            '<span class="sub">panadería</span>'
        )
    return f'<div class="logo-master" role="img" aria-label="Criolla panadería">{inner}</div>'


def mapa_sede(titulo: str, direccion: str) -> str:
    q = quote_plus(direccion)
    embed_url = f"https://maps.google.com/maps?q={q}&t=&z=16&ie=UTF8&iwloc=&output=embed"
    maps_url = f"https://www.google.com/maps/search/?api=1&query={q}"
    return (
        f'<div class="sede">'
        f'<iframe loading="lazy" referrerpolicy="no-referrer-when-downgrade" src="{embed_url}" '
        f'title="Mapa {esc(titulo)}"></iframe>'
        f'<div class="sede-info"><div class="h3">{esc(titulo)}</div>'
        f'<div class="dir">{esc(direccion)}</div>'
        f'<a class="sede-btn" href="{maps_url}" target="_blank" rel="noopener noreferrer">Abrir en Google Maps</a>'
        f'</div></div>'
    )


st.markdown(f"<style>{CSS}{OFF}</style>", unsafe_allow_html=True)

# ═══ ENCABEZADO (WATER #D1EBFF) ═══
h(f'<header class="hdr">{render_logo_horizontal()}</header>')

# ═══ NAVEGACIÓN INSTANTÁNEA (sin recargar la página ni línea roja) ═══
t_inicio, t_galeria, t_dom = st.tabs(["Inicio", "Galería", "Domicilios"])

# ═══ INICIO ═══
with t_inicio:
    h(
        '<section class="hero"><div class="cx hero-grid"><div>',
        '<div class="eyebrow">Es hora de un pan a la Criolla</div>',
        '<div class="h1">Hacemos pan a nuestra propia manera.</div>',
        '<div class="lead">Nacemos desde la democratización del pan: masa madre a un precio accesible, '
        'aliñada con productos naturales para ofrecer texturas y sabores propios que se alejan de lo europeo '
        'y acompañan tu cotidianidad.</div>',
        '<div class="chips">',
        '<a class="chip cta" href="#sedes">Nuestras sedes</a>',
        '<span class="chip off">Domicilios · Pronto</span>',
        '</div></div>',
        render_logo_master(),
        '</div></section>',
    )

    h(
        '<section class="sec mog"><div class="cx mog-grid"><div>',
        '<div class="eyebrow">Nuestra base</div>',
        '<div class="h1">Mogolla a la Criolla</div>',
        '<div class="sub-txt">En Criolla, las mogollas son la base. Tienen un proceso de fermentación de 24 horas '
        'y un horneo de 2. Aseguramos que una mordida es el balance perfecto entre suavidad y naturalidad.</div></div>',
        f'<div class="mog-ico"><img src="{MOGOLLA}" alt="Mogolla a la Criolla"></div></div></section>',
    )

    tarjetas = [
        ("sombrero.png", "Pan para la cotidianidad",
         "Democratizamos el pan con una propuesta de precio-calidad pensada para estar presente todos los días.", ""),
        ("batidora.png", "Masa madre, a lo criollo",
         "Aliñamos el pan con productos naturales para lograr texturas y sabores propios que se alejan de lo europeo.", "water"),
        ("mogolla.png", "24 horas de paciencia",
         "Fermentación lenta de 24 horas y horneo de 2 para lograr el balance perfecto entre suavidad y naturalidad.", ""),
    ]
    h(
        '<section class="sec sec-white"><div class="cx"><div class="eyebrow">Lo que nos define</div>',
        '<div class="h1" style="font-size:clamp(1.85rem,3.8vw,2.85rem)">Una muestra de cariño, a la Criolla.</div>',
        '<div class="vals">',
        "".join(
            f'<div class="val {cls}"><img src="{img_uri(img)}" alt=""><div class="h3">{titulo}</div>'
            f'<div class="p">{desc}</div></div>'
            for img, titulo, desc, cls in tarjetas
        ),
        '</div></div></section>',
    )

    h(
        '<section class="story-strip"><div class="cx story-inner">',
        ESPIGA_SVG,
        '<div><div class="story-quote">Llévanos contigo a donde vayas: el tardeo y la tertulia son mejores con pan.</div>',
        '<div class="story-sub">Un proyecto social alrededor del pan criollo, hecho con ingredientes naturales y oficio paciente.</div></div>',
        '</div></section>',
    )

    sedes = [
        ("SEDE J.J VARGAS", "Cl. 67 #65a 28, Bogotá"),
        ("SEDE ALCAZARES", "Cra. 25 #70 - 66, Bogotá"),
    ]
    h(
        '<section id="sedes" class="sec"><div class="cx">',
        '<div class="eyebrow">Visítanos en Bogotá</div>',
        '<div class="h1" style="font-size:clamp(1.85rem,3.8vw,2.85rem)">Nuestras sedes</div>',
        '<div class="sedes-grid">',
        "".join(mapa_sede(nombre, direccion) for nombre, direccion in sedes),
        '</div>',
        '<div class="social-box">',
        '<div class="eyebrow">Redes sociales</div>',
        '<div class="h2">Síguenos en Instagram</div>',
        '<div class="sub-txt">Compartimos el día a día del horno: nuestros procesos, equipo, clientes y productos recién salidos.</div>',
        '<div class="ig-tags">'
        '<span class="ig-tag">Procesos</span><span class="ig-tag">Equipo</span>'
        '<span class="ig-tag">Clientes</span><span class="ig-tag">Productos</span>'
        '</div>',
        f'<a class="ig-btn" href="https://www.instagram.com/criollapanaderia/" target="_blank" rel="noopener noreferrer">'
        f'{IG_SVG}<span>@criollapanaderia</span></a>',
        '</div></div></section>',
    )

    h(
        '<section class="band"><div class="cx">',
        '<div class="q">Qué aburrido debe ser tomarse algo caliente sin comerse un pan.</div>',
        '<div class="s">Enriquecido con amor.</div></div></section>',
    )

# ═══ GALERÍA ═══
with t_galeria:
    items = cargar_galeria()
    if items:
        celdas = "".join(
            f'<a class="card" href="{it["src"]}" target="_blank" rel="noopener noreferrer">'
            f'<img class="ph" loading="lazy" src="{it["src"]}" alt="{esc(it["nombre"])}">'
            f'<div class="cap"><div class="n">{esc(it["nombre"])}</div>'
            + (f'<div class="d">{esc(it["descripcion"])}</div>' if it["descripcion"] else "")
            + "</div></a>"
            for it in items
        )
    else:
        celdas = "".join(
            f'<div class="card"><div class="ico"><img src="{img_uri(i + ".png")}" alt=""></div><div class="cap">'
            '<div class="n">Próximamente</div><div class="d">Aquí irá la foto de un producto.</div></div></div>'
            for i in ["mogolla", "batidora", "sombrero"] * 2
        )
    h(
        '<div class="cx"><div class="gal-top"><div class="eyebrow">Nuestros productos</div>'
        '<div class="h1">Galería</div><div class="sub-txt">Nuestros panes, de cerca.</div></div>',
        f'<div class="grid">{celdas}</div></div>',
    )

# ═══ DOMICILIOS (deshabilitada) ═══
with t_dom:
    h(
        f'<div class="cx soon"><img src="{ISO_AZUL}" alt="Criolla panadería"><div class="h1">Domicilios</div>',
        '<div class="sub-txt">Muy pronto llevaremos el pan hasta tu puerta.</div></div>',
    )

# ═══ PIE DE PÁGINA ═══
h(
    f'<footer class="pie"><img src="{ISO_CREMA}" alt="Criolla panadería">'
    '<div class="t">Criolla panadería</div>',
    '<div class="c">Hacemos pan a nuestra propia manera · Enriquecido con amor</div>',
    f'<a class="ig-pie" href="https://www.instagram.com/criollapanaderia/" target="_blank" rel="noopener noreferrer">'
    f'{IG_SVG}<span>@criollapanaderia</span></a></footer>',
)
