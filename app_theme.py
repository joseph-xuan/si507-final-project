"""Visual theme for the Streamlit app: page CSS and the skyline hero banner.

Presentation only. Nothing here touches data loading or ranking logic.
The skyline is an original, hand-drawn SVG silhouette inspired by
Shanghai's Pudong waterfront (left) and Manhattan (right); it is not a
photograph and is not a data visualization.
"""

import base64
from html import escape

# City shapes in a 1200-wide drawing whose ground line is y=230.
# They carry no fill so each <use> can paint them differently.
_CITY_SHAPES = """
<g id="far">
  <rect x="20" y="170" width="40" height="60"/><rect x="62" y="150" width="28" height="80"/>
  <rect x="210" y="160" width="30" height="70"/><rect x="245" y="140" width="22" height="90"/>
  <rect x="470" y="150" width="34" height="80"/><rect x="520" y="165" width="40" height="65"/>
  <rect x="590" y="180" width="60" height="50"/><rect x="660" y="160" width="26" height="70"/>
  <rect x="740" y="140" width="30" height="90"/><rect x="860" y="150" width="20" height="80"/>
  <rect x="975" y="135" width="26" height="95"/><rect x="1070" y="150" width="36" height="80"/>
  <rect x="1120" y="170" width="50" height="60"/>
</g>
<g id="near">
  <!-- Shanghai: low-rise -->
  <rect x="0" y="195" width="60" height="35"/><rect x="92" y="180" width="30" height="50"/>
  <rect x="124" y="200" width="24" height="30"/><rect x="196" y="190" width="26" height="40"/>
  <rect x="226" y="175" width="20" height="55"/>
  <!-- Oriental Pearl-style tower -->
  <rect x="168.5" y="20" width="3" height="52"/><rect x="166" y="70" width="8" height="20"/>
  <circle cx="170" cy="96" r="9"/><rect x="165" y="104" width="10" height="38"/>
  <circle cx="170" cy="158" r="20"/>
  <polygon points="148,230 160,172 166,174 157,230"/><rect x="167" y="176" width="6" height="54"/>
  <polygon points="192,230 180,172 174,174 183,230"/>
  <!-- Tiered tower -->
  <path d="M283 230 L283 110 L287 110 L287 95 L291 95 L291 80 L295 80 L295 66 L298.5 66 L298.5 38
           L301.5 38 L301.5 66 L305 66 L305 80 L309 80 L309 95 L313 95 L313 110 L317 110 L317 230 Z"/>
  <rect x="322" y="170" width="18" height="60"/>
  <!-- Bottle-opener tower (aperture is cut out with evenodd) -->
  <path fill-rule="evenodd" d="M344 230 L348 62 Q349 48 354 46 L372 46 Q377 48 378 62 L382 230 Z
           M356 52 L370 52 L367 63 L359 63 Z"/>
  <rect x="388" y="160" width="16" height="70"/>
  <!-- Tall twisting tower -->
  <path d="M410 230 L414 122 Q418 62 431 28 L436 26 Q445 70 447 122 L452 230 Z"/>
  <rect x="456" y="175" width="22" height="55"/><rect x="482" y="190" width="30" height="40"/>
  <rect x="515" y="182" width="18" height="48"/><rect x="536" y="198" width="40" height="32"/>
  <!-- River gap, then Manhattan -->
  <rect x="600" y="205" width="50" height="25"/><rect x="680" y="185" width="24" height="45"/>
  <rect x="706" y="165" width="30" height="65"/><rect x="740" y="178" width="22" height="52"/>
  <rect x="765" y="150" width="26" height="80"/>
  <!-- Art-deco stepped tower -->
  <path d="M796 230 L796 130 L802 130 L802 110 L808 110 L808 92 L812 92 L812 78 L815 78 L815 66
           L818 66 L818 34 L820 34 L820 66 L823 66 L823 78 L826 78 L826 92 L830 92 L830 110 L836 110
           L836 130 L842 130 L842 230 Z"/>
  <rect x="846" y="160" width="24" height="70"/>
  <!-- Arched-crown tower -->
  <path d="M882 230 L882 112 L886 112 L886 94 Q898 58 910 94 L910 112 L914 112 L914 230 Z"/>
  <polygon points="896.5,72 898,36 899.5,72"/>
  <rect x="918" y="172" width="20" height="58"/>
  <!-- Pencil tower -->
  <rect x="944" y="60" width="14" height="170"/>
  <rect x="962" y="150" width="30" height="80"/><rect x="995" y="180" width="12" height="50"/>
  <!-- Tapered glass tower with spire -->
  <path d="M1008 230 L1016 78 L1044 78 L1052 230 Z"/><rect x="1029" y="28" width="2" height="50"/>
  <rect x="1056" y="140" width="22" height="90"/><rect x="1082" y="170" width="28" height="60"/>
  <rect x="1114" y="155" width="20" height="75"/><rect x="1138" y="188" width="62" height="42"/>
</g>
"""

_STARS = "".join(
    f'<circle cx="{x}" cy="{y}" r="{r}" fill="#fff" opacity="{o}"/>'
    for x, y, r, o in (
        (60, 30, 1.2, .8), (140, 70, .9, .6), (250, 22, 1.1, .7), (330, 90, .8, .5),
        (470, 40, 1.3, .8), (560, 75, .9, .6), (640, 28, 1.1, .7), (700, 95, .8, .5),
        (760, 50, 1.0, .7), (880, 20, 1.2, .8), (960, 85, .9, .5), (1000, 35, 1.0, .7),
        (1150, 110, .8, .5), (1180, 30, 1.1, .7), (520, 120, .7, .4), (610, 140, .7, .4),
    )
)

