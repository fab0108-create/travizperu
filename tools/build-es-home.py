#!/usr/bin/env python3
"""Build the Spanish home page (/es/index.html) from the English home page.

The English home (index.html) carries its Spanish copy in data-es,
data-alt-es and data-href-es attributes. This script writes that copy into
the HTML itself, so Google sees a real Spanish page at /es/, and points
internal links to their Spanish versions where one exists.

Run it again from the repository root whenever index.html changes:
    python3 tools/build-es-home.py
"""
import html
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
src = (ROOT / "index.html").read_text(encoding="utf-8")

# English page -> Spanish page (from the hreflang="es" tags of the site)
ES_LINKS = {
    "/beyond-peru/": "/es/mas-alla-de-peru/",
    "/blog/": "/es/blog/",
    "/el-nino/": "/es/el-nino/",
    "/groups/": "/es/grupos/",
    "/incentive-travel-peru/": "/es/viajes-de-incentivo-peru/",
    "/private-tailor-made-peru-tours/": "/es/viaje-privado-a-peru-a-medida/",
    "/peru-costa-rica/": "/es/peru-y-costa-rica/",
    "/peru-honeymoon/": "/es/luna-de-miel-en-peru/",
    "/private-machu-picchu-tour/": "/es/tour-privado-machu-picchu/",
    "/travel-advisors/": "/es/agentes-de-viaje/",
}

TITLE = "Viajes Privados a Perú a Medida | Machu Picchu | TravizPeru"
DESC = ("Viajes privados y a medida por Perú con un experto de APOTUR con más de "
        "22 años: Machu Picchu, Valle Sagrado, Lima y Titicaca.")
OG_TITLE = "TravizPeru — Perú privado, hecho a tu medida"
OG_DESC = "Viajes privados y a medida por Perú, diseñados por un experto local con 22 años de experiencia."


def replace_inner(doc: str) -> str:
    """Replace the content of every element that has data-es with that value."""
    # Attribute values may contain ">" (e.g. data-en="... <em>...</em>"), so
    # match quoted attributes as whole units.
    tag_re = re.compile(r'<([a-zA-Z][\w-]*)((?:\s+[\w:-]+(?:\s*=\s*(?:"[^"]*"|\'[^\']*\'|[^\s>]+))?)*)\s*/?>')
    opens = []
    for m in tag_re.finditer(doc):
        es = re.search(r'\sdata-es="([^"]*)"', m.group(2))
        if es:
            opens.append((m, es.group(1)))
    for m, raw in sorted(opens, key=lambda x: x[0].start(), reverse=True):
        tag, value = m.group(1), html.unescape(raw)
        start = m.end()
        depth, pos = 1, start
        pat = re.compile(r'<(/?)%s\b[^>]*>' % re.escape(tag), re.I)
        while depth:
            t = pat.search(doc, pos)
            if not t:
                raise SystemExit(f"Unclosed <{tag}> near offset {m.start()}")
            depth += -1 if t.group(1) else 1
            pos = t.end()
        end = t.start()
        doc = doc[:start] + value + doc[end:]
    return doc


def sub1(pattern, repl, doc, flags=0):
    new, n = re.subn(pattern, repl, doc, count=1, flags=flags)
    if n != 1:
        raise SystemExit(f"Pattern not found: {pattern}")
    return new


doc = replace_inner(src)

# Image alt text and links that carry a Spanish variant
doc = re.sub(r'(<img\b[^>]*?)\salt="[^"]*"([^>]*?\sdata-alt-es="([^"]*)")',
             lambda m: f'{m.group(1)} alt="{m.group(3)}"{m.group(2)}', doc)
doc = re.sub(r'href="[^"]*"([^>]*?\sdata-href-es="([^"]*)")',
             lambda m: f'href="{m.group(2)}"{m.group(1)}', doc)

# Internal links -> Spanish pages
for en, es in ES_LINKS.items():
    doc = doc.replace(f'href="{en}"', f'href="{es}"')

