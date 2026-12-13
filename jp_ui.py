# -*- coding: utf-8 -*-
"""
JP-PDF EDITOR v2.0 화면 부품 - "Clean Studio" 테마

 * 색 토큰, 글꼴(픽셀 크기 x 화면 배율), 선 아이콘(SVG 문자열 내장 -> PyMuPDF로 렌더), 둥근 모양 이미지
 * 사용자 위젯: 버튼, 도구 레일, 세그먼트, 토글, 슬라이더, 색상 스와치, 얇은 스크롤바, 드롭다운 메뉴,
   툴팁, 도움말 팝오버, 썸네일 목록, 레이어 목록, 입력 상자(일반·스핀·콤보), 대화상자
 * 추가 라이브러리(PIL 등) 없이 tkinter + PyMuPDF만 쓴다. Python 3.8 문법.
 * 모든 크기는 화면 배율 100% 기준 값이며 px()로 실제 화면 픽셀로 바꾼다.
"""
import math
import os
import re
import sys
import tkinter as tk
from tkinter import ttk
from tkinter import font as tkfont

try:
    import pymupdf as fitz
except ImportError:  # 구버전 호환
    import fitz

# ============================================================
#  색 토큰 (design_spec.md 1.1)
# ============================================================
BG = "#F7F8FA"          # 파일 칩, NavZoom 그룹, 비활성 입력
PANEL = "#FFFFFF"       # 상단 바, 카드, 입력, 메뉴
CANVAS = "#E9ECF1"      # 작업 영역 = 카드 사이 바탕
BORDER = "#E5E7EB"
TEXT = "#1F2937"
TEXT2 = "#6B7280"
MUTED = "#9CA3AF"
ACCENT = "#4F46E5"
ACCENT_H = "#4338CA"
ACCENT_P = "#3730A3"
TINT = "#EEF2FF"
TINT_B = "#C7D2FE"
DANGER = "#DC2626"
SUCCESS = "#059669"
HOVER = "#F3F4F6"
PRESSED = "#E5E7EB"
STRONG = "#D1D5DB"
DANGER_T = "#FEF2F2"
DANGER_P = "#FEE2E2"
SCROLL = "#C5CAD3"
SCROLL_H = "#A9B0BC"
SHADOW = ("#E1E5EB", "#D7DCE3", "#CBD1DA")     # 페이지 그림자 (바깥 -> 안)
MAGIC = "#E8EBF0"       # 떠 있는 창의 둥근 모서리 바깥을 투명하게 할 색 (내용에는 쓰지 않는다)

# ============================================================
#  아이콘 (design/icons.json - 24x24, 선 1.75, currentColor)
#  <svg> 머리는 모두 같아서 안쪽 내용만 보관한다
# ============================================================
_SVG_HEAD = ('<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24" '
             'fill="none" stroke="%s" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round">')
ICONS = {
    'select': '<path d="M6 3.5v15.2l4-3.6 2.7 5.6 2.6-1.2-2.7-5.5 5.4-.3z"/>',
    'hand': (
        '<path d="M8 14V7a1.5 1.5 0 0 1 3 0v4.5"/>'
        '<path d="M11 11.5V5.5a1.5 1.5 0 0 1 3 0v6"/>'
        '<path d="M14 11.5V7a1.5 1.5 0 0 1 3 0v7a6 6 0 0 1-6 6h-.8a5 5 0 0 1-4-2L4.4 14.6a1.5 1.5 0 0 1 2.3-1.9L8 14.2"/>'),
    'text': '<path d="M5 7V5h14v2"/><path d="M12 5v14"/><path d="M9.5 19h5"/>',
    'highlighter': (
        '<path d="M15 4l5 5-8.5 8.5-5-5z"/>'
        '<path d="M6.5 12.5L4 18.5 5.5 20l6-2.5"/>'
        '<path d="M14 20h6"/>'),
    'shape': '<rect x="3.5" y="9.5" width="11" height="11" rx="1.5"/><circle cx="15.5" cy="8.5" r="5"/>',
    'rect': '<rect x="4" y="6" width="16" height="12" rx="1"/>',
    'rrect': '<rect x="4" y="6" width="16" height="12" rx="4"/>',
    'oval': '<ellipse cx="12" cy="12" rx="8.5" ry="6.5"/>',
    'triangle': '<path d="M12 5l8 13.5H4z"/>',
    'line': '<path d="M5 19L19 5"/>',
    'arrow': '<path d="M5 19L19 5"/><path d="M10 5h9v9"/>',
    'darrow': '<path d="M5 19L19 5"/><path d="M12.5 5H19v6.5"/><path d="M5 12.5V19h6.5"/>',
    'open': (
        '<path d="M3.5 18V6.5A1.5 1.5 0 0 1 5 5h4.2l2 2.5H19a1.5 1.5 0 0 1 1.5 1.5V18a1.5 1.5 0 0 1-1.5 1.5H5A1.5 1.5 0 0 1 3.5 18z"/>'
        '<path d="M3.5 11h17"/>'),
    'save': (
        '<path d="M5 4h11l3.5 3.5V19a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V5a1 1 0 0 1 1-1z"/>'
        '<path d="M8 4v4.5h7V4"/>'
        '<path d="M7.5 20v-6h9v6"/>'),
    'save-pdf': (
        '<path d="M14 3.5H7A1.5 1.5 0 0 0 5.5 5v14A1.5 1.5 0 0 0 7 20.5h10a1.5 1.5 0 0 0 1.5-1.5V8z"/>'
        '<path d="M14 3.5V8h4.5"/>'
        '<path d="M12 11v6"/>'
        '<path d="M9.5 14.5L12 17l2.5-2.5"/>'),
    'save-project': (
        '<path d="M11 3.5L3.5 7.5 11 11.5l7.5-4z"/>'
        '<path d="M3.5 11.5L11 15.5l3-1.6"/>'
        '<path d="M3.5 15.5L11 19.5l2-1.1"/>'
        '<path d="M18.5 12.5v7.5"/>'
        '<path d="M15.5 17l3 3 3-3"/>'),
    'file': (
        '<path d="M14 3.5H7A1.5 1.5 0 0 0 5.5 5v14A1.5 1.5 0 0 0 7 20.5h10a1.5 1.5 0 0 0 1.5-1.5V8z"/>'
        '<path d="M14 3.5V8h4.5"/>'
        '<path d="M9 13h6"/>'
        '<path d="M9 16.5h4"/>'),
    'undo': '<path d="M9 14L4.5 9.5 9 5"/><path d="M4.5 9.5H15a4.5 4.5 0 0 1 0 9h-3"/>',
    'chevron-left': '<path d="M14.5 6l-6 6 6 6"/>',
    'chevron-right': '<path d="M9.5 6l6 6-6 6"/>',
    'chevron-up': '<path d="M6 14.5l6-6 6 6"/>',
    'chevron-down': '<path d="M6 9.5l6 6 6-6"/>',
    'zoom-in': '<path d="M12 6.5v11"/><path d="M6.5 12h11"/>',
    'zoom-out': '<path d="M6.5 12h11"/>',
    'fit-width': (
        '<path d="M4 5v14"/>'
        '<path d="M20 5v14"/>'
        '<path d="M7.5 12h9"/>'
        '<path d="M10 9.5L7.5 12l2.5 2.5"/>'
        '<path d="M14 9.5l2.5 2.5-2.5 2.5"/>'),
    'rotate': '<path d="M18.8 13.8A7 7 0 1 1 17 7"/><path d="M17 3v4h-4"/>',
    'move-up': '<path d="M12 19V5"/><path d="M6.5 10.5L12 5l5.5 5.5"/>',
    'move-down': '<path d="M12 5v14"/><path d="M6.5 13.5L12 19l5.5-5.5"/>',
    'trash': (
        '<path d="M4.5 7h15"/>'
        '<path d="M9.5 7V5a1 1 0 0 1 1-1h3a1 1 0 0 1 1 1v2"/>'
        '<path d="M6.5 7l.8 12a1.5 1.5 0 0 0 1.5 1.4h6.4a1.5 1.5 0 0 0 1.5-1.4l.8-12"/>'
        '<path d="M10 11v6"/>'
        '<path d="M14 11v6"/>'),
    'plus': '<path d="M12 5v14"/><path d="M5 12h14"/>',
    'more': '<circle cx="6" cy="12" r=".9"/><circle cx="12" cy="12" r=".9"/><circle cx="18" cy="12" r=".9"/>',
    'page-blank': (
        '<path d="M14 3.5H7A1.5 1.5 0 0 0 5.5 5v14A1.5 1.5 0 0 0 7 20.5h10a1.5 1.5 0 0 0 1.5-1.5V8z"/>'
        '<path d="M14 3.5V8h4.5"/>'),
    'image': (
        '<rect x="3.5" y="5" width="17" height="14" rx="2"/>'
        '<circle cx="9" cy="10" r="1.75"/>'
        '<path d="M20.5 15.5L16 11l-9 8"/>'),
    'file-pdf-insert': (
        '<path d="M14 3.5H7A1.5 1.5 0 0 0 5.5 5v14A1.5 1.5 0 0 0 7 20.5h10a1.5 1.5 0 0 0 1.5-1.5V8z"/>'
        '<path d="M14 3.5V8h4.5"/>'
        '<path d="M12 11v6"/>'
        '<path d="M9 14h6"/>'),
    'page-move': (
        '<path d="M12.5 8V5.5A1.5 1.5 0 0 0 11 4H5a1.5 1.5 0 0 0-1.5 1.5v13A1.5 1.5 0 0 0 5 20h6a1.5 1.5 0 0 0 1.5-1.5V16"/>'
        '<path d="M8.5 12h12"/>'
        '<path d="M17.5 9l3 3-3 3"/>'),
    'split': (
        '<path d="M5 9V5.5A1.5 1.5 0 0 1 6.5 4h11A1.5 1.5 0 0 1 19 5.5V9"/>'
        '<path d="M5 15v3.5A1.5 1.5 0 0 0 6.5 20h11a1.5 1.5 0 0 0 1.5-1.5V15"/>'
        '<path d="M3 12h2.5"/>'
        '<path d="M9.5 12h5"/>'
        '<path d="M18.5 12H21"/>'),
    'merge': (
        '<path d="M6 3.5v3a5 5 0 0 0 5 5h2a5 5 0 0 0 5-5v-3"/>'
        '<path d="M12 11.5v9"/>'
        '<path d="M9 17.5l3 3 3-3"/>'),
    'eye': (
        '<path d="M2.5 12Q6.5 5.5 12 5.5Q17.5 5.5 21.5 12Q17.5 18.5 12 18.5Q6.5 18.5 2.5 12z"/>'
        '<circle cx="12" cy="12" r="2.75"/>'),
    'eye-off': (
        '<path d="M2.5 12Q6.5 5.5 12 5.5Q17.5 5.5 21.5 12Q17.5 18.5 12 18.5Q6.5 18.5 2.5 12z"/>'
        '<path d="M4 4l16 16"/>'
        '<circle cx="12" cy="12" r="2.75"/>'),
    'layers': (
        '<path d="M12 3.5L20.5 8 12 12.5 3.5 8z"/>'
        '<path d="M3.5 12L12 16.5 20.5 12"/>'
        '<path d="M3.5 16L12 20.5 20.5 16"/>'),
    'bring-front': '<path d="M5 4h14"/><path d="M12 20V8.5"/><path d="M7.5 13L12 8.5l4.5 4.5"/>',
    'send-back': '<path d="M5 20h14"/><path d="M12 4v11.5"/><path d="M7.5 11L12 15.5l4.5-4.5"/>',
    'duplicate': (
        '<rect x="8.5" y="8.5" width="12" height="12" rx="1.5"/>'
        '<path d="M15.5 8.5V5A1.5 1.5 0 0 0 14 3.5H5A1.5 1.5 0 0 0 3.5 5v9A1.5 1.5 0 0 0 5 15.5h3.5"/>'
        '<path d="M14.5 12v5"/>'
        '<path d="M12 14.5h5"/>'),
    'copy': (
        '<rect x="8.5" y="8.5" width="12" height="12" rx="1.5"/>'
        '<path d="M15.5 8.5V5A1.5 1.5 0 0 0 14 3.5H5A1.5 1.5 0 0 0 3.5 5v9A1.5 1.5 0 0 0 5 15.5h3.5"/>'),
    'paste': (
        '<path d="M9 4.5H7a2 2 0 0 0-2 2v12a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2v-12a2 2 0 0 0-2-2h-2"/>'
        '<rect x="9" y="3" width="6" height="3.5" rx="1"/>'
        '<path d="M9 12h6"/>'
        '<path d="M9 15.5h4"/>'),
    'edit-text': (
        '<path d="M4 6h11"/>'
        '<path d="M4 10h7"/>'
        '<path d="M4 14h4"/>'
        '<path d="M17.5 10.5l2 2-6.5 6.5-2.8.8.8-2.8z"/>'),
    'rename': (
        '<path d="M12 7H5a2 2 0 0 0-2 2v6a2 2 0 0 0 2 2h7"/>'
        '<path d="M18 7h1a2 2 0 0 1 2 2v6a2 2 0 0 1-2 2h-1"/>'
        '<path d="M15 4v16"/>'
        '<path d="M13 4h4"/>'
        '<path d="M13 20h4"/>'),
    'copy-all-pages': (
        '<rect x="9.5" y="3" width="11" height="13" rx="1.5"/>'
        '<path d="M6.5 6v11a1.5 1.5 0 0 0 1.5 1.5h10"/>'
        '<path d="M3.5 9v10.5A1.5 1.5 0 0 0 5 21h10"/>'),
    'align-left': '<path d="M4 6h16"/><path d="M4 10h10"/><path d="M4 14h16"/><path d="M4 18h10"/>',
    'align-center': '<path d="M4 6h16"/><path d="M7 10h10"/><path d="M4 14h16"/><path d="M7 18h10"/>',
    'align-right': '<path d="M4 6h16"/><path d="M10 10h10"/><path d="M4 14h16"/><path d="M10 18h10"/>',
    'help': (
        '<circle cx="12" cy="12" r="8.5"/>'
        '<path d="M9.6 9.6a2.5 2.5 0 0 1 4.9.7c0 1.7-2.5 2.2-2.5 3.7"/>'
        '<circle cx="12" cy="17" r=".4"/>'),
    'keep-tool': '<path d="M9 3.5h6"/><path d="M10 3.5v5.5L7 13h10l-3-4V3.5"/><path d="M12 13v7.5"/>',
    'check': '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    'close': '<path d="M6 6l12 12"/><path d="M18 6L6 18"/>',
    # 사용 설명서 (도움말 → 사용 설명서)
    'book': ('<path d="M3 5h5.5A3.5 3.5 0 0 1 12 8.5V20a2.5 2.5 0 0 0-2.5-2.5H3z"/>'
             '<path d="M21 5h-5.5A3.5 3.5 0 0 0 12 8.5V20a2.5 2.5 0 0 1 2.5-2.5H21z"/>'),
    'search': '<circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.3-4.3"/>',
    'zoom': '<circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.3-4.3"/><path d="M11 8.5v5M8.5 11h5"/>',
    'keyboard': ('<rect x="2.5" y="6" width="19" height="12" rx="2"/>'
                 '<circle cx="6.5" cy="10" r=".4"/><circle cx="10" cy="10" r=".4"/>'
                 '<circle cx="14" cy="10" r=".4"/><circle cx="17.5" cy="10" r=".4"/>'
                 '<path d="M8.5 14h7"/>'),
    'layout': '<rect x="3" y="4" width="18" height="16" rx="2"/><path d="M3 9h18"/><path d="M9 9v11"/>',
}