SKYLINE_SVG = f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink"
 viewBox="0 0 1200 360" preserveAspectRatio="xMidYMax slice">
<defs>
  <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#0a1230"/><stop offset=".45" stop-color="#1e2b5a"/>
    <stop offset=".72" stop-color="#5e4677"/><stop offset=".9" stop-color="#d9795b"/>
    <stop offset="1" stop-color="#f4a261"/>
  </linearGradient>
  <linearGradient id="water" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="#2a2b55"/><stop offset="1" stop-color="#0a1024"/>
  </linearGradient>
  <pattern id="win" width="7" height="9" patternUnits="userSpaceOnUse">
    <rect x="2" y="2" width="2" height="3" fill="#ffd89a"/>
  </pattern>
  <pattern id="win2" x="3" y="4" width="11" height="13" patternUnits="userSpaceOnUse">
    <rect x="1" y="1" width="2" height="3" fill="#ffe7b8"/>
  </pattern>
  <clipPath id="waterClip"><rect x="0" y="310" width="1200" height="50"/></clipPath>
  {_CITY_SHAPES}
</defs>
<rect width="1200" height="310" fill="url(#sky)"/>
{_STARS}
<circle cx="705" cy="62" r="16" fill="#fbe9c8" opacity=".95"/>
<circle cx="699" cy="58" r="16" fill="#1a2550" opacity=".55"/>
<g transform="translate(0,80)">
  <use xlink:href="#far" href="#far" fill="#36406e"/>
  <use xlink:href="#near" href="#near" fill="#0d1530"/>
  <use xlink:href="#near" href="#near" fill="url(#win)" opacity=".18"/>
  <use xlink:href="#near" href="#near" fill="url(#win2)" opacity=".32"/>
</g>
<rect y="310" width="1200" height="50" fill="url(#water)"/>
<g clip-path="url(#waterClip)" opacity=".35">
  <g transform="translate(0,620) scale(1,-1) translate(0,80)">
    <use xlink:href="#near" href="#near" fill="#0d1530"/>
  </g>
</g>
<g stroke="#f4a261" stroke-width="1" opacity=".35">
  <line x1="120" y1="322" x2="260" y2="322"/><line x1="380" y1="334" x2="470" y2="334"/>
  <line x1="780" y1="326" x2="900" y2="326"/><line x1="990" y1="340" x2="1080" y2="340"/>
</g>
</svg>"""

_SKYLINE_URI = "data:image/svg+xml;base64," + base64.b64encode(SKYLINE_SVG.encode()).decode()

PAGE_CSS = """
<style>
.block-container { padding-top: 3.5rem; max-width: 1180px; }
h1, h2, h3 { letter-spacing: -0.01em; }

.gcd-hero {
  position: relative; height: 300px; border-radius: 18px; overflow: hidden;
  background-size: cover; background-position: center bottom; background-color: #0a1230;
  box-shadow: 0 12px 32px rgba(13, 21, 48, 0.25); margin-bottom: 1.1rem;
}
.gcd-hero::before {
  content: ""; position: absolute; inset: 0;
  background: linear-gradient(100deg, rgba(10,18,48,.85) 0%, rgba(10,18,48,.45) 38%, rgba(10,18,48,0) 60%);
}
.gcd-hero-text { position: absolute; top: 26px; left: 34px; right: 34px; color: #fff; }
.gcd-eyebrow {
  font-size: .78rem; letter-spacing: .16em; text-transform: uppercase;
  color: #f4c9a8; font-weight: 600;
}
.gcd-title {
  font-size: 2.6rem; font-weight: 800; line-height: 1.1; margin: .2rem 0 .35rem;
  text-shadow: 0 2px 12px rgba(0,0,0,.35);
}
.gcd-subtitle { font-size: 1rem; color: #dfe4f5; max-width: 460px; text-shadow: 0 1px 6px rgba(0,0,0,.6); }


/* Mode selector: horizontal radio rendered as pills. */
div[role="radiogroup"] { gap: .5rem; flex-wrap: wrap; }
div[role="radiogroup"] > label {
  background: #fff; border: 1px solid #d9d3c5; border-radius: 999px;
  padding: .4rem 1rem .4rem .6rem; margin: 0 !important; transition: all .15s ease;
}
div[role="radiogroup"] > label:hover { border-color: #e0794f; }
div[role="radiogroup"] > label:has(input:checked) {
  background: #16213e; border-color: #16213e; color: #fff;
}
div[role="radiogroup"] > label:has(input:checked) p { color: #fff; }

.gcd-mode-hint { color: #5b6075; font-size: .92rem; margin: -.2rem 0 1rem; }

div[data-testid="stExpander"] details {
  background: #fff; border: 1px solid #e3ded2; border-radius: 12px;
}
div[data-testid="stMetric"] {
  background: #fff; border: 1px solid #e3ded2; border-radius: 12px; padding: .7rem 1rem;
}
.gcd-footer { color: #7a7f92; font-size: .8rem; margin-top: 2.5rem; border-top: 1px solid #e3ded2; padding-top: .8rem; }
</style>
"""


def hero_html(title: str, eyebrow: str, subtitle: str) -> str:
    """Skyline banner with the app title laid over the night sky."""
    return (
        f'<div class="gcd-hero" style="background-image:url({_SKYLINE_URI})">'
        '<div class="gcd-hero-text">'
        f'<div class="gcd-eyebrow">{escape(eyebrow)}</div>'
        f'<div class="gcd-title">{escape(title)}</div>'
        f'<div class="gcd-subtitle">{escape(subtitle)}</div>'
        "</div></div>"
    )