# Head: language, title, description, canonical, hreflang, social tags
doc = sub1(r'<html lang="en">', '<html lang="es">', doc)
doc = sub1(r'<title>.*?</title>', f'<title>{TITLE}</title>', doc)
doc = sub1(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{DESC}">', doc)
doc = sub1(r'<link rel="canonical" href="[^"]*">', '<link rel="canonical" href="https://travizperu.com/es/">', doc)
doc = sub1(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{OG_TITLE}">', doc)
doc = sub1(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{OG_DESC}">', doc)
doc = sub1(r'<meta property="og:url" content="[^"]*">', '<meta property="og:url" content="https://travizperu.com/es/">', doc)
doc = sub1(r'<meta property="og:locale" content="en_US">',
           '<meta property="og:locale" content="es_PE">\n<meta property="og:locale:alternate" content="en_US">', doc)
doc = sub1(r'<meta name="twitter:title" content="[^"]*">', f'<meta name="twitter:title" content="{OG_TITLE}">', doc)
doc = sub1(r'<meta name="twitter:description" content="[^"]*">', f'<meta name="twitter:description" content="{OG_DESC}">', doc)
doc = doc.replace('<meta name="google-site-verification" content="OpFL78vq6LeKjGtFGw8yxFsfRA7sq7WeEerZcFO6fq0">\n', '')

# Structured data: translate the three journey descriptions
for en, es in {
    "Andean Classic, from 5 days: the Sacred Valley, a private Machu Picchu guided tour and Cusco, with 3-star and 4-star hotels by default. Tailor-made, price on request.":
        "Clásico Andino, desde 5 días: Valle Sagrado, visita guiada privada a Machu Picchu y Cusco, con hoteles 3 y 4 estrellas por defecto. A medida, precio a consultar.",
    "Complete Peru, from 10 days: Lima, Cusco, the Sacred Valley, Machu Picchu and Lake Titicaca, with 3-star and 4-star hotels by default and internal flights. Price on request.":
        "Perú Completo, desde 10 días: Lima, Cusco, Valle Sagrado, Machu Picchu y Lago Titicaca, con hoteles 3 y 4 estrellas por defecto y vuelos internos. Precio a consultar.",
    "Grand Expedition, from 15 days: the Andes, Machu Picchu and the Amazon rainforest, with Amazon lodges and a 100% bespoke itinerary. Price on request.":
        "Gran Expedición, desde 15 días: los Andes, Machu Picchu y la Amazonía, con lodges amazónicos e itinerario 100% a medida. Precio a consultar.",
    '"name": "TravizPeru journey styles"': '"name": "Estilos de viaje de TravizPeru"',
    '"name": "Andean Classic"': '"name": "Clásico Andino"',
    '"name": "Complete Peru"': '"name": "Perú Completo"',
    '"name": "Grand Expedition"': '"name": "Gran Expedición"',
}.items():
    doc = doc.replace(en, es)

# Hero title: its Spanish version lives in the setLang() script
hero_es = re.search(r"\.hero-title'\)\.innerHTML = lang === 'en'\s*\?\s*'[^']*'\s*:\s*'([^']*)'", src)
if not hero_es:
    raise SystemExit("Spanish hero title not found in index.html")
doc = re.sub(r'(<h1 class="hero-title">).*?(</h1>)', lambda m: m.group(1) + hero_es.group(1) + m.group(2), doc, count=1)

# Visible text that has no data-es in the English page
for en, es in {
    'Christmas &amp; New Year at Machu Picchu &rarr;</a></p>':
        'Navidad y Año Nuevo en Machu Picchu &rarr;</a></p>\n'
        '    <p style="margin-top:.6rem;font-size:.82rem;letter-spacing:.04em"><a href="/es/promo-cusco-machu-picchu-febrero-2027/" '
        'style="color:#fff;border-bottom:1px solid rgba(255,255,255,.6)"><strong>Promo para peruanos:</strong> '
        'Cusco y Machu Picchu, 15–18 feb 2027, S/ 1,899 &rarr;</a></p>',
    '<span>Member · AP030-11</span>': '<span>Miembro · AP030-11</span>',
    '<h3 class="dest-name">Sacred Valley</h3>': '<h3 class="dest-name">Valle Sagrado</h3>',
    '<h3 class="dest-name">Lake Titicaca</h3>': '<h3 class="dest-name">Lago Titicaca</h3>',
    'aria-label="Lake Titicaca"': 'aria-label="Lago Titicaca"',
    'aria-label="Sacred Valley"': 'aria-label="Valle Sagrado"',
    '>Photo: <a': '>Foto: <a',
    '(modified)': '(modificada)',
    '<p class="cinfo-val">Lima, Peru</p>': '<p class="cinfo-val">Lima, Perú</p>',
    'placeholder="your@email.com"': 'placeholder="tu@email.com"',
    '<option>Select destination...</option>': '<option value="">Elige un destino...</option>',
    '<option>Sacred Valley</option>': '<option>Valle Sagrado</option>',
    '<option>Lake Titicaca</option>': '<option>Lago Titicaca</option>',
    '<option>Amazon</option>': '<option>Amazonía</option>',
    '<option>Full Peru</option>': '<option>Perú completo</option>',
    '<option>Custom Route</option>': '<option>Ruta a medida</option>',
    '<option>Select...</option>': '<option value="">Elige...</option>',
    '<option>1–2 travelers</option>': '<option>1–2 viajeros</option>',
    '<option>3–5 travelers</option>': '<option>3–5 viajeros</option>',
    '<option>6–10 travelers</option>': '<option>6–10 viajeros</option>',
    '<option>10+ travelers</option>': '<option>10+ viajeros</option>',
    'placeholder="Describe your ideal Peru experience — dates, interests, special requirements..."':
        'placeholder="Cuéntanos tu viaje ideal por Perú: fechas, intereses, necesidades especiales..."',
    '<p class="footer-col-title">Contact</p>': '<p class="footer-col-title">Contacto</p>',
    '<span>© 2026 TravizPeru · Lima, Peru</span>': '<span>© 2026 TravizPeru · Lima, Perú</span>',
    '<li><a href="/es/viaje-privado-a-peru-a-medida/">Español</a></li>': '<li><a href="/" hreflang="en">English</a></li>',
}.items():
    doc = doc.replace(en, es)

# Language switch: EN goes to the English home, ES is this page
doc = re.sub(r'<button type="button" class="lang-btn is-on" id="langEn"[^>]*>EN</button>\s*'
             r'<(?:button|a)[^>]*id="langEs"[^>]*>ES</(?:button|a)>',
             '<a class="lang-btn" id="langEn" href="/" hreflang="en" lang="en">EN</a>\n'
             '      <a class="lang-btn is-on" id="langEs" href="/es/" aria-current="page">ES</a>', doc, count=1)

# Script: Spanish by default, Spanish WhatsApp message, no in-page toggle
doc = doc.replace("let lang = 'en';", "let lang = 'es';")
doc = doc.replace("if (new URLSearchParams(location.search).get('lang') === 'es') setLang('es');\n", "")
doc = doc.replace("if (new URLSearchParams(location.search).get('lang') === 'es') location.replace('/es/');\n", "")
doc = doc.replace('''"Hello Francisco! I'd like a custom Peru quote.\\n\\nName: " + name + "\\nEmail: " + email''',
                  '''"¡Hola Francisco! Quisiera una cotización a medida para Perú.\\n\\nNombre: " + name + "\\nEmail: " + email''')
doc = doc.replace('text += "\\nDestination: " + dest;', 'text += "\\nDestino: " + dest;')
doc = doc.replace('text += "\\nTravelers: " + travelers;', 'text += "\\nViajeros: " + travelers;')
doc = doc.replace('text += "\\n\\nMessage: " + msg;', 'text += "\\n\\nMensaje: " + msg;')
doc = doc.replace("_subject: 'TravizPeru — New quote request'", "_subject: 'TravizPeru — Nueva solicitud de cotización (ES)'")

# Spanish home uses the Spanish presentation Short, not the English MICE reel.
doc = doc.replace("Gwyj2y7NRic", "d6xApAPndwI")
doc = doc.replace(
    'aria-label="Play TravizPeru 35-second Peru &amp; MICE reel"',
    'aria-label="Reproducir el video de 37 segundos de TravizPeru sobre viajes privados a medida"',
)
doc = doc.replace(
    "iframe.title = 'TravizPeru — Private Peru Tours & MICE (35s)';",
    "iframe.title = 'Viajes privados a medida en Perú | TravizPeru (Lima, Cusco, Machu Picchu y más)';",
)
doc = doc.replace(
    "<!-- 35-SECOND REEL: below the fold, click-to-load -->",
    "<!-- VIDEO DE 37 SEGUNDOS: debajo del pliegue, carga al hacer clic -->",
)

(ROOT / "es" / "index.html").write_text(doc, encoding="utf-8")
print("Wrote es/index.html")
