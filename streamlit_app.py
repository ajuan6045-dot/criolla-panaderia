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
def img_uri(name: str, recolor_to: str | None = None) -> str:
    """Incrusta la imagen como data URI (no depende del servidor de estáticos).
    Conserva las medidas exactas del viewBox para evitar cualquier distorsión en los SVG."""
    f = IMG_DIR / name
    if not f.exists():
        return S + "img/" + name
    data = f.read_bytes()
    if f.suffix == ".svg":
        t = data.decode("utf-8")
        m = re.search(r'viewBox="[-\d.]+ [-\d.]+ ([\d.]+) ([\d.]+)"', t)
        if m and "width=" not in t[: t.index(">")]:
            t = t.replace("<svg ", f'<svg width="{m[1]}" height="{m[2]}" ', 1)
        if recolor_to:
            t = re.sub(
                r'#ffedd1|#ffffff|#fff\b|rgb\(\s*255\s*,\s*237\s*,\s*209\s*\)',
                recolor_to,
                t,
                flags=re.IGNORECASE,
            )
        data = t.encode("utf-8")
    mime = {".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg"}[f.suffix]
    return f"data:{mime};base64," + base64.b64encode(data).decode()


# Reglas de marca:
# - Fondos oscuros (#6E90AA): versiones crema
# - Fondos claros (#FFEDD1 / #FFFFFF): versiones azul
LOGO_H = img_uri("logo-horizontal-crema.svg")
LOGO_HERO = (
    img_uri("logo-azul.svg")
    if (IMG_DIR / "logo-azul.svg").exists()
    else img_uri("logo-crema.svg", recolor_to="#6E90AA")
)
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
.hdr{background:var(--blue);text-align:center;padding:28px 0 30px}
.hdr img{height:54px;width:auto;max-width:90%;object-fit:contain;filter:none}
[data-testid="stRadio"]{background:var(--blue)!important;padding:4px 16px 28px!important;margin:0!important;width:100%!important}
[data-testid="stRadio"] > label{display:none!important}
[data-testid="stRadio"] div[role="radiogroup"]{justify-content:center!important;gap:12px!important;flex-wrap:wrap!important}
[data-testid="stRadio"] label[data-baseweb="radio"]{
  background:transparent!important;border-radius:999px!important;padding:10px 26px!important;margin:0!important;
  color:var(--flesh)!important;cursor:pointer;transition:background .2s,color .2s;border:0!important;box-shadow:none!important
}
[data-testid="stRadio"] label[data-baseweb="radio"] > div:first-child{display:none!important}
[data-testid="stRadio"] label[data-baseweb="radio"] > div:last-child{padding:0!important;margin:0!important}
[data-testid="stRadio"] label[data-baseweb="radio"] p{
  font-family:var(--disp)!important;font-weight:700!important;font-size:1.05rem!important;color:inherit!important;margin:0!important
}
[data-testid="stRadio"] label[data-baseweb="radio"]:hover{background:rgba(255,237,209,.2)!important}
[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked){
  background:var(--flesh)!important;color:var(--blue)!important
}
.cx{width:100%;max-width:1120px;margin:0 auto;padding:0 clamp(18px,4vw,40px);box-sizing:border-box}
.h1{font-family:var(--disp);font-weight:700;color:var(--blue);line-height:1.06}
.eyebrow{font-family:var(--disp);color:#9c8760;letter-spacing:.14em;text-transform:uppercase;font-size:.85rem;margin-bottom:14px}
.lead,.sub{font-family:var(--txt);font-size:1.08rem;line-height:1.75;max-width:34em}
.hero{padding:clamp(36px,7vw,84px) 0}
.hero-grid{display:grid;grid-template-columns:1.1fr .9fr;gap:clamp(24px,5vw,64px);align-items:center}
.hero .h1{font-size:clamp(2.2rem,5.4vw,4rem)}.hero .lead{margin-top:22px}
.chip{display:inline-block;margin:26px 10px 0 0;padding:9px 22px;border-radius:999px;font-family:var(--disp);font-weight:700;
  border:2px solid var(--blue);color:var(--blue)}
.chip.off{opacity:.55}
.hero-card{background:var(--flesh);border:2.5px solid var(--blue);border-radius:36px;padding:clamp(28px,5vw,56px);
  display:flex;align-items:center;justify-content:center;box-shadow:0 24px 50px -28px rgba(110,144,170,.75)}
.hero-card img{display:block;width:100%;max-width:340px;height:auto;object-fit:contain;filter:none}
.sec{padding:clamp(44px,7vw,88px) 0}
.mog{background:var(--khaki)}.mog .h1{color:var(--flesh);font-size:clamp(2rem,4.6vw,3.4rem)}.mog .sub{color:#2b2418;margin-top:14px}
.mog-grid{display:grid;grid-template-columns:1fr 280px;gap:40px;align-items:center}
.mog-ico{background:var(--flesh);border-radius:50%;aspect-ratio:1;display:flex;align-items:center;justify-content:center}
.mog-ico img{display:block;width:62%;height:auto;object-fit:contain}
.vals{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:22px;margin-top:34px}
.val{background:var(--flesh);border-radius:28px;padding:30px 26px}
.val img{height:64px;width:auto;object-fit:contain;margin-bottom:18px}
.val .h3{font-family:var(--disp);font-weight:700;color:var(--blue);font-size:1.35rem;margin-bottom:10px}
.val .p{line-height:1.65}
.sedes-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(300px,1fr));gap:24px;margin-top:34px}
.sede{background:#fff;border-radius:28px;overflow:hidden;box-shadow:0 16px 36px -24px rgba(110,144,170,.75);display:flex;flex-direction:column}
.sede iframe{width:100%;height:280px;border:0;display:block}
.sede-info{padding:22px 24px 24px;display:flex;flex-direction:column;gap:8px;flex:1}
.sede-info .h3{font-family:var(--disp);font-weight:700;color:var(--blue);font-size:1.3rem}
.sede-info .dir{font-size:1rem;line-height:1.5;color:var(--ink)}
.sede-btn{display:inline-block;align-self:flex-start;margin-top:8px;padding:8px 18px;border-radius:999px;
  font-family:var(--disp);font-weight:700;font-size:.92rem;background:var(--flesh);color:var(--blue)!important;
  text-decoration:none!important;transition:background .2s,color .2s}
.sede-btn:hover{background:var(--blue);color:var(--flesh)!important}
.social-box{background:var(--flesh);border-radius:32px;padding:clamp(28px,5vw,48px);text-align:center;margin-top:40px}
.social-box .h2{font-family:var(--disp);font-weight:700;color:var(--blue);font-size:clamp(1.5rem,3.2vw,2.2rem)}
.social-box .sub{margin:10px auto 22px}
.ig-btn{display:inline-flex;align-items:center;gap:10px;padding:12px 26px;border-radius:999px;background:var(--blue);
  color:var(--flesh)!important;font-family:var(--disp);font-weight:700;font-size:1.05rem;text-decoration:none!important;
  transition:transform .2s,box-shadow .2s}
.ig-btn:hover{transform:translateY(-2px);box-shadow:0 12px 24px -14px rgba(110,144,170,.95)}
.band{background:linear-gradient(rgba(110,144,170,.8),rgba(110,144,170,.8)),url(/app/static/img/patron.jpg) center/cover;
  padding:clamp(56px,9vw,110px) 0;text-align:center}
.band .q{font-family:var(--disp);font-weight:700;color:var(--flesh);font-size:clamp(1.6rem,4vw,2.8rem);line-height:1.2;max-width:19em;margin:0 auto}
.band .s{color:var(--water);margin-top:16px;font-size:1.05rem}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:22px;padding:28px 0 clamp(48px,7vw,96px)}
.card{display:block;background:#fff;border-radius:28px;overflow:hidden;transition:transform .25s,box-shadow .25s;color:inherit}
a.card,a.card:hover{text-decoration:none!important;color:inherit!important}
a.card:hover{transform:translateY(-4px);box-shadow:0 18px 36px -20px rgba(110,144,170,.9)}
.card img.ph{width:100%;aspect-ratio:4/5;object-fit:cover;display:block}
.card .cap{padding:16px 20px 20px}
.card .n{font-family:var(--disp);font-weight:700;color:var(--blue);font-size:1.2rem}
.card .d{font-size:.95rem;margin-top:4px;line-height:1.5}
.ico{aspect-ratio:4/5;display:flex;align-items:center;justify-content:center;background:var(--water)}
.ico img{display:block;width:42%;height:auto;object-fit:contain;opacity:.85}
.gal-top{padding:clamp(36px,6vw,72px) 0 6px}
.gal-top .h1{font-size:clamp(2rem,4.6vw,3.4rem)}.gal-top .sub{margin-top:12px}
.soon{padding:clamp(60px,10vw,120px) 0;text-align:center}
.soon img{height:90px;width:auto;object-fit:contain;margin-bottom:18px;filter:none}
.soon .h1{font-size:clamp(2rem,4.6vw,3.4rem)}.soon .sub{margin:12px auto}
.pie{background:var(--blue);color:var(--flesh);padding:34px 0;text-align:center}
.pie img{height:56px;width:auto;object-fit:contain;display:block;margin:0 auto 10px;filter:none}
.pie .t{font-family:var(--disp);font-weight:700;font-size:1.1rem}.pie .c{font-size:.85rem;opacity:.85;margin-top:6px}
.pie .ig-pie{display:inline-flex;align-items:center;gap:6px;margin-top:14px;color:var(--flesh)!important;
  font-family:var(--disp);font-weight:700;font-size:.95rem;text-decoration:none!important;opacity:.92}
.pie .ig-pie:hover{opacity:1;text-decoration:underline!important}
@media(max-width:820px){.hero-grid,.mog-grid{grid-template-columns:1fr}.hero-card{order:-1;padding:24px}
  .hero-card img{max-width:200px}.mog-ico{max-width:220px}.hdr img{height:42px;width:auto}}
"""
# La opción "Domicilios" (3.ª) queda deshabilitada mientras DOMICILIOS_ACTIVO sea False
OFF = "" if DOMICILIOS_ACTIVO else '[data-testid="stRadio"] label[data-baseweb="radio"]:nth-child(3){pointer-events:none;opacity:.5}'


def h(*partes: str) -> None:
    """Renderiza HTML en una sola línea (evita que Markdown lo interprete)."""
    st.markdown("".join(partes), unsafe_allow_html=True)


def esc(x: str) -> str:
    return html.escape(x, quote=True)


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
h(f'<div class="hdr"><img src="{LOGO_H}" alt="Criolla panadería"></div>')

pagina = st.radio(
    "Navegación",
    ["Inicio", "Galería", "Domicilios"],
    horizontal=True,
    label_visibility="collapsed",
)

# ═══ INICIO ═══
if pagina == "Inicio":
    h('<section class="hero"><div class="cx hero-grid"><div>',
      '<div class="eyebrow">Es hora de un pan a la Criolla</div>',
      '<div class="h1">Hacemos pan a nuestra propia manera.</div>',
      '<div class="lead">Pan de masa madre a un precio accesible, aliñado con productos naturales para ofrecer '
      'texturas y sabores que se alejan de lo europeo. Porque el pan es de todxs, todos los días.</div>',
      '<span class="chip off">Domicilios · Pronto</span></div>',
      f'<div class="hero-card"><img src="{LOGO_HERO}" alt="Criolla panadería"></div></div></section>')
    h('<section class="sec mog"><div class="cx mog-grid"><div><div class="h1">Mogolla a la Criolla</div>',
      '<div class="sub">En Criolla, las mogollas son la base. Tienen un proceso de fermentación de 24 horas y un '
      'horneo de 2. Aseguramos que una mordida es el balance perfecto entre suavidad y naturalidad.</div></div>',
      f'<div class="mog-ico"><img src="{MOGOLLA}" alt="Mogolla"></div></div></section>')
    tarjetas = [("sombrero.png", "Pan para todxs",
                 "Democratizamos el pan: calidad a un precio accesible, presente en tu cotidianidad."),
                ("batidora.png", "Masa madre, a lo criollo",
                 "Aliñamos el pan con productos naturales para crear texturas y sabores propios."),
                ("mogolla.png", "24 horas de paciencia",
                 "Fermentación lenta y horneo cuidadoso para una mordida suave y natural.")]
    h('<section class="sec" style="background:#fff"><div class="cx"><div class="eyebrow">Lo que nos define</div>',
      '<div class="h1" style="font-size:clamp(1.8rem,3.8vw,2.8rem)">Pan con propósito, sabor de casa.</div><div class="vals">',
      "".join(f'<div class="val"><img src="{img_uri(i)}" alt=""><div class="h3">{t}</div><div class="p">{d}</div></div>'
              for i, t, d in tarjetas), '</div></div></section>')

    # Sedes y mapas + Instagram
    sedes = [
        ("Sede Calle 67", "Cl. 67 #65a 28, Bogotá"),
        ("Sede Carrera 25", "Cra. 25 #70 - 66, Bogotá"),
    ]
    h('<section class="sec"><div class="cx">',
      '<div class="eyebrow">Visítanos en Bogotá</div>',
      '<div class="h1" style="font-size:clamp(1.8rem,3.8vw,2.8rem)">Nuestras sedes</div>',
      '<div class="sedes-grid">',
      "".join(mapa_sede(nombre, direccion) for nombre, direccion in sedes),
      '</div>',
      '<div class="social-box" style="background:#fff">',
      '<div class="eyebrow">Redes sociales</div>',
      '<div class="h2">Síguenos en Instagram</div>',
      '<div class="sub">Mira los panes recién salidos del horno, novedades y antojos del día.</div>',
      f'<a class="ig-btn" href="https://www.instagram.com/criollapanaderia/" target="_blank" rel="noopener noreferrer">'
      f'{IG_SVG}<span>@criollapanaderia</span></a>',
      '</div></div></section>')

    h('<section class="band"><div class="cx"><div class="q">Qué aburrido debe ser tomarse algo caliente sin comerse un pan.</div>',
      '<div class="s">Enriquecido con amor.</div></div></section>')

# ═══ GALERÍA ═══
elif pagina == "Galería":
    items = cargar_galeria()
    if items:
        celdas = "".join(
            f'<a class="card" href="{it["src"]}" target="_blank"><img class="ph" loading="lazy" src="{it["src"]}" '
            f'alt="{esc(it["nombre"])}"><div class="cap"><div class="n">{esc(it["nombre"])}</div>'
            + (f'<div class="d">{esc(it["descripcion"])}</div>' if it["descripcion"] else "") + "</div></a>"
            for it in items)
    else:  # marcadores mientras se definen productos y fotos
        celdas = "".join(
            f'<div class="card"><div class="ico"><img src="{img_uri(i + ".png")}" alt=""></div><div class="cap">'
            '<div class="n">Próximamente</div><div class="d">Aquí irá la foto de un producto.</div></div></div>'
            for i in ["mogolla", "batidora", "sombrero"] * 2)
    h('<div class="cx"><div class="gal-top"><div class="h1">Galería</div><div class="sub">Nuestros panes, de cerca.</div></div>',
      f'<div class="grid">{celdas}</div></div>')

# ═══ DOMICILIOS (deshabilitada) ═══
elif pagina == "Domicilios":
    h(f'<div class="cx soon"><img src="{ISO_AZUL}" alt=""><div class="h1">Domicilios</div>',
      '<div class="sub">Muy pronto llevaremos el pan hasta tu puerta.</div></div>')

h(f'<div class="pie"><img src="{ISO_CREMA}" alt="Criolla"><div class="t">Criolla panadería</div>',
  '<div class="c">Hacemos pan a nuestra propia manera · Enriquecido con amor</div>',
  f'<a class="ig-pie" href="https://www.instagram.com/criollapanaderia/" target="_blank" rel="noopener noreferrer">'
  f'{IG_SVG}<span>@criollapanaderia</span></a></div>')
