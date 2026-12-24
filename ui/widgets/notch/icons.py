"""
icons.py — Fast cached monochrome SVG icon renderer using QSvgRenderer.
Loads crisp icons from assets/notch_icons/ (copied from zickrian/isle).
"""
from __future__ import annotations

from pathlib import Path
from typing import Dict, Tuple

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QPainter, QPixmap
from PySide6.QtSvg import QSvgRenderer

_ICONS_DIR = Path(__file__).resolve().parents[3] / "assets" / "notch_icons"
_RENDERERS: Dict[str, QSvgRenderer] = {}
_CACHE: Dict[Tuple[str, int, int], QPixmap] = {}


def _get_renderer(name: str) -> QSvgRenderer | None:
    if name in _RENDERERS:
        return _RENDERERS[name]
    path = _ICONS_DIR / (name if name.endswith(".svg") else f"{name}.svg")
    if not path.exists():
        return None
    renderer = QSvgRenderer(str(path))
    if not renderer.isValid():
        return None
    _RENDERERS[name] = renderer
    return renderer


def get_icon_pixmap(name: str, size: int, color: QColor) -> QPixmap | None:
    """Return a cached, tinted QPixmap of the SVG icon at device pixel size."""
    sz = max(4, int(round(size)))
    key = (name, sz, color.rgba())
    cached = _CACHE.get(key)
    if cached is not None:
        return cached
    renderer = _get_renderer(name)
    if renderer is None:
        return None
    pm = QPixmap(sz, sz)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    renderer.render(p, QRectF(0, 0, sz, sz))
    p.setCompositionMode(QPainter.CompositionMode.CompositionMode_SourceIn)
    p.fillRect(0, 0, sz, sz, color)
    p.end()
    _CACHE[key] = pm
    return pm


def draw_icon(
    painter: QPainter,
    name: str,
    rect: QRectF,
    color: QColor | None = None,
    opacity: float = 1.0,
) -> bool:
    """Draw a crisp monochrome SVG icon centered in `rect`."""
    if opacity <= 0.01:
        return False
    col = color if color is not None else QColor(255, 255, 255)
    dpr = painter.device().devicePixelRatioF() if painter.device() else 1.0
    px_size = max(8, int(round(min(rect.width(), rect.height()) * max(1.0, dpr))))
    pm = get_icon_pixmap(name, px_size, col)
    if pm is None:
        return False
    painter.save()
    if opacity < 0.999:
        painter.setOpacity(painter.opacity() * opacity)
    side = min(rect.width(), rect.height())
    target = QRectF(
        rect.center().x() - side * 0.5,
        rect.center().y() - side * 0.5,
        side,
        side,
    )
    painter.drawPixmap(target, pm, QRectF(0, 0, pm.width(), pm.height()))
    painter.restore()
    return True