# ============================================================
#  배율 / 글꼴 / 이미지 캐시
# ============================================================
S = 1.0                 # 화면 배율 (125% -> 1.25)
FAMILY = "TkDefaultFont"
_ROOT = None
_IMG = {}
_FONTS = {}


def px(v):
    """배율 100% 기준 값 -> 실제 화면 픽셀"""
    return int(round(v * S))


def init(root, scale=1.0):
    """앱 시작 시 한 번: 배율·글꼴 결정, 이미지 캐시 비우기, ttk 스타일(clam 기반) 설정"""
    global S, _ROOT, FAMILY
    S = float(scale)
    _ROOT = root
    _IMG.clear()
    _FONTS.clear()
    TIPS.reset()
    Flyout.current = None
    try:
        fams = set(tkfont.families(root))
    except tk.TclError:
        fams = set()
    FAMILY = next((f for f in ("맑은 고딕", "Malgun Gothic", "Segoe UI") if f in fams), "TkDefaultFont")
    _setup_styles(root)


def font(size, bold=False, family=None):
    """글꼴 (size = 100% 기준 픽셀, Tk에는 음수=픽셀로 넘긴다)"""
    fam = family or FAMILY
    p = max(6, px(size))
    key = (fam, p, bool(bold))
    f = _FONTS.get(key)
    if f is None:
        f = _FONTS[key] = tkfont.Font(_ROOT, family=fam, size=-p, weight="bold" if bold else "normal")
    return f


def _svg(w, h, body):
    return ('<svg xmlns="http://www.w3.org/2000/svg" width="%g" height="%g" viewBox="0 0 %g %g">%s</svg>'
            % (w, h, w, h, body))


def svg_photo(svg, scale=1.0):
    """SVG 문자열 -> tk.PhotoImage (투명 배경 PNG)"""
    doc = fitz.open(stream=svg.encode("utf-8"), filetype="svg")
    try:
        pix = doc[0].get_pixmap(matrix=fitz.Matrix(scale, scale), alpha=True)
        return tk.PhotoImage(master=_ROOT, data=pix.tobytes("png"))
    finally:
        doc.close()


def _cached(key, make):
    img = _IMG.get(key)
    if img is None:
        img = _IMG[key] = make()
    return img


def icon_svg(name, color):
    return (_SVG_HEAD % color) + ICONS[name].replace("currentColor", color) + "</svg>"


def icon(name, color=None, size=20):
    """선 아이콘 이미지 (name, 색, 크기)별 캐시"""
    color = color or TEXT2
    p = max(8, px(size))
    return _cached(("i", name, color, p), lambda: svg_photo(icon_svg(name, color), p / 24.0))


def rrect(w, h, r, fill, stroke=None, sw=1, ring=None, outer=None, cache=True):
    """둥근 사각형 이미지 (실제 픽셀). ring = 안쪽 두 번째 테두리(포커스), outer = 모서리 바깥 색"""
    w, h = max(2, int(w)), max(2, int(h))
    key = ("r", w, h, round(r, 2), fill, stroke, sw, ring, outer)

    def make():
        b = []
        if outer:
            b.append('<rect width="%d" height="%d" fill="%s"/>' % (w, h, outer))
        f = fill or "none"
        if stroke:
            o = sw / 2.0
            b.append('<rect x="%g" y="%g" width="%g" height="%g" rx="%g" fill="%s" stroke="%s" stroke-width="%g"/>'
                     % (o, o, w - sw, h - sw, max(0.0, r - o), f, stroke, sw))
            if ring:
                o2 = sw + 0.5
                b.append('<rect x="%g" y="%g" width="%g" height="%g" rx="%g" fill="none" stroke="%s" '
                         'stroke-width="1"/>' % (o2, o2, w - 2 * o2, h - 2 * o2, max(0.0, r - o2), ring))
        else:
            b.append('<rect width="%d" height="%d" rx="%g" fill="%s"/>' % (w, h, r, f))
        return svg_photo(_svg(w, h, "".join(b)))
    return _cached(key, make) if cache else make()


def _circle(cx, cy, r, fill, stroke=None, sw=1.0):
    s = ' stroke="%s" stroke-width="%g"' % (stroke, sw) if stroke else ""
    return '<circle cx="%g" cy="%g" r="%g" fill="%s"%s/>' % (cx, cy, r, fill, s)


def is_light(hexv, th=0.9):
    try:
        h = hexv.lstrip("#")
        r, g, b = (int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))
    except (ValueError, AttributeError):
        return False
    return 0.2126 * r + 0.7152 * g + 0.0722 * b > th


def _bg_of(w, default=PANEL):
    try:
        return w.cget("background")
    except (tk.TclError, AttributeError):
        return default


def _setup_styles(root):
    st = ttk.Style(root)
    try:
        st.theme_use("clam")
    except tk.TclError:
        pass
    st.configure(".", background=PANEL, foreground=TEXT, font=font(14), bordercolor=BORDER,
                 focuscolor=ACCENT, troughcolor=BG)
    # 카드: 라운드 10, 테두리 1, 바깥(모서리)은 작업영역 색 - 9조각 이미지로 늘린다.
    # 원본이 작으면 가운데·변 조각(몇 px)이 카드 크기만큼 수천 번 반복돼 다시 그리기가 몇 초씩 걸리므로 크게 만든다
    r = px(10)
    img = rrect(2 * r + 200, 2 * r + 200, r, PANEL, BORDER, outer=CANVAS)
    try:
        st.element_create("Card.bg", "image", img, border=r + 1, sticky="nsew")
    except tk.TclError:
        pass
    st.layout("Card.TFrame", [("Card.bg", {"sticky": "nsew"})])


def card_inset():
    """카드 안쪽 내용이 둥근 모서리를 덮지 않는 최소 여백"""
    return int(px(10) * 0.3) + 1


class Card(ttk.Frame):
    """떠 있는 흰 카드 (라운드 10, 테두리 1). 자식은 tk 위젯(흰 바탕)을 넣는다"""

    def __init__(self, master, **kw):
        self.inset = card_inset()
        super().__init__(master, style="Card.TFrame", padding=self.inset, **kw)


def vdiv(master, h=20, bg=None):
    """세로 구분선 1 x h"""
    return tk.Frame(master, width=1, height=px(h), bg=BORDER, bd=0, highlightthickness=0)


def hline(master):
    return tk.Frame(master, height=1, bg=BORDER, bd=0, highlightthickness=0)


def label(master, text="", size=14, bold=False, fg=TEXT, bg=None, **kw):
    return tk.Label(master, text=text, font=font(size, bold), fg=fg, bg=bg or _bg_of(master), bd=0, **kw)


# ============================================================
#  툴팁
# ============================================================
class _Tips:
    """하나뿐인 툴팁 창: 400ms 머문 뒤 표시, 떠나거나 누르면 숨김"""

    def __init__(self):
        self.reset()

    def reset(self):
        self.job = None
        self.owner = None
        self.win = None

    def schedule(self, widget, text, key=None, side="bottom", bbox=None, delay=420):
        self.cancel()
        if not text:
            return
        self.owner = widget
        try:
            self.job = widget.after(delay, lambda: self._show(widget, text, key, side, bbox))
        except tk.TclError:
            self.job = None

    def cancel(self):
        if self.job is not None and self.owner is not None:
            try:
                self.owner.after_cancel(self.job)
            except (tk.TclError, ValueError):
                pass
        self.job = None
        if self.win is not None:
            try:
                self.win.destroy()
            except tk.TclError:
                pass
            self.win = None

    def _show(self, widget, text, key, side, bbox):
        self.job = None
        try:
            if callable(text):
                text = text()
            if not text or not widget.winfo_viewable() or Flyout.current is not None:
                return
            win = Popup(widget, fill=TEXT, stroke=None, radius=6)
            b = win.body
            tk.Label(b, text=text, font=font(13), fg="#FFFFFF", bg=TEXT, bd=0).pack(
                side="left", padx=(px(8), px(8) if not key else 0), pady=px(5))
            if key:
                tk.Label(b, text=key, font=font(13), fg=MUTED, bg=TEXT, bd=0).pack(
                    side="left", padx=(px(8), px(8)), pady=px(5))
            W, H = win.measure()
            x0, y0, x1, y1 = bbox or (0, 0, widget.winfo_width(), widget.winfo_height())
            rx, ry = widget.winfo_rootx(), widget.winfo_rooty()
            if side == "right":
                x, y = rx + x1 + px(8), ry + (y0 + y1) // 2 - H // 2
            elif side == "top":
                x, y = rx + (x0 + x1) // 2 - W // 2, ry + y0 - px(6) - H
            else:
                x, y = rx + (x0 + x1) // 2 - W // 2, ry + y1 + px(6)
            top = widget.winfo_toplevel()
            right = top.winfo_rootx() + top.winfo_width()
            x = max(top.winfo_rootx() + 2, min(x, right - W - 2))
            win.finish(x, y)
            self.win = win
        except tk.TclError:
            self.win = None


TIPS = _Tips()


def tooltip(widget, text, key=None, side="bottom"):
    """위젯에 툴팁 연결 (text는 문자열 또는 함수)"""
    widget.bind("<Enter>", lambda e: TIPS.schedule(widget, text, key, side), add="+")
    widget.bind("<Leave>", lambda e: TIPS.cancel(), add="+")
    widget.bind("<ButtonPress>", lambda e: TIPS.cancel(), add="+")


# ============================================================
#  떠 있는 창 (툴팁 / 메뉴 / 팝오버)
# ============================================================
class Popup(tk.Toplevel):
    """테두리 없는 떠 있는 창. 둥근 바탕을 그리고 그 안 self.body 에 내용을 넣는다
    (Windows: 모서리 바깥을 투명색으로 지정해 둥글게 보이게 한다)"""

    def __init__(self, master, fill=PANEL, stroke=STRONG, radius=8):
        super().__init__(master)
        self.withdraw()
        self.overrideredirect(True)
        self._round = False
        if sys.platform.startswith("win"):
            try:
                self.attributes("-transparentcolor", MAGIC)
                self._round = True
            except tk.TclError:
                pass
        try:
            self.transient(master.winfo_toplevel())     # 메인 창 위에만 (다른 프로그램 위로 뜨지 않음)
        except tk.TclError:
            pass
        self.fill, self.stroke, self.radius = fill, stroke, px(radius)
        self.configure(bg=MAGIC if self._round else fill)
        self.cv = tk.Canvas(self, bg=MAGIC if self._round else fill, highlightthickness=0, bd=0)
        self.cv.pack(fill="both", expand=True)
        self.inset = max(1, int(self.radius * 0.3) + 1)
        self.body = tk.Frame(self.cv, bg=fill)
        self.cv.create_window(self.inset, self.inset, window=self.body, anchor="nw", tags="body")
        self._bgimg = None

    def measure(self):
        self.body.update_idletasks()
        return (self.body.winfo_reqwidth() + 2 * self.inset,
                self.body.winfo_reqheight() + 2 * self.inset)

    def finish(self, x, y):
        """내용 크기에 맞춰 바탕을 그리고 (x, y)에 보인다"""
        W, H = self.measure()
        self.cv.itemconfigure("body", width=W - 2 * self.inset, height=H - 2 * self.inset)
        self.cv.configure(width=W, height=H)
        self.cv.delete("bg")
        self._bgimg = rrect(W, H, self.radius if self._round else 0, self.fill, self.stroke, cache=False)
        self.cv.create_image(0, 0, anchor="nw", image=self._bgimg, tags="bg")
        self.cv.tag_lower("bg")
        self.geometry("%dx%d+%d+%d" % (W, H, int(x), int(y)))
        self.deiconify()
        self.lift()


def app_is_foreground():
    """Windows: 지금 앞(활성) 창이 이 프로그램(같은 프로세스)의 창인가. 다른 OS는 항상 True"""
    if not sys.platform.startswith("win"):
        return True
    try:
        import ctypes
        from ctypes import wintypes
        u = ctypes.windll.user32
        u.GetForegroundWindow.restype = wintypes.HWND
        u.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
        h = u.GetForegroundWindow()
        if not h:
            return True                     # 전환 중 (앞 창 없음) - 판단 보류
        pid = wintypes.DWORD()
        u.GetWindowThreadProcessId(h, ctypes.byref(pid))
        return pid.value == os.getpid()
    except Exception:
        return True


