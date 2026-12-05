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
.hdr{background:var(--blue);text-align:center;padding:22px 0 14px}
.hdr img{height:54px}
[role="tablist"]{background:var(--blue)!important;justify-content:center;gap:8px;padding:0 16px 20px!important;border:0!important;box-shadow:none!important}
[role="tablist"]::after{display:none!important}
[role="tab"]{height:42px;border-radius:999px!important;padding:0 24px!important;background:transparent;color:var(--flesh)!important;border:0!important}
[role="tab"]:hover{background:rgba(255,237,209,.2)!important}
[role="tab"]::after{display:none!important}
[role="tab"] *{font-family:var(--disp)!important;font-weight:700!important;font-size:1.05rem!important;color:inherit!important}
[role="tab"][aria-selected="true"]{background:var(--flesh)!important;color:var(--blue)!important}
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
.hero-card{background:var(--blue);border-radius:36px;padding:clamp(28px,5vw,56px);display:flex;align-items:center;justify-content:center;
  box-shadow:0 24px 50px -24px rgba(110,144,170,.8)}
.hero-card img{display:block;width:100%;max-width:340px;height:auto}
.sec{padding:clamp(44px,7vw,88px) 0}
.mog{background:var(--khaki)}.mog .h1{color:var(--flesh);font-size:clamp(2rem,4.6vw,3.4rem)}.mog .sub{color:#2b2418;margin-top:14px}
.mog-grid{display:grid;grid-template-columns:1fr 280px;gap:40px;align-items:center}
.mog-ico{background:var(--flesh);border-radius:50%;aspect-ratio:1;display:flex;align-items:center;justify-content:center}.mog-ico img{display:block;width:62%;height:auto}
.vals{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:22px;margin-top:34px}
.val{background:var(--flesh);border-radius:28px;padding:30px 26px}.val img{height:64px;margin-bottom:18px}
.val .h3{font-family:var(--disp);font-weight:700;color:var(--blue);font-size:1.35rem;margin-bottom:10px}
.val .p{line-height:1.65}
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
.ico{aspect-ratio:4/5;display:flex;align-items:center;justify-content:center;background:var(--water)}.ico img{display:block;width:42%;height:auto;opacity:.85}
.gal-top{padding:clamp(36px,6vw,72px) 0 6px}
.gal-top .h1{font-size:clamp(2rem,4.6vw,3.4rem)}.gal-top .sub{margin-top:12px}
.soon{padding:clamp(60px,10vw,120px) 0;text-align:center}.soon img{height:90px;margin-bottom:18px}
.soon .h1{font-size:clamp(2rem,4.6vw,3.4rem)}.soon .sub{margin:12px auto}
.pie{background:var(--blue);color:var(--flesh);padding:34px 0;text-align:center}
.pie img{height:56px;display:block;margin:0 auto 10px}
.pie .t{font-family:var(--disp);font-weight:700;font-size:1.1rem}.pie .c{font-size:.85rem;opacity:.85;margin-top:6px}
@media(max-width:820px){.hero-grid,.mog-grid{grid-template-columns:1fr}.hero-card{order:-1;padding:24px}
  .hero-card img{max-width:200px}.mog-ico{max-width:220px}.hdr img{height:42px}}
"""
# La pestaña "Domicilios" (3.ª) queda deshabilitada mientras DOMICILIOS_ACTIVO sea False
OFF = "" if DOMICILIOS_ACTIVO else '[role="tablist"] [role="tab"]:nth-child(3){pointer-events:none;opacity:.5}'


def h(*partes: str) -> None:
    """Renderiza HTML en una sola línea (evita que Markdown lo interprete)."""
    st.markdown("".join(partes), unsafe_allow_html=True)


def esc(x: str) -> str:
    return html.escape(x, quote=True)


st.markdown(f"<style>{CSS}{OFF}</style>", unsafe_allow_html=True)
h(f'<div class="hdr"><img src="{LOGO_H}" alt="Criolla panadería"></div>')

t_inicio, t_galeria, t_dom = st.tabs(["Inicio", "Galería", "Domicilios"])

# ═══ INICIO ═══
with t_inicio:
    h('<section class="hero"><div class="cx hero-grid"><div>',
      '<div class="eyebrow">Es hora de un pan a la Criolla</div>',
      '<div class="h1">Hacemos pan a nuestra propia manera.</div>',
      '<div class="lead">Pan de masa madre a un precio accesible, aliñado con productos naturales para ofrecer '
      'texturas y sabores que se alejan de lo europeo. Porque el pan es de todxs, todos los días.</div>',
      '<span class="chip off">Domicilios · Pronto</span></div>',
      f'<div class="hero-card"><img src="{LOGO}" alt="Criolla panadería"></div></div></section>')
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
    h('<section class="band"><div class="cx"><div class="q">Qué aburrido debe ser tomarse algo caliente sin comerse un pan.</div>',
      '<div class="s">Enriquecido con amor.</div></div></section>')

# ═══ GALERÍA ═══
with t_galeria:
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
with t_dom:
    h(f'<div class="cx soon"><img src="{ISO_AZUL}" alt=""><div class="h1">Domicilios</div>',
      '<div class="sub">Muy pronto llevaremos el pan hasta tu puerta.</div></div>')

h(f'<div class="pie"><img src="{ISO_CREMA}" alt="Criolla"><div class="t">Criolla panadería</div>',
  '<div class="c">Hacemos pan a nuestra propia manera · Enriquecido con amor</div></div>')
