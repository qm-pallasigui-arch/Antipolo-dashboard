"""Shared interface font and self-contained HTML report font resources."""
import base64
from functools import lru_cache
from pathlib import Path

FONT = 'Esphimere, Segoe UI, system-ui, -apple-system, sans-serif'
FONT_DIRECTORY = Path(__file__).resolve().parents[1] / 'assets' / 'fonts'
FONT_FILES = {
    (400, 'normal'): 'Esphimere-Regular.otf',
    (600, 'normal'): 'Esphimere-SemiBold.otf',
    (700, 'normal'): 'Esphimere-Bold.otf',
    (400, 'italic'): 'Esphimere-Italic.otf',
    (600, 'italic'): 'Esphimere-SemiBoldItalic.otf',
    (700, 'italic'): 'Esphimere-BoldItalic.otf',
}
PUBLIC_FONT_PATHS = frozenset('/monthly-fonts/' + name for name in FONT_FILES.values())


@lru_cache(maxsize=1)
def report_font_faces():
    """Keep downloaded reports readable offline without external font requests."""
    return ''.join(
        '@font-face{font-family:"Esphimere";font-style:' + style + ';font-weight:' + str(weight)
        + ';font-display:swap;src:url(data:font/otf;base64,'
        + base64.b64encode((FONT_DIRECTORY / filename).read_bytes()).decode('ascii')
        + ') format("opentype");}'
        for (weight, style), filename in FONT_FILES.items()
    )