class Flyout(Popup):
    """바깥 클릭·Esc로 닫히는 플라이아웃 (드롭다운 메뉴, 도움말 팝오버). 한 번에 하나만 열린다"""
    current = None

    def __init__(self, master, on_close=None, keep_edit=False, **kw):
        prev = None
        if Flyout.current is not None:          # 열린 것을 닫고 바꿔 열 때: 처음 초점을 이어받는다
            prev = Flyout.current._prev_focus
            Flyout.current.close(restore_focus=False)
        TIPS.cancel()
        super().__init__(master, **kw)
        self.on_close = on_close
        self.jp_prop = keep_edit        # True: 페이지 위 글 입력 중이어도 입력을 끝내지 않음 (속성 패널 조작)
        if prev is None:
            try:
                prev = master.focus_get()
            except (KeyError, tk.TclError):
                prev = None
        self._prev_focus = prev
        self._closed = False
        self._poll_job = None
        self._was_fg = False
        Flyout.current = self
        self.bind("<ButtonPress>", self._outside, add="+")
        self.bind("<Escape>", lambda e: self.close())

    def _outside(self, e):
        X, Y = self.winfo_rootx(), self.winfo_rooty()
        if not (X <= e.x_root < X + self.winfo_width() and Y <= e.y_root < Y + self.winfo_height()):
            self.close()
            return "break"
        return None

    def open_at(self, x, y):
        W, H = self.measure()
        lx, ly, rx, by = self._limits(self.master)
        m = px(8)                                   # 메인 창 가장자리에서 8px 안쪽에
        x = max(lx + m, min(x, rx - m - W))
        y = max(ly + m, min(y, by - m - H))
        self.finish(x, y)
        try:
            self.grab_set()
        except tk.TclError:
            pass
        self.focus_target().focus_force()
        self._was_fg = app_is_foreground()
        self._poll_job = self.after(250, self._poll_fg)

    def _poll_fg(self):
        """다른 프로그램이 앞으로 오면 닫는다 (초점은 되돌리지 않음). 0.25초마다 앞 창 확인"""
        self._poll_job = None
        if self._closed:
            return
        fg = app_is_foreground()
        if fg:
            self._was_fg = True
        elif self._was_fg:
            self.close(restore_focus=False)
            return
        try:
            self._poll_job = self.after(250, self._poll_fg)
        except tk.TclError:
            pass

    def focus_target(self):
        return self.cv

    def _limits(self, widget):
        top = widget.winfo_toplevel()
        return (top.winfo_rootx(), top.winfo_rooty(),
                top.winfo_rootx() + top.winfo_width(), top.winfo_rooty() + top.winfo_height())

    def show_below(self, widget, align="left", gap=4):
        W, H = self.measure()
        lx, ly, rx, by = self._limits(widget)
        wx, wy = widget.winfo_rootx(), widget.winfo_rooty()
        x = wx if align == "left" else wx + widget.winfo_width() - W
        y = wy + widget.winfo_height() + px(gap)
        if y + H > by and wy - px(gap) - H >= ly:            # 아래에 자리가 없으면 위로
            y = wy - px(gap) - H
        if x + W > rx:
            x = max(lx, rx - W)
        self.open_at(max(lx, x), y)

    def show_beside(self, widget, gap=8, valign="bottom"):
        """위젯 오른쪽에 (도구 레일의 도움말)"""
        W, H = self.measure()
        x = widget.winfo_rootx() + widget.winfo_width() + px(gap)
        y = widget.winfo_rooty() + (widget.winfo_height() - H if valign == "bottom" else 0)
        self.open_at(x, y)

    def close(self, restore_focus=True):
        """restore_focus: 열기 전 위젯으로 키보드 초점을 되돌린다 (항목 선택·Esc·바깥 클릭).
        창 이동·최소화·다른 프로그램으로 전환해서 닫을 때는 False (앞 창을 빼앗지 않음)"""
        if self._closed:
            return
        self._closed = True
        if Flyout.current is self:
            Flyout.current = None
        if self._poll_job is not None:
            try:
                self.after_cancel(self._poll_job)
            except (tk.TclError, ValueError):
                pass
            self._poll_job = None
        try:
            had = self.focus_get() is not None          # 이 앱이 키보드 초점을 갖고 있었나
        except (KeyError, tk.TclError):
            had = False
        top = None
        try:
            top = self.master.winfo_toplevel()
        except tk.TclError:
            pass
        try:
            self.grab_release()
        except tk.TclError:
            pass
        try:
            self.destroy()
        except tk.TclError:
            pass
        pf = self._prev_focus
        try:
            if pf is None or not pf.winfo_exists():
                pf = top
        except tk.TclError:
            pf = top
        if pf is not None:
            try:
                if restore_focus and had:
                    # 떠 있던 창(transient)이 초점을 가져갔으므로 focus_set 만으로는 돌아오지 않는다
                    pf.focus_force()
                else:
                    pf.focus_set()                      # 앱으로 돌아오면 이 위젯에 초점
            except tk.TclError:
                pass
        if self.on_close:
            self.on_close()


class Menu(Flyout):
    """드롭다운 메뉴 (명세 3.10). items: (글, 아이콘, 단축키, 명령) / None = 구분선.
    checked = 앞에 ✓ 표시할 항목 글 (콤보 목록·배율 목록)"""

    def __init__(self, master, items, min_width=196, max_rows=12, checked=None, keep_edit=False,
                 on_close=None):
        super().__init__(master, on_close=on_close, keep_edit=keep_edit)
        f, fk = font(14), font(13)
        RH, SEP, pad = px(36), px(9), px(4)
        self.RH = RH
        has_icon = checked is not None or any(it and it[1] for it in items)
        ic = px(18)
        x_text = px(10) + ((ic + px(10)) if has_icon else 0)
        tw = max([f.measure(it[0]) for it in items if it] or [0])
        kw = max([fk.measure(it[2]) for it in items if it and it[2]] or [0])
        W = max(px(min_width) - 2 * pad, x_text + tw + (px(28) + kw if kw else 0) + px(12))
        self.rows, y = [], 0
        for it in items:
            h = SEP if it is None else RH
            self.rows.append((y, y + h, it))
            y += h
        total = y
        VH = min(total, max_rows * RH)
        self.body.configure(padx=pad, pady=pad)
        c = self.list = tk.Canvas(self.body, width=W, height=VH, bg=self.fill, highlightthickness=0, bd=0,
                                  takefocus=1)
        c.pack(side="left")
        self.W = W
        self.scroll = None
        if total > VH:
            c.configure(scrollregion=(0, 0, W, total), yscrollincrement=RH)
            self.scroll = InlineScroll(c)
        self.hl = None
        for y0, y1, it in self.rows:
            ym = (y0 + y1) / 2.0
            if it is None:
                c.create_line(px(6), int(ym), W - px(6), int(ym), fill=BORDER)
                continue
            text, ic_name, key = it[0], it[1], it[2]
            dis = self._disabled(it)
            on = checked is not None and text == checked
            img = icon("check", ACCENT, 16) if on else (icon(ic_name, STRONG if dis else TEXT2, 18)
                                                         if ic_name else None)
            if img is not None:
                c.create_image(px(10) + ic // 2, ym, image=img)
            c.create_text(x_text, ym, text=text, anchor="w", font=f,
                          fill=MUTED if dis else ACCENT if on else TEXT)
            if key:
                c.create_text(W - px(12), ym, text=key, anchor="e", font=fk, fill=STRONG if dis else MUTED)
        c.bind("<Motion>", lambda e: self._hover(self._row_at(e.y)))
        c.bind("<Leave>", lambda e: self._hover(None))
        c.bind("<ButtonRelease-1>", lambda e: self._activate(self._row_at(e.y)))
        c.bind("<MouseWheel>", self._wheel)
        for k, d in (("<Up>", -1), ("<Down>", 1)):
            c.bind(k, lambda e, d=d: self._key_move(d))
        c.bind("<Return>", lambda e: self._activate(self.hl))
        c.bind("<Escape>", lambda e: self.close())
        if checked is not None:          # 선택된 항목이 보이게
            for i, (_a, _b, it) in enumerate(self.rows):
                if it and it[0] == checked:
                    self.after_idle(lambda i=i: self._see(i))

    def focus_target(self):
        return self.list

    @staticmethod
    def _disabled(it):
        return it is not None and len(it) > 4 and bool(it[4])

    def _row_at(self, y):
        y = self.list.canvasy(y)
        for i, (y0, y1, it) in enumerate(self.rows):
            if y0 <= y < y1 and it is not None and not self._disabled(it):
                return i
        return None

    def _hover(self, i):
        if i == self.hl:
            return
        self.hl = i
        c = self.list
        c.delete("hl")
        if i is not None:
            y0, y1, _it = self.rows[i]
            c.create_image(0, y0, anchor="nw", image=rrect(self.W, y1 - y0, px(6), HOVER), tags="hl")
            c.tag_lower("hl")

    def _see(self, i):
        if self.scroll is None or not self.winfo_exists():
            return
        y0, y1, _ = self.rows[i]
        total = self.rows[-1][1]
        top, vh = self.list.canvasy(0), int(self.list.cget("height"))
        if y0 < top:
            self.list.yview_moveto(y0 / float(total))
        elif y1 > top + vh:
            self.list.yview_moveto((y1 - vh) / float(total))

    def _key_move(self, d):
        idx = [i for i, r in enumerate(self.rows) if r[2] is not None and not self._disabled(r[2])]
        if not idx:
            return "break"
        if self.hl not in idx:
            n = idx[0] if d > 0 else idx[-1]
        else:
            n = idx[(idx.index(self.hl) + d) % len(idx)]
        self._hover(n)
        self._see(n)
        return "break"

    def _wheel(self, e):
        if self.scroll is not None:
            self.list.yview_scroll(-1 if e.delta > 0 else 1, "units")
        return "break"

    def _activate(self, i):
        if i is None:
            return
        it = self.rows[i][2]
        if it is None or self._disabled(it):
            return
        cmd = it[3]
        self.close()
        if cmd:
            cmd()

    def invoke(self, text):
        """(점검용) 글로 항목 실행"""
        for i, r in enumerate(self.rows):
            if r[2] is not None and r[2][0] == text:
                if self._disabled(r[2]):
                    return False
                self._activate(i)
                return True
        return False

    def is_disabled(self, text):
        """(점검용) 그 글의 항목이 비활성인지"""
        for r in self.rows:
            if r[2] is not None and r[2][0] == text:
                return self._disabled(r[2])
        return None


class Popover(Flyout):
    """도움말 팝오버 (명세 3.12): 제목 + 2열 표 (설명 | 키). lines = [(설명, 키)] 또는 [문자열]"""

    def __init__(self, master, title, lines, width=380, on_close=None):
        super().__init__(master, on_close=on_close)
        b = self.body
        inner = tk.Frame(b, bg=PANEL)
        pad = px(16) - self.inset
        inner.pack(fill="both", expand=True, padx=pad, pady=pad)
        tk.Label(inner, text=title, font=font(16, True), fg=TEXT, bg=PANEL, anchor="w").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=(0, px(4)))
        wrap = px(width) - 2 * px(16)
        for r, ln in enumerate(lines, start=1):
            desc, key = ln if isinstance(ln, (tuple, list)) else (ln, "")
            tk.Label(inner, text=desc, font=font(13), fg=TEXT2, bg=PANEL, anchor="w", justify="left",
                     wraplength=wrap if not key else 0).grid(row=r, column=0, columnspan=1 if key else 2,
                                                            sticky="w", pady=(px(6), 0))
            if key:
                tk.Label(inner, text=key, font=font(13), fg=TEXT, bg=PANEL, anchor="e").grid(
                    row=r, column=1, sticky="e", padx=(px(16), 0), pady=(px(6), 0))
        inner.columnconfigure(0, weight=1)
        tk.Frame(inner, width=wrap, height=0, bg=PANEL).grid(row=len(lines) + 1, column=0, columnspan=2)  # 최소 폭


