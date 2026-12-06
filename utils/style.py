"""Visual building blocks. Images, texts and colors come from config.py and assets/,
so changing the look never requires editing the pages."""
import base64
from html import escape
from pathlib import Path

import streamlit as st

from config import BRAND_NAME, BRAND_SUBTITLE, IMAGES, STYLE_PATH, THRESHOLD, TIPS
from utils.formatting import comma, pct

MIME = {".svg": "image/svg+xml", ".png": "image/png", ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg", ".webp": "image/webp", ".gif": "image/gif"}


@st.cache_data
def image_uri(path: Path) -> str:
    """Embeds an image file as a data URI so it can be used inside HTML."""
    data = base64.b64encode(Path(path).read_bytes()).decode()
    return f"data:{MIME.get(Path(path).suffix.lower(), 'image/png')};base64,{data}"


def apply_style():
    """Loads assets/style.css. Called once in app.py."""
    st.html(f"<style>{STYLE_PATH.read_text(encoding='utf-8')}</style>")


def top_brand():
    """Sticker in the top bar + brand row at the top of every page. Called once in app.py."""
    st.logo(str(IMAGES["logo"]), size="large")
    st.markdown(
        f"<div class='brand-row'><div><span class='brand'>{BRAND_NAME}</span>"
        f"<span class='brand-sub'>{BRAND_SUBTITLE}</span></div>"
        f"<div class='brand-card'>Prototipo académico · humano, ratón y vaca</div></div>",
        unsafe_allow_html=True)


def eyebrow(text: str):
    """Small uppercase label above a page title."""
    st.markdown(f"<p class='eyebrow'>{escape(text)}</p>", unsafe_allow_html=True)


def hero(eyebrow_text: str, title: str, subtitle: str):
    """Home banner: background image + text + mascot."""
    st.markdown(
        f"<div class='hero' style=\"background-image:url('{image_uri(IMAGES['hero'])}')\">"
        f"<div class='hero-text'><div class='hero-eyebrow'>{eyebrow_text}</div>"
        f"<h1>{title}</h1><p>{subtitle}</p></div>"
        f"<img class='hero-mascot' src='{image_uri(IMAGES['mascot_home'])}' alt='mascota'></div>",
        unsafe_allow_html=True)


def tip(page: str):
    """The mascot says the fact configured for this page in config.TIPS."""
    if page not in TIPS:
        return
    st.markdown(
        f"<div class='tip'><img src='{image_uri(IMAGES.get(f'tip_{page}', IMAGES['mascot_home']))}' alt='mascota'>"
        f"<div class='tip-bubble'><b>¿Sabías que…?</b> {TIPS[page]}</div></div>",
        unsafe_allow_html=True)


def empty_state(text: str):
    st.markdown(
        f"<div class='empty'><img src='{image_uri(IMAGES['empty'])}' alt='mascota'>"
        f"<div>{text}</div></div>",
        unsafe_allow_html=True)


def result_card(probability: float, high: bool):
    """Big risk number with a plain-language verdict."""
    # Near the cut-off, show two decimals so "21 %" never appears next to "menor que 21 %"
    d = 2 if abs(probability - THRESHOLD) < 0.01 else 0
    if high:
        label, note, kind = ("Revisar primero",
                             f"El riesgo es de {pct(THRESHOLD, d)} o más. Puede que la forma que predijo AlphaFold "
                             "no sea fiable: compruébala antes de usarla.", "high")
    else:
        label, note, kind = ("Riesgo bajo",
                             f"El riesgo es menor que {pct(THRESHOLD, d)}, así que no hace falta revisarla primero. "
                             "Aun así, no es una garantía: de cada 10 proteínas con problemas, el modelo no reconoce 1.", "low")
    st.markdown(
        f"<div class='result {kind}'><div class='result-label'>{label}</div>"
        f"<div class='result-value'>{pct(probability, d)}</div>"
        f"<div class='result-caption'>de probabilidad de que AlphaFold tenga poca confianza en esta proteína</div>"
        f"<div class='result-note'>{note}</div></div>",
        unsafe_allow_html=True)


def section(technical: str, plain: str):
    """Section title with the technical name, and a plain-language line below for non-experts."""
    st.subheader(technical)
    st.markdown(f"<p class='plain'>{plain}</p>", unsafe_allow_html=True)


def verdict(kind: str, text: str):
    """Small colored label: kind is "confirmed", "rejected" or "partial"."""
    st.markdown(f"<span class='verdict {kind}'>{escape(text)}</span>", unsafe_allow_html=True)


def beads():
    """Decorative divider: a short chain of colored beads."""
    st.markdown("<div class='beads'>" + "<span></span>" * 12 + "</div>", unsafe_allow_html=True)