# ============================================================
#  스크롤바 (폭 8, 라운드 4, 화살표·트랙 없음)
# ============================================================
class Scrollbar(tk.Canvas):
    """얇은 스크롤바 위젯 - ttk.Scrollbar 와 같은 set(first, last) / command 규약"""

    def __init__(self, master, orient="vertical", command=None, bg=None):
        self.vert = orient == "vertical"
        self.thick = px(12)
        kw = dict(width=self.thick, height=px(40)) if self.vert else dict(height=self.thick, width=px(40))
        super().__init__(master, bg=bg or _bg_of(master), highlightthickness=0, bd=0, takefocus=0, **kw)
        self.command = command
        self.first, self.last = 0.0, 1.0
        self.hover = False
        self._drag = None
        self._img = None
        self._key = None
        self.bind("<Configure>", lambda e: self.draw())
        self.bind("<Enter>", lambda e: self._set_hover(True))
        self.bind("<Leave>", lambda e: self._set_hover(False))
        self.bind("<ButtonPress-1>", self._press)
        self.bind("<B1-Motion>", self._motion)
        self.bind("<ButtonRelease-1>", self._release)

    def set(self, first, last):
        self.first, self.last = float(first), float(last)
        self.draw()

    def needed(self):
        return not (self.first <= 0.0 and self.last >= 1.0)

    def _geom(self):
        length = self.winfo_height() if self.vert else self.winfo_width()
        m, t = px(2), px(8)
        track = max(1, length - 2 * m)
        L = min(track, max(px(32), int(round((self.last - self.first) * track))))
        pos = min(m + int(round(self.first * track)), length - m - L)
        return pos, L, track, m, t

    def draw(self):
        self.delete("all")
        if not self.needed() or self.winfo_height() <= 1:
            return
        pos, L, _track, m, t = self._geom()
        col = SCROLL_H if (self.hover or self._drag) else SCROLL
        key = (L, col)
        if key != self._key:
            self._img = rrect(t, L, t / 2.0, col, cache=False) if self.vert else \
                rrect(L, t, t / 2.0, col, cache=False)
            self._key = key
        if self.vert:
            self.create_image((self.winfo_width() - t) // 2, pos, anchor="nw", image=self._img)
        else:
            self.create_image(pos, (self.winfo_height() - t) // 2, anchor="nw", image=self._img)

    def _set_hover(self, on):
        self.hover = on
        self.draw()

    def _press(self, e):
        if not self.needed() or not self.command:
            return
        pos, L, track, _m, _t = self._geom()
        v = e.y if self.vert else e.x
        if pos <= v <= pos + L:
            self._drag = (v, self.first, track)
        else:
            self.command("scroll", -1 if v < pos else 1, "pages")
        self.draw()

    def _motion(self, e):
        if self._drag and self.command:
            v0, f0, track = self._drag
            v = e.y if self.vert else e.x
            self.command("moveto", f0 + (v - v0) / float(track))

    def _release(self, _e):
        self._drag = None
        self.draw()


class InlineScroll:
    """목록 캔버스 위에 손잡이만 직접 그리는 세로 스크롤바 (바탕 줄 없음).
    마우스 처리는 목록 위젯이 hit()/press()/drag()/release()로 넘겨준다"""

    def __init__(self, canvas):
        self.c = canvas
        self.first, self.last = 0.0, 1.0
        self.hover = False
        self._drag = None
        self._img = None
        self._key = None
        canvas.configure(yscrollcommand=self.set)

    def set(self, first, last):
        self.first, self.last = float(first), float(last)
        self.draw()

    def visible(self):
        return not (self.first <= 0.0 and self.last >= 1.0)

    def _geom(self):
        H, W = self.c.winfo_height(), self.c.winfo_width()
        m, t = px(2), px(8)
        track = max(1, H - 2 * m)
        L = min(track, max(px(32), int(round((self.last - self.first) * track))))
        y = min(m + int(round(self.first * track)), H - m - L)
        return W - m - t, y, t, L, track

    def draw(self):
        c = self.c
        try:
            tk.Canvas.delete(c, "vsb")     # 목록 위젯의 delete는 Treeview 호환이라 캔버스 것을 직접
            if not self.visible() or c.winfo_height() <= 1:
                return
        except tk.TclError:
            return
        x, y, t, L, _ = self._geom()
        col = SCROLL_H if (self.hover or self._drag) else SCROLL
        if (t, L, col) != self._key:
            self._img = rrect(t, L, t / 2.0, col, cache=False)
            self._key = (t, L, col)
        c.create_image(c.canvasx(x), c.canvasy(y), anchor="nw", image=self._img, tags="vsb")
        c.tag_raise("vsb")

    def hit(self, ex):
        return self.visible() and ex >= self.c.winfo_width() - px(12)

    def press(self, ey):
        x, y, t, L, track = self._geom()
        if y <= ey <= y + L:
            self._drag = (ey, self.first, track)
        else:
            self.c.yview_scroll(-1 if ey < y else 1, "pages")
        self.draw()

    def drag(self, ey):
        if self._drag:
            y0, f0, track = self._drag
            self.c.yview_moveto(f0 + (ey - y0) / float(track))
            return True
        return False

    def release(self):
        if self._drag:
            self._drag = None
            self.draw()
            return True
        return False

    def set_hover(self, on):
        if on != self.hover:
            self.hover = on
            self.draw()


def wheel_units(widget, e, acc_attr="_wacc"):
    """휠 delta(120 단위, 터치패드는 더 작게)를 줄 수로 바꾼다"""
    acc = getattr(widget, acc_attr, 0) + e.delta
    n = int(acc / 120)
    setattr(widget, acc_attr, acc - n * 120)
    return n


class ScrollFrame(tk.Frame):
    """세로 스크롤 영역 (내용은 .body 에). 내용이 영역보다 길 때만 오른쪽에 얇은 스크롤바가 겹쳐 나타난다"""

    def __init__(self, master, bg=PANEL, step=20):
        super().__init__(master, bg=bg)
        self.canvas = tk.Canvas(self, bg=bg, highlightthickness=0, bd=0, yscrollincrement=px(step), takefocus=0,
                                width=1, height=1)
        self.canvas.pack(fill="both", expand=True)
        self.vsb = Scrollbar(self, command=self.canvas.yview, bg=bg)
        self.canvas.configure(yscrollcommand=self._yset)
        # 아래에 내용이 더 있으면 맨 아래에 '더 있음' 띠 (잘린 칸 대신 흰 띠 + 아래 화살표)
        self.more_h = px(18)
        self.more = tk.Canvas(self, bg=bg, height=self.more_h, highlightthickness=0, bd=0, takefocus=0,
                              cursor="hand2")
        self.more.bind("<Configure>", lambda e: self._draw_more())
        self.more.bind("<ButtonRelease-1>", lambda e: self.canvas.yview_scroll(1, "pages"))
        self.more_shown = False
        self.body = tk.Frame(self.canvas, bg=bg)
        self._win = self.canvas.create_window(0, 0, window=self.body, anchor="nw")
        self._last = None
        self.need = False
        self._tag = "JPScroll%d" % id(self)
        self.canvas.bind("<Configure>", self._relayout)
        self.body.bind("<Configure>", self._relayout)
        self.bind_class(self._tag, "<MouseWheel>", self._on_wheel)

    def refresh(self):
        self._last = None
        self._relayout()

    def _yset(self, first, last):
        self.vsb.set(first, last)
        show = self.need and float(last) < 0.999
        if show != self.more_shown:
            self.more_shown = show
            if show:
                self.more.place(x=0, rely=1.0, anchor="sw", relwidth=1.0, width=-self.vsb.thick)
                tk.Misc.tkraise(self.more)
            else:
                self.more.place_forget()

    def _draw_more(self):
        c = self.more
        c.delete("all")
        W, H = c.winfo_width(), c.winfo_height()
        c.create_line(0, 0, W, 0, fill=BORDER)          # 위 테두리: 여기서 잘린다는 표시
        c.create_image(W // 2, H // 2 + 1, image=icon("chevron-down", MUTED, 14))

    def _relayout(self, _e=None):
        c = self.canvas
        cw, ch = c.winfo_width(), c.winfo_height()
        if ch <= 1:
            return
        bh = self.body.winfo_reqheight()
        need = bh > ch + 1
        h = max(ch, bh)
        state = (cw, h, need)
        if state == self._last:
            return
        self._last = state
        c.itemconfigure(self._win, width=cw, height=h)
        c.configure(scrollregion=(0, 0, cw, h))
        self.need = need
        if need:
            self.vsb.place(relx=1.0, x=-self.vsb.thick, y=0, relheight=1.0)
            tk.Misc.tkraise(self.vsb)      # 캔버스의 lift는 그림 항목용이라 위젯용을 직접
        else:
            self.vsb.place_forget()
            c.yview_moveto(0)

    def watch(self):
        """영역 안 위젯 위에서 휠을 굴리면 영역이 스크롤되게 한다 (위젯을 다 만든 뒤 호출)"""
        def add(w):
            tags = w.bindtags()
            if self._tag not in tags:
                w.bindtags((tags[0], self._tag) + tags[1:])      # 클래스 바인딩보다 먼저
            for ch in w.winfo_children():
                add(ch)
        add(self)

    def _on_wheel(self, e):
        if not self.need:
            return None
        w = e.widget
        if getattr(w, "jp_spin", False) and w.focus_get() is w:
            return None                     # 입력 중인 스핀 상자는 휠로 값 변경
        n = wheel_units(self, e)
        if n:
            self.canvas.yview_scroll(-n * 3, "units")
        return "break"


# ============================================================
#  둥근 바탕 컨테이너 / 입력 상자
# ============================================================
class RoundPanel(tk.Canvas):
    """둥근 사각형 바탕 위에 .body(Frame)를 얹는 컨테이너.
    width/height를 주면 그 크기(배치 관리자가 늘리면 늘어난 크기), 안 주면 내용 크기를 따른다"""

    def __init__(self, master, fill=PANEL, stroke=BORDER, radius=6, inset=None, width=None, height=None,
                 bg=None):
        tk.Canvas.__init__(self, master, bg=bg or _bg_of(master), highlightthickness=0, bd=0, takefocus=0)
        self.fill, self.stroke, self.r = fill, stroke, px(radius)
        self.ring = False
        self.inset = px(inset) if inset is not None else max(1, int(self.r * 0.3) + 1)
        self.fw = px(width) if width else None
        self.fh = px(height) if height else None
        self.body = tk.Frame(self, bg=fill, bd=0, highlightthickness=0)
        self._win = self.create_window(self.inset, self.inset, window=self.body, anchor="nw")
        tk.Canvas.configure(self, width=self.fw or 1, height=self.fh or 1)
        self.bind("<Configure>", self._redraw, add="+")
        self.body.bind("<Configure>", self._fit, add="+")
        self._key = None
        if not (self.fw and self.fh):
            self.after_idle(self._fit)     # 아직 1px이라 내용이 안 보여 <Configure>가 안 오는 경우

    def _fit(self, _e=None):
        kw = {}
        try:
            i2 = 2 * self.inset
            if not self.fw:
                kw["width"] = self.body.winfo_reqwidth() + i2
            if not self.fh:
                kw["height"] = self.body.winfo_reqheight() + i2
            if kw:
                tk.Canvas.configure(self, **kw)
        except tk.TclError:
            pass

    def set_fill(self, color):
        """바탕색 바꾸기 (비활성 입력 칸은 BG)"""
        if color != self.fill:
            self.fill = color
            self.body.configure(bg=color)
            self._key = None
            self._redraw()

    def _redraw(self, _e=None):
        W, H = self.winfo_width(), self.winfo_height()
        if W <= 2 or H <= 2:
            return
        i = self.inset
        opts = {}
        if self.fw:
            opts["width"] = max(1, W - 2 * i)
        if self.fh:
            opts["height"] = max(1, H - 2 * i)
        if opts:
            self.itemconfigure(self._win, **opts)
        key = (W, H, self.fill, self.stroke, self.ring)
        if key == self._key:
            return
        self._key = key
        self.delete("bg")
        st = ACCENT if self.ring else self.stroke
        img = rrect(W, H, self.r, self.fill, st, ring=TINT_B if self.ring else None)
        self.create_image(0, 0, anchor="nw", image=img, tags="bg")
        self.tag_lower("bg")

    def set_ring(self, on):
        """포커스 표시: 테두리 강조색 + 안쪽 틴트 선"""
        if on != self.ring:
            self.ring = on
            self._redraw()


class Entry(RoundPanel):
    """둥근 입력 상자 (높이 36, 라운드 6). 실제 입력 위젯은 .entry (tk.Entry)"""

    def __init__(self, master, width=120, height=36, textvariable=None, justify="left", font_size=14,
                 padx=10, bg=None, show=None):
        super().__init__(master, fill=PANEL, stroke=BORDER, radius=6, width=width, height=height, bg=bg)
        e = self.entry = tk.Entry(self.body, bd=0, relief="flat", highlightthickness=0, bg=PANEL, fg=TEXT,
                                  insertbackground=TEXT, disabledbackground=BG, font=font(font_size),
                                  justify=justify, selectbackground=TINT_B, selectforeground=TEXT)
        if textvariable is not None:
            e.configure(textvariable=textvariable)
        if show:
            e.configure(show=show)
        e.pack(fill="x", expand=True, padx=max(0, px(padx) - self.inset))
        e.bind("<FocusIn>", lambda _e: self.set_ring(True), add="+")
        e.bind("<FocusOut>", lambda _e: self.set_ring(False), add="+")
        for w in (self, self.body):
            w.bind("<Button-1>", lambda _e: e.focus_set())


class SpinBox(RoundPanel):
    """숫자 입력 + 오른쪽 위/아래 단추 열 (명세 3.2). 휠·방향키로 증감"""

    def __init__(self, master, variable, from_, to, step=1, width=96, height=36, bg=None):
        super().__init__(master, fill=PANEL, stroke=BORDER, radius=6, width=width, height=height, bg=bg)
        self.var, self.lo, self.hi, self.step = variable, from_, to, step
        self.col = tk.Canvas(self.body, width=px(22), bg=PANEL, highlightthickness=0, bd=0, takefocus=0)
        self.col.pack(side="right", fill="y")
        e = self.entry = tk.Entry(self.body, textvariable=variable, bd=0, relief="flat", highlightthickness=0,
                                  bg=PANEL, fg=TEXT, insertbackground=TEXT, font=font(14), width=4,
                                  selectbackground=TINT_B, selectforeground=TEXT)
        e.jp_prop = True
        e.jp_spin = True
        e.pack(side="left", fill="x", expand=True, padx=(max(0, px(10) - self.inset), px(4)))
        e.bind("<FocusIn>", lambda _e: self.set_ring(True), add="+")
        e.bind("<FocusOut>", lambda _e: self.set_ring(False), add="+")
        e.bind("<Up>", lambda _e: (self.bump(1), "break")[1])
        e.bind("<Down>", lambda _e: (self.bump(-1), "break")[1])
        e.bind("<MouseWheel>", self._wheel)
        self.col.bind("<Configure>", lambda _e: self._draw_col())
        self.col.bind("<Motion>", lambda ev: self._draw_col(ev.y))
        self.col.bind("<Leave>", lambda _e: self._draw_col())
        self.col.bind("<ButtonPress-1>", lambda ev: self.bump(1 if ev.y < self.col.winfo_height() / 2 else -1))
        self.col.bind("<MouseWheel>", self._wheel)

    def _draw_col(self, hy=None):
        c = self.col
        c.delete("all")
        W, H = c.winfo_width(), c.winfo_height()
        if H <= 2:
            return
        c.create_line(0, 0, 0, H, fill=BORDER)
        c.create_line(0, H // 2, W, H // 2, fill=BORDER)
        up = hy is not None and hy < H / 2
        dn = hy is not None and hy >= H / 2
        c.create_image(W // 2 + 1, H // 4 + 1, image=icon("chevron-up", TEXT if up else TEXT2, 12))
        c.create_image(W // 2 + 1, 3 * H // 4, image=icon("chevron-down", TEXT if dn else TEXT2, 12))

    def value(self):
        try:
            return float(self.var.get())
        except (tk.TclError, ValueError):
            return float(self.lo)

    def bump(self, d):
        v = min(self.hi, max(self.lo, self.value() + d * self.step))
        self.var.set(int(round(v)) if isinstance(self.var, tk.IntVar) else v)

    def _wheel(self, e):
        if self.entry.focus_get() is not self.entry and e.widget is self.entry:
            return None                     # 입력 중이 아니면 패널 스크롤에 맡긴다
        self.bump(1 if e.delta > 0 else -1)
        return "break"


class Combo(RoundPanel):
    """콤보박스 (입력과 같은 모양 + chevron). 펼친 목록은 드롭다운 메뉴.
    ttk.Combobox처럼 config(values=...)와 <<ComboboxSelected>> 이벤트를 지원한다"""

    def __init__(self, master, textvariable, values, width=200, height=36, bg=None):
        super().__init__(master, fill=PANEL, stroke=BORDER, radius=6, width=width, height=height, bg=bg)
        self.var = textvariable
        self.values = list(values)
        self.chev = tk.Label(self.body, image=icon("chevron-down", TEXT2, 16), bg=PANEL, bd=0)
        self.chev.pack(side="right", padx=(0, max(0, px(6) - self.inset)))
        self.lbl = tk.Label(self.body, text=textvariable.get(), font=font(14), fg=TEXT, bg=PANEL, anchor="w", bd=0)
        self.lbl.pack(side="left", fill="x", expand=True, padx=(max(0, px(10) - self.inset), 0))
        for w in (self, self.body, self.lbl, self.chev):
            w.bind("<ButtonRelease-1>", self.open)
        textvariable.trace_add("write", lambda *_a: self.lbl.configure(text=self.var.get()))

    def configure(self, cnf=None, **kw):
        if "values" in kw:
            self.values = list(kw.pop("values"))
        if cnf or kw:
            return tk.Canvas.configure(self, cnf, **kw)
        return None

    config = configure

    def open(self, _e=None):
        self.update_idletasks()                 # 목록 폭 = 지금 보이는 상자 폭
        items = [(v, None, "", (lambda v=v: self.pick(v))) for v in self.values]
        self.set_ring(True)
        m = Menu(self, items, min_width=self.winfo_width() / S, checked=self.var.get(), keep_edit=True,
                 on_close=lambda: self.set_ring(False))
        m.show_below(self)
        return m

    def pick(self, v):
        self.var.set(v)
        self.event_generate("<<ComboboxSelected>>")


# ============================================================
#  버튼
# ============================================================
class Button(tk.Canvas):
    """둥근 버튼 (명세 3.1 + C6). kind: primary | secondary | ghost | icon | danger(삭제 아이콘)
    - 아이콘만 있으면 정사각형, 글이 있으면 내용 폭 + 좌우 여백
    - set_on(True): 아이콘 버튼은 틴트+강조색(토글 켜짐), 글 버튼은 누름색(메뉴 열림)"""
    KINDS = {
        "primary": dict(bg=(ACCENT, ACCENT_H, ACCENT_P, TINT_B), border=None, fg=("#FFFFFF",) * 4,
                        ic=("#FFFFFF",) * 4),
        "secondary": dict(bg=(PANEL, HOVER, PRESSED, BG), border=BORDER, fg=(TEXT, TEXT, TEXT, MUTED),
                          ic=(TEXT2, TEXT2, TEXT2, MUTED)),
        "ghost": dict(bg=(None, HOVER, PRESSED, None), border=None, fg=(TEXT, TEXT, TEXT, MUTED),
                      ic=(TEXT2, TEXT, TEXT, MUTED)),
        "icon": dict(bg=(None, HOVER, PRESSED, None), border=None, fg=(TEXT2, TEXT, TEXT, STRONG),
                     ic=(TEXT2, TEXT, TEXT, STRONG)),
        "danger": dict(bg=(None, DANGER_T, DANGER_P, None), border=None, fg=(TEXT2, DANGER, DANGER, STRONG),
                       ic=(TEXT2, DANGER, DANGER, STRONG)),
    }

    def __init__(self, master, text="", icon=None, kind="secondary", command=None, height=36, width=None,
                 padx=14, icon_size=None, font_size=14, bold=None, tip=None, key=None, tip_side="bottom",
                 bg=None, radius=None, min_width=None, anchor="center"):
        tk.Canvas.__init__(self, master, bg=bg or _bg_of(master), highlightthickness=0, bd=0, takefocus=0,
                           width=1, height=1)
        self.kind, self.text, self.icon_name, self.command = kind, text, icon, command
        self.anchor = anchor
        self.h = px(height)
        self.padx = px(padx)
        self.fixed_w = px(width) if width else None
        self.min_w = px(min_width) if min_width else 0
        self.isz = icon_size or (20 if kind in ("icon", "danger") and not text else 16)
        self.radius = px(radius) if radius is not None else (px(8) if height >= 34 else px(6))
        self.font = font(font_size, (kind == "primary") if bold is None else bold)
        self.hover = self.pressed = self.on = self.disabled = self.open = False
        self.compact = False
        self.bind("<Enter>", lambda e: self._st(hover=True))
        self.bind("<Leave>", lambda e: self._st(hover=False, pressed=False))
        self.bind("<ButtonPress-1>", lambda e: None if self.disabled else self._st(pressed=True))
        self.bind("<ButtonRelease-1>", self._release)
        if tip:
            tooltip(self, tip, key, tip_side)
        self._draw()

    # ---- 상태
    def _st(self, **kw):
        changed = False
        for k, v in kw.items():
            if getattr(self, k) != v:
                setattr(self, k, v)
                changed = True
        if changed:
            self._draw()

    def _release(self, e):
        was = self.pressed
        self._st(pressed=False)
        if was and 0 <= e.x < self.winfo_width() and 0 <= e.y < self.winfo_height():
            self.invoke()

    def invoke(self):
        if not self.disabled and self.command:
            return self.command()
        return None

    def set_on(self, on):
        self._st(on=bool(on))

    def set_open(self, on):
        """이 버튼이 연 메뉴가 열려 있는 동안 눌림 모양 (명세 3.10)"""
        self._st(open=bool(on))

    def set_compact(self, on):
        """글을 숨기고 아이콘만 (좁은 화면)"""
        self._st(compact=bool(on))

    def configure(self, cnf=None, **kw):
        mine = {k: kw.pop(k) for k in ("text", "icon", "state", "command") if k in kw}
        r = None
        if cnf or kw:
            r = tk.Canvas.configure(self, cnf, **kw)
        if mine:
            self.text = mine.get("text", self.text)
            self.icon_name = mine.get("icon", self.icon_name)
            self.command = mine.get("command", self.command)
            if "state" in mine:
                self.disabled = mine["state"] == "disabled"
            self._draw()
        return r

    config = configure

    def cget(self, key):
        if key == "text":
            return self.text
        return tk.Canvas.cget(self, key)

    # ---- 그리기
    def _width(self):
        if self.fixed_w:
            return self.fixed_w
        if not self.text or self.compact:
            return self.h
        w = 2 * self.padx + self.font.measure(self.text)
        if self.icon_name:
            w += px(self.isz) + px(6)
        return max(w, self.min_w)

    def _draw(self):
        w, h = self._width(), self.h
        tk.Canvas.configure(self, width=w, height=h)
        self.delete("all")
        st = self.KINDS[self.kind]
        i = 3 if self.disabled else 2 if (self.pressed or self.open) else 1 if self.hover else 0
        bg, fg, ic = st["bg"][i], st["fg"][i], st["ic"][i]
        if self.open and not self.disabled and self.kind in ("icon", "danger", "ghost"):
            bg, ic, fg = PRESSED, TEXT, TEXT
        border = st["border"]
        if self.on and not self.disabled:
            if self.kind in ("icon", "danger"):
                bg, ic, fg = TINT, (ACCENT_H if self.hover else ACCENT), ACCENT
            else:
                bg = PRESSED
        if bg or border:
            self.create_image(0, 0, anchor="nw", image=rrect(w, h, self.radius, bg or _bg_of(self), border))
        show_text = self.text and not self.compact
        if show_text:
            tw = self.font.measure(self.text)
            iw = px(self.isz) + px(6) if self.icon_name else 0
            x = self.padx if self.anchor == "w" else (w - tw - iw) / 2.0
            if self.icon_name:
                self.create_image(x + px(self.isz) / 2.0, h / 2.0, image=icon(self.icon_name, ic, self.isz))
                x += iw
            self.create_text(x, h / 2.0, text=self.text, anchor="w", fill=fg, font=self.font)
        elif self.icon_name:
            self.create_image(w / 2.0, h / 2.0, image=icon(self.icon_name, ic, self.isz))


class Logo(tk.Canvas):
    """로고: 28x28, 라운드 6, 강조색 바탕에 흰 JP"""

    def __init__(self, master, size=28, bg=None):
        s = px(size)
        super().__init__(master, width=s, height=s, bg=bg or _bg_of(master), highlightthickness=0, bd=0)
        self.create_image(0, 0, anchor="nw", image=rrect(s, s, px(6), ACCENT))
        self.create_text(s / 2.0, s / 2.0, text="JP", fill="#FFFFFF", font=font(12, True, "Segoe UI"))


class Chip(tk.Canvas):
    """파일 칩: 파일 아이콘 + 파일명(길면 말줄임) + 수정됨 점"""

    def __init__(self, master, bg=None):
        super().__init__(master, height=px(30), width=px(60), bg=bg or _bg_of(master), highlightthickness=0, bd=0)
        self.name, self.modified, self.max_w = "", False, px(220)
        tooltip(self, lambda: self.name + (" (수정됨)" if self.modified else ""))

    def set(self, name=None, modified=None, max_w=None):
        if name is not None:
            self.name = name
        if modified is not None:
            self.modified = modified
        if max_w is not None:
            self.max_w = px(max_w)
        self._draw()

    def _draw(self):
        f = font(14)
        h = px(30)
        fixed = px(8) + px(16) + px(6) + (px(6) + px(6) if self.modified else 0) + px(10)
        text = self.name
        room = self.max_w - fixed
        if f.measure(text) > room:
            while text and f.measure(text + "…") > room:
                text = text[:-1]
            text += "…"
        w = fixed + f.measure(text)
        self.configure(width=w)
        self.delete("all")
        self.create_image(0, 0, anchor="nw", image=rrect(w, h, px(6), BG, BORDER))
        x = px(8)
        self.create_image(x + px(8), h / 2.0, image=icon("file", TEXT2, 16))
        x += px(16) + px(6)
        self.create_text(x, h / 2.0, text=text, anchor="w", font=f, fill=TEXT)
        if self.modified:
            d = px(6)
            dx = x + f.measure(text) + px(6)
            self.create_image(dx, (h - d) // 2, anchor="nw", image=rrect(d, d, d / 2.0, ACCENT))


class Badge(tk.Canvas):
    """개수 배지: 높이 20, 라운드 10, 바탕 border, 13px 보조 글자"""

    def __init__(self, master, text="0", bg=None):
        super().__init__(master, height=px(20), width=px(22), bg=bg or _bg_of(master), highlightthickness=0, bd=0)
        self.set(text)

    def set(self, text):
        self.text = text
        f = font(13)
        h = px(20)
        w = max(px(22), f.measure(text) + px(14))
        self.configure(width=w)
        self.delete("all")
        self.create_image(0, 0, anchor="nw", image=rrect(w, h, h / 2.0, BORDER))
        self.create_text(w / 2.0, h / 2.0, text=text, font=f, fill=TEXT2)


class CoordLabel(tk.Frame):
    """상태 바 오른쪽 좌표 "x 598   y 48 pt" (x·y·pt 흐린 색).
    기존 코드처럼 config(text="x=..  y=..  (pt)")로 값을 넘기면 숫자만 뽑아 표시한다"""
    _RX = re.compile(r"x=\s*(-?[\d.]+)\s+y=\s*(-?[\d.]+)")

    def __init__(self, master, bg=CANVAS):
        tk.Frame.__init__(self, master, bg=bg)
        f = font(13)
        self.parts = []
        for text, col, padl in (("x", MUTED, 0), ("", TEXT2, 4), ("y", MUTED, 14), ("", TEXT2, 4), ("pt", MUTED, 4)):
            lb = tk.Label(self, text=text, font=f, fg=col, bg=bg, bd=0)
            lb.pack(side="left", padx=(px(padl), 0))
            self.parts.append(lb)
        self.configure(text="")

    def configure(self, cnf=None, **kw):
        if "text" in kw:
            m = self._RX.search(kw.pop("text") or "")
            show = m is not None
            for lb in self.parts:
                if show:
                    lb.pack_configure()
            self.parts[1].configure(text=m.group(1) if m else "")
            self.parts[3].configure(text=m.group(2) if m else "")
            for i in (0, 2, 4):
                self.parts[i].configure(fg=MUTED if show else _bg_of(self))
        if cnf or kw:
            return tk.Frame.configure(self, cnf, **kw)
        return None

    config = configure


# ============================================================
#  도구 레일 (C7: 카드 폭 60, 버튼 44x44 라운드 8, 아이콘 20)
# ============================================================
class Rail(tk.Canvas):
    """도구 레일 카드: 도구 버튼(라디오) + 구분선 + 토글 + (아래) 도움말.
    tools = [(값, 아이콘, 툴팁, 단축키)], toggle = (아이콘, 툴팁함수, BooleanVar), bottom = (아이콘, 툴팁, 명령)"""

    def __init__(self, master, tools, variable, command, toggle=None, bottom=None, width=60, bg=None):
        super().__init__(master, width=px(width), height=px(200), bg=bg or _bg_of(master, CANVAS),
                         highlightthickness=0, bd=0, takefocus=0)
        self.tools, self.var, self.command = tools, variable, command
        self.toggle, self.bottom = toggle, bottom
        self.B, self.gap, self.top = px(44), px(4), px(8)
        self.hover = None
        self.press = None
        self.bottom_on = False          # 아래 '?'의 팝오버가 열려 있는 동안 활성 표시
        self.slots = []
        self._bgimg = None
        self._bgkey = None
        variable.trace_add("write", lambda *_a: self._draw())
        if toggle:
            toggle[2].trace_add("write", lambda *_a: self._draw())
        self.bind("<Configure>", lambda e: self._draw())
        self.bind("<Motion>", self._motion)
        self.bind("<Leave>", lambda e: (self._set_hover(None), TIPS.cancel()))
        self.bind("<ButtonPress-1>", self._press)
        self.bind("<ButtonRelease-1>", self._release)

    def _layout(self):
        W, H = self.winfo_width(), self.winfo_height()
        B = self.B
        x0 = (W - B) // 2
        y = self.top
        slots = []
        for value, ic, tip, key in self.tools:
            slots.append(("tool", value, ic, tip, key, (x0, y, x0 + B, y + B)))
            y += B + self.gap
        self.div_y = y + px(2)
        y = self.div_y + 1 + px(10)
        if self.toggle:
            ic, tip, _var = self.toggle
            slots.append(("toggle", None, ic, tip, None, (x0, y, x0 + B, y + B)))
            y += B + self.gap
        if self.bottom:
            yb = H - self.top - B
            if yb >= y:
                ic, tip, _cmd = self.bottom
                slots.append(("bottom", None, ic, tip, None, (x0, yb, x0 + B, yb + B)))
        self.slots = slots

    def _draw(self):
        W, H = self.winfo_width(), self.winfo_height()
        if W <= 2 or H <= 2:
            return
        self._layout()
        self.delete("all")
        if (W, H) != self._bgkey:
            self._bgimg = rrect(W, H, px(10), PANEL, BORDER, outer=_bg_of(self), cache=False)
            self._bgkey = (W, H)
        self.create_image(0, 0, anchor="nw", image=self._bgimg)
        x0 = (W - px(24)) // 2
        self.create_line(x0, self.div_y, x0 + px(24), self.div_y, fill=BORDER)
        cur = self.var.get()
        for i, (kind, value, ic, _tip, _key, (a, b, c, d)) in enumerate(self.slots):
            active = ((kind == "tool" and value == cur) or (kind == "toggle" and self.toggle[2].get())
                      or (kind == "bottom" and self.bottom_on))
            hov = i == self.hover
            if active:
                bg, col = TINT, ACCENT_H if hov else ACCENT
            elif self.press == i:
                bg, col = PRESSED, TEXT
            elif hov:
                bg, col = HOVER, TEXT
            else:
                bg, col = None, TEXT2
            if bg:
                self.create_image(a, b, anchor="nw", image=rrect(c - a, d - b, px(8), bg))
            self.create_image((a + c) / 2.0, (b + d) / 2.0, image=icon(ic, col, 20))
            if active and kind == "tool":         # 활성 도구 표시 막대 (레일 왼쪽 끝)
                bh = px(24)
                self.create_image(0, (b + d - bh) // 2, anchor="nw",
                                  image=rrect(max(2, px(3)), bh, px(1.5), ACCENT))

    def _slot_at(self, x, y):
        for i, s in enumerate(self.slots):
            a, b, c, d = s[5]
            if a <= x < c and b <= y < d:
                return i
        return None

    def _set_hover(self, i):
        if i != self.hover:
            self.hover = i
            self._draw()

    def _motion(self, e):
        i = self._slot_at(e.x, e.y)
        if i != self.hover:
            self._set_hover(i)
            if i is None:
                TIPS.cancel()
            else:
                _k, _v, _ic, tip, key, bbox = self.slots[i]
                TIPS.schedule(self, tip, key, "right", bbox)

    def _press(self, e):
        TIPS.cancel()
        self.press = self._slot_at(e.x, e.y)
        self._draw()

    def _release(self, e):
        i, self.press = self.press, None
        j = self._slot_at(e.x, e.y)
        self._draw()
        if i is not None and i == j:
            self.invoke_slot(i)

    def invoke_slot(self, i):
        kind, value = self.slots[i][0], self.slots[i][1]
        if kind == "tool":
            self.var.set(value)
            self.command()
        elif kind == "toggle":
            v = self.toggle[2]
            v.set(not v.get())
        elif kind == "bottom":
            self.bottom[2]()

    def invoke(self, value):
        """(점검용) 도구 값 / 'toggle' / 'bottom' 실행"""
        self._layout()
        for i, s in enumerate(self.slots):
            if s[1] == value or s[0] == value:
                self.invoke_slot(i)
                return True
        return False

    def set_bottom_on(self, on):
        if bool(on) != self.bottom_on:
            self.bottom_on = bool(on)
            self._draw()

    def slot_widget_bbox(self, kind):
        for s in self.slots:
            if s[0] == kind:
                return s[5]
        return None


# ============================================================
#  세그먼트 / 토글 / 슬라이더 / 스와치
# ============================================================
class Segmented(tk.Canvas):
    """세그먼트 컨트롤 (명세 3.4). items = [(값, 아이콘|None, 글|None, 툴팁|None)].
    variable을 주면 그 변수와 묶이고, command(값)는 클릭할 때 불린다"""

    def __init__(self, master, items, variable=None, command=None, height=34, icon_size=20, font_size=13,
                 width=120, bg=None):
        super().__init__(master, height=px(height), width=px(width), bg=bg or _bg_of(master),
                         highlightthickness=0, bd=0, takefocus=0)
        self.items, self.var, self.command = items, variable, command
        self.isz, self.fs = icon_size, font_size
        self.value = variable.get() if variable is not None else None
        self.hover = None
        if variable is not None:
            variable.trace_add("write", lambda *_a: self.set(variable.get()))
        self.bind("<Configure>", lambda e: self._draw())
        self.bind("<Motion>", self._motion)
        self.bind("<Leave>", lambda e: (self._set_hover(None), TIPS.cancel()))
        self.bind("<ButtonRelease-1>", self._click)

    def set(self, value):
        if value != self.value:
            self.value = value
            self._draw()

    def _cells(self):
        """칸 나누기. 글만 있는 칸들은 글 폭(굵게 기준 + 좌우 8)에 비례해서 나누고 남는 폭은 고르게.
        그래도 좁으면 글자를 한 단계 작게 (self.fs_now)"""
        W, H = self.winfo_width(), self.winfo_height()
        pad = gap = px(2)
        n = len(self.items)
        avail = W - 2 * pad - (n - 1) * gap
        key = (W, H)
        if getattr(self, "_ckey", None) == key:
            return self._ccache, pad, H
        ws = [avail / float(n)] * n
        self.fs_now = self.fs
        texts = [it[2] for it in self.items]
        if all(t and not it[1] for t, it in zip(texts, self.items)):
            for size in (self.fs, self.fs - 1):
                f = font(size, True)
                nat = [f.measure(t) + 2 * px(8) for t in texts]
                self.fs_now = size
                if sum(nat) <= avail:
                    break
            tot = float(sum(nat))
            extra = (avail - tot) / n
            ws = [w + extra for w in nat] if extra >= 0 else [w * avail / tot for w in nat]
        cells, x = [], float(pad)
        for w in ws:
            cells.append((x, x + w))
            x += w + gap
        self._ckey, self._ccache = key, cells
        return cells, pad, H

    def _draw(self):
        W, H = self.winfo_width(), self.winfo_height()
        if W <= 2 or H <= 2:
            return
        self.delete("all")
        self.create_image(0, 0, anchor="nw", image=rrect(W, H, px(6), HOVER))
        cells, pad, _ = self._cells()
        for i, ((x0, x1), (value, ic, text, _tip)) in enumerate(zip(cells, self.items)):
            on = value == self.value
            if on:
                self.create_image(int(round(x0)), pad, anchor="nw",
                                  image=rrect(int(round(x1 - x0)), H - 2 * pad, px(4), PANEL, BORDER))
            col = ACCENT if on else TEXT if i == self.hover else TEXT2
            xm = (x0 + x1) / 2.0
            if ic:
                self.create_image(xm, H / 2.0, image=icon(ic, col, self.isz))
            else:
                self.create_text(xm, H / 2.0, text=text, fill=col, font=font(getattr(self, "fs_now", self.fs), on))

    def _index(self, x):
        cells, _p, _h = self._cells()
        for i, (x0, x1) in enumerate(cells):
            if x0 - px(1) <= x <= x1 + px(1):
                return i
        return None

    def _set_hover(self, i):
        if i != self.hover:
            self.hover = i
            self._draw()

    def _motion(self, e):
        i = self._index(e.x)
        if i != self.hover:
            self._set_hover(i)
            tip = self.items[i][3] if i is not None else None
            if tip:
                cells, pad, H = self._cells()
                x0, x1 = cells[i]
                TIPS.schedule(self, tip, None, "bottom", (int(x0), 0, int(x1), H))
            else:
                TIPS.cancel()

    def _click(self, e):
        i = self._index(e.x)
        if i is not None and 0 <= e.y < self.winfo_height():
            self.invoke(self.items[i][0])

    def invoke(self, value):
        TIPS.cancel()
        if self.var is not None:
            self.var.set(value)
        else:
            self.set(value)
        if self.command:
            self.command(value)


class Toggle(tk.Canvas):
    """토글 스위치 32x18 (명세 3.5), BooleanVar와 묶임"""

    def __init__(self, master, variable, command=None, bg=None):
        self.W, self.H = px(32), px(18)
        super().__init__(master, width=self.W, height=self.H, bg=bg or _bg_of(master), highlightthickness=0,
                         bd=0, takefocus=0)
        self.var, self.command = variable, command
        variable.trace_add("write", lambda *_a: self._draw())
        self.bind("<ButtonRelease-1>", lambda e: self.invoke())
        self._draw()

    def _img(self, on):
        W, H = self.W, self.H
        r = H / 2.0
        k = px(14) / 2.0
        cx = W - r if on else r
        body = ('<rect width="%d" height="%d" rx="%g" fill="%s"/>' % (W, H, r, ACCENT if on else STRONG)
                + _circle(cx, r, k, "#FFFFFF"))
        return _cached(("tg", W, H, on), lambda: svg_photo(_svg(W, H, body)))

    def _draw(self):
        self.delete("all")
        try:
            on = bool(self.var.get())
        except tk.TclError:
            on = False
        self.create_image(0, 0, anchor="nw", image=self._img(on))

    def invoke(self):
        self.var.set(not bool(self.var.get()))
        if self.command:
            self.command()


def _knob(hover):
    d = px(16)
    sw = max(1.5, px(2))
    body = _circle(d / 2.0, d / 2.0, d / 2.0 - sw / 2.0, TINT if hover else PANEL, ACCENT_H if hover else ACCENT, sw)
    return _cached(("knob", d, hover), lambda: svg_photo(_svg(d, d, body)))


class Slider(tk.Frame):
    """슬라이더 + 값 상자 (명세 3.6 + C11). Tk 변수(IntVar/DoubleVar)와 묶이고 값 상자에서 직접 입력 가능"""

    def __init__(self, master, variable, from_, to, step, unit="", bg=None):
        bgc = bg or _bg_of(master)
        tk.Frame.__init__(self, master, bg=bgc)
        self.var, self.lo, self.hi, self.step, self.unit = variable, from_, to, step, unit
        self.is_int = isinstance(variable, tk.IntVar)
        self.box = RoundPanel(self, fill=PANEL, stroke=BORDER, radius=6, width=72, height=30, bg=bgc)
        self.box.pack(side="right")
        self.cv = tk.Canvas(self, height=px(30), width=px(120), bg=bgc, highlightthickness=0, bd=0, takefocus=0)
        self.cv.pack(side="left", fill="x", expand=True, padx=(0, px(12)))
        tk.Label(self.box.body, text=unit, font=font(13), fg=MUTED, bg=PANEL, bd=0).pack(
            side="right", padx=(px(4), max(0, px(8) - self.box.inset)))
        e = self.entry = tk.Entry(self.box.body, bd=0, relief="flat", highlightthickness=0, bg=PANEL, fg=TEXT,
                                  insertbackground=TEXT, font=font(14), justify="right", width=4,
                                  selectbackground=TINT_B, selectforeground=TEXT)
        e.jp_prop = True
        e.pack(side="right", fill="x", expand=True)
        self.hover = False
        self.dragging = False
        c = self.cv
        c.bind("<Configure>", lambda _e: self._draw())
        c.bind("<ButtonPress-1>", self._press)
        c.bind("<B1-Motion>", lambda ev: self._set(self._v_of(ev.x)))
        c.bind("<ButtonRelease-1>", lambda _e: self._end())
        c.bind("<Motion>", self._motion)
        c.bind("<Leave>", lambda _e: self._hov(False))
        c.bind("<MouseWheel>", self._wheel)
        e.bind("<MouseWheel>", self._wheel)
        e.bind("<Return>", lambda _e: self._commit())
        e.bind("<KP_Enter>", lambda _e: self._commit())
        e.bind("<FocusOut>", lambda _e: (self._commit(), self.box.set_ring(False)), add="+")
        e.bind("<FocusIn>", lambda _e: self.box.set_ring(True), add="+")
        e.bind("<KeyRelease>", self._live)
        variable.trace_add("write", lambda *_a: self._sync())
        self._sync()

    def value(self):
        try:
            v = float(self.var.get())
        except (tk.TclError, ValueError):
            v = float(self.lo)
        return min(self.hi, max(self.lo, v))

    def fmt(self, v):
        if self.is_int:
            return "%d" % int(round(v))
        return ("%.2f" % v).rstrip("0").rstrip(".")

    def _snap(self, v):
        v = min(self.hi, max(self.lo, v))
        v = self.lo + math.floor((v - self.lo) / self.step + 0.5) * self.step      # .5는 항상 올림
        return min(self.hi, round(v, 6))

    def _set(self, v, snap=True):
        """snap=False: 값 상자에 직접 입력한 값 - 범위만 맞추고 단계로 반올림하지 않는다"""
        v = self._snap(v) if snap else min(self.hi, max(self.lo, v))
        if self.is_int:
            v = int(math.floor(v + 0.5))
        try:
            same = abs(float(self.var.get()) - v) < 1e-9
        except (tk.TclError, ValueError):
            same = False
        if not same:
            self.var.set(v)

    def _x_of(self, v):
        W = self.cv.winfo_width()
        m = px(8)
        return m + (v - self.lo) / float(self.hi - self.lo) * max(1, W - 2 * m)

    def _v_of(self, x):
        W = self.cv.winfo_width()
        m = px(8)
        return self.lo + (x - m) / float(max(1, W - 2 * m)) * (self.hi - self.lo)

    def _draw(self):
        c = self.cv
        W, H = c.winfo_width(), c.winfo_height()
        if W <= 2:
            return
        c.delete("all")
        m, y = px(8), H / 2.0
        x = self._x_of(self.value())
        lw = max(2, px(4))
        c.create_line(m, y, W - m, y, width=lw, fill=BORDER, capstyle="round")
        c.create_line(m, y, x, y, width=lw, fill=ACCENT, capstyle="round")
        c.create_image(x, y, image=_knob(self.hover or self.dragging))

    def _sync(self):
        self._draw()
        try:
            focused = self.entry.focus_get() is self.entry
        except (KeyError, tk.TclError):
            focused = False
        if not focused:
            self.entry.delete(0, "end")
            self.entry.insert(0, self.fmt(self.value()))

    def _press(self, e):
        TIPS.cancel()
        self.dragging = True
        self._set(self._v_of(e.x))
        self._draw()

    def _end(self):
        self.dragging = False
        self._draw()

    def _motion(self, e):
        near = abs(e.x - self._x_of(self.value())) <= px(10)
        self._hov(near)

    def _hov(self, on):
        if on != self.hover:
            self.hover = on
            self._draw()

    def _wheel(self, e):
        try:
            focused = self.entry.focus_get() is self.entry
        except (KeyError, tk.TclError):
            focused = False
        if not focused:
            return None                     # 카드(스크롤 영역)가 휠을 받는다 - 실수로 값이 바뀌지 않게
        self._set(self.value() + (self.step if e.delta > 0 else -self.step))
        return "break"

    def _parse(self):
        try:
            return float(self.entry.get().replace(",", ".").strip())
        except ValueError:
            return None

    def _live(self, e):
        if e.keysym in ("Return", "KP_Enter", "Tab"):
            return
        v = self._parse()
        if v is not None and self.lo <= v <= self.hi:
            self._set(v, snap=False)

    def _commit(self):
        v = self._parse()
        if v is not None:
            self._set(v, snap=False)
        self.entry.delete(0, "end")
        self.entry.insert(0, self.fmt(self.value()))

    def set_value(self, v):
        """(점검용)"""
        self._set(v)


def swatch_img(color, state, cell):
    """스와치 1칸 이미지 (명세 3.7 + C9: 칸 30, 원 26, 선택 링 2 + 안쪽 원 20).
    color = '#RRGGBB' | None('없음') | '+'(직접 선택),  state = n 기본 / h 호버 / s 선택"""
    key = ("sw", color, state, cell)

    def make():
        c = cell / 2.0
        R, r_in = px(26) / 2.0, px(20) / 2.0
        b = []
        if state in ("h", "s"):
            sw = max(1.5, px(2))
            b.append(_circle(c, c, c - sw / 2.0, "none", ACCENT if state == "s" else STRONG, sw))
            rr = r_in
        else:
            rr = R
        if color is None:
            b.append(_circle(c, c, rr - 0.5, "#FFFFFF", STRONG, 1))
            d = rr * 0.6
            b.append('<line x1="%g" y1="%g" x2="%g" y2="%g" stroke="%s" stroke-width="%g" stroke-linecap="round"/>'
                     % (c - d, c + d, c + d, c - d, MUTED, max(1.0, 1.5 * S)))
        elif color == "+":
            b.append(_circle(c, c, rr - 0.5, "#FFFFFF", BORDER, 1))
            d = px(5)
            w = max(1.0, 1.5 * S)
            b.append('<path d="M%g %gH%gM%g %gV%g" stroke="%s" stroke-width="%g" stroke-linecap="round"/>'
                     % (c - d, c, c + d, c, c - d, c + d, TEXT2, w))
        else:
            light = is_light(color)
            b.append(_circle(c, c, rr - (0.5 if light else 0), color, BORDER if light else None, 1))
        return svg_photo(_svg(cell, cell, "".join(b)))
    return _cached(key, make)


class SwatchRow(tk.Canvas):
    """색상 스와치 줄: 팔레트 8칸 + 마지막 '+'(직접 선택). 팔레트 안의 None = '없음' 칸.
    get() -> (색, 없음여부), pick(색|None), custom() = 색 고르기 창"""

    def __init__(self, master, palette, get, pick, custom, value_label=None, bg=None):
        self.cell = px(30)
        super().__init__(master, height=self.cell, width=px(270), bg=bg or _bg_of(master), highlightthickness=0,
                         bd=0, takefocus=0)
        self.palette = list(palette)
        self.get, self.pick, self.custom = get, pick, custom
        self.vlabel = value_label
        self.hover = None
        self.bind("<Configure>", lambda e: self.refresh())
        self.bind("<Motion>", self._motion)
        self.bind("<Leave>", lambda e: (self._set_hover(None), TIPS.cancel()))
        self.bind("<ButtonRelease-1>", self._click)

    def _items(self):
        return self.palette + ["+"]

    def _xs(self):
        W = self.winfo_width()
        if W <= 2:
            W = int(self.cget("width"))
        n = len(self.palette) + 1
        step = (W - self.cell) / float(n - 1)
        return [int(round(i * step)) for i in range(n)]

    def selected(self):
        """(선택 칸 번호, '+'칸에 보일 사용자 색)"""
        color, none = self.get()
        if none:
            return (self.palette.index(None) if None in self.palette else -1), None
        up = (color or "").upper()
        for i, p in enumerate(self.palette):
            if p and p.upper() == up:
                return i, None
        return len(self.palette), color

    def refresh(self):
        self.delete("all")
        sel, custom = self.selected()
        for i, (x, item) in enumerate(zip(self._xs(), self._items())):
            st = "s" if i == sel else "h" if i == self.hover else "n"
            col = custom if (item == "+" and custom) else item
            self.create_image(x, 0, anchor="nw", image=swatch_img(col, st, self.cell))
        if self.vlabel is not None:
            color, none = self.get()
            self.vlabel.configure(text="없음" if none else (color or "").upper())

    def _index(self, x):
        for i, x0 in enumerate(self._xs()):
            if x0 <= x < x0 + self.cell:
                return i
        return None

    def _set_hover(self, i):
        if i != self.hover:
            self.hover = i
            self.refresh()

    def _motion(self, e):
        i = self._index(e.x)
        if i != self.hover:
            self._set_hover(i)
            if i is None:
                TIPS.cancel()
            else:
                item = self._items()[i]
                tip = "없음" if item is None else "직접 선택…" if item == "+" else item.upper()
                x0 = self._xs()[i]
                TIPS.schedule(self, tip, None, "bottom", (x0, 0, x0 + self.cell, self.cell))

    def _click(self, e):
        i = self._index(e.x)
        if i is not None:
            self.invoke(i)

    def invoke(self, i):
        TIPS.cancel()
        item = self._items()[i]
        if item == "+":
            self.custom()
        else:
            self.pick(item)


# ============================================================
#  썸네일 목록 (ttk.Treeview 호환 일부)
# ============================================================
def _flat(items):
    out = []
    for it in items:
        if isinstance(it, (list, tuple)):
            out.extend(_flat(it))
        elif it is not None and it != "":
            out.append(str(it))
    return out


class ThumbList(tk.Canvas):
    """페이지 썸네일 카드 목록. 기존 코드가 쓰던 ttk.Treeview 함수를 같은 이름으로 제공한다:
    insert / delete / get_children / exists / item(image=) / selection / selection_set / selection_add /
    selection_remove / focus / see, 그리고 사용자가 선택을 바꾸면 <<TreeviewSelect>> 이벤트.
    클릭=하나, Ctrl+클릭=추가/빼기, Shift+클릭=범위, 위/아래 방향키, 휠 스크롤"""

    def __init__(self, master, box=(124, 170), size_fn=None, bg=None):
        super().__init__(master, bg=bg or PANEL, highlightthickness=0, bd=0, takefocus=1, width=px(200),
                         height=px(200), yscrollincrement=px(20))
        self.scroll = InlineScroll(self)
        self.box = (px(box[0]), px(box[1]))
        self.size_fn = size_fn
        self._order, self._d, self._sel = [], {}, set()
        self._focus, self._anchor, self._hover = "", None, None
        self._job = None
        self._W = None
        self.PAD, self.NUM_GAP, self.NUM_H, self.SLOT_GAP, self.TOP = px(7), px(6), px(18), px(10), px(6)
        self.bind("<Configure>", self._on_configure)
        self.bind("<Motion>", self._motion)
        self.bind("<Leave>", lambda e: (self._set_hover(None), self.scroll.set_hover(False)))
        self.bind("<ButtonPress-1>", lambda e: self._click(e, "one"))
        self.bind("<Control-ButtonPress-1>", lambda e: self._click(e, "toggle"))
        self.bind("<Shift-ButtonPress-1>", lambda e: self._click(e, "range"))
        self.bind("<B1-Motion>", lambda e: self.scroll.drag(e.y))
        self.bind("<ButtonRelease-1>", lambda e: self.scroll.release())
        self.bind("<MouseWheel>", self._wheel)
        for k, d in (("<Up>", -1), ("<Down>", 1)):
            self.bind(k, lambda e, d=d: self._key(d, False))
            self.bind("<Shift-%s>" % k[1:-1], lambda e, d=d: self._key(d, True))
        self.bind("<Home>", lambda e: self._key_to(0))
        self.bind("<End>", lambda e: self._key_to(len(self._order) - 1))

    # ---- Treeview 호환 함수
    def insert(self, parent, index, iid=None, text="", image=None, **_kw):
        iid = str(iid if iid is not None else len(self._order))
        size = None
        if image is not None:
            size = (image.width(), image.height())
        elif self.size_fn is not None:
            size = self.size_fn(iid)
        d = {"text": str(text).strip(), "img": image, "size": size or self.box}
        if index == "end":
            self._order.append(iid)
        else:
            self._order.insert(int(index), iid)
        self._d[iid] = d
        self._schedule()
        return iid

    def delete(self, *items):
        for iid in _flat(items):
            if iid in self._d:
                del self._d[iid]
                self._order.remove(iid)
                self._sel.discard(iid)
                if self._focus == iid:
                    self._focus = ""
        if not self._order:
            self._sel.clear()
        self._layout()

    def get_children(self, _item=""):
        return tuple(self._order)

    def exists(self, iid):
        return str(iid) in self._d

    def item(self, iid, option=None, **kw):
        d = self._d[str(iid)]
        if "text" in kw:
            d["text"] = str(kw["text"]).strip()
        if "image" in kw:
            img = kw["image"]
            d["img"] = img
            size = (img.width(), img.height()) if img else d["size"]
            if size != d["size"]:
                d["size"] = size
                self._schedule()
            elif d.get("tid"):
                self.itemconfigure(d["tid"], image=img)
            elif d.get("card") and img:
                x0, y0, _w, _h = d["card"]
                d["tid"] = self.create_image(x0 + self.PAD, y0 + self.PAD, anchor="nw", image=img)
                self.scroll.draw()
        if option is not None:
            return d.get({"image": "img"}.get(option, option))
        return {"text": d["text"], "image": d["img"]}

    def selection(self):
        return tuple(i for i in self._order if i in self._sel)

    def selection_set(self, *items):
        self._sel = set(i for i in _flat(items) if i in self._d)
        self._restyle()

    def selection_add(self, *items):
        self._sel |= set(i for i in _flat(items) if i in self._d)
        self._restyle()

    def selection_remove(self, *items):
        self._sel -= set(_flat(items))
        self._restyle()

    def focus(self, item=None):
        if item is None:
            return self._focus
        self._focus = self._anchor = str(item)     # Shift+클릭 범위의 기준점도 함께 (v1.2.1 Treeview와 같게)
        return None

    def see(self, iid):
        iid = str(iid)
        if self._job is not None:            # 배치가 끝난 뒤에
            self.after_idle(lambda: self.see(iid))
            return
        d = self._d.get(iid)
        if not d or "slot" not in d:
            return
        y0, y1 = d["slot"]
        total = max(1, self._total)
        top = self.canvasy(0)
        vh = self.winfo_height()
        inc = self._inc()       # Tk 는 스크롤 위치를 inc 단위로 반올림한다 -> 잘리지 않는 쪽으로 미리 맞춘다
        if y0 < top or (y1 - y0) > vh:              # 위로 벗어났거나 보기보다 큰 항목 -> 윗부분을 맞춤
            need = max(0, y0 - self.TOP)
            if inc > 0:
                need = need // inc * inc                # 내림 (위가 잘리지 않게)
            self.yview_moveto(need / float(total))
        elif y1 > top + vh:
            need = y1 - vh
            if inc > 0:
                need = -(-need // inc) * inc            # 올림 (아래가 잘리지 않게)
            self.yview_moveto(need / float(total))

    def _inc(self):
        try:
            return int(round(self.winfo_fpixels(self.cget("yscrollincrement"))))
        except (tk.TclError, ValueError):
            return 0

    # ---- 배치 / 그리기
    def _schedule(self):
        if self._job is None:
            self._job = self.after_idle(self._layout)

    def _on_configure(self, e):
        if e.width != self._W:
            self._W = e.width
            self._layout()
        else:
            self._set_region()
            self.scroll.draw()

    def _layout(self):
        if self._job is not None:
            try:
                self.after_cancel(self._job)
            except (tk.TclError, ValueError):
                pass
            self._job = None
        tk.Canvas.delete(self, "all")
        W = self.winfo_width()
        if W <= 2:
            W = int(self.cget("width"))
        y = self.TOP
        for iid in self._order:
            d = self._d[iid]
            tw, th = d["size"]
            cw, ch = tw + 2 * self.PAD, th + 2 * self.PAD
            x0 = (W - cw) // 2
            d["card"] = (x0, y, cw, ch)
            y1 = y + ch + self.NUM_GAP + self.NUM_H + self.SLOT_GAP
            d["slot"] = (y, y1)
            d["cid"] = self.create_image(x0, y, anchor="nw", image=self._card_img(iid))
            d["tid"] = self.create_image(x0 + self.PAD, y + self.PAD, anchor="nw", image=d["img"]) \
                if d["img"] else None
            on = iid in self._sel
            d["nid"] = self.create_text(W / 2.0, y + ch + self.NUM_GAP + self.NUM_H / 2.0, text=d["text"],
                                        font=font(13, on), fill=ACCENT if on else TEXT2)
            y = y1
        self._content_h = y + px(4)
        self._set_region(W)
        self.scroll.draw()

    def _set_region(self, W=None):
        """스크롤 영역. 맨 아래까지 내린 위치가 스크롤 단위(yscrollincrement)의 배수가 되게 끝을 늘린다
        (Tk 는 위치를 단위로 반올림하므로 그렇지 않으면 마지막 썸네일 아래가 몇 px 잘린다)"""
        if W is None:
            W = self.winfo_width()
            if W <= 2:
                W = int(self.cget("width"))
        total = getattr(self, "_content_h", px(4))
        vh = self.winfo_height()
        inc = self._inc()
        if inc > 0 and vh > 2 and total > vh:
            total += (-(total - vh)) % inc
        self._total = total
        self.configure(scrollregion=(0, 0, W, total))

    def _card_img(self, iid):
        d = self._d[iid]
        _x, _y, cw, ch = d["card"]
        if iid in self._sel:
            return rrect(cw, ch, px(6), TINT, ACCENT, sw=max(2, px(2)))
        if iid == self._hover:
            return rrect(cw, ch, px(6), PANEL, TINT_B)
        return rrect(cw, ch, px(6), PANEL, BORDER)

    def _restyle(self, only=None):
        for iid in (only or self._order):
            d = self._d.get(iid)
            if not d or not d.get("cid"):
                continue
            on = iid in self._sel
            self.itemconfigure(d["cid"], image=self._card_img(iid))
            self.itemconfigure(d["nid"], font=font(13, on), fill=ACCENT if on else TEXT2)

    # ---- 마우스 / 키보드
    def _iid_at(self, y):
        y = self.canvasy(y)
        for iid in self._order:
            s = self._d[iid].get("slot")
            if s and s[0] <= y < s[1]:
                return iid
        return None

    def _set_hover(self, iid):
        if iid != self._hover:
            old, self._hover = self._hover, iid
            self._restyle([i for i in (old, iid) if i])

    def _motion(self, e):
        on_bar = self.scroll.hit(e.x)
        self.scroll.set_hover(on_bar)
        self._set_hover(None if on_bar else self._iid_at(e.y))

    def _click(self, e, how):
        self.focus_set()
        if self.scroll.hit(e.x):
            self.scroll.press(e.y)
            return "break"
        iid = self._iid_at(e.y)
        if iid is None:
            return "break"
        if how == "toggle":
            if iid in self._sel:
                self._sel.discard(iid)
            else:
                self._sel.add(iid)
            self._anchor = iid
        elif how == "range" and self._anchor in self._d:
            a, b = self._order.index(self._anchor), self._order.index(iid)
            self._sel = set(self._order[min(a, b):max(a, b) + 1])
        else:
            self._sel = {iid}
            self._anchor = iid
        self._focus = iid
        self._restyle()
        self.event_generate("<<TreeviewSelect>>")
        return "break"

    def _key(self, d, extend):
        if not self._order:
            return "break"
        cur = self._focus if self._focus in self._d else self._order[0]
        i = max(0, min(len(self._order) - 1, self._order.index(cur) + d))
        self._key_to(i, extend)
        return "break"

    def _key_to(self, i, extend=False):
        if not self._order:
            return "break"
        iid = self._order[max(0, min(len(self._order) - 1, i))]
        if extend and self._anchor in self._d:
            a, b = self._order.index(self._anchor), self._order.index(iid)
            self._sel = set(self._order[min(a, b):max(a, b) + 1])
        else:
            self._sel = {iid}
            self._anchor = iid
        self._focus = iid
        self._restyle()
        self.see(iid)
        self.event_generate("<<TreeviewSelect>>")
        return "break"

    def _wheel(self, e):
        n = wheel_units(self, e)
        if n:
            self.yview_scroll(-n * 3, "units")
        return "break"

    # ---- 파일 끌어다 놓기: 끼워 넣을 자리 표시
    def drop_index(self, y):
        """위젯 y(목록 밖이면 위·아래 끝으로) -> 끼워 넣을 위치 0~n.
        썸네일의 위쪽 절반이면 그 앞, 아래쪽 절반이면 그 뒤"""
        if self._job is not None:
            self._layout()
        y = self.canvasy(min(max(0, y), max(0, self.winfo_height() - 1)))
        for k, iid in enumerate(self._order):
            c = self._d[iid].get("card")
            if c and y < c[1] + c[3] / 2.0:
                return k
        return len(self._order)

    def show_drop(self, index):
        """index 자리(그 썸네일 바로 위, 끝이면 마지막 아래)에 강조색 가로선"""
        tk.Canvas.delete(self, "dropmark")
        n = len(self._order)
        if not n:
            return
        if index < n:
            y = self._d[self._order[index]]["slot"][0] - (self.SLOT_GAP / 2.0 if index else self.TOP / 2.0)
        else:
            y = self._d[self._order[-1]]["slot"][1] - self.SLOT_GAP / 2.0
        W = self.winfo_width()
        x0, x1 = px(12), W - px(16)
        r = max(3, px(4))
        top = self.canvasy(0)                   # 반쯤 가려진 썸네일의 앞 자리도 보이게 화면 안으로
        y = min(max(y, top + r + 1), top + self.winfo_height() - r - 1)
        self.create_line(x0, y, x1, y, fill=ACCENT, width=max(2, px(3)), capstyle="round", tags="dropmark")
        for x in (x0, x1):
            self.create_oval(x - r, y - r, x + r, y + r, fill=ACCENT, outline=PANEL, tags="dropmark")
        self.tag_raise("dropmark")

    def clear_drop(self):
        tk.Canvas.delete(self, "dropmark")

    def drop_scroll(self, y, boost=0):
        """끌어다 놓는 중 목록 위·아래 끝 가까이(y = 위젯 y)면 스크롤.
        끝에 깊이 들어갈수록(1~3칸), 오래 머무를수록(boost 칸 더) 빨라진다.
        끝 가까이가 아니면 None, 끝이지만 더 못 움직이면 False, 움직였으면 True"""
        edge = px(36)
        h = self.winfo_height()
        if y < edge:
            d, depth = -1, (edge - y) / float(edge)
        elif y > h - edge:
            d, depth = 1, (y - (h - edge)) / float(edge)
        else:
            return None
        n = 1 + int(min(1.0, depth) * 2) + max(0, int(boost))
        top0 = self.canvasy(0)
        self.yview_scroll(d * n, "units")
        return self.canvasy(0) != top0

    def click_item(self, iid, how="one"):
        """(점검용) 사용자가 클릭한 것처럼 선택"""
        if self._job is not None:
            self._layout()
        d = self._d[str(iid)]
        y = d["slot"][0] + 2 - self.canvasy(0)

        class _E:
            pass
        ev = _E()
        ev.x, ev.y = self.winfo_width() // 2, y
        self.see(str(iid))
        ev.y = d["slot"][0] + 2 - self.canvasy(0)
        return self._click(ev, how)


# ============================================================
#  레이어 목록 (C10: 행 40, 눈 · 종류 아이콘(개체 색) · 이름 · ⋯)
# ============================================================
KIND_ICONS = {"text": "text", "rect": "rect", "rrect": "rrect", "oval": "oval", "triangle": "triangle",
              "line": "line", "arrow": "arrow", "darrow": "darrow", "image": "image"}


class LayerList(tk.Canvas):
    """레이어 목록. ttk.Treeview처럼 insert / delete / get_children / exists / selection /
    selection_set / selection_remove / see 와 <<TreeviewSelect>>를 제공한다.
    on_eye(iid), on_more(iid, x_root, y_root), on_double(iid) 콜백"""

    def __init__(self, master, bg=None, empty_text=""):
        super().__init__(master, bg=bg or PANEL, highlightthickness=0, bd=0, takefocus=1, width=px(200),
                         height=px(120))
        self.scroll = InlineScroll(self)
        self.RH = px(40)
        self.empty_text = empty_text
        self._order, self._d, self._sel = [], {}, None
        self._hover = None
        self._job = None
        self.on_eye = self.on_more = self.on_double = None
        self.bind("<Configure>", lambda e: self._draw())
        self.bind("<Motion>", self._motion)
        self.bind("<Leave>", lambda e: (self._set_hover(None), self.scroll.set_hover(False), TIPS.cancel()))
        self.bind("<ButtonPress-1>", self._press)
        self.bind("<B1-Motion>", lambda e: self.scroll.drag(e.y))
        self.bind("<ButtonRelease-1>", lambda e: self.scroll.release())
        self.bind("<Double-Button-1>", self._double)
        self.bind("<MouseWheel>", self._wheel)
        self.bind("<Up>", lambda e: self._key(-1))
        self.bind("<Down>", lambda e: self._key(1))

    # ---- Treeview 호환
    def insert(self, parent, index, iid=None, text="", kind="rect", color=None, visible=True, **_kw):
        iid = str(iid if iid is not None else len(self._order))
        self._d[iid] = dict(text=text, kind=kind, color=color, visible=visible)
        if index == "end":
            self._order.append(iid)
        else:
            self._order.insert(int(index), iid)
        self._schedule()
        return iid

    def delete(self, *items):
        for iid in _flat(items):
            if iid in self._d:
                del self._d[iid]
                self._order.remove(iid)
                if self._sel == iid:
                    self._sel = None
        self._schedule()

    def get_children(self, _item=""):
        return tuple(self._order)

    def exists(self, iid):
        return str(iid) in self._d

    def selection(self):
        return (self._sel,) if self._sel else ()

    def selection_set(self, *items):
        f = [i for i in _flat(items) if i in self._d]
        self._sel = f[-1] if f else None
        self._schedule()

    def selection_remove(self, *items):
        if self._sel in _flat(items):
            self._sel = None
            self._schedule()

    def focus(self, item=None):
        if item is None:
            return self._sel or ""
        return None

    def see(self, iid):
        iid = str(iid)
        if iid not in self._d:
            return
        if self._job is not None:               # 밀린 다시 그리기 먼저 (스크롤 영역이 옛 값이면 못 맞춘다)
            self._draw()
        i = self._order.index(iid)
        y0, y1 = i * self.RH, (i + 1) * self.RH
        top, vh = self.canvasy(0), self.winfo_height()
        total = max(1, len(self._order) * self.RH)
        if y0 < top:
            self.yview_moveto(y0 / float(total))
        elif y1 > top + vh:
            self.yview_moveto((y1 - vh) / float(total))

    # ---- 그리기
    def _schedule(self):
        if self._job is None:
            self._job = self.after_idle(self._draw)

    def _draw(self):
        if self._job is not None:
            try:
                self.after_cancel(self._job)
            except (tk.TclError, ValueError):
                pass
            self._job = None
        tk.Canvas.delete(self, "all")
        W, H = self.winfo_width(), self.winfo_height()
        if W <= 2:
            return
        RH = self.RH
        total = len(self._order) * RH
        self.configure(scrollregion=(0, 0, W, max(total, 1)))
        if not self._order and self.empty_text:
            self.create_text(W / 2.0, RH / 2.0 + px(4), text=self.empty_text, font=font(13), fill=MUTED,
                             width=W - px(32), justify="center")
        f = font(14)
        for i, iid in enumerate(self._order):
            d = self._d[iid]
            y0 = i * RH
            ym = y0 + RH / 2.0
            on, vis = iid == self._sel, d["visible"]
            bg = TINT if on else BG if iid == self._hover else None
            if bg:
                self.create_rectangle(0, y0, W, y0 + RH, fill=bg, outline="")
            x = px(16)
            self.create_image(x + px(9), ym, image=icon("eye" if vis else "eye-off",
                                                         ACCENT if on else MUTED, 18))
            x += px(18) + px(10)
            col = d["color"]
            if d["kind"] == "highlight":
                bc = (col or "#FFE34D") if vis else BORDER
                self.create_image(x, ym - px(4.5), anchor="nw",
                                  image=rrect(px(18), px(9), px(2), bc))
            else:
                kc = TEXT2 if (not col or is_light(col, 0.85) or d["kind"] == "image") else col
                if not vis:
                    kc = MUTED
                self.create_image(x + px(9), ym, image=icon(KIND_ICONS.get(d["kind"], "rect"), kc, 18))
            x += px(18) + px(10)
            more_x = W - px(16) - px(9)
            room = more_x - px(14) - x
            text = d["text"]
            if f.measure(text) > room:
                while text and f.measure(text + "…") > room:
                    text = text[:-1]
                text += "…"
            self.create_text(x, ym, text=text, anchor="w", font=f,
                             fill=ACCENT if on else (MUTED if not vis else TEXT))
            self.create_image(more_x, ym, image=icon("more", ACCENT if on else TEXT2, 18))
        self.scroll.draw()
        if H != getattr(self, "_lastH", None):    # 목록 높이가 바뀌면 선택 행이 보이게 다시 맞춘다
            self._lastH = H
            if self._sel in self._d:
                self.see(self._sel)

    def set_empty_text(self, text):
        if text != self.empty_text:
            self.empty_text = text
            self._schedule()

    # ---- 마우스
    def _iid_at(self, y):
        i = int(self.canvasy(y) // self.RH)
        return self._order[i] if 0 <= i < len(self._order) else None

    def _zone(self, x):
        if x < px(16) + px(18) + px(5):
            return "eye"
        if x > self.winfo_width() - px(16) - px(18) - px(8):
            return "more"
        return "row"

    def _set_hover(self, iid):
        if iid != self._hover:
            self._hover = iid
            self._draw()

    def _motion(self, e):
        on_bar = self.scroll.hit(e.x)
        self.scroll.set_hover(on_bar)
        iid = None if on_bar else self._iid_at(e.y)
        if iid != self._hover:
            self._set_hover(iid)
        z = self._zone(e.x) if iid else None
        key = (iid, z)
        if key != getattr(self, "_tipkey", None):
            self._tipkey = key
            if iid and z in ("eye", "more"):
                i = self._order.index(iid)
                y0 = int(i * self.RH - self.canvasy(0))
                tip = "표시 / 숨김" if z == "eye" else "레이어 메뉴"
                x0 = px(16) if z == "eye" else self.winfo_width() - px(16) - px(18)
                TIPS.schedule(self, tip, None, "bottom", (x0, y0, x0 + px(18), y0 + self.RH))
            else:
                TIPS.cancel()

    def _press(self, e):
        TIPS.cancel()
        self.focus_set()
        if self.scroll.hit(e.x):
            self.scroll.press(e.y)
            return "break"
        iid = self._iid_at(e.y)
        if iid is None:
            return "break"
        z = self._zone(e.x)
        self.select_user(iid)
        if z == "eye" and self.on_eye:
            self.on_eye(iid)
        elif z == "more" and self.on_more:
            i = self._order.index(iid)
            y1 = int((i + 1) * self.RH - self.canvasy(0))
            self.on_more(iid, self.winfo_rootx() + self.winfo_width() - px(16) - px(18), self.winfo_rooty() + y1)
        return "break"

    def select_user(self, iid):
        """사용자가 행을 고른 것처럼 선택하고 <<TreeviewSelect>>"""
        if iid != self._sel:
            self._sel = iid
            self._draw()
        self.event_generate("<<TreeviewSelect>>")

    def _double(self, e):
        iid = self._iid_at(e.y)
        z = self._zone(e.x) if iid else None
        if z == "eye":                          # 빠른 두 번째 클릭도 토글
            return self._press(e)
        if z == "row" and self.on_double:
            self.on_double(iid)
        return "break"

    def _wheel(self, e):
        n = wheel_units(self, e)
        if n:
            self.yview_scroll(-n, "units")
        return "break"

    def _key(self, d):
        if not self._order:
            return "break"
        i = self._order.index(self._sel) + d if self._sel in self._d else 0
        i = max(0, min(len(self._order) - 1, i))
        self.select_user(self._order[i])
        self.see(self._order[i])
        return "break"


# ============================================================
#  대화상자
# ============================================================
class Dialog(tk.Toplevel):
    """흰 바탕 대화상자 틀: 제목(16 굵게) + 설명 + 본문(self.body) + 오른쪽 아래 버튼 줄"""

    def __init__(self, master, title, heading=None, sub=None, wrap=420):
        tk.Toplevel.__init__(self, master)
        self.withdraw()
        self.title(title)
        self.configure(bg=PANEL)
        self.resizable(False, False)
        self.master_top = master.winfo_toplevel()
        try:
            self.transient(self.master_top)
        except tk.TclError:
            pass
        wrapf = tk.Frame(self, bg=PANEL)
        wrapf.pack(fill="both", expand=True, padx=px(22), pady=px(18))
        if heading:
            tk.Label(wrapf, text=heading, font=font(16, True), fg=TEXT, bg=PANEL, anchor="w").pack(fill="x")
        if sub:
            tk.Label(wrapf, text=sub, font=font(14), fg=TEXT2, bg=PANEL, anchor="w", justify="left",
                     wraplength=px(wrap)).pack(fill="x", pady=(px(6) if heading else 0, 0))
        self.body = tk.Frame(wrapf, bg=PANEL)
        self.body.pack(fill="both", expand=True, pady=(px(14), 0))
        self.bar = tk.Frame(wrapf, bg=PANEL)
        self.bar.pack(fill="x", side="bottom", pady=(px(18), 0))
        self.primary = None
        self.bind("<Escape>", lambda e: self.cancel())
        self.bind("<Return>", self._enter)            # Enter = 주 버튼
        self.bind("<KP_Enter>", self._enter)
        self.protocol("WM_DELETE_WINDOW", self.cancel)

    def button(self, text, command, kind="secondary", icon=None):
        """버튼 줄 오른쪽부터 차례로 붙인다 (주 버튼을 먼저)"""
        b = Button(self.bar, text=text, icon=icon, kind=kind, command=command, bg=PANEL)
        b.pack(side="right", padx=(px(8), 0))
        if kind == "primary" and self.primary is None:
            self.primary = b
        return b

    def _enter(self, _e=None):
        if self.primary is not None:
            self.primary.invoke()
        return "break"

    def cancel(self):
        self.destroy()

    def show(self, modal=True):
        self.update_idletasks()
        m = self.master_top
        w, h = self.winfo_reqwidth(), self.winfo_reqheight()
        x = m.winfo_rootx() + (m.winfo_width() - w) // 2
        y = m.winfo_rooty() + max(0, (m.winfo_height() - h) // 3)
        self.geometry("+%d+%d" % (max(0, x), max(0, y)))
        self.deiconify()
        self.lift()
        if modal:
            try:
                self.grab_set()
            except tk.TclError:
                pass


class _AskDialog(Dialog):
    def __init__(self, master, title, prompt, initial="", show=None, heading=None, check=None):
        Dialog.__init__(self, master, title, heading=heading, sub=prompt)
        self.result = None
        self.check = check
        self.ent = Entry(self.body, width=380, height=36, show=show, bg=PANEL)
        self.ent.pack(fill="x")
        self.err = tk.Label(self.body, text="", font=font(13), fg=DANGER, bg=PANEL, anchor="w")
        self.err.pack(fill="x", pady=(px(6), 0))
        if initial is not None and initial != "":
            self.ent.entry.insert(0, str(initial))
            self.ent.entry.select_range(0, "end")
        self.button("확인", self.ok, kind="primary")
        self.button("취소", self.cancel)

    def ok(self):
        v = self.ent.entry.get()
        if self.check is not None:
            try:
                v = self.check(v)
            except ValueError as e:
                self.err.configure(text=str(e))
                return
        self.result = v
        self.destroy()

    def run(self):
        self.show(modal=True)
        e = self.ent.entry
        e.focus_force()
        if e.get():                                 # 채워 둔 값은 전체 선택 (바로 덮어쓰기)
            e.select_range(0, "end")
            e.icursor("end")
        self.wait_window()
        return self.result


def ask_string(parent, title, prompt, initialvalue="", show=None, heading=None):
    """simpledialog.askstring 대신 쓰는 새 테마 입력 창 (취소하면 None)"""
    return _AskDialog(parent, title, prompt, initialvalue, show=show, heading=heading).run()


def ask_integer(parent, title, prompt, minvalue=None, maxvalue=None, initialvalue=None, heading=None):
    """simpledialog.askinteger 대신 쓰는 새 테마 숫자 입력 창 (취소하면 None)"""
    def check(v):
        try:
            n = int(v.strip())
        except ValueError:
            raise ValueError("숫자를 입력하세요.")
        if (minvalue is not None and n < minvalue) or (maxvalue is not None and n > maxvalue):
            raise ValueError("%s~%s 사이의 숫자를 입력하세요." % (minvalue, maxvalue))
        return n
    return _AskDialog(parent, title, prompt, initialvalue, heading=heading, check=check).run()


class Radio(tk.Frame):
    """라디오 버튼 (원 18 + 글 14), StringVar와 묶임"""

    def __init__(self, master, text, variable, value, bg=None):
        bgc = bg or _bg_of(master)
        tk.Frame.__init__(self, master, bg=bgc)
        self.var, self.value = variable, value
        d = px(18)
        self.cv = tk.Canvas(self, width=d, height=d, bg=bgc, highlightthickness=0, bd=0)
        self.cv.pack(side="left")
        self.lbl = tk.Label(self, text=text, font=font(14), fg=TEXT, bg=bgc, bd=0)
        self.lbl.pack(side="left", padx=(px(8), 0))
        for w in (self, self.cv, self.lbl):
            w.bind("<ButtonRelease-1>", lambda e: self.var.set(self.value))
        variable.trace_add("write", lambda *_a: self._draw())
        self._draw()

    def _draw(self):
        d = px(18)
        on = self.var.get() == self.value
        sw = max(1.5, 1.5 * S)
        body = _circle(d / 2.0, d / 2.0, d / 2.0 - sw / 2.0, PANEL, ACCENT if on else MUTED, sw)
        if on:
            body += _circle(d / 2.0, d / 2.0, d * 0.25, ACCENT)
        img = _cached(("radio", d, on), lambda: svg_photo(_svg(d, d, body)))
        self.cv.delete("all")
        self.cv.create_image(0, 0, anchor="nw", image=img)


def self_check(root):
    """(자체 점검) 아이콘 전부와 둥근 모양이 렌더되는지 -> (렌더 성공 개수, 전체 개수)"""
    ok = 0
    for name in ICONS:
        try:
            img = icon(name, ACCENT, 20)
            if img.width() == px(20):
                ok += 1
        except Exception:
            pass
    rr = rrect(40, 30, 8, PANEL, BORDER)
    return ok, len(ICONS), (rr.width(), rr.height())
