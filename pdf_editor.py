# -*- coding: utf-8 -*-
"""
JP-PDF EDITOR  v2.1  -  설치 없이 쓰는 오프라인 PDF 편집기 (레이어 방식)

 v2.1 변경
 * 탐색기에서 PDF·작업 파일을 창에 끌어다 놓아 열기 (메뉴 열기·Ctrl+O는 그대로)
 * 문서를 편집하는 중에는 페이지 목록(파란 선 자리) · 페이지 화면 오른쪽 절반(선택한 페이지 뒤)에
   놓아 페이지 추가, 왼쪽 절반은 열기. 여러 파일은 이름 순, Ctrl+Z 한 번으로 되돌림 (jp_drop.py)

 v2.0 변경 (화면 전면 개편, 편집 기능은 그대로)
 * "Clean Studio" 디자인: 흰 상단 명령 바 + 회색 바탕 위에 떠 있는 둥근 카드
   (도구 레일 · 페이지 패널 · 속성 카드 · 레이어 카드), 강조색 인디고, 선 아이콘 60개
 * 도움말 → 사용 설명서 (F1): 목차·찾기가 있는 설명서 창 (jp_manual.py)
 * 속성 패널은 선택한 개체(없으면 현재 도구)에 맞는 섹션만 표시 (텍스트 / 형광펜 / 도형)
 * 색상 스와치·슬라이더·토글·세그먼트, 레이어 행의 눈(표시/숨김)·⋯ 메뉴, 단축키 도움말 팝오버
 * 도구 단축키 V(선택) H(화면 이동) T(텍스트) M(형광펜) S(도형)
 * 화면 부품은 jp_ui.py (아이콘 SVG 내장, PyMuPDF로 그림 - 추가 라이브러리 없음)

 v1.2.1 변경
 * 작은 모니터·화면 배율 125%/150%에서 화면이 잘리던 문제 수정
   (오른쪽 패널 세로 스크롤, 왼쪽 페이지 편집 버튼 항상 표시, 위쪽 버튼 줄 자동 줄바꿈, 창 크기 배율 반영)

 v1.2 변경
 * 화면 캡처(Win+Shift+S, PrtSc) 후 Ctrl+V -> 이미지 레이어로 붙여넣기
   (탐색기에서 복사한 그림 파일도 가능, 모서리 핸들은 비율 유지, 작업 파일에 이미지 함께 저장)

 v1.1 (R01) 변경
 * 텍스트 레이어 상자가 글자 크기·내용에 맞춰 자동으로 맞춰짐 (크기 핸들을 끌면 글자 크기가 바뀜)
 * 텍스트 굵기 지정 (보통 / 약간 굵게 / 굵게 / 아주 굵게)
 * 텍스트 추가·수정을 팝업창 없이 페이지 위에서 바로 입력
 * '도형 그리기' 도구 아래에서 도형 종류 선택 (사각형·둥근 사각형·원·삼각형·직선·화살표·양쪽 화살표)

 * 텍스트 / 형광펜 / 도형은 PDF에 바로 새겨지지 않고 '레이어 개체'로 얹힙니다.
   -> 선택, 이동, 크기 조절, 속성(글꼴·색·두께…) 변경, 텍스트 내용 수정, 삭제, 앞/뒤 순서 변경 가능
 * 'PDF로 저장' 할 때만 개체가 PDF에 합쳐집니다.
 * 나중에 다시 수정하려면 '작업 파일(.pdfedit)'로 저장하세요 (원본 PDF + 레이어 정보).
 * 페이지: 분할 / 병합 / 삭제 / 추가(빈 페이지·PDF·이미지) / 순서 변경 / 회전

설치:   pip install pymupdf fonttools
실행:   python pdf_editor.py  [파일.pdf 또는 파일.pdfedit]
exe화:  build_exe.bat 실행  (dist 폴더에 "JP-PDF EDITOR.exe" 생성 - 설치 없이 실행되는 단일 파일)
"""
import os
import re
import time
import sys
import math
import json
import copy
import zipfile
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, colorchooser
from tkinter import font as tkfont

try:
    import pymupdf as fitz
except ImportError:  # 구버전 호환
    import fitz

import jp_ui as ui      # v2.0 화면 부품 (색·글꼴·아이콘·위젯)
import jp_manual        # 사용 설명서 창 (도움말 → 사용 설명서, F1)
import jp_drop          # 탐색기에서 파일 끌어다 놓기 (Windows OLE)

APP_TITLE = "JP-PDF EDITOR"
APP_VERSION = "2.1.0"
PROJ_EXT = ".pdfedit"
THUMB_W, THUMB_H = 124, 170     # 썸네일 최대 크기 (배율 100% 기준 px)
THUMB_NARROW = (100, 138)       # 좁은 창(폭 1280 미만)의 썸네일 최대 크기
PAD = 24                        # 캔버스 위·아래·옆 여백 (배율 100% 기준 px)
UNDO_LIMIT = 40
TEXT_PAD = 2
HANDLE_R = 4                    # 선택 핸들 8x8 의 반
SEL_GAP = 4                     # 선택 틀은 개체 경계보다 4px 바깥
SHADOW_OFF = ((-3, 1, 3, 5), (-2, 0, 2, 3), (-1, -1, 1, 1))     # 페이지 그림자 3겹 (바깥 -> 안)
HANDLE_DIR = {"nw": (-1, -1), "n": (0, -1), "ne": (1, -1), "e": (1, 0),
              "se": (1, 1), "s": (0, 1), "sw": (-1, 1), "w": (-1, 0)}

# 도구 레일: (값, 아이콘, 툴팁, 단축키)
TOOLS = [("select", "select", "선택/편집", "V"), ("hand", "hand", "화면 이동", "H"),
         ("text", "text", "텍스트", "T"), ("highlight", "highlighter", "형광펜", "M"),
         ("shape", "shape", "도형", "S")]
TOOL_KEYS = {"v": "select", "h": "hand", "t": "text", "m": "highlight", "s": "shape"}
# Windows 키 번호: V H T M S (자판 배열과 무관. 한글 입력 상태는 ImeGuard 가 IME 문맥을 떼어 이 키로 들어옴)
TOOL_KEYCODES = {86: "select", 72: "hand", 84: "text", 77: "highlight", 83: "shape"}
# 색상 스와치 팔레트 (명세 3.7, None = '없음')
PAL_STROKE = ["#1F2937", "#DC2626", "#E8590C", "#F59E0B", "#059669", "#2563EB", "#4F46E5", "#FFFFFF"]
PAL_TEXT = ["#000000", "#DC2626", "#E8590C", "#F59E0B", "#059669", "#2563EB", "#4F46E5", "#FFFFFF"]
PAL_FILL = [None, "#FFFFFF", "#1F2937", "#DC2626", "#E8590C", "#F59E0B", "#059669", "#2563EB"]
PAL_BG = ["#FFFFFF", "#FFF59D", "#FEE2E2", "#FFEDD5", "#D1FAE5", "#DBEAFE", "#EEF2FF", "#E5E7EB"]
PAL_HL = ["#FFE34D", "#A3E635", "#5EEAD4", "#7DD3FC", "#F9A8D4", "#FDBA74", "#C4B5FD", "#D1D5DB"]
# 단축키 도움말 (v1.2.1 [조작] 문구 + 새 단축키)
# (설명, 키) - 팝오버에서 2열 표로 보인다
HELP_LINES = [("텍스트 넣기", "클릭 후 바로 입력"),
              ("텍스트 입력 확정", "Ctrl+Enter · 바깥 클릭"),
              ("텍스트 내용 수정", "더블클릭"),
              ("텍스트 글자 크기", "핸들 끌기"),
              ("개체 이동 · 크기", "드래그 · 핸들"),
              ("선택 개체 삭제", "Delete"),
              ("미세 이동 (Shift = 10pt)", "방향키"),
              ("캡처 이미지 붙여넣기", "Win+Shift+S → Ctrl+V"),
              ("선택 · 화면 이동 · 텍스트", "V · H · T"),
              ("형광펜 · 도형", "M · S"),
              ("이전 · 다음 페이지", "PgUp · PgDn"),
              ("열기 · 저장", "Ctrl+O · Ctrl+S"),
              ("실행 취소 · 복제", "Ctrl+Z · Ctrl+D"),
              ("사용 설명서", "F1")]


class ImeGuard:
    """Windows 한국어 입력기: 메인 창에서 글 입력 칸이 아닌 곳(캔버스·목록 등)에 초점이 있으면
    창의 IME 문맥을 떼어 둔다 -> '한글' 상태에서도 V·H·T·M·S 키가 조합되지 않고 단축키로 들어온다.
    글 입력 칸(Entry·Text·Spinbox)에 초점이 가면 기본 문맥을 다시 붙여 한글 입력은 그대로 된다.
    (Tk는 키 입력을 최상위 창 HWND 하나로 받으므로 그 창들의 문맥만 바꾼다. 대화상자는 별도 창이라 영향 없음)"""
    TEXT_CLASSES = ("Entry", "Text", "Spinbox", "TEntry", "TCombobox", "TSpinbox")

    def __init__(self, top):
        self.top = top
        self.ok = False
        self.attached = True
        if not sys.platform.startswith("win"):
            return
        try:
            import ctypes
            from ctypes import wintypes
            imm = ctypes.windll.imm32
            imm.ImmAssociateContextEx.argtypes = [wintypes.HWND, ctypes.c_void_p, wintypes.DWORD]
            imm.ImmAssociateContextEx.restype = wintypes.BOOL
            self.imm = imm
            self.ok = True
        except Exception:
            self.ok = False

    def _hwnds(self):
        try:
            return [int(self.top.wm_frame(), 16), self.top.winfo_id()]
        except (tk.TclError, ValueError):
            return []

    def set(self, attach):
        if not self.ok or attach == self.attached:
            return
        for h in self._hwnds():
            try:
                self.imm.ImmAssociateContextEx(h, None, 0x10 if attach else 0)    # 0x10 = IACE_DEFAULT
            except Exception:
                pass
        self.attached = attach

    def sync(self, widget=None):
        """초점 위젯에 맞춰 붙이거나 뗀다 (widget=None: 지금 초점)"""
        if not self.ok:
            return
        w = widget
        if w is None:
            try:
                w = self.top.focus_get()
            except (KeyError, tk.TclError):
                return
        if w is None or not isinstance(w, tk.Misc):
            return
        try:
            if w.winfo_toplevel() is not self.top:
                return                      # 다른 창(대화상자·메뉴)은 그 창의 문맥을 그대로 쓴다
            cls = w.winfo_class()
        except tk.TclError:
            return
        self.set(cls in self.TEXT_CLASSES)


def resource_path(name):
    """exe(PyInstaller)로 묶였을 때와 일반 실행 모두에서 데이터 파일 경로 찾기"""
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)


# ============================================================
#  글꼴
# ============================================================
def _font_dirs():
    dirs = []
    if sys.platform.startswith("win"):
        win = os.environ.get("WINDIR", r"C:\Windows")
        dirs.append(os.path.join(win, "Fonts"))
        la = os.environ.get("LOCALAPPDATA")
        if la:
            dirs.append(os.path.join(la, "Microsoft", "Windows", "Fonts"))
    elif sys.platform == "darwin":
        dirs += ["/System/Library/Fonts", "/Library/Fonts",
                 os.path.expanduser("~/Library/Fonts")]
    else:
        dirs += ["/usr/share/fonts", os.path.expanduser("~/.fonts")]
    return dirs


FONT_CANDIDATES = [
    ("맑은 고딕", "malgun.ttf"), ("맑은 고딕 Bold", "malgunbd.ttf"),
    ("바탕", "batang.ttc"), ("굴림", "gulim.ttc"), ("돋움", "dotum.ttc"),
    ("궁서", "gungsuh.ttc"),
    ("나눔고딕", "NanumGothic.ttf"), ("나눔고딕 Bold", "NanumGothicBold.ttf"),
    ("나눔바른고딕", "NanumBarunGothic.ttf"), ("나눔명조", "NanumMyeongjo.ttf"),
    ("Arial", "arial.ttf"), ("Arial Bold", "arialbd.ttf"),
    ("Times New Roman", "times.ttf"), ("Courier New", "cour.ttf"),
    ("Consolas", "consola.ttf"), ("Calibri", "calibri.ttf"),
]
KOREAN_FALLBACKS = ["맑은 고딕", "나눔고딕", "굴림", "바탕", "돋움"]


class FontSpec:
    """kind='file' (TTF/TTC/OTF 파일) 또는 'builtin' (helv/tiro/cour)"""

    def __init__(self, label, kind, value):
        self.label, self.kind, self.value = label, kind, value
        self._font = None

    def font(self):
        if self._font is None:
            self._font = (fitz.Font(fontfile=self.value) if self.kind == "file"
                          else fitz.Font(self.value))
        return self._font

    def supports(self, text):
        f = self.font()
        return all(f.has_glyph(ord(c)) for c in text if not c.isspace())

    def kwargs(self):
        if self.kind == "file":
            return {"fontname": "F%d" % (abs(hash(self.value)) % 10 ** 7),
                    "fontfile": self.value}
        return {"fontname": self.value}


def find_fonts():
    fonts = {}
    for label, fname in FONT_CANDIDATES:
        for d in _font_dirs():
            p = os.path.join(d, fname)
            if os.path.isfile(p):
                fonts[label] = FontSpec(label, "file", p)
                break
    fonts["Helvetica (기본·영문만)"] = FontSpec("Helvetica (기본·영문만)", "builtin", "helv")
    fonts["Times (기본·영문만)"] = FontSpec("Times (기본·영문만)", "builtin", "tiro")
    fonts["Courier (기본·영문만)"] = FontSpec("Courier (기본·영문만)", "builtin", "cour")
    return fonts


FONTS = find_fonts()
_SPEC_CACHE = {}


def default_spec():
    for n in KOREAN_FALLBACKS:
        if n in FONTS:
            return FONTS[n]
    return next(iter(FONTS.values()))


def korean_fallback():
    for n in KOREAN_FALLBACKS:
        if n in FONTS:
            return FONTS[n]
    return None


def spec_for(o):
    """개체에 저장된 글꼴 정보 -> FontSpec (파일이 없으면 기본 한글 글꼴로 대체)"""
    key = (o.font_kind, o.font_value)
    if key in _SPEC_CACHE:
        return _SPEC_CACHE[key]
    spec = None
    if o.font_kind == "file" and os.path.isfile(o.font_value):
        spec = FontSpec(o.font_label or os.path.basename(o.font_value), "file", o.font_value)
    elif o.font_kind == "builtin":
        spec = FontSpec(o.font_label, "builtin", o.font_value)
    if spec is None:
        spec = FONTS.get(o.font_label) or default_spec()
    _SPEC_CACHE[key] = spec
    return spec


# ============================================================
#  유틸
# ============================================================
def hex_to_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def parse_ranges(text, n):
    """'1-3, 5, 7-' -> [('1-3',[0,1,2]), ('5',[4]), ('7-n',[6..n-1])]  (1-based 입력)"""
    out = []
    for part in text.replace(" ", "").split(","):
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            a = int(a) if a else 1
            b = int(b) if b else n
        else:
            a = b = int(part)
        if a < 1 or b > n or a > b:
            raise ValueError("범위 오류: %s  (1~%d 사이여야 합니다)" % (part, n))
        out.append(("%d-%d" % (a, b) if a != b else str(a), list(range(a - 1, b))))
    if not out:
        raise ValueError("범위를 입력하세요.")
    return out


def _natural_key(path):
    """파일 이름 순서 (숫자는 크기대로: 2.pdf < 10.pdf)"""
    name = os.path.basename(path).lower()
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", name)]


def drop_targets(files):
    """끌어온 파일 -> (열 수 있는 파일, 페이지로 넣을 PDF) - 각각 파일 이름 순.
    끌어오는 중(OLE 콜백 안)에도 불리므로 Tk를 쓰지 않는다"""
    ok = sorted((f for f in files
                 if os.path.splitext(f)[1].lower() in (".pdf", PROJ_EXT) and os.path.isfile(f)), key=_natural_key)
    return ok, [f for f in ok if f.lower().endswith(".pdf")]


def group_contiguous(indices):
    groups = []
    for i in indices:
        if groups and i == groups[-1][1] + 1:
            groups[-1][1] = i
        else:
            groups.append([i, i])
    return groups


def unique_path(path):
    if not os.path.exists(path):
        return path
    base, ext = os.path.splitext(path)
    k = 1
    while os.path.exists("%s_%d%s" % (base, k, ext)):
        k += 1
    return "%s_%d%s" % (base, k, ext)


def _silent_remove(p):
    try:
        os.remove(p)
    except OSError:
        pass


def _atomic_write(path, data):
    """임시파일에 쓴 뒤 교체. 한글 경로 / 다른 프로그램이 파일을 열고 있는 경우(윈도우) 대응"""
    tmp_path = path + ".tmp"
    try:
        with open(tmp_path, "wb") as f:
            f.write(data)
        os.replace(tmp_path, path)
    except PermissionError:
        _silent_remove(tmp_path)
        raise PermissionError("'%s' 파일이 다른 프로그램(PDF 뷰어 등)에서 열려 있어 저장할 수 없습니다.\n"
                              "그 프로그램을 닫거나 다른 이름으로 저장하세요." % os.path.basename(path))
    except Exception:
        _silent_remove(tmp_path)
        raise


def save_doc(doc, path, subset=False, inplace=False):
    """PDF 저장. subset=True 이면 삽입한 글꼴을 필요한 글자만 남겨 용량 축소(fonttools 필요)"""
    if subset:
        target = doc if inplace else fitz.open("pdf", doc.tobytes())
        try:
            target.subset_fonts()
        except Exception:
            pass
        data = target.tobytes(garbage=3, deflate=True)
        if not inplace:
            target.close()
    else:
        data = doc.tobytes(garbage=3, deflate=True)
    _atomic_write(path, data)


# ============================================================
#  페이지 좌표계
#   개체 좌표는 '회전 전(page space, P)' 기준으로 저장 -> 페이지를 돌려도 개체가 같이 돈다.
#   화면 좌표(V)는 회전이 반영된 page.rect 기준.  V = P * rotm,  P = V * derotm
# ============================================================
class PageGeo:
    def __init__(self, page):
        self.rot = page.rotation
        self.rotm = fitz.Matrix(page.rotation_matrix)
        self.derotm = fitz.Matrix(page.derotation_matrix)
        r = page.rect
        self.vw, self.vh = r.width, r.height
        u = (r * self.derotm).normalize()
        self.uw, self.uh = u.width, u.height


def rect_v2p(r, geo):
    return (fitz.Rect(r) * geo.derotm).normalize()


def rect_p2v(r, geo):
    return (fitz.Rect(r) * geo.rotm).normalize()


# ============================================================
#  레이어 개체
# ============================================================
BOX_KINDS = ("text", "rect", "rrect", "oval", "triangle", "image")
LINE_KINDS = ("line", "arrow", "darrow")
ARROW_KINDS = ("arrow", "darrow")
KIND_LABEL = {"text": "텍스트", "rect": "사각형", "rrect": "둥근 사각형", "oval": "원", "triangle": "삼각형",
              "line": "직선", "arrow": "화살표", "darrow": "양쪽 화살표", "highlight": "형광펜", "image": "이미지"}
# '도형' 도구의 도형 종류 (순서 = 속성 카드 '종류' 세그먼트 순서, 값 = 아이콘 이름)
SHAPE_TYPES = [("rect", "사각형"), ("rrect", "둥근 사각형"), ("oval", "원 / 타원"),
               ("triangle", "삼각형"), ("line", "직선"), ("arrow", "화살표"),
               ("darrow", "양쪽 화살표")]
RRECT_RADIUS = 0.2          # 둥근 사각형 모서리 반경 (짧은 변 대비 비율)
# 텍스트 굵기: 글자 외곽선 두께 (글자 크기 대비 비율) - 어떤 글꼴이든 굵게 만들 수 있다
WEIGHTS = [("보통", 0.0), ("약간 굵게", 0.025), ("굵게", 0.05), ("아주 굵게", 0.09)]
WEIGHT_NAMES = [n for n, _ in WEIGHTS]


# ---- 이미지 레이어: 그림 데이터는 개체가 아니라 여기에 한 번만 보관 (키 = 내용 해시)
#   개체에는 키만 들어 있어 실행 취소 기록·복사가 가볍다. 작업 파일에는 images/<키>.png 로 저장.
IMAGE_STORE = {}


def store_image(png):
    import hashlib
    key = hashlib.sha1(png).hexdigest()[:20]
    IMAGE_STORE[key] = png
    return key


def to_png(data):
    """이미지 바이트(PNG/JPG/BMP 등) -> (PNG 바이트, 폭px, 높이px). 읽을 수 없으면 예외"""
    pm = fitz.Pixmap(data)
    if pm.colorspace and pm.colorspace.n not in (1, 3):    # CMYK 등 -> RGB
        pm = fitz.Pixmap(fitz.csRGB, pm)
    if pm.alpha:
        a = bytes(pm.samples_mv[pm.n - 1::pm.n])
        if not a or a.count(a[0]) == len(a):               # 캡처(32비트)처럼 알파가 전부 같으면 -> 불투명
            pm = fitz.Pixmap(pm, 0)
    return pm.tobytes("png"), pm.width, pm.height


# ---- 윈도우 클립보드에서 이미지 읽기 (추가 라이브러리 없이 ctypes)
CF_DIB, CF_HDROP = 8, 15
IMG_EXTS = (".png", ".jpg", ".jpeg", ".bmp", ".gif", ".tif", ".tiff")


def _clip_api():
    import ctypes
    from ctypes import wintypes as wt
    u, k, s = ctypes.windll.user32, ctypes.windll.kernel32, ctypes.windll.shell32
    u.OpenClipboard.argtypes = [wt.HWND]
    u.GetClipboardData.argtypes = [wt.UINT]
    u.GetClipboardData.restype = wt.HANDLE
    u.IsClipboardFormatAvailable.argtypes = [wt.UINT]
    u.RegisterClipboardFormatW.argtypes = [wt.LPCWSTR]
    u.RegisterClipboardFormatW.restype = wt.UINT
    k.GlobalLock.argtypes = [wt.HGLOBAL]
    k.GlobalLock.restype = ctypes.c_void_p
    k.GlobalUnlock.argtypes = [wt.HGLOBAL]
    k.GlobalSize.argtypes = [wt.HGLOBAL]
    k.GlobalSize.restype = ctypes.c_size_t
    s.DragQueryFileW.argtypes = [wt.HANDLE, wt.UINT, wt.LPWSTR, wt.UINT]
    s.DragQueryFileW.restype = wt.UINT
    return ctypes, u, k, s


def clipboard_seq():
    try:
        import ctypes
        return ctypes.windll.user32.GetClipboardSequenceNumber()
    except Exception:
        return None


def dib_to_bmp(dib):
    """클립보드 CF_DIB(BITMAPINFO + 픽셀) 앞에 BMP 파일 머리를 붙인다"""
    import struct
    hsize, = struct.unpack_from("<I", dib, 0)
    bpp, comp = struct.unpack_from("<HI", dib, 14)
    used, = struct.unpack_from("<I", dib, 32)
    off = hsize
    if comp == 3 and hsize == 40:                 # BI_BITFIELDS: 색 마스크 3개
        off += 12
    if bpp <= 8:
        off += 4 * (used or (1 << bpp))
    return struct.pack("<2sIHHI", b"BM", 14 + len(dib), 0, 0, 14 + off) + dib


def clipboard_image():
    """클립보드의 이미지 -> 이미지 바이트. 캡처(PNG/비트맵) 또는 탐색기에서 복사한 그림 파일. 없으면 None"""
    if not sys.platform.startswith("win"):
        return None
    try:
        ctypes, u, k, s = _clip_api()
    except Exception:
        return None
    opened = False
    for _ in range(10):                           # 다른 프로그램이 잠깐 잡고 있을 수 있다
        if u.OpenClipboard(None):
            opened = True
            break
        import time
        time.sleep(0.05)
    if not opened:
        return None

    def read(fmt):
        h = u.GetClipboardData(fmt)
        if not h:
            return None
        p = k.GlobalLock(h)
        if not p:
            return None
        try:
            return ctypes.string_at(p, k.GlobalSize(h))
        finally:
            k.GlobalUnlock(h)

    try:
        png_fmt = u.RegisterClipboardFormatW("PNG")
        if png_fmt and u.IsClipboardFormatAvailable(png_fmt):
            data = read(png_fmt)
            if data:
                return data
        if u.IsClipboardFormatAvailable(CF_DIB):
            data = read(CF_DIB)
            if data:
                return dib_to_bmp(data)
        if u.IsClipboardFormatAvailable(CF_HDROP):
            h = u.GetClipboardData(CF_HDROP)
            n = s.DragQueryFileW(h, 0xFFFFFFFF, None, 0) if h else 0
            for i in range(n):
                buf = ctypes.create_unicode_buffer(1024)
                s.DragQueryFileW(h, i, buf, 1024)
                if buf.value.lower().endswith(IMG_EXTS) and os.path.isfile(buf.value):
                    with open(buf.value, "rb") as f:
                        return f.read()
    finally:
        u.CloseClipboard()
    return None


def weight_ratio(o):
    try:
        return WEIGHTS[int(o.weight)][1]
    except (ValueError, TypeError, IndexError):
        return 0.0


class Obj:
    _counter = 0
    FIELDS = dict(
        kind="rect", visible=True, name="",
        rect=None, p0=None, p1=None, rects=None,                 # 기하 (page space)
        text="", font_kind="builtin", font_value="helv", font_label="",
        size=14.0, align=0, color="#000000", bg=None, auto_w=False,   # 텍스트/형광펜
        weight=0,                                                     # 텍스트 굵기 (WEIGHTS 번호)
        img="", img_rot=0,                                            # 이미지: IMAGE_STORE 키, 붙일 때 페이지 회전
        stroke="#FF0000", fill=None, width=2.0, opacity=1.0)          # 도형

    def __init__(self, kind, **kw):
        Obj._counter += 1
        self.id = Obj._counter
        for k, v in self.FIELDS.items():
            setattr(self, k, copy.deepcopy(v))
        self.kind = kind
        for k, v in kw.items():
            setattr(self, k, v)
        self._img = None
        self._img_key = None
        self._lay_key = None
        self._lay_val = None

    # ---- 직렬화
    def to_dict(self):
        d = {"id": self.id}
        for k in self.FIELDS:
            d[k] = copy.deepcopy(getattr(self, k))
        return d

    @classmethod
    def from_dict(cls, d):
        o = cls(d.get("kind", "rect"))
        for k in cls.FIELDS:
            if k in d:
                setattr(o, k, copy.deepcopy(d[k]))
        o.id = d.get("id", o.id)
        cls._counter = max(cls._counter, o.id)
        if o.rect is not None:
            o.rect = tuple(o.rect)
        if o.p0 is not None:
            o.p0 = tuple(o.p0)
        if o.p1 is not None:
            o.p1 = tuple(o.p1)
        if o.rects is not None:
            o.rects = [tuple(r) for r in o.rects]
        return o

    def clone(self, new_id=True):
        o = Obj.from_dict(self.to_dict())
        if new_id:
            Obj._counter += 1
            o.id = Obj._counter
        return o

    def sig(self):
        return repr(tuple(getattr(self, k) for k in self.FIELDS if k not in ("visible", "name")))

    # ---- 이동
    def shift(self, dx, dy):
        if self.rect:
            x0, y0, x1, y1 = self.rect
            self.rect = (x0 + dx, y0 + dy, x1 + dx, y1 + dy)
        if self.p0:
            self.p0 = (self.p0[0] + dx, self.p0[1] + dy)
        if self.p1:
            self.p1 = (self.p1[0] + dx, self.p1[1] + dy)
        if self.rects:
            self.rects = [(a + dx, b + dy, c + dx, d + dy) for a, b, c, d in self.rects]

    def label(self):
        if self.name:
            return self.name
        if self.kind == "text":
            t = " ".join(self.text.split())
            return t[:14] + ("…" if len(t) > 14 else "")
        return KIND_LABEL[self.kind]


# ---- 텍스트 배치 (줄바꿈 / 자동 높이)
def measure_text(spec, text, size, width, align):
    """주어진 폭에서 줄바꿈했을 때 필요한 높이와 (필요 시 넓힌) 폭"""
    tmp = fitz.open()
    try:
        pg = tmp.new_page(width=4000, height=4000)
        w = max(width, 10.0)
        for _ in range(8):
            rc = pg.insert_textbox(fitz.Rect(0, 0, w, 3990), text, fontsize=size,
                                   align=align, **spec.kwargs())
            if rc >= 0:
                return 3990 - rc, w
            w = min(w * 1.3, 3900)
        return size * 1.3 * (text.count("\n") + 1), w
    finally:
        tmp.close()


def text_layout(o, geo):
    """텍스트 개체가 실제로 차지하는 사각형(화면 기준 V).
    상자는 글자 크기·내용에 딱 맞춘다 (auto_w=True: 폭도 글에 맞춤, False: 지정 폭에서 줄바꿈)."""
    key = (o.text, o.font_kind, o.font_value, round(o.size, 3), o.align, o.weight,
           tuple(round(v, 3) for v in o.rect), o.auto_w, geo.rot, round(geo.vw, 2))
    if o._lay_key == key and o._lay_val is not None:
        return fitz.Rect(o._lay_val)
    spec = spec_for(o)
    pad = TEXT_PAD + o.size * weight_ratio(o) / 2      # 굵게(외곽선)만큼 여유
    rv = rect_p2v(o.rect, geo)
    if o.auto_w:
        fobj = spec.font()
        natural = max(fobj.text_length(l, fontsize=o.size) for l in o.text.split("\n")) + 2 * pad + 2
        w = min(natural, geo.vw - 4)
        rv = fitz.Rect(rv.x0, rv.y0, rv.x0 + w, rv.y0 + o.size * 1.3)
    used, inner_w = measure_text(spec, o.text, o.size, rv.width - 2 * pad, o.align)
    h = used + 2 * pad
    rv = fitz.Rect(rv.x0, rv.y0, rv.x0 + inner_w + 2 * pad, rv.y0 + h)
    o._lay_key, o._lay_val = key, tuple(rv)
    return rv


def bbox_p(o, geo):
    """개체의 (선택용) 외곽 사각형 - page space"""
    if o.kind == "text":
        return rect_v2p(text_layout(o, geo), geo)
    if o.kind == "highlight":
        r = fitz.Rect(o.rects[0])
        for q in o.rects[1:]:
            r |= fitz.Rect(q)
        return r
    if o.kind in LINE_KINDS:
        return fitz.Rect(fitz.Point(o.p0), fitz.Point(o.p1)).normalize()
    return fitz.Rect(o.rect).normalize()


def render_bbox_p(o, geo):
    """그릴 때 필요한 여백 포함 사각형"""
    r = fitz.Rect(bbox_p(o, geo))
    if o.kind == "text":
        m = 3
    elif o.kind in ("highlight", "image"):
        m = 2
    else:
        m = o.width / 2 + 2 + (max(10.0, o.width * 5) if o.kind in ARROW_KINDS else 0)
    return fitz.Rect(r.x0 - m, r.y0 - m, r.x1 + m, r.y1 + m)


# ---- 그리기 (page space, 회전 전 좌표)
def draw_obj(page, o, geo):
    k = o.kind
    if k == "text":
        spec = spec_for(o)
        rv = text_layout(o, geo)
        bw = weight_ratio(o)
        pad = TEXT_PAD + o.size * bw / 2
        if o.bg:
            page.draw_rect(rect_v2p(rv, geo), color=None, fill=hex_to_rgb(o.bg), overlay=True)
        inner = fitz.Rect(rv.x0 + pad, rv.y0 + pad, rv.x1 - pad, rv.y1 - pad)
        col = hex_to_rgb(o.color)
        bold = dict(render_mode=2, border_width=bw, fill=col) if bw > 0 else {}
        page.insert_textbox(rect_v2p(inner, geo), o.text, fontsize=o.size,
                            color=col, align=o.align,
                            rotate=geo.rot, **bold, **spec.kwargs())
    elif k == "image":
        data = IMAGE_STORE.get(o.img)
        if data:     # 붙일 때의 페이지 회전만큼 돌려 그 화면에서 바로 보이게. 나중에 페이지를 돌리면 함께 돈다
            page.insert_image(fitz.Rect(o.rect).normalize(), stream=data, keep_proportion=False,
                              rotate=o.img_rot, overlay=True)
    elif k == "highlight":
        for r in o.rects:
            page.draw_rect(fitz.Rect(r).normalize(), color=None, fill=hex_to_rgb(o.color),
                           fill_opacity=o.opacity, overlay=True)
    else:
        stroke = hex_to_rgb(o.stroke)
        fill = hex_to_rgb(o.fill) if o.fill else None
        common = dict(color=stroke, width=o.width, stroke_opacity=o.opacity, overlay=True)
        if k == "rect":
            page.draw_rect(fitz.Rect(o.rect).normalize(), fill=fill, fill_opacity=o.opacity, **common)
        elif k == "rrect":
            page.draw_rect(fitz.Rect(o.rect).normalize(), fill=fill, fill_opacity=o.opacity,
                           radius=RRECT_RADIUS, **common)
        elif k == "oval":
            page.draw_oval(fitz.Rect(o.rect).normalize(), fill=fill, fill_opacity=o.opacity, **common)
        elif k == "triangle":
            page.draw_polyline(triangle_pts(o, geo), fill=fill, fill_opacity=o.opacity,
                               closePath=True, lineJoin=1, **common)
        else:
            a, b = fitz.Point(o.p0), fitz.Point(o.p1)
            page.draw_line(a, b, **common)
            heads = [(a, b)] if k == "arrow" else [(a, b), (b, a)] if k == "darrow" else []
            for s, e in heads:
                ang = math.atan2(e.y - s.y, e.x - s.x)
                L = max(10.0, o.width * 5)
                h1 = fitz.Point(e.x - L * math.cos(ang - 0.45), e.y - L * math.sin(ang - 0.45))
                h2 = fitz.Point(e.x - L * math.cos(ang + 0.45), e.y - L * math.sin(ang + 0.45))
                page.draw_polyline([e, h1, h2], color=stroke, fill=stroke, width=o.width,
                                   closePath=True, stroke_opacity=o.opacity,
                                   fill_opacity=o.opacity, overlay=True)


def triangle_pts(o, geo):
    """삼각형 꼭짓점 (page space). 화면에서 위쪽이 꼭짓점이 되도록 화면 좌표(V)에서 만든 뒤 되돌린다"""
    rv = rect_p2v(o.rect, geo)
    pts_v = [fitz.Point((rv.x0 + rv.x1) / 2, rv.y0), fitz.Point(rv.x1, rv.y1), fitz.Point(rv.x0, rv.y1)]
    return [p * geo.derotm for p in pts_v]


def apply_objects(page, objs):
    """실제 PDF 페이지에 (보이는) 개체들을 순서대로 합친다"""
    vis = [o for o in objs if o.visible]
    if not vis:
        return
    try:
        page.wrap_contents()
    except Exception:
        pass
    geo = PageGeo(page)
    for o in vis:
        draw_obj(page, o, geo)


def render_obj_png(o, geo, zoom):
    """개체 1개를 투명 배경 PNG로 렌더 -> (png bytes, 장치좌표 x, y)"""
    bb = render_bbox_p(o, geo)
    tmp = fitz.open()
    try:
        pg = tmp.new_page(width=max(geo.uw, 1), height=max(geo.uh, 1))
        draw_obj(pg, o, geo)
        if geo.rot:
            pg.set_rotation(geo.rot)
        clip = (bb * geo.rotm).normalize()
        clip.intersect(pg.rect)
        if clip.is_empty or clip.width < 0.2 or clip.height < 0.2:
            return None
        pix = pg.get_pixmap(matrix=fitz.Matrix(zoom, zoom), clip=clip, alpha=True)
        return pix.tobytes("png"), pix.x, pix.y
    finally:
        tmp.close()


# ---- 맞춤(hit) 검사
def dist_seg(p, a, b):
    ax, ay, bx, by = a[0], a[1], b[0], b[1]
    dx, dy = bx - ax, by - ay
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((p.x - ax) * dx + (p.y - ay) * dy) / L2))
    return math.hypot(p.x - (ax + t * dx), p.y - (ay + t * dy))


def obj_hit(o, pt, tol, geo):
    k = o.kind
    if k in ("text", "image"):
        r = bbox_p(o, geo)
        return fitz.Rect(r.x0 - tol, r.y0 - tol, r.x1 + tol, r.y1 + tol).contains(pt)
    if k == "highlight":
        return any(fitz.Rect(r.x0 - tol, r.y0 - tol, r.x1 + tol, r.y1 + tol).contains(pt)
                   for r in (fitz.Rect(q).normalize() for q in o.rects))
    if k in LINE_KINDS:
        return dist_seg(pt, o.p0, o.p1) <= max(tol, o.width / 2 + 1)
    if k == "triangle":
        pts = triangle_pts(o, geo)
        if o.fill:
            return _in_poly(pt, pts) or any(dist_seg(pt, pts[i], pts[(i + 1) % 3]) <= tol + o.width / 2
                                            for i in range(3))
        return any(dist_seg(pt, pts[i], pts[(i + 1) % 3]) <= tol + o.width / 2 for i in range(3))
    r = fitz.Rect(o.rect).normalize()
    if k in ("rect", "rrect"):
        t = tol + o.width / 2
        outer = (r.x0 - t <= pt.x <= r.x1 + t) and (r.y0 - t <= pt.y <= r.y1 + t)
        if not outer:
            return False
        if o.fill:
            return True
        return not ((r.x0 + t < pt.x < r.x1 - t) and (r.y0 + t < pt.y < r.y1 - t))
    # oval
    cx, cy = (r.x0 + r.x1) / 2, (r.y0 + r.y1) / 2
    a, b = max(r.width / 2, 0.01), max(r.height / 2, 0.01)
    rr = math.hypot((pt.x - cx) / a, (pt.y - cy) / b)
    m = min(a, b)
    if o.fill:
        return rr <= 1 + (tol + o.width / 2) / m
    return abs(rr - 1) * m <= tol + o.width / 2


def _in_poly(pt, pts):
    inside = False
    n = len(pts)
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        if (a.y > pt.y) != (b.y > pt.y):
            x = a.x + (pt.y - a.y) * (b.x - a.x) / (b.y - a.y)
            if pt.x < x:
                inside = not inside
    return inside


# ---- 페이지 위 바로 입력(인라인 편집기)용 화면 글꼴
#   PDF 글꼴 이름 -> Tk 글꼴 이름. 입력하는 동안만 쓰고, 확정하면 실제 PDF 글꼴로 레이어를 그린다.
TK_FAMILY = {"맑은 고딕": "맑은 고딕", "맑은 고딕 Bold": "맑은 고딕", "바탕": "바탕", "굴림": "굴림",
             "돋움": "돋움", "궁서": "궁서", "나눔고딕": "나눔고딕", "나눔고딕 Bold": "나눔고딕",
             "나눔바른고딕": "나눔바른고딕", "나눔명조": "나눔명조", "Arial": "Arial", "Arial Bold": "Arial",
             "Times New Roman": "Times New Roman", "Courier New": "Courier New", "Consolas": "Consolas",
             "Calibri": "Calibri", "Helvetica (기본·영문만)": "Arial",
             "Times (기본·영문만)": "Times New Roman", "Courier (기본·영문만)": "Courier New"}
_TK_FAMILIES = None


def tk_family(label):
    global _TK_FAMILIES
    if _TK_FAMILIES is None:
        try:
            _TK_FAMILIES = set(tkfont.families())
        except tk.TclError:
            _TK_FAMILIES = set()
    for fam in (TK_FAMILY.get(label, label), "맑은 고딕", "Malgun Gothic", "Arial"):
        if fam in _TK_FAMILIES:
            return fam
    return "TkDefaultFont"


# ============================================================
#  화면 배율 / 스크롤 영역
# ============================================================
def screen_work_area(root):
    """작업 표시줄을 뺀 화면 영역 (x, y, 폭, 높이)"""
    if sys.platform.startswith("win"):
        try:
            import ctypes
            from ctypes import wintypes
            r = wintypes.RECT()
            if ctypes.windll.user32.SystemParametersInfoW(0x30, 0, ctypes.byref(r), 0):  # SPI_GETWORKAREA
                return r.left, r.top, r.right - r.left, r.bottom - r.top
        except Exception:
            pass
    return 0, 0, root.winfo_screenwidth(), root.winfo_screenheight() - 60


# ============================================================
#  보조 대화상자
# ============================================================

CURRENT_DOC = "\0current"


class MergeDialog(ui.Dialog):
    """여러 PDF를 순서 지정해서 하나로 병합"""

    def __init__(self, app):
        ui.Dialog.__init__(self, app, APP_TITLE, heading="PDF 병합",
                           sub="여러 PDF를 순서대로 이어 붙여 새 PDF 1개로 저장합니다.")
        self.app = app
        self.files = []
        P = ui.px
        fr = tk.Frame(self.body, bg=ui.PANEL)
        fr.pack(fill="both", expand=True)
        box = ui.RoundPanel(fr, fill=ui.PANEL, stroke=ui.BORDER, radius=8, width=440, height=250)
        box.pack(side="left", fill="both", expand=True)
        self.lb = tk.Listbox(box.body, selectmode="extended", bd=0, highlightthickness=0, relief="flat",
                             font=ui.font(14), fg=ui.TEXT, bg=ui.PANEL, selectbackground=ui.TINT,
                             selectforeground=ui.ACCENT, activestyle="none", selectborderwidth=0)
        sb = ui.Scrollbar(box.body, command=self.lb.yview)
        self.lb.config(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.lb.pack(side="left", fill="both", expand=True, padx=(P(6), 0), pady=P(4))
        self.empty = tk.Label(box.body, text="'파일 추가…'로 병합할 PDF를 넣으세요\n(위에서부터 순서대로 이어 붙입니다)",
                              font=ui.font(13), fg=ui.MUTED, bg=ui.PANEL, justify="center")
        col = tk.Frame(fr, bg=ui.PANEL)
        col.pack(side="left", fill="y", padx=(P(12), 0))
        for text, icon, cmd in [("파일 추가…", "plus", self.add), ("제거", "trash", self.remove),
                                ("위로", "move-up", lambda: self.move(-1)),
                                ("아래로", "move-down", lambda: self.move(1))]:
            ui.Button(col, text=text, icon=icon, kind="secondary", command=cmd, min_width=128,
                      anchor="w").pack(anchor="w", pady=(0, P(8)))
        self.button("병합하여 저장…", self.merge, kind="primary", icon="merge")
        self.button("닫기", self.destroy)
        if app.doc is not None:
            self.files.append(CURRENT_DOC)
            self.lb.insert("end", "(현재 편집 중인 문서 - 레이어 포함)")
        self._sync_empty()
        self.show(modal=False)

    def _sync_empty(self):
        """목록이 비었으면 가운데에 안내 글"""
        if self.files:
            self.empty.place_forget()
        else:
            self.empty.place(relx=0.5, rely=0.5, anchor="center")

    def add(self):
        for p in filedialog.askopenfilenames(parent=self, title="병합할 PDF 선택",
                                             filetypes=[("PDF", "*.pdf")]):
            self.files.append(p)
            self.lb.insert("end", p)
        self._sync_empty()

    def remove(self):
        for i in reversed(self.lb.curselection()):
            self.lb.delete(i)
            del self.files[i]
        self._sync_empty()

    def move(self, d):
        sel = list(self.lb.curselection())
        if len(sel) != 1:
            return
        i, j = sel[0], sel[0] + d
        if not 0 <= j < len(self.files):
            return
        self.files[i], self.files[j] = self.files[j], self.files[i]
        txt_i, txt_j = self.lb.get(i), self.lb.get(j)
        self.lb.delete(i)
        self.lb.insert(i, txt_j)
        self.lb.delete(j)
        self.lb.insert(j, txt_i)
        self.lb.selection_set(j)

    def merge(self):
        if len(self.files) < 2:
            messagebox.showinfo(APP_TITLE, "2개 이상의 PDF를 추가하세요.", parent=self)
            return
        out = filedialog.asksaveasfilename(parent=self, defaultextension=".pdf",
                                           initialfile="병합.pdf", filetypes=[("PDF", "*.pdf")])
        if not out:
            return
        try:
            new = fitz.open()
            for p in self.files:
                src = self.app.build_flat_doc() if p == CURRENT_DOC else self.app.open_pdf_file(p)
                if src is None:
                    return
                new.insert_pdf(src)
                src.close()
            save_doc(new, out, subset=True, inplace=True)
            new.close()
        except Exception as e:
            messagebox.showerror(APP_TITLE, "병합 실패:\n%s" % e, parent=self)
            return
        if messagebox.askyesno(APP_TITLE, "병합 완료. 지금 열어볼까요?", parent=self):
            self.destroy()
            self.app.open_path(out)


# ============================================================
#  메인 앱
# ============================================================
class PDFEditor(tk.Tk):
    def __init__(self, initial=None):
        super().__init__()
        self.title(APP_TITLE)
        self.ui = max(1.0, self.winfo_fpixels("1i") / 96.0)     # 화면 배율 (125% -> 1.25)
        ui.init(self, self.ui)                                  # 새 테마: 글꼴·아이콘·스타일 (배율 반영)
        self._fit_window()
        try:
            self.iconbitmap(resource_path("jp_pdf.ico"))
            self.iconbitmap(default=resource_path("jp_pdf.ico"))   # 보조 대화상자에도 같은 아이콘
        except Exception:
            pass

        self.doc = None
        self.path = None
        self.file_kind = None          # 'pdf' | 'proj'
        self.modified = False
        self.undo_stack = []
        self.layers = []               # 페이지별 개체 리스트 (리스트 앞쪽 = 뒤, 뒤쪽 = 앞)
        self.sel_id = None
        self.geo = None
        self.cur = 0
        self.zoom = 1.0
        self.off = (PAD, PAD)
        self.page_img = None
        self.thumb_imgs = {}
        self._thumb_job = 0
        self._syncing = False
        self._syncing_layers = False
        self._loading = False
        self._prop_job = None
        self._drag = None
        self._clip = None
        self._paste_n = 0
        self._ed = None                # 페이지 위 텍스트 입력 중인 상태 (인라인 편집기)
        self._props_state = None       # 속성 카드에 지금 보이는 섹션
        self._fit_mode = False         # 지금 배율이 '너비 맞춤'으로 정해졌나 (좁은 창 전환 때 다시 맞춤)
        self._layout_ready = False     # 첫 배치(_init_layout) 뒤부터 창 폭으로 좁은 창 판단
        self._thumb_reload_job = None
        self._applied_narrow = None    # 썸네일·너비 맞춤까지 반영된 좁은 창 상태

        self.fonts = FONTS
        self.tool = tk.StringVar(value="select")
        self.shape_var = tk.StringVar(value="rect")      # '도형' 도구의 도형 종류
        self.weight_var = tk.StringVar(value=WEIGHT_NAMES[0])
        self.keep_tool = tk.BooleanVar(value=False)
        default_font = default_spec().label
        self.font_var = tk.StringVar(value=default_font)
        self.size_var = tk.IntVar(value=14)
        self.align_var = tk.StringVar(value="왼쪽")
        self.bg_none = tk.BooleanVar(value=True)
        self.fill_none = tk.BooleanVar(value=True)
        self.width_var = tk.DoubleVar(value=2.0)
        self.opacity_var = tk.IntVar(value=100)
        self.hl_opacity_var = tk.IntVar(value=40)
        # 기본색은 스와치 팔레트 안의 색 (형광펜 기본 #FFE34D - 명세 2.6)
        self.colors = {"text": "#000000", "text_bg": "#FFF59D", "hl": "#FFE34D",
                       "stroke": "#DC2626", "fill": "#FFFFFF"}
        self.swatches = {}             # 색 키 -> 스와치 줄 (v1.2.1의 색 버튼 color_btns 대신)

        self._build_menu()
        self._build_ui()
        self._bind_keys()
        for v in (self.font_var, self.size_var, self.align_var, self.weight_var, self.bg_none,
                  self.fill_none, self.width_var, self.opacity_var, self.hl_opacity_var):
            v.trace_add("write", self.on_prop_var)
        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.update_title()
        self.ime = ImeGuard(self)
        self.bind("<FocusIn>", lambda e: self.ime.sync(), add="+")
        self.after(300, self._init_layout)
        jp_manual.prewarm(self)                 # 시작 0.5초 뒤부터 설명서 아이콘을 조금씩 미리 그려 F1을 빠르게
        # 탐색기에서 PDF 끌어다 놓기: 빈 화면 = 열기, 페이지 목록 = 그 자리에 추가, 페이지 화면 = 열기/추가
        self.dropst = jp_drop.DropState(lambda files: bool(drop_targets(files)[0]), guard=jp_drop.native_modal)
        self.drop_mode = jp_drop.register(self, self.dropst)
        self._drop_ui = None                    # 지금 보이는 놓기 표시 (영역 정보)
        self._drop_seen = -1
        self._drop_hidden = []                  # 놓기 표시 동안 숨긴 캔버스 위젯 항목
        self._drop_scroll_t = 0.0
        self._drop_busy = False
        self._drop_cv_key = None
        self._drop_tcache = None                # 끄는 동안 받을 파일 판정 보관 (_drop_files)
        self._drop_edge_since = None            # 목록 끝에 머물기 시작한 때 (자동 스크롤 가속)
        self._drop_show_t = 0.0                 # 마지막으로 놓기 안내를 갱신한 때
        self.inserted_files = 0                 # 마지막 insert_pdf_files 가 실제로 넣은 파일 수
        self.after(300, self._drop_tick)
        if initial and os.path.isfile(initial):
            self.after(200, lambda: self.open_path(initial))

    def _fit_window(self):
        """첫 창 크기: 1420x900(배율 100% 기준)에 화면 배율을 곱하되,
        작업 표시줄을 뺀 화면에 다 들어가지 않으면 최대화해서 창 아래쪽이 화면 밖으로 나가지 않게 한다"""
        s = self.ui
        x0, y0, aw, ah = screen_work_area(self)
        fw, fh = int(20 * s), int(70 * s)               # 창 테두리 + 제목 표시줄 + 메뉴 여유
        w, h = int(1420 * s), int(900 * s)
        self.minsize(min(int(1040 * s), aw - fw), min(int(620 * s), ah - fh))     # 최소 크기도 배율만큼
        if w + fw <= aw and h + fh <= ah:
            self.geometry("%dx%d+%d+%d" % (w, h, x0 + (aw - w - fw) // 2, y0 + (ah - h - fh) // 2))
        else:
            self.geometry("%dx%d+%d+%d" % (min(w, aw - fw), min(h, ah - fh), x0, y0))
            try:
                self.state("zoomed")
            except tk.TclError:
                pass

    def _init_layout(self):
        """창이 뜬 뒤 상단 바·오른쪽 열 배치를 한 번 더 맞춘다 (좁은 창 판단도 이때 처음 한다)"""
        try:
            self.update_idletasks()
        except tk.TclError:
            return
        self._layout_ready = True
        self._check_narrow(self.winfo_width())
        self._layout_topbar()
        self._layout_right()
        self.ime.sync()

    # ---------------------------------------------------------- UI 구성
    def _build_menu(self):
        """상단 바 텍스트 메뉴 (v1.2.1 메뉴 그대로 - 명세 6). 항목은 열 때마다 _menu_def()로 만든다
        (문서·선택 상태에 따라 비활성 표시)"""
        self.menu_keys = ("파일", "편집", "도구", "도움말")

    @property
    def menu_items(self):
        return dict((k, self._menu_def(k)) for k in self.menu_keys)

    def _menu_def(self, key):
        """메뉴 항목: (글, 아이콘, 단축키, 명령[, 비활성]) / None=구분선"""
        d = self.doc is not None
        o = self.sel_obj() if d else None
        if key == "파일":
            return [("새 PDF (빈 A4)", "page-blank", "", self.new_doc),
                    ("열기…", "open", "Ctrl+O", self.open_dialog),
                    ("저장", "save", "Ctrl+S", self.save, not d),
                    None,
                    ("PDF로 저장… (레이어 합침)", "save-pdf", "", self.save_as_pdf, not d),
                    ("작업 파일(.pdfedit)로 저장… (레이어 유지)", "save-project", "", self.save_project_as, not d),
                    None,
                    ("종료", "close", "", self.on_close)]
        if key == "편집":
            return [("실행 취소", "undo", "Ctrl+Z", self.undo, not self.undo_stack),
                    None,
                    ("선택 개체 복사", "copy", "Ctrl+C", self.copy_obj, o is None),
                    ("붙여넣기 - 개체 또는 캡처 이미지", "paste", "Ctrl+V", self.paste_obj, not d),
                    ("선택 개체 복제", "duplicate", "Ctrl+D", self.duplicate_obj, o is None),
                    ("선택 개체 삭제", "trash", "Delete", self.delete_obj, o is None)]
        if key == "도구":
            return [("PDF 병합 (여러 파일 → 1개)…", "merge", "", lambda: MergeDialog(self)),
                    ("분할 / 추출…", "split", "", self.split_dialog, not d)]
        return [("사용 설명서", "book", "F1", self.show_manual),
                ("단축키 도움말", "help", "", lambda: self.show_help()),
                None,
                ("정보", "file", "", self.show_about)]

    def show_manual(self, section=None):
        """사용 설명서 창 (도움말 메뉴 · F1 · 빈 화면 링크). 이미 열려 있으면 앞으로"""
        if ui.Flyout.current is not None:       # 열린 메뉴는 먼저 닫는다 (닫으며 메인 창이 앞으로 오지 않게)
            ui.Flyout.current.close(restore_focus=False)
        try:
            g = self.grab_current()
        except (KeyError, tk.TclError):
            g = None
        if g is not None:                       # 대화상자가 입력을 잡고 있으면 설명서를 써도 조작할 수 없다
            self.set_status("대화상자를 닫은 뒤 F1(또는 도움말 → 사용 설명서)로 여세요")
            self.bell()
            return None
        return jp_manual.open_manual(self, section, APP_VERSION)

    def show_about(self):
        messagebox.showinfo(
            "정보", "%s  v%s\n\n설치 없이 실행하는 오프라인 PDF 편집기\n"
                    "· 텍스트(페이지 위 바로 입력·굵기)/형광펜/도형/캡처 이미지 레이어 편집\n· 페이지 분할·병합·삭제·추가·순서 변경\n"
                    "· v2.0 새 화면 (Clean Studio): 도구 레일·카드 패널, 도구 단축키 V·H·T·M·S\n"
                    "· v2.1 PDF 끌어다 놓기: 열기 · 페이지 추가\n\n"
                    "PDF 엔진: PyMuPDF" % (APP_TITLE, APP_VERSION), parent=self)

    def show_help(self, anchor=None, beside=False):
        """단축키 도움말 팝오버 (명세 3.12). beside=True: 도구 레일 '?' 오른쪽 (열린 동안 '?' 활성)"""
        if beside:
            self.rail.set_bottom_on(True)
            p = ui.Popover(self, "단축키 도움말", HELP_LINES, on_close=lambda: self.rail.set_bottom_on(False))
            p.show_beside(anchor or self.rail, gap=8, valign="bottom")    # 레일에서 8 떨어져
        else:
            p = ui.Popover(self, "단축키 도움말", HELP_LINES)
            p.show_below(anchor or self.menu_btn["도움말"])
        return p

    @staticmethod
    def _mark_open(btn, on):
        """메뉴를 연 버튼의 눌림 표시 (글 버튼은 누름색, 아이콘 버튼은 눌림 모양 - 명세 3.10)"""
        if btn.text:
            btn.set_on(on)
        else:
            btn.set_open(on)

    def _popup_menu(self, btn, items, align="left"):
        """버튼 아래에 드롭다운 메뉴 (열려 있는 동안 버튼은 눌린 모양)"""
        self._mark_open(btn, True)
        m = ui.Menu(self, items, on_close=lambda: self._mark_open(btn, False))
        m.show_below(btn, align)
        return m

    def open_menu(self, key):
        return self._popup_menu(self.menu_btn[key], self._menu_def(key))

    def zoom_menu(self):
        cur = "%d%%" % round(self.zoom * 100)
        items = [("%d%%" % z, None, "", (lambda z=z: self.set_zoom(z / 100.0)))
                 for z in (50, 75, 100, 125, 150, 200, 300, 400)]
        items += [None, ("너비 맞춤", "fit-width", "", self.fit_width)]
        btn = self.zoom_lbl
        self._mark_open(btn, True)
        m = ui.Menu(self, items, min_width=150, checked=cur, on_close=lambda: self._mark_open(btn, False))
        m.show_below(btn)
        return m

    def pages_add_menu(self):
        d = self.doc is None
        return self._popup_menu(self.btn_padd, [
            ("빈 페이지 추가", "page-blank", "", self.insert_blank, d),
            ("이미지 추가", "image", "", self.insert_images, d),
            ("PDF 삽입(선택 뒤)", "file-pdf-insert", "", lambda: self.insert_pdfs("after"), d),
            ("PDF 붙이기(맨 끝)", "merge", "", lambda: self.insert_pdfs("end"), d)])

    def pages_more_menu(self):
        d = self.doc is None
        return self._popup_menu(self.btn_pmore, [
            ("위치 이동…", "page-move", "", self.move_to, d or not self.selected_pages()),
            ("분할 / 추출…", "split", "", self.split_dialog, d)], align="right")

    def _layer_menu_items(self, row=False):
        """레이어 메뉴: 행 ⋯ (C10) 은 복제·삭제까지, 도구 줄 ⋯ 는 나머지 기능. 할 수 없는 항목은 비활성"""
        d = self.doc is not None
        o = self.sel_obj() if d else None
        no = o is None
        items = [("이름 변경…", "rename", "", self.rename_obj, no),
                 ("내용 수정…", "edit-text", "", self.edit_text_selected, no or o.kind != "text"),
                 None,
                 ("복사", "copy", "Ctrl+C", self.copy_obj, no),
                 ("붙여넣기", "paste", "Ctrl+V", self.paste_obj, not d)]
        if row:
            items.append(("복제", "duplicate", "Ctrl+D", self.duplicate_obj, no))
        items += [None, ("모든 페이지에 복사", "copy-all-pages", "", self.copy_to_all_pages, no)]
        if row:
            items += [None, ("삭제", "trash", "Delete", self.delete_obj, no)]
        return items

    def layer_more_menu(self):
        return self._popup_menu(self.btn_lmore, self._layer_menu_items(), align="right")

    def _layer_row_menu(self, iid, x, y):
        m = ui.Menu(self, self._layer_menu_items(row=True))
        W, H = m.measure()
        top = self.winfo_rooty() + self.winfo_height()
        m.open_at(x + ui.px(18) - W, y if y + H <= top else y - ui.px(40) - H)
        return m

    def _build_ui(self):
        P = ui.px
        self.configure(bg=ui.CANVAS)
        # ---- 상단 명령 바: 창 전체 폭 흰색 + 아래 테두리 1 (카드 아님)
        top = tk.Frame(self, bg=ui.PANEL, height=P(52) - 1)
        top.pack(side="top", fill="x")
        top.pack_propagate(False)
        ui.hline(self).pack(side="top", fill="x")
        self.topbar = top
        self._build_topbar(top)
        # ---- 상태 바: 카드 바깥 바탕 위에 글자만 (높이 28). 왼쪽 = 파일 정보(고정), 그 뒤 = 안내(5초 뒤 지움)
        sb = tk.Frame(self, bg=ui.CANVAS, height=P(28))
        sb.pack(side="bottom", fill="x")
        sb.pack_propagate(False)
        self.coord_lbl = ui.CoordLabel(sb, bg=ui.CANVAS)
        self.coord_lbl.pack(side="right", padx=(P(12), P(14)))
        self.file_info = tk.Label(sb, text="PDF를 열어주세요 (Ctrl+O)", font=ui.font(13), fg=ui.TEXT2,
                                  bg=ui.CANVAS, anchor="w", bd=0)
        self.file_info.pack(side="left", padx=(P(14), 0))
        self.status = tk.Label(sb, text="", font=ui.font(13), fg=ui.MUTED, bg=ui.CANVAS, anchor="w", bd=0)
        self.status.pack(side="left", fill="x", expand=True, padx=(P(16), 0))
        self._status_job = None
        # ---- 본문: 회색 바탕 위 카드들 (카드 사이·창 가장자리 간격 8)
        body = tk.Frame(self, bg=ui.CANVAS)
        body.pack(fill="both", expand=True, padx=P(8), pady=(P(8), 0))
        self.rail = ui.Rail(body, TOOLS, self.tool, self.on_tool_change,
                            toggle=("keep-tool", self._keep_tip, self.keep_tool),
                            bottom=("help", "단축키 도움말", lambda: self.show_help(self.rail, beside=True)),
                            bg=ui.CANVAS)
        self.rail.pack(side="left", fill="y")
        self._narrow = None            # 좁은 창 여부 (None = 아직 판단 전)
        self.thumb_box = (THUMB_W, THUMB_H)
        pages = self.pages_card = ui.Card(body, width=P(216))
        pages.pack(side="left", fill="y", padx=(P(8), 0))
        pages.pack_propagate(False)
        self._build_pages(pages)
        right = self.right_col = tk.Frame(body, bg=ui.CANVAS, width=P(320))
        right.pack(side="right", fill="y")
        self.props_card = ui.Card(right)
        self.layers_card = ui.Card(right)
        self._build_props(self.props_card)
        self._build_layer_tab(self.layers_card)
        right.bind("<Configure>", self._layout_right)
        cf = tk.Frame(body, bg=ui.CANVAS)
        cf.pack(side="left", fill="both", expand=True, padx=P(8))
        self._build_canvas(cf)
        # 떠 있는 메뉴·툴팁은 창을 옮기거나 최소화하거나 다른 프로그램으로 가면 닫는다
        self._geom = None
        self.bind("<Configure>", self._on_root_configure, add="+")
        self.bind("<Unmap>", lambda e: self._close_floating() if e.widget is self else None, add="+")
        self.bind("<FocusOut>", self._on_root_focus_out, add="+")

    def _close_floating(self):
        """창 이동·최소화·다른 프로그램 전환: 메뉴·툴팁을 닫되 키보드 초점은 빼앗지 않는다"""
        ui.TIPS.cancel()
        if ui.Flyout.current is not None:
            ui.Flyout.current.close(restore_focus=False)

    def _on_root_configure(self, e):
        if e.widget is not self:
            return
        g = (e.x, e.y, e.width, e.height)
        if g != self._geom:
            moved = self._geom is not None
            self._geom = g
            if moved:
                self._close_floating()
            if self._layout_ready:
                self._check_narrow(e.width)

    def _on_root_focus_out(self, e):
        def check():
            try:
                f = self.focus_get()
            except (KeyError, tk.TclError):
                f = None
            if f is None:                       # 다른 프로그램으로 감 (메뉴 안으로 간 초점은 그대로)
                self._close_floating()
        self.after(60, check)

    def _check_narrow(self, W=None):
        """좁은 창: 오른쪽 열 320->288, 페이지 카드 216->184 (썸네일도 작게).
        처음 판단은 폭 1280 x 배율 기준. 그 뒤에는 경계에서 깜박이지 않게
        1260 x 배율 미만이면 좁은 창으로, 1300 x 배율 이상이면 보통 창으로 바꾼다"""
        if W is None:
            W = self.winfo_width()
        if W <= 2:
            return
        u = self.ui
        if self._narrow is None:
            narrow = W < int(1280 * u)
        elif self._narrow:
            narrow = W < int(1300 * u)
        else:
            narrow = W < int(1260 * u)
        if narrow == self._narrow:
            return
        first = self._narrow is None
        self._narrow = narrow
        P = ui.px
        self.pages_card.configure(width=P(184 if narrow else 216))
        self.right_col.configure(width=P(288 if narrow else 320))
        if self._thumb_reload_job is not None:
            self.after_cancel(self._thumb_reload_job)
            self._thumb_reload_job = None
        if first:
            self._apply_compact()
        else:       # 경계를 오가며 끌 때는 멈춘 뒤 0.25초에 한 번만 (썸네일 다시 만들기·너비 맞춤)
            self._thumb_reload_job = self.after(250, self._apply_compact)

    def _apply_compact(self):
        """좁은 창 전환의 무거운 일: 썸네일 크기 바꿔 다시 만들기, '너비 맞춤' 배율 다시"""
        self._thumb_reload_job = None
        narrow = self._narrow
        if narrow == self._applied_narrow:
            return                              # 왔다가 되돌아감 - 할 일 없음
        first = self._applied_narrow is None
        self._applied_narrow = narrow
        box = THUMB_NARROW if narrow else (THUMB_W, THUMB_H)
        if box != self.thumb_box:
            self.thumb_box = box
            self.tree.box = (ui.px(box[0]), ui.px(box[1]))
            self._reload_thumbs()
        if self._fit_mode and self.doc is not None and not (first and not narrow):
            self._refit()                       # 캔버스 폭이 바뀌었으니 '너비 맞춤'을 다시

    def _refit(self):
        if self._fit_mode and self.doc is not None and self._ed is None:
            self.fit_width()

    def _reload_thumbs(self):
        """썸네일 크기가 바뀌었을 때 그림만 다시 만든다 (선택·현재 페이지·편집 상태는 그대로)"""
        t = self.tree
        self._thumb_job += 1
        job = self._thumb_job
        self.thumb_imgs = {}
        for iid in t.get_children():
            d = t._d[iid]
            d["img"] = None
            d["size"] = self._thumb_size(iid) or t.box
        t._schedule()
        if self.doc is not None:
            self.after(10, lambda: self._fill_thumbs(0, job))

    def _keep_tip(self):
        return "연속 그리기 (그린 후에도 도구 유지) — %s" % ("켜짐" if self.keep_tool.get() else "꺼짐")

    def _build_topbar(self, top):
        """상단 명령 바: 로고 · 앱 이름 · 파일 칩 | 파일 편집 도구 도움말 | 열기 저장 실행취소 ·
        (가운데) 페이지 이동 + 확대 · (오른쪽) 작업파일 저장, PDF로 저장"""
        P = ui.px
        self.logo = ui.Logo(top)
        self.appname = ui.label(top, APP_TITLE, 16, True)
        self.chip = ui.Chip(top)
        self.tb_div1 = ui.vdiv(top)
        self.menu_btn = {}
        for k in ("파일", "편집", "도구", "도움말"):
            self.menu_btn[k] = ui.Button(top, text=k, kind="ghost", height=36, padx=8,
                                         command=lambda k=k: self.open_menu(k))
        self.tb_div2 = ui.vdiv(top)
        self.tb_icons = [ui.Button(top, icon="open", kind="icon", tip="열기", key="Ctrl+O", command=self.open_dialog),
                         ui.Button(top, icon="save", kind="icon", tip="저장", key="Ctrl+S", command=self.save),
                         ui.Button(top, icon="undo", kind="icon", tip="실행 취소", key="Ctrl+Z", command=self.undo)]
        # 가운데 NavZoom 그룹: ‹ [1] / 5 › | − 140% + 너비맞춤
        nz = self.navzoom = ui.RoundPanel(top, fill=ui.BG, stroke=ui.BORDER, radius=8, height=38, inset=3)
        b = nz.body
        self.nav_btns = []

        def ib(icon, tip, key, cmd):
            btn = ui.Button(b, icon=icon, kind="icon", height=30, tip=tip, key=key, command=cmd, bg=ui.BG)
            self.nav_btns.append(btn)
            return btn
        ib("chevron-left", "이전 페이지", "PgUp", lambda: self.goto(self.cur - 1)).pack(side="left")
        pe = self.page_box = ui.Entry(b, width=42, height=28, justify="center", padx=4, bg=ui.BG)
        pe.pack(side="left", padx=(P(2), 0))
        self.page_entry = pe.entry
        self.page_entry.configure(disabledforeground=ui.MUTED, disabledbackground=ui.BG)
        self.page_entry.bind("<Return>", self.on_page_entry)
        self.page_entry.bind("<KP_Enter>", self.on_page_entry)
        self.page_total = tk.Label(b, text="/ –", font=ui.font(14), fg=ui.TEXT2, bg=ui.BG, bd=0)
        self.page_total.pack(side="left", padx=(P(4), P(2)))
        ib("chevron-right", "다음 페이지", "PgDn", lambda: self.goto(self.cur + 1)).pack(side="left")
        ui.vdiv(b, 18).pack(side="left", padx=P(6))
        ib("zoom-out", "축소", "Ctrl+휠", lambda: self.set_zoom(self.zoom / 1.2)).pack(side="left")
        self.zoom_lbl = ui.Button(b, text="100%", kind="ghost", height=30, padx=6, min_width=52, bg=ui.BG,
                                  tip="배율 선택", command=self.zoom_menu)
        self.zoom_lbl.pack(side="left", padx=P(2))
        ib("zoom-in", "확대", "Ctrl+휠", lambda: self.set_zoom(self.zoom * 1.2)).pack(side="left")
        ib("fit-width", "너비 맞춤", None, self.fit_width).pack(side="left", padx=(P(2), 0))
        # 오른쪽: 보조 "작업파일 저장" · 주 "PDF로 저장"
        self.btn_proj = ui.Button(top, text="작업파일 저장", icon="save-project", kind="secondary",
                                  tip="레이어를 유지한 작업파일(.pdfedit)로 저장", command=self.save_project_as)
        self.btn_pdf = ui.Button(top, text="PDF로 저장", icon="save-pdf", kind="primary",
                                 tip="레이어를 합쳐 PDF로 저장", command=self.save_as_pdf)
        top.bind("<Configure>", self._layout_topbar)
        nz.bind("<Configure>", lambda e: self.after_idle(self._layout_topbar), add="+")

    def _layout_topbar(self, _e=None):
        """상단 바 배치 (명세 2.2). NavZoom은 창 가운데 (왼쪽 묶음과 24px 넘게 떨어지도록 오른쪽으로 최대 96px까지
        비켜 놓을 수 있음). 그래도 좁으면 차례로 ① 앱 이름 숨김 ② 파일 칩 최대 140 ③ 그룹을 왼쪽 묶음 뒤에 붙임
        ④ 파일 칩 숨김 ⑤ 열기·저장·실행취소 아이콘 숨김(메뉴·단축키로 가능) ⑥ '작업파일 저장'은 아이콘만 ⑦ 그룹 숨김.
        저장 버튼 두 개는 항상 보인다"""
        top = self.topbar
        W, H = top.winfo_width(), top.winfo_height()
        if W <= 2:
            return
        P = ui.px

        def rw(w):
            return w.winfo_reqwidth()
        m = P(12)
        has_doc = self.doc is not None
        #        이름   칩폭  가운데 아이콘 아이콘만 그룹
        plans = [(True, 220, True, True, False, True), (False, 220, True, True, False, True),
                 (False, 140, True, True, False, True), (False, 140, False, True, False, True),
                 (False, 0, False, True, False, True), (False, 0, False, False, False, True),
                 (False, 0, False, False, True, True), (False, 0, False, False, True, False)]
        for name, chip_w, centered, icons, compact, nav in plans:
            if chip_w:
                self.chip.set(max_w=chip_w)
            self.btn_proj.set_compact(compact)
            x = m + rw(self.logo)
            if name:
                x += P(10) + rw(self.appname)
            if chip_w and has_doc:
                x += P(14) + rw(self.chip)
            x += P(12) + 1 + P(8) + sum(rw(b) for b in self.menu_btn.values())
            if icons:
                x += P(8) + 1 + P(8) + sum(rw(b) for b in self.tb_icons)
            left_end = x
            right_start = W - m - rw(self.btn_pdf) - P(8) - rw(self.btn_proj)
            nw = rw(self.navzoom)
            if centered:
                c = (W - nw) // 2
                nx = max(c, left_end + P(24))             # 가운데에서 오른쪽으로 최대 96px까지 비킴
                fits = nx - c <= P(96)
            else:
                nx = left_end + P(24)
                fits = True
            if not nav or (fits and nx + nw + P(24) <= right_start):
                break

        def put(w, x):
            w.place(x=int(x), y=(H - w.winfo_reqheight()) // 2)
            return x + rw(w)
        x = put(self.logo, m)
        if name:
            x = put(self.appname, x + P(10))
        else:
            self.appname.place_forget()
        if chip_w and has_doc:
            x = put(self.chip, x + P(14))
        else:
            self.chip.place_forget()
        x = put(self.tb_div1, x + P(12)) + P(8)
        for b in self.menu_btn.values():
            x = put(b, x)
        if icons:
            x = put(self.tb_div2, x + P(8)) + P(8)
            for b in self.tb_icons:
                x = put(b, x)
        else:
            self.tb_div2.place_forget()
            for b in self.tb_icons:
                b.place_forget()
        if nav:
            put(self.navzoom, nx)
        else:
            self.navzoom.place_forget()
        xr = W - m - rw(self.btn_pdf)
        put(self.btn_pdf, xr)
        put(self.btn_proj, xr - P(8) - rw(self.btn_proj))

    def _build_pages(self, card):
        """페이지 카드: 머리글(제목·개수·+·⋯) / 썸네일 목록 / 힌트 + 동작 줄(회전·위로·아래로·삭제)"""
        P = ui.px
        self.page_card = card                   # 끌어다 놓기: 이 카드 위에 놓으면 그 자리에 페이지 추가
        i = card.inset
        head = tk.Frame(card, bg=ui.PANEL, height=P(48) - i)
        head.pack(fill="x")
        head.pack_propagate(False)
        ui.label(head, "페이지", 16, True).pack(side="left", padx=(P(14) - i, 0))
        self.page_badge = ui.Badge(head, "0")
        self.page_badge.pack(side="left", padx=(P(8), 0))
        self.btn_pmore = ui.Button(head, icon="more", kind="icon", height=36, tip="더보기 (위치 이동·분할/추출)",
                                   command=self.pages_more_menu)
        self.btn_pmore.pack(side="right", padx=(0, P(6) - i))
        self.btn_padd = ui.Button(head, icon="plus", kind="icon", height=36, tip="페이지 추가",
                                  command=self.pages_add_menu)
        self.btn_padd.pack(side="right")
        bottom = tk.Frame(card, bg=ui.PANEL)            # 아래 묶음을 먼저 붙여 목록에 밀리지 않게
        bottom.pack(side="bottom", fill="x")
        ui.hline(bottom).pack(fill="x")
        ui.label(bottom, "Ctrl/Shift로 여러 페이지 선택", 13, fg=ui.MUTED).pack(fill="x", pady=(P(8), P(2)))
        acts = tk.Frame(bottom, bg=ui.PANEL)
        acts.pack(fill="x", padx=P(6), pady=(0, max(0, P(8) - i)))
        self.page_btns = {}
        for col, (ic, tip, key, cmd, kind) in enumerate([
                ("rotate", "회전 90°", None, self.rotate_selected, "icon"),
                ("move-up", "위로", None, lambda: self.move_selected(-1), "icon"),
                ("move-down", "아래로", None, lambda: self.move_selected(1), "icon"),
                ("trash", "삭제", "Delete", self.delete_selected, "danger")]):
            b = self.page_btns[ic] = ui.Button(acts, icon=ic, kind=kind, height=36, tip=tip, key=key, command=cmd)
            b.grid(row=0, column=col)
            acts.columnconfigure(col, weight=1)
        lst = tk.Frame(card, bg=ui.PANEL)
        lst.pack(fill="both", expand=True)
        self.tree = ui.ThumbList(lst, box=(THUMB_W, THUMB_H), size_fn=self._thumb_size)
        self.tree.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

    def _build_canvas(self, cf):
        """작업 영역: PDF 캔버스 + 얇은 스크롤바 (바탕 #E9ECF1)"""
        self.canvas = tk.Canvas(cf, bg=ui.CANVAS, highlightthickness=0, bd=0)
        vs = ui.Scrollbar(cf, orient="vertical", command=self.canvas.yview, bg=ui.CANVAS)
        hs = ui.Scrollbar(cf, orient="horizontal", command=self.canvas.xview, bg=ui.CANVAS)
        self.canvas.config(yscrollcommand=vs.set, xscrollcommand=hs.set)
        self.canvas.grid(row=0, column=0, sticky="nsew")
        vs.grid(row=0, column=1, sticky="ns")
        hs.grid(row=1, column=0, sticky="ew")
        cf.rowconfigure(0, weight=1)
        cf.columnconfigure(0, weight=1)
        self.canvas.bind("<ButtonPress-1>", self.on_press)
        self.canvas.bind("<B1-Motion>", self.on_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_release)
        self.canvas.bind("<Double-Button-1>", self.on_double)
        self.canvas.bind("<Motion>", self.on_motion)
        self.canvas.bind("<Configure>", lambda e: self.place_page() if self.doc is not None else self._draw_empty())
        self.canvas.bind("<MouseWheel>", self.on_wheel)
        self.canvas.bind("<Button-4>", lambda e: self.on_wheel(e, 1))
        self.canvas.bind("<Button-5>", lambda e: self.on_wheel(e, -1))
        self.canvas.bind("<ButtonPress-2>", lambda e: self.canvas.scan_mark(e.x, e.y))
        self.canvas.bind("<B2-Motion>", lambda e: self.canvas.scan_dragto(e.x, e.y, gain=1))
        self.empty_btn = ui.Button(self.canvas, text="PDF 열기", icon="open", kind="primary", bg=ui.CANVAS,
                                   command=self.open_dialog)

    def _draw_empty(self):
        """문서가 없을 때 캔버스 가운데 안내"""
        c = self.canvas
        c.delete("empty")
        cw, ch = c.winfo_width(), c.winfo_height()
        if self.doc is not None or cw <= 2:
            return
        P = ui.px
        c.configure(scrollregion=(0, 0, cw, ch))
        x, y = cw / 2.0, ch / 2.0 - P(40)
        c.create_image(x, y - P(44), image=ui.icon("file-pdf-insert", ui.MUTED, 44), tags="empty")
        c.create_text(x, y, text="PDF를 열어 편집을 시작하세요", font=ui.font(16, True), fill=ui.TEXT, tags="empty")
        c.create_text(x, y + P(26), text="PDF 파일을 이 창에 끌어다 놓거나, 열기(Ctrl+O)를 누르세요",
                      font=ui.font(13), fill=ui.TEXT2, tags="empty")
        c.create_text(x, y + P(46), text="빈 문서는 파일 메뉴의 새 PDF (빈 A4)",
                      font=ui.font(12), fill=ui.MUTED, tags="empty")
        c.create_window(x, y + P(92), window=self.empty_btn, tags="empty")
        # 처음 쓰는 사람을 위한 사용 설명서 링크
        link = c.create_text(x, y + P(138), text="처음이신가요?  사용 설명서 보기 (F1)", font=ui.font(13),
                             fill=ui.ACCENT, tags=("empty", "empty_link"))
        def hover(on):
            if on:
                self._empty_cursor = c.cget("cursor")
                c.configure(cursor="hand2")
            else:
                c.configure(cursor=getattr(self, "_empty_cursor", "arrow"))
        c.tag_bind(link, "<Enter>", lambda e: hover(True))
        c.tag_bind(link, "<Leave>", lambda e: hover(False))
        c.tag_bind(link, "<ButtonRelease-1>", lambda e: self.show_manual())

    # ---- 오른쪽 열: 속성 카드 + 레이어 카드
    def _layer_fixed_h(self):
        """레이어 카드에서 목록을 뺀 높이 (머리글 + 도구 줄 + 도움말 줄 + 안쪽 여백)"""
        i = self.layers_card.inset
        h = self.lay_head.winfo_reqheight() + (ui.px(14) - i) + ui.px(8)
        h += self.lay_tools.winfo_reqheight()
        if not self._help_hidden:
            h += self.lay_help.winfo_reqheight()
        return h + 2 * i

    def _layout_right(self, _e=None):
        """속성 카드(내용만큼, 길면 카드 안에서 스크롤) + 간격 8 + 레이어 카드.
        레이어 카드는 최소 3행을 먼저 보장하고, 되도록 행 수만큼(최대 5행) 보이게 속성 카드 높이를 제한한다"""
        col = self.right_col
        H = col.winfo_height()
        if H <= 2:
            return
        P = ui.px
        gap = P(8)
        hide = H < P(560)                       # 낮은 창: '단축키 도움말' 줄 숨김 (레일 '?'로 열 수 있음)
        if hide != self._help_hidden:
            self._help_hidden = hide
            if hide:
                self.lay_help.pack_forget()
            else:
                self.lay_help.pack(side="bottom", fill="x", before=self.lay_list)
        i2 = 2 * self.props_card.inset
        need = self.props_root.winfo_reqheight() + 2 * self._props_pad + i2
        fixed = self._layer_fixed_h()
        RH = self.layer_tree.RH
        self._lay_pref_rows = self._pref_rows()
        lay_min, lay_pref = fixed + 3 * RH, fixed + self._lay_pref_rows * RH
        avail = H - gap - lay_min
        if avail < P(140):
            ph = max(P(96), avail)
        else:
            ph = min(need, avail, max(H - gap - lay_pref, P(320)))
        if ph < need:
            ph = self._props_snap(ph)
        self.props_card.place(x=0, y=0, relwidth=1.0, height=ph)
        lh = max(P(60), H - ph - gap)
        self.layers_card.place(x=0, y=ph + gap, relwidth=1.0, height=lh)
        self._size_layer_list(lh)

    def _props_rows(self):
        """속성 카드에서 자를 수 있는 줄들의 (위, 아래) - 스크롤 내용 기준 y.
        섹션을 막 바꾼 직후에는 실제 위치(winfo_y)가 아직 옛 값이라 요청 높이와 pack 여백으로 계산한다"""
        def pads(w):
            try:
                v = w.pack_info().get("pady", 0)
                if not isinstance(v, (tuple, list)):
                    v = self.tk.splitlist(v) if isinstance(v, str) else (v,)
                v = [int(round(w.winfo_fpixels(x))) for x in v] or [0]
            except (tk.TclError, ValueError, TypeError):
                v = [0]
            return v[0], v[-1]
        out = []
        y = self._props_pad
        for c in self.props_root.pack_slaves():
            t, b = pads(c)
            y += t
            if c in self.sec.values():
                yy = y
                for f in c.pack_slaves():
                    ft, fb = pads(f)
                    yy += ft
                    out.append((yy, yy + f.winfo_reqheight()))
                    yy += f.winfo_reqheight() + fb
            else:
                out.append((y, y + c.winfo_reqheight()))
            y += c.winfo_reqheight() + b
        return out

    def _props_snap(self, ph):
        """스크롤이 필요할 때: '더 있음' 띠 바로 위에 반쯤 잘린 칸이 남지 않게,
        마지막으로 다 보이는 칸의 아래(+6)에서 카드 높이를 정한다. 남는 높이는 레이어 카드로"""
        P = ui.px
        i2 = 2 * self.props_card.inset
        strip = self.props_sf.more_h
        view = ph - i2 - strip
        best = None
        for top, bot in self._props_rows():
            if bot + P(6) <= view and bot > top:
                best = bot if best is None else max(best, bot)
        if best is None:
            return ph
        return min(ph, best + P(6) + strip + i2)

    def _pref_rows(self):
        """레이어 카드가 되도록 보여 줄 행 수: 행 수만큼, 3~5행"""
        return min(5, max(3, len(self.layer_tree.get_children())))

    def _size_layer_list(self, card_h=None):
        """레이어 목록 높이 = 행 수만큼 (남는 높이까지) -> 도구 줄이 목록 바로 아래에 온다"""
        if card_h is None:
            card_h = self.layers_card.winfo_height()
            if card_h <= 2:
                return
        RH = self.layer_tree.RH
        n = len(self.layer_tree.get_children())
        want = n * RH if n else RH + ui.px(8)
        room = card_h - self._layer_fixed_h()
        if want <= room:
            h = want
        else:                                   # 다 안 들어가면 행 단위로 (남는 높이는 카드 아래 빈칸)
            h = max(RH, (room // RH) * RH)
        if int(self.layer_tree.cget("height")) != h:
            self.layer_tree.configure(height=h)

    def _layout_right_later(self):
        def go():
            try:
                self.update_idletasks()          # 섹션을 바꾼 뒤의 요청 높이를 먼저 계산
                self._layout_right()
            except tk.TclError:
                pass
        self.after_idle(go)

    def _build_props(self, card):
        """속성 카드: 선택한 개체(없으면 현재 도구)에 맞는 섹션만 보인다 - 텍스트 / 형광펜 / 도형"""
        P = ui.px
        sf = self.props_sf = ui.ScrollFrame(card, bg=ui.PANEL, step=20)
        sf.pack(fill="both", expand=True)
        self._props_pad = pad = P(16) - card.inset
        root = self.props_root = tk.Frame(sf.body, bg=ui.PANEL)
        root.pack(fill="x", padx=pad, pady=pad)
        info = self.props_info = tk.Frame(root, bg=ui.PANEL)
        self.info_ic = tk.Label(info, image=ui.icon("check", ui.SUCCESS, 16), bg=ui.PANEL, bd=0)
        self.info_ic.pack(side="left")
        self.info_lbl = ui.label(info, "선택한 개체에 바로 적용됩니다", 13, fg=ui.TEXT2)
        self.info_lbl.pack(side="left", padx=(P(6), 0))
        self.sec = {"text": self._sec_text(root), "highlight": self._sec_highlight(root),
                    "shape": self._sec_shape(root),
                    "image": self._sec_note(root, "이미지", "image",
                                            "이미지 개체는 위치·크기·순서만 바꿀 수 있습니다. "
                                            "모서리 핸들은 가로세로 비율을 유지합니다."),
                    "empty": self._sec_note(root, None, "select",
                                            "개체를 선택하거나 텍스트·형광펜·도형 도구를 고르면 "
                                            "여기에 속성이 나타납니다.")}
        self.bg_none.trace_add("write", lambda *_a: self.swatches["text_bg"].refresh())
        self.fill_none.trace_add("write", lambda *_a: self.swatches["fill"].refresh())
        sf.watch()
        self._refresh_props(force=True)

    def _sec_head(self, parent, title):
        """섹션 제목 줄: 제목 16 굵게 + 오른쪽 부제(현재 종류). 부제 라벨을 돌려준다"""
        f = tk.Frame(parent, bg=ui.PANEL)
        f.pack(fill="x", pady=(ui.px(14), 0))
        ui.label(f, title, 16, True).pack(side="left")
        sub = ui.label(f, "", 13, fg=ui.TEXT2)
        sub.pack(side="right")
        return sub

    def _field(self, parent, title):
        """필드: 라벨 줄(왼쪽 라벨 13 보조색, 오른쪽 값 13 흐린색) + 간격 8 + 컨트롤 자리"""
        P = ui.px
        f = tk.Frame(parent, bg=ui.PANEL)
        f.pack(fill="x", pady=(P(16), 0))
        row = tk.Frame(f, bg=ui.PANEL)
        row.pack(fill="x")
        ui.label(row, title, 13, fg=ui.TEXT2).pack(side="left")
        val = ui.label(row, "", 13, fg=ui.MUTED)
        val.pack(side="right")
        body = tk.Frame(f, bg=ui.PANEL)
        body.pack(fill="x", pady=(P(8), 0))
        return body, val, row

    def _sec_text(self, root):
        P = ui.px
        sec = tk.Frame(root, bg=ui.PANEL)
        self.text_sub = self._sec_head(sec, "텍스트")
        body, _v, _r = self._field(sec, "글꼴")
        self.font_cb = ui.Combo(body, self.font_var, list(self.fonts) + ["글꼴 파일 선택…"], width=200, height=36)
        self.font_cb.pack(fill="x")
        self.font_cb.bind("<<ComboboxSelected>>", self.on_font_select)
        f = tk.Frame(sec, bg=ui.PANEL)                # 크기 · 정렬 한 줄
        f.pack(fill="x", pady=(P(16), 0))
        ui.label(f, "크기 (pt)", 13, fg=ui.TEXT2).grid(row=0, column=0, sticky="w")
        ui.label(f, "정렬", 13, fg=ui.TEXT2).grid(row=0, column=1, sticky="w", padx=(P(12), 0))
        self.size_spin = ui.SpinBox(f, self.size_var, 4, 300, 1, width=96, height=36)
        self.size_spin.grid(row=1, column=0, sticky="w", pady=(P(8), 0))
        self.align_seg = ui.Segmented(f, [("왼쪽", "align-left", None, "왼쪽 정렬"),
                                          ("가운데", "align-center", None, "가운데 정렬"),
                                          ("오른쪽", "align-right", None, "오른쪽 정렬")],
                                      variable=self.align_var, height=36)
        self.align_seg.grid(row=1, column=1, sticky="ew", padx=(P(12), 0), pady=(P(8), 0))
        f.columnconfigure(1, weight=1)
        body, _v, _r = self._field(sec, "굵기")
        self.weight_seg = ui.Segmented(body, [(n, None, n, None) for n in WEIGHT_NAMES], variable=self.weight_var,
                                       height=34, font_size=13)
        self.weight_seg.pack(fill="x")
        body, val, _r = self._field(sec, "글자색")
        self._swatch_row(body, "text", PAL_TEXT, val)
        body, _v, row = self._field(sec, "배경색")
        self.bg_toggle = ui.Toggle(row, self.bg_none)
        self.bg_toggle.pack(side="right")
        ui.label(row, "배경 없음", 13).pack(side="right", padx=(0, P(8)))
        self._swatch_row(body, "text_bg", PAL_BG, None)
        return sec

    def _sec_highlight(self, root):
        sec = tk.Frame(root, bg=ui.PANEL)
        self.hl_sub = self._sec_head(sec, "형광펜")
        body, val, _r = self._field(sec, "색상")
        self._swatch_row(body, "hl", PAL_HL, val)
        body, _v, _r = self._field(sec, "불투명도")
        self.hl_slider = ui.Slider(body, self.hl_opacity_var, 10, 100, 10, "%")
        self.hl_slider.pack(fill="x")
        return sec

    def _sec_shape(self, root):
        sec = tk.Frame(root, bg=ui.PANEL)
        self.shape_sub = self._sec_head(sec, "도형")
        body, _v, _r = self._field(sec, "종류")
        self.shape_seg = ui.Segmented(body, [(k, k, None, label) for k, label in SHAPE_TYPES],
                                      command=self._on_shape_seg, height=36)
        self.shape_seg.pack(fill="x")
        body, val, _r = self._field(sec, "선 색")
        self._swatch_row(body, "stroke", PAL_STROKE, val)
        self.stroke_field = body.master
        body, val, _r = self._field(sec, "채우기")
        self._swatch_row(body, "fill", PAL_FILL, val)
        self.fill_field = body.master               # 선·화살표에서는 숨김
        body, _v, _r = self._field(sec, "선 두께")
        self.width_slider = ui.Slider(body, self.width_var, 0.5, 20, 0.5, "pt")
        self.width_slider.pack(fill="x")
        body, _v, _r = self._field(sec, "불투명도")
        self.opacity_slider = ui.Slider(body, self.opacity_var, 10, 100, 10, "%")
        self.opacity_slider.pack(fill="x")
        return sec

    def _sec_note(self, root, title, icon, text):
        """속성이 없는 경우의 안내 (이미지 개체 / 빈 상태)"""
        P = ui.px
        sec = tk.Frame(root, bg=ui.PANEL)
        if title:
            self._sec_head(sec, title)
        row = tk.Frame(sec, bg=ui.PANEL)
        row.pack(fill="x", pady=(P(12) if title else 0, 0))
        tk.Label(row, image=ui.icon(icon, ui.MUTED, 20), bg=ui.PANEL, bd=0).pack(side="left", anchor="n")
        lbl = ui.label(row, text, 14, fg=ui.TEXT2, justify="left", anchor="w", wraplength=P(220))
        lbl.pack(side="left", fill="x", expand=True, padx=(P(10), 0))
        # 카드 폭(좁은 창 288 / 보통 320)에 맞춰 줄바꿈 폭을 정한다
        lbl.bind("<Configure>", lambda e: lbl.configure(wraplength=max(P(120), e.width - P(4)))
                 if abs(int(lbl.cget("wraplength")) - (e.width - P(4))) > 2 else None)
        return sec

    def _on_shape_seg(self, kind):
        """도형 종류 칸 = 그 도형 그리기 도구 (v1.2.1 '도형 그리기' 아래 라디오와 같은 동작)"""
        self.shape_var.set(kind)
        self.on_shape_pick()

    def _refresh_props(self, force=False):
        """속성 카드 섹션 고르기: 선택 개체 종류, 없으면 현재 도구 (텍스트/형광펜/도형/이미지/빈 상태)"""
        o = self.sel_obj() if self.doc is not None else None
        if o is not None:
            mode = {"text": "text", "highlight": "highlight", "image": "image"}.get(o.kind, "shape")
            kind = o.kind
        else:
            mode = {"text": "text", "highlight": "highlight", "shape": "shape"}.get(self.tool.get(), "empty")
            kind = self.shape_var.get() if mode == "shape" else mode
        state = (mode, kind, o is not None)
        if state == self._props_state and not force:
            return
        old = self._props_state
        self._props_state = state
        relayout = force or old is None or old[0] != mode
        if mode == "shape":
            self.shape_seg.set(kind)
            self.shape_sub.configure(text=KIND_LABEL.get(kind, ""))
            line = kind in LINE_KINDS                   # 선·화살표에는 채우기가 없다
            if line == bool(self.fill_field.winfo_manager()):
                if line:
                    self.fill_field.pack_forget()
                else:
                    self.fill_field.pack(fill="x", pady=(ui.px(16), 0), after=self.stroke_field)
                relayout = True
        sub = "선택한 개체" if o is not None else "새로 만들 개체"
        self.text_sub.configure(text=sub)
        self.hl_sub.configure(text=sub)
        if o is not None:
            self.info_ic.configure(image=ui.icon("check", ui.SUCCESS, 16))
            self.info_lbl.configure(text="선택한 개체에 바로 적용됩니다")
        else:
            self.info_ic.configure(image=ui.icon("plus", ui.TEXT2, 16))
            self.info_lbl.configure(text="새로 그릴 개체에 적용됩니다")
        if force or old is None or old[0] != mode:
            for s in self.sec.values():
                s.pack_forget()
            self.props_info.pack_forget()
            if mode in ("text", "highlight", "shape"):
                self.props_info.pack(fill="x")
            self.sec[mode].pack(fill="x")
            self.props_sf.canvas.yview_moveto(0)
        if relayout:
            self._layout_right_later()

    def _build_layer_tab(self, card):
        """레이어 카드: 머리글(레이어 · 개수, 위 = 맨 앞) / 행 목록 / 바로 아래 도구 줄 7개 / (맨 아래) 단축키 도움말 줄"""
        P = ui.px
        i = card.inset
        head = self.lay_head = tk.Frame(card, bg=ui.PANEL)
        head.pack(fill="x", padx=P(16) - i, pady=(P(14) - i, P(8)))
        ui.label(head, "레이어", 16, True).pack(side="left")
        self.layer_count = ui.label(head, "· 0", 16, fg=ui.MUTED)
        self.layer_count.pack(side="left", padx=(P(6), 0))
        ui.label(head, "위 = 맨 앞", 13, fg=ui.TEXT2).pack(side="right")
        # 맨 아래: 단축키 도움말 줄 (낮은 창에서는 숨김)
        hlw = self.lay_help = tk.Frame(card, bg=ui.PANEL)
        hlw.pack(side="bottom", fill="x")
        self._help_hidden = False
        ui.hline(hlw).pack(fill="x")
        hl = tk.Frame(hlw, bg=ui.PANEL, height=P(40) - i)
        hl.pack(fill="x")
        hl.pack_propagate(False)
        link = self.help_link = tk.Frame(hl, bg=ui.PANEL, cursor="hand2")
        link.pack(side="left", padx=P(16) - i)
        tk.Label(link, image=ui.icon("help", ui.ACCENT, 16), bg=ui.PANEL, bd=0).pack(side="left")
        ui.label(link, "단축키 도움말", 13, fg=ui.ACCENT).pack(side="left", padx=(P(6), 0))
        for w in [link] + link.winfo_children():
            w.bind("<ButtonRelease-1>", lambda e: self.show_help(self.help_link))
        # 목록 (높이 = 행 수) + 바로 아래 도구 줄
        lst = self.lay_list = tk.Frame(card, bg=ui.PANEL)
        lst.pack(fill="x")
        self.layer_tree = ui.LayerList(lst, empty_text="PDF를 열면 레이어가 여기에 표시됩니다")
        self.layer_tree.pack(fill="x")
        self.layer_tree.bind("<<TreeviewSelect>>", self.on_layer_select)
        self.layer_tree.bind("<Delete>", lambda e: self.delete_obj())
        # 레이어 행을 클릭해 선택한 뒤에도 복사·복제·선택 해제 키가 먹게 (방향키는 행 이동)
        self.layer_tree.bind("<Control-c>", lambda e: (self.copy_obj(), "break")[1])
        self.layer_tree.bind("<Control-d>", lambda e: (self.duplicate_obj(), "break")[1])
        self.layer_tree.bind("<Escape>", lambda e: self.select_obj(None))
        self.layer_tree.on_eye = lambda iid: self.toggle_visible()
        self.layer_tree.on_more = self._layer_row_menu
        self.layer_tree.on_double = self._layer_double
        tw = self.lay_tools = tk.Frame(card, bg=ui.PANEL)
        tw.pack(fill="x")
        ui.hline(tw).pack(fill="x")
        tools = tk.Frame(tw, bg=ui.PANEL)
        tools.pack(fill="x", padx=P(6), pady=P(4))
        btns = [("move-up", "앞으로", None, lambda: self.reorder("up"), "icon"),
                ("move-down", "뒤로", None, lambda: self.reorder("down"), "icon"),
                ("bring-front", "맨 앞으로", None, lambda: self.reorder("front"), "icon"),
                ("send-back", "맨 뒤로", None, lambda: self.reorder("back"), "icon"),
                ("duplicate", "복제", "Ctrl+D", self.duplicate_obj, "icon"),
                ("trash", "삭제", "Delete", self.delete_obj, "danger"),
                ("more", "더보기: 이름 변경·내용 수정·복사·붙여넣기·모든 페이지에 복사", None,
                 self.layer_more_menu, "icon")]
        self.layer_btns = {}
        for col, (ic, tip, key, cmd, kind) in enumerate(btns):
            b = ui.Button(tools, icon=ic, kind=kind, height=36, tip=tip, key=key, command=cmd)
            b.grid(row=0, column=col)
            tools.columnconfigure(col, weight=1)
            self.layer_btns[ic] = b
        self.btn_lmore = self.layer_btns["more"]

    def _layer_double(self, _iid):
        """레이어 행 더블클릭 = 이름 변경 (텍스트 개체는 내용 수정)"""
        o = self.sel_obj()
        if o is not None and o.kind == "text":
            self.edit_text_selected()
        else:
            self.rename_obj()

    def _sync_enabled(self):
        """문서·선택·실행 취소 상태에 따라 버튼을 켜고 끈다 (명세 3.1 비활성 모양)"""
        d = self.doc is not None
        o = self.sel_obj() if d else None
        st = (d, o is not None, bool(self.undo_stack))
        if st == getattr(self, "_en_state", None):
            return
        self._en_state = st

        def on(b, flag):
            b.configure(state="normal" if flag else "disabled")
        for b in [self.btn_pdf, self.btn_proj, self.tb_icons[1], self.zoom_lbl, self.btn_padd, self.btn_pmore] \
                + self.nav_btns + list(self.page_btns.values()):
            on(b, d)
        on(self.tb_icons[2], st[2])
        for k, b in self.layer_btns.items():
            on(b, d and (k == "more" or o is not None))
        pe = self.page_entry
        self.page_box.set_fill(ui.PANEL if d else ui.BG)     # 비활성 칸은 회색 바탕
        if d:
            pe.configure(state="normal")
        else:
            pe.configure(state="normal")
            pe.delete(0, "end")
            pe.insert(0, "–")
            pe.configure(state="disabled")
            self.page_total.configure(text="/ –")
        self.layer_tree.set_empty_text("이 페이지에는 레이어 개체가 없습니다" if d
                                       else "PDF를 열면 레이어가 여기에 표시됩니다")

    # ---- 색상 스와치 (v1.2.1 색 버튼 + colorchooser 대신)
    def _swatch_row(self, parent, key, palette, val_label):
        row = ui.SwatchRow(parent, palette, get=lambda: self._swatch_get(key),
                           pick=lambda c: self._swatch_pick(key, c), custom=lambda: self.pick_color(key),
                           value_label=val_label)
        row.pack(fill="x")
        self.swatches[key] = row
        return row

    def _swatch_get(self, key):
        none = (key == "fill" and self.fill_none.get()) or (key == "text_bg" and self.bg_none.get())
        return self.colors[key], bool(none)

    def _swatch_pick(self, key, color):
        """스와치 클릭. color=None = '없음' 칸 (기존 '채우기 없음' 체크)"""
        if color is None:
            if key == "fill":
                self.fill_none.set(True)
            elif key == "text_bg":
                self.bg_none.set(True)
        else:
            self.colors[key] = color
            if key == "text_bg":
                self.bg_none.set(False)
            if key == "fill":
                self.fill_none.set(False)
        self.swatches[key].refresh()
        self.on_prop_var()

    def pick_color(self, key):
        """'+' 칸: 색 고르기 창으로 직접 선택"""
        c = colorchooser.askcolor(color=self.colors[key], parent=self, title="색상 선택")[1]
        if not c:
            return
        self._swatch_pick(key, c)

    def rgb(self, key):
        return hex_to_rgb(self.colors[key])

    def on_font_select(self, _e=None):
        if self.font_var.get() != "글꼴 파일 선택…":
            return
        p = filedialog.askopenfilename(parent=self, title="글꼴 파일 선택",
                                       filetypes=[("글꼴", "*.ttf *.ttc *.otf"), ("모든 파일", "*.*")])
        if p:
            name = os.path.splitext(os.path.basename(p))[0]
            FONTS[name] = FontSpec(name, "file", p)
            self.font_cb.config(values=list(self.fonts) + ["글꼴 파일 선택…"])
            self.font_var.set(name)
        else:
            self.font_var.set(default_spec().label)

    def _bind_keys(self):
        self.bind_all("<F1>", lambda e: (self.show_manual(), "break")[1])
        self.bind_all("<Control-o>", lambda e: self.open_dialog())
        self.bind_all("<Control-s>", lambda e: self.save())
        self.bind_all("<Control-z>", self._key_undo)
        self.tree.bind("<Delete>", lambda e: self.delete_selected())
        self.bind("<Prior>", lambda e: self.goto(self.cur - 1))
        self.bind("<Next>", lambda e: self.goto(self.cur + 1))
        c = self.canvas
        c.bind("<Delete>", lambda e: self.delete_obj())
        c.bind("<Escape>", lambda e: self.select_obj(None))
        c.bind("<Control-c>", lambda e: self.copy_obj())
        self.bind_all("<Control-v>", self._key_paste)      # 캡처 후 돌아왔을 때 초점이 어디 있든
        self.bind_all("<Control-V>", self._key_paste)
        c.bind("<Control-d>", lambda e: self.duplicate_obj())
        for key, dx, dy in (("Left", -1, 0), ("Right", 1, 0), ("Up", 0, -1), ("Down", 0, 1)):
            c.bind("<%s>" % key, lambda e, dx=dx, dy=dy: self.nudge(dx, dy, 1))
            c.bind("<Shift-%s>" % key, lambda e, dx=dx, dy=dy: self.nudge(dx, dy, 10))
        # 도구 단축키 V H T M S: 메인 창 어디서나 (글 입력 칸·페이지 위 입력 중에는 무시).
        # 글자가 아니라 키 번호(keycode)로 본다. 한글 입력 상태에서는 글 입력 칸이 아닌 곳에 초점이 있는 동안
        # ImeGuard 가 IME 문맥을 떼어 두므로 키가 조합되지 않고 그대로 들어온다
        self.bind("<KeyPress>", self._tool_key, add="+")

    def _tool_key(self, e):
        if self._ed is not None or (e.state & 0x4) or (e.state & 0x20000):
            return None                     # 텍스트 입력 중 / Ctrl·Alt 조합은 건드리지 않음
        if sys.platform.startswith("win"):
            t = TOOL_KEYCODES.get(e.keycode)
        else:
            t = TOOL_KEYS.get((e.keysym or "").lower())
        if t is None:
            return None
        w = e.widget
        if isinstance(w, (tk.Entry, tk.Text, tk.Spinbox, tk.Listbox, ttk.Entry, ttk.Spinbox, ttk.Combobox)):
            return None                     # 글 입력 칸에서는 글자 그대로
        try:
            if isinstance(w, tk.Misc) and w.winfo_toplevel() is not self:
                return None                 # 대화상자·메뉴 창
        except tk.TclError:
            return None
        self.tool.set(t)
        self.on_tool_change()
        return "break"

    def _key_paste(self, e):
        try:
            w = self.focus_get()
        except (KeyError, tk.TclError):
            return
        if isinstance(w, (tk.Text, tk.Entry, ttk.Entry, ttk.Spinbox, ttk.Combobox)):
            return                      # 입력창 안에서는 글자 붙여넣기
        if isinstance(w, tk.Toplevel) or (w is not None and w.winfo_toplevel() is not self):
            return                      # 다른 창(병합·분할 대화상자 등)
        self.paste_obj()
        return "break"

    def _key_undo(self, e):
        w = self.focus_get()
        if isinstance(w, (tk.Text, tk.Entry, ttk.Entry, ttk.Spinbox, ttk.Combobox, tk.Listbox)):
            return                      # 입력창 안에서는 그 입력창의 동작에 맡긴다
        self.undo()

    def set_status(self, msg):
        """안내 메시지 (상태 바 파일 정보 뒤, 5초 뒤 지워짐)"""
        self.status.config(text=msg)
        if self._status_job is not None:
            try:
                self.after_cancel(self._status_job)
            except (tk.TclError, ValueError):
                pass
        self._status_job = self.after(5000, self._clear_status) if msg else None

    def _clear_status(self):
        self._status_job = None
        self.status.config(text="")

    def _update_file_info(self):
        """상태 바 왼쪽 고정 정보: 파일명 · N페이지"""
        if self.doc is None:
            txt = "PDF를 열어주세요 (Ctrl+O)"
        else:
            name = os.path.basename(self.path) if self.path else "새 문서"
            txt = "%s · %d페이지" % (name, len(self.doc))
        if self.file_info.cget("text") != txt:
            self.file_info.config(text=txt)

    def update_title(self):
        name = os.path.basename(self.path) if self.path else "(제목 없음)"
        self.title("%s%s - %s" % ("*" if self.modified else "", name, APP_TITLE))
        self._update_file_info()
        self._sync_enabled()
        st = (name, self.modified, self.doc is not None)
        if getattr(self, "_chip_state", None) != st:     # 상단 바 파일 칩 (바뀐 경우에만 다시 배치)
            self._chip_state = st
            self.chip.set(name, self.modified)
            self._layout_topbar()

    # ---------------------------------------------------------- 좌표 변환
    def v2c(self, x, y):
        return self.off[0] + x * self.zoom, self.off[1] + y * self.zoom

    def c2v(self, cx, cy):
        return fitz.Point((cx - self.off[0]) / self.zoom, (cy - self.off[1]) / self.zoom)

    def c2v_clamped(self, cx, cy):
        p = self.c2v(cx, cy)
        return fitz.Point(min(max(p.x, 0), self.geo.vw), min(max(p.y, 0), self.geo.vh))

    def p2c(self, pt):
        v = fitz.Point(pt) * self.geo.rotm
        return self.v2c(v.x, v.y)

    def obj_rect_v(self, o):
        return rect_p2v(bbox_p(o, self.geo), self.geo)

    # ---------------------------------------------------------- 파일
    def confirm_discard(self):
        self.finish_inline_edit()
        if self.doc is not None and self.modified:
            r = messagebox.askyesnocancel(APP_TITLE, "저장하지 않은 변경 사항이 있습니다. 저장할까요?")
            if r is None:
                return False
            if r:
                return self.save()
        return True

    def open_pdf_bytes(self, data, name):
        try:
            d = fitz.open(stream=data, filetype="pdf")
        except Exception as e:
            messagebox.showerror(APP_TITLE, "파일을 열 수 없습니다:\n%s" % e)
            return None
        if d.needs_pass:
            for _ in range(3):
                pw = ui.ask_string(self, APP_TITLE, "%s\n비밀번호를 입력하세요" % name, show="*",
                                   heading="암호로 보호된 PDF")
                if pw is None:
                    return None
                if d.authenticate(pw):
                    break
            else:
                messagebox.showerror(APP_TITLE, "비밀번호가 맞지 않습니다.")
                return None
        return d

    def open_pdf_file(self, path):
        """스트림으로 열어 원본 파일 잠금을 피한다"""
        try:
            with open(path, "rb") as f:
                data = f.read()
        except Exception as e:
            messagebox.showerror(APP_TITLE, "파일을 열 수 없습니다:\n%s" % e)
            return None
        return self.open_pdf_bytes(data, os.path.basename(path))

    def open_dialog(self):
        if not self.confirm_discard():
            return
        p = filedialog.askopenfilename(
            parent=self, title="PDF 또는 작업 파일 열기",
            filetypes=[("PDF / 작업 파일", "*.pdf *.pdfedit"), ("PDF", "*.pdf"),
                       ("작업 파일", "*.pdfedit")])
        if p:
            self.open_path(p, checked=True)

    def open_path(self, path, checked=False):
        if not checked and not self.confirm_discard():
            return
        if path.lower().endswith(PROJ_EXT):
            self.open_project(path)
            return
        d = self.open_pdf_file(path)
        if d is not None:
            self.set_doc(d, path, "pdf", [[] for _ in range(len(d))])

    def open_project(self, path):
        try:
            with zipfile.ZipFile(path) as z:
                base = z.read("base.pdf")
                lay = json.loads(z.read("layers.json").decode("utf-8"))
                for n in z.namelist():                  # 이미지 레이어의 그림
                    if n.startswith("images/") and n.endswith(".png"):
                        IMAGE_STORE[n[7:-4]] = z.read(n)
        except Exception as e:
            messagebox.showerror(APP_TITLE, "작업 파일을 열 수 없습니다:\n%s" % e)
            return
        d = self.open_pdf_bytes(base, os.path.basename(path))
        if d is None:
            return
        layers = [[Obj.from_dict(x) for x in pg] for pg in lay.get("pages", [])]
        self.set_doc(d, path, "proj", layers)

    def new_doc(self):
        if not self.confirm_discard():
            return
        d = fitz.open()
        d.new_page(width=595, height=842)
        self.set_doc(d, None, None, [[]])
        self.modified = True
        self.update_title()

    def set_doc(self, d, path, kind, layers):
        self.doc, self.path, self.file_kind = d, path, kind
        self.layers = layers
        self.ensure_layers()
        self.sel_id = None
        self.modified = False
        self.undo_stack.clear()
        self.cur = 0
        self.refresh_thumbs(select=[0])
        self.after(50, self.fit_width)
        self.update_title()
        n_obj = sum(len(p) for p in self.layers)
        # 파일 이름·페이지 수는 왼쪽 고정 표시에 있으므로 안내에는 열었다는 사실과 레이어 수만
        self.set_status("문서를 열었습니다%s" % (" · 레이어 개체 %d개" % n_obj if n_obj else ""))

    def ensure_layers(self):
        n = len(self.doc)
        while len(self.layers) < n:
            self.layers.append([])
        del self.layers[n:]

    # ---- 합치기 / 저장
    def has_file_fonts(self, layers=None):
        return any(o.kind == "text" and spec_for(o).kind == "file"
                   for pg in (layers if layers is not None else self.layers) for o in pg)

    def build_flat_doc(self):
        """편집 중인 문서 + 레이어 개체를 합친 새 PDF (원본은 그대로)"""
        out = fitz.open("pdf", self.doc.tobytes())
        for i, objs in enumerate(self.layers):
            apply_objects(out[i], objs)
        return out

    def write_pdf(self, path):
        out = self.build_flat_doc()
        try:
            save_doc(out, path, subset=self.has_file_fonts(), inplace=True)
        finally:
            out.close()

    def write_project(self, path):
        data = self.doc.tobytes(garbage=3, deflate=True)
        lay = {"version": 2, "pages": [[o.to_dict() for o in pg] for pg in self.layers]}
        tmp = path + ".tmp"
        try:
            with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
                z.writestr("base.pdf", data)
                z.writestr("layers.json", json.dumps(lay, ensure_ascii=False))
                for key in sorted({o.img for pg in self.layers for o in pg if o.kind == "image"}):
                    if key in IMAGE_STORE:
                        z.writestr("images/%s.png" % key, IMAGE_STORE[key], zipfile.ZIP_STORED)
            os.replace(tmp, path)
        except PermissionError:
            _silent_remove(tmp)
            raise PermissionError("'%s' 파일이 다른 프로그램에서 열려 있어 저장할 수 없습니다." % os.path.basename(path))
        except Exception:
            _silent_remove(tmp)
            raise

    def n_objects(self):
        return sum(len(p) for p in self.layers)

    def save(self):
        self.finish_inline_edit()
        if self.doc is None:
            return False
        if not self.path:
            return self.save_as_pdf()
        try:
            if self.file_kind == "proj":
                self.write_project(self.path)
                msg = "작업 파일 저장 완료: %s  (레이어 유지)" % self.path
            else:
                self.write_pdf(self.path)
                msg = "PDF 저장 완료: %s" % self.path
                if self.n_objects():
                    msg += "  (개체는 PDF에 합쳐짐 · 나중에 수정하려면 '작업파일 저장')"
        except Exception as e:
            messagebox.showerror(APP_TITLE, "저장 실패:\n%s" % e)
            return False
        self.modified = False
        self.update_title()
        self.set_status(msg)
        return True

    def save_as_pdf(self):
        self.finish_inline_edit()
        if self.doc is None:
            return False
        base = os.path.splitext(os.path.basename(self.path))[0] if self.path else "새문서"
        init = base + ("_편집.pdf" if self.path and self.file_kind == "pdf" else ".pdf")
        p = filedialog.asksaveasfilename(parent=self, defaultextension=".pdf", initialfile=init,
                                         filetypes=[("PDF", "*.pdf")])
        if not p:
            return False
        try:
            self.write_pdf(p)
        except Exception as e:
            messagebox.showerror(APP_TITLE, "저장 실패:\n%s" % e)
            return False
        if self.file_kind == "proj":          # 작업 파일 편집 중이면 '내보내기'로만 동작
            self.set_status("PDF 내보내기 완료: %s  (작업 파일은 그대로)" % p)
            return True
        self.path, self.file_kind = p, "pdf"
        self.modified = False
        self.update_title()
        self.set_status("PDF 저장 완료: %s" % p + ("  (개체는 PDF에 합쳐짐)" if self.n_objects() else ""))
        return True

    def save_project_as(self):
        self.finish_inline_edit()
        if self.doc is None:
            return False
        base = os.path.splitext(os.path.basename(self.path))[0] if self.path else "작업"
        p = filedialog.asksaveasfilename(parent=self, defaultextension=PROJ_EXT, initialfile=base + PROJ_EXT,
                                         filetypes=[("PDF 편집 작업 파일", "*" + PROJ_EXT)])
        if not p:
            return False
        try:
            self.write_project(p)
        except Exception as e:
            messagebox.showerror(APP_TITLE, "저장 실패:\n%s" % e)
            return False
        self.path, self.file_kind = p, "proj"
        self.modified = False
        self.update_title()
        self.set_status("작업 파일 저장 완료: %s  (레이어 유지)" % p)
        return True

    def on_close(self):
        if self.confirm_discard():
            self.destroy()

    # ---------------------------------------------------------- 실행 취소
    def snapshot(self, with_doc=False):
        return {"doc": self.doc.tobytes() if with_doc else None,
                "layers": [[o.to_dict() for o in pg] for pg in self.layers],
                "cur": self.cur, "sel": self.sel_id}

    def push_undo(self, structural=False):
        """페이지 구조를 바꾸는 작업 직전에 호출 (문서 사본 포함)"""
        self.undo_stack.append(self.snapshot(with_doc=structural))
        self._trim_undo()
        self.modified = True
        self.update_title()

    def _trim_undo(self):
        while len(self.undo_stack) > UNDO_LIMIT:
            self.undo_stack.pop(0)

    def commit(self, pre, msg=None):
        """레이어 개체 변경 작업 확정: pre = 변경 전 snapshot(with_doc=False)"""
        self.undo_stack.append(pre)
        self._trim_undo()
        self.modified = True
        self.update_title()
        self.after_obj_change(msg)

    def after_obj_change(self, msg=None):
        self.update_thumb(self.cur)
        self.draw_overlays()
        self.refresh_layer_list()
        if msg:
            self.set_status(msg)

    def undo(self, quiet=False):
        if self._ed is not None:            # 입력 중이면 입력만 취소
            self.finish_inline_edit(cancel=True)
            return
        if not self.undo_stack or self.doc is None:
            return
        s = self.undo_stack.pop()
        if s["doc"] is not None:
            self.doc = fitz.open("pdf", s["doc"])
        self.layers = [[Obj.from_dict(d) for d in pg] for pg in s["layers"]]
        self.ensure_layers()
        self.cur = min(s["cur"], len(self.doc) - 1)
        self.sel_id = s["sel"]
        self.modified = True
        self.update_title()
        if s["doc"] is not None:
            self.refresh_thumbs(select=[self.cur])
        else:
            self.update_thumb(self.cur)
            self.render()
            self.refresh_layer_list()
        if not quiet:
            self.set_status("실행 취소됨 (남은 취소 가능 횟수: %d)" % len(self.undo_stack))

    # ---------------------------------------------------------- 썸네일
    def refresh_thumbs(self, select=None):
        self._thumb_job += 1
        job = self._thumb_job
        self.tree.delete(*self.tree.get_children())
        self.thumb_imgs = {}
        if self.doc is None:
            self.page_badge.set("0")
            self.page_total.config(text="/ –")
            self.render()
            self.refresh_layer_list()
            return
        n = len(self.doc)
        self.page_badge.set(str(n))
        for i in range(n):
            self.tree.insert("", "end", iid=str(i), text="%d" % (i + 1))
        if select:
            select = [i for i in select if 0 <= i < n] or [0]
            self._syncing = True
            self.tree.selection_set([str(i) for i in select])
            self.tree.focus(str(select[-1]))
            self.tree.see(str(select[-1]))
            self._syncing = False
            self.cur = select[-1]
        self.page_total.config(text="/ %d" % n)
        self._update_file_info()                # 상태 바 'N페이지'도 (페이지 추가·삭제 뒤)
        self.render()
        self.refresh_layer_list()
        self.after(10, lambda: self._fill_thumbs(0, job))

    def _fill_thumbs(self, start, job):
        if job != self._thumb_job or self.doc is None:
            return
        n = len(self.doc)
        for i in range(start, min(start + 4, n)):
            self.thumb_imgs[i] = self.make_thumb(i)
            if self.tree.exists(str(i)):
                self.tree.item(str(i), image=self.thumb_imgs[i])
        if start + 4 < n:
            self.after(5, lambda: self._fill_thumbs(start + 4, job))

    def make_thumb(self, i):
        objs = self.layers[i] if i < len(self.layers) else []
        tmp = None
        page = self.doc[i]
        if any(o.visible for o in objs):
            tmp = fitz.open()
            tmp.insert_pdf(self.doc, from_page=i, to_page=i)
            page = tmp[0]
            try:
                apply_objects(page, objs)
            except Exception:
                pass
        r = page.rect
        tw, th = self.thumb_box
        s = min(tw * self.ui / r.width, th * self.ui / r.height)     # 화면 배율만큼 선명하게
        pix = page.get_pixmap(matrix=fitz.Matrix(s, s), alpha=False)
        img = tk.PhotoImage(data=pix.tobytes("ppm"))
        if tmp is not None:
            tmp.close()
        return img

    def _thumb_size(self, iid):
        """썸네일을 그리기 전 자리 크기 (그린 뒤 목록이 출렁이지 않게)"""
        try:
            r = self.doc[int(iid)].rect
            tw, th = self.thumb_box
            s = min(tw * self.ui / r.width, th * self.ui / r.height)
            return int(math.ceil(r.width * s)), int(math.ceil(r.height * s))
        except Exception:
            return None

    def update_thumb(self, i):
        if self.doc is None or not self.tree.exists(str(i)):
            return
        self.thumb_imgs[i] = self.make_thumb(i)
        self.tree.item(str(i), image=self.thumb_imgs[i])

    def selected_pages(self):
        return sorted(int(i) for i in self.tree.selection())

    def on_tree_select(self, _e=None):
        if self._syncing or self.doc is None:
            return
        sel = self.tree.selection()
        if not sel:
            return
        f = self.tree.focus()
        idx = int(f) if f in sel else int(sel[-1])
        if idx != self.cur:
            self.show_page(idx, sync=False)

    # ---------------------------------------------------------- 뷰어
    def goto(self, i):
        if self.doc is None or not 0 <= i < len(self.doc):
            return
        self.show_page(i, sync=True)

    def on_page_entry(self, _e=None):
        try:
            self.goto(int(self.page_entry.get()) - 1)
        except ValueError:
            pass

    def show_page(self, i, sync=True):
        self.finish_inline_edit()
        self.cur = i
        self.sel_id = None
        if sync:
            self._syncing = True
            self.tree.selection_set(str(i))
            self.tree.focus(str(i))
            self.tree.see(str(i))
            self._syncing = False
        self.render()
        self.refresh_layer_list()
        self.canvas.yview_moveto(0)

    def render(self):
        self.finish_inline_edit()
        self.canvas.delete("all")
        self.page_img = None
        if self.doc is None:
            self._refresh_props()
            self.zoom_lbl.config(text="100%")
            self._sync_enabled()
            self._draw_empty()
            return
        self.ensure_layers()
        self._sync_enabled()
        self.page_entry.delete(0, "end")
        self.page_entry.insert(0, str(self.cur + 1))
        page = self.doc[self.cur]
        self.geo = PageGeo(page)
        z = self.zoom
        pix = page.get_pixmap(matrix=fitz.Matrix(z, z), alpha=False)
        self.page_img = tk.PhotoImage(data=pix.tobytes("ppm"))
        self.img_w, self.img_h = pix.width, pix.height
        for k, col in enumerate(ui.SHADOW):     # 그림자 3겹, 바깥 -> 안 (명세 4.4)
            self.canvas.create_rectangle(0, 0, 1, 1, tags=("shadow", "shadow%d" % k), outline="", fill=col)
        self.img_item = self.canvas.create_image(0, 0, anchor="nw", image=self.page_img, tags="page")
        self.place_page()
        self.zoom_lbl.config(text="%d%%" % round(z * 100))

    def place_page(self):
        if self.doc is None or self.page_img is None:
            return
        cw = self.canvas.winfo_width()
        pad = ui.px(PAD)
        ox = max(pad, (cw - self.img_w) // 2)
        oy = pad
        self.off = (ox, oy)
        self.canvas.coords(self.img_item, ox, oy)
        w, h = self.img_w, self.img_h
        for k, (a, b, c, d) in enumerate(SHADOW_OFF):
            s = self.ui
            self.canvas.coords("shadow%d" % k, ox + a * s, oy + b * s, ox + w + c * s, oy + h + d * s)
        self.canvas.config(scrollregion=(0, 0, ox + w + pad, oy + h + pad))
        self.draw_overlays()

    # ---- 레이어 개체 그리기
    def overlay_image(self, o):
        key = (round(self.zoom, 4), self.geo.rot, o.sig())
        if o._img_key == key:
            return o._img
        res = None
        try:
            res = render_obj_png(o, self.geo, self.zoom)
        except Exception as e:
            self.set_status("개체 표시 실패: %s" % e)
        o._img = (tk.PhotoImage(data=res[0]), res[1], res[2]) if res else None
        o._img_key = key
        return o._img

    def draw_overlays(self):
        if self.doc is None or self.page_img is None:
            return
        self.canvas.delete("ov")
        ox, oy = self.off
        ed = self._ed
        editing = ed["obj"] if ed is not None else None
        if ed is not None and ed["page"] == self.cur:     # 창 크기가 바뀌어 페이지가 움직이면 입력창도
            cx, cy = self.v2c(ed["pv"].x, ed["pv"].y)
            ipx, ipy = ed.get("pad", (0, 0))
            self.canvas.coords(ed["win"], cx - 1 - ipx, cy - 1 - ipy)
        for o in self.layers[self.cur]:
            if not o.visible or o is editing:     # 그 자리에서 고치는 중인 글은 입력창만 보인다
                continue
            img = self.overlay_image(o)
            if img:
                self.canvas.create_image(ox + img[1], oy + img[2], anchor="nw", image=img[0],
                                         tags=("ov", "o%d" % o.id))
        self.draw_selection()

    def sel_obj(self):
        if self.sel_id is None or self.doc is None:
            return None
        for o in self.layers[self.cur]:
            if o.id == self.sel_id:
                return o
        return None

    def handles(self, o):
        if o.kind in LINE_KINDS:
            a, b = self.p2c(o.p0), self.p2c(o.p1)
            return [("p0", a[0], a[1]), ("p1", b[0], b[1])]
        x0, y0, x1, y1 = self.sel_frame(o)
        xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
        lim = 6 * HANDLE_R * self.ui             # 작은 개체: 가운데 핸들을 빼서 핸들끼리 겹치지 않게
        hs = [("nw", x0, y0), ("n", xm, y0), ("ne", x1, y0), ("e", x1, ym),
              ("se", x1, y1), ("s", xm, y1), ("sw", x0, y1), ("w", x0, ym)]
        drop = set()
        if x1 - x0 < lim:
            drop |= {"n", "s"}
        if y1 - y0 < lim:
            drop |= {"e", "w"}
        return [h for h in hs if h[0] not in drop]

    def sel_frame(self, o):
        """선택 틀: 개체 경계보다 4px 바깥 (명세 4.5)"""
        r = self.obj_rect_v(o)
        x0, y0 = self.v2c(r.x0, r.y0)
        x1, y1 = self.v2c(r.x1, r.y1)
        g = SEL_GAP * self.ui
        return x0 - g, y0 - g, x1 + g, y1 + g

    def draw_selection(self):
        self.canvas.delete("sel")
        o = self.sel_obj()
        self._refresh_props()                   # 속성 카드 섹션도 선택에 맞춘다
        self._sync_enabled()
        if o is None or not o.visible or (self._ed is not None and self._ed["obj"] is o):
            return
        hs = self.handles(o)
        c = self.canvas
        if o.kind not in LINE_KINDS:            # 선 종류는 끝점 핸들 2개만 (점선 없음)
            c.create_rectangle(*self.sel_frame(o), outline=ui.ACCENT, dash=(4, 3), tags="sel")
        hr = HANDLE_R * self.ui
        for _n, x, y in hs:                     # 8x8 흰 핸들 + 강조색 테두리 2
            c.create_rectangle(x - hr, y - hr, x + hr, y + hr, fill="#FFFFFF", outline=ui.ACCENT,
                               width=2, tags="sel")

    def handle_at(self, cx, cy):
        o = self.sel_obj()
        if o is None or not o.visible:
            return None
        tol = (HANDLE_R + 4) * self.ui
        for name, x, y in reversed(self.handles(o)):
            if abs(cx - x) <= tol and abs(cy - y) <= tol:
                return name
        return None

    def _grab_offset(self, o, h, cx, cy):
        """핸들을 잡은 점과 실제 개체 경계의 차이 (틀이 4px 바깥이라 잡는 순간 튀지 않게)"""
        if o.kind in LINE_KINDS:
            ex, ey = self.p2c(o.p0 if h == "p0" else o.p1)
            return cx - ex, cy - ey
        r = self.obj_rect_v(o)
        x0, y0 = self.v2c(r.x0, r.y0)
        x1, y1 = self.v2c(r.x1, r.y1)
        dx, dy = HANDLE_DIR[h]
        return (cx - (x0 if dx < 0 else x1)) if dx else 0, (cy - (y0 if dy < 0 else y1)) if dy else 0

    def hit_test(self, cx, cy):
        pt = self.c2v(cx, cy) * self.geo.derotm
        tol = 5.0 / self.zoom
        for o in reversed(self.layers[self.cur]):
            if o.visible and obj_hit(o, pt, tol, self.geo):
                return o
        return None

    def set_zoom(self, z):
        self._fit_mode = False
        self.zoom = max(0.1, min(8.0, z))
        self.render()

    def fit_width(self):
        if self.doc is None:
            return
        try:
            self.update_idletasks()             # 열 폭을 막 바꿨으면(좁은 창 전환) 캔버스 폭이 반영된 뒤에 잰다
        except tk.TclError:
            return
        cw = max(self.canvas.winfo_width(), 300)
        self.set_zoom((cw - 2 * ui.px(PAD) - ui.px(12)) / self.doc[self.cur].rect.width)
        self._fit_mode = True

    def on_wheel(self, e, direction=None):
        d = direction if direction is not None else (1 if e.delta > 0 else -1)
        if e.state & 0x4:                                # Ctrl + 휠 = 확대/축소
            self.set_zoom(self.zoom * (1.1 if d > 0 else 1 / 1.1))
        elif e.state & 0x1:                              # Shift + 휠 = 좌우
            self.canvas.xview_scroll(-d * 3, "units")
        else:
            self.canvas.yview_scroll(-d * 3, "units")

    def active_tool(self):
        """실제로 쓸 도구. '도형 그리기'면 그 아래에서 고른 도형 종류"""
        t = self.tool.get()
        return self.shape_var.get() if t == "shape" else t

    def on_shape_pick(self):
        self.tool.set("shape")
        self.on_tool_change()

    def on_tool_change(self):
        self.finish_inline_edit()
        t = self.active_tool()
        if t != "select":
            self.select_obj(None)        # 새 개체를 만들 때 이전 선택 개체가 바뀌지 않도록
        self.canvas.config(cursor={"select": "arrow", "hand": "fleur", "text": "xterm"}.get(t, "crosshair"))
        hints = {"select": "개체를 클릭해 선택 · 드래그로 이동 · 네모 핸들로 크기 조절 · 텍스트는 더블클릭으로 수정",
                 "hand": "드래그하여 화면 이동",
                 "text": "글을 넣을 자리를 클릭하고 바로 입력 (Enter=줄바꿈, Ctrl+Enter·바깥 클릭=확정, Esc=취소)",
                 "highlight": "형광펜: 드래그 (글자 위면 글자에 맞춰짐)"}
        self.set_status(hints.get(t) or "도형 그리기 - %s: 드래그하여 그리기" % KIND_LABEL[t])
        self._refresh_props()            # 속성 카드: 선택 개체가 없으면 지금 도구의 섹션

    def on_motion(self, e):
        if self.doc is None or self.page_img is None:
            return
        cx, cy = self.canvas.canvasx(e.x), self.canvas.canvasy(e.y)
        p = self.c2v(cx, cy)
        self.coord_lbl.config(text="x=%.0f  y=%.0f  (pt)" % (p.x, p.y))
        if self.tool.get() == "select" and self._drag is None:
            cur = "arrow"
            if self.handle_at(cx, cy):
                cur = "sizing"
            elif self.hit_test(cx, cy):
                cur = "fleur"
            self.canvas.config(cursor=cur)

    # ---------------------------------------------------------- 마우스 편집
    def on_press(self, e):
        if self.doc is None:
            return
        if self._ed is not None:          # 입력 중에 바깥을 클릭 -> 입력 확정만 하고 끝
            self.finish_inline_edit()
            self._drag = None
            self.canvas.focus_set()
            return
        self.canvas.focus_set()
        cx, cy = self.canvas.canvasx(e.x), self.canvas.canvasy(e.y)
        self._drag = {"start": (cx, cy), "last": (cx, cy), "mode": None}
        t = self.tool.get()
        if t == "hand":
            self.canvas.scan_mark(e.x, e.y)
            self._drag["mode"] = "pan"
            return
        if t != "select":
            self._drag["mode"] = "create"
            return
        o = self.sel_obj()
        h = self.handle_at(cx, cy) if o else None
        if o and h:
            self._drag.update(mode="resize", handle=h, obj=o, pre=self.snapshot(False),
                              rv0=self.obj_rect_v(o) if o.kind not in LINE_KINDS else None,
                              grab=self._grab_offset(o, h, cx, cy))
            return
        hit = self.hit_test(cx, cy)
        if hit:
            self.select_obj(hit)
            self._drag.update(mode="move", obj=hit, pre=self.snapshot(False))
        else:
            self.select_obj(None)
            self._drag = None

    def on_drag(self, e):
        d = self._drag
        if self.doc is None or d is None:
            return
        cx, cy = self.canvas.canvasx(e.x), self.canvas.canvasy(e.y)
        m = d["mode"]
        if m == "pan":
            self.canvas.scan_dragto(e.x, e.y, gain=1)
            return
        if m == "move":
            ddx, ddy = cx - d["last"][0], cy - d["last"][1]
            o = d["obj"]
            self.canvas.move("o%d" % o.id, ddx, ddy)
            self.canvas.move("sel", ddx, ddy)
            d["last"] = (cx, cy)
            return
        if m == "resize":
            self.canvas.delete("tmp")
            o, h = d["obj"], d["handle"]
            cx, cy = cx - d["grab"][0], cy - d["grab"][1]
            pv = self.c2v(cx, cy)
            if o.kind in LINE_KINDS:
                other = self.p2c(o.p1 if h == "p0" else o.p0)
                self.canvas.create_line(other[0], other[1], cx, cy, fill=ui.ACCENT, dash=(4, 3), tags="tmp")
            else:
                r = self.resized_rect_v(d["rv0"], h, pv, keep_ratio=(o.kind == "image"))
                x0, y0 = self.v2c(r.x0, r.y0)
                x1, y1 = self.v2c(r.x1, r.y1)
                self.canvas.create_rectangle(x0, y0, x1, y1, outline=ui.ACCENT, dash=(4, 3), tags="tmp")
            return
        if m == "create":
            t = self.active_tool()
            x0, y0 = d["start"]
            self.canvas.delete("tmp")
            if t == "text":
                return
            if t == "oval":
                self.canvas.create_oval(x0, y0, cx, cy, outline=ui.ACCENT, width=2, tags="tmp")
            elif t == "triangle":
                self.canvas.create_polygon((x0 + cx) / 2, min(y0, cy), max(x0, cx), max(y0, cy),
                                           min(x0, cx), max(y0, cy), outline=ui.ACCENT, fill="",
                                           width=2, tags="tmp")
            elif t in LINE_KINDS:
                self.canvas.create_line(x0, y0, cx, cy, fill=ui.ACCENT, width=2, tags="tmp",
                                        arrow={"arrow": "last", "darrow": "both"}.get(t))
            else:
                self.canvas.create_rectangle(x0, y0, cx, cy, outline=ui.ACCENT, width=2,
                                             dash=(4, 3), tags="tmp")

    def on_release(self, e):
        d = self._drag
        self._drag = None
        if self.doc is None or d is None:
            return
        self.canvas.delete("tmp")
        cx, cy = self.canvas.canvasx(e.x), self.canvas.canvasy(e.y)
        m = d["mode"]
        if m == "pan" or m is None:
            return
        x0, y0 = d["start"]
        moved = abs(cx - x0) > 3 or abs(cy - y0) > 3
        if m == "move":
            o = d["obj"]
            if abs(cx - x0) < 0.5 and abs(cy - y0) < 0.5:
                self.draw_overlays()
                return
            dp = self.delta_v2p((cx - x0) / self.zoom, (cy - y0) / self.zoom)
            o.shift(dp[0], dp[1])
            self.commit(d["pre"], "개체 이동")
            return
        if m == "resize":
            o = d["obj"]
            self.apply_resize(o, d["handle"], d["rv0"], self.c2v(cx - d["grab"][0], cy - d["grab"][1]))
            self.commit(d["pre"], "크기 조절")
            return
        # 생성
        t = self.active_tool()
        p0, p1 = self.c2v_clamped(x0, y0), self.c2v_clamped(cx, cy)
        if t == "text":
            self.create_text(p0, p1)
        elif not moved:
            return
        elif t == "highlight":
            self.create_highlight(p0, p1)
        else:
            self.create_shape(t, p0, p1)

    def on_double(self, e):
        if self.doc is None or self.tool.get() != "select":
            return
        cx, cy = self.canvas.canvasx(e.x), self.canvas.canvasy(e.y)
        o = self.hit_test(cx, cy)
        if o is not None and o.kind == "text":
            self._drag = None
            self.select_obj(o)
            self.edit_text(o)

    def delta_v2p(self, dvx, dvy):
        a = fitz.Point(0, 0) * self.geo.derotm
        b = fitz.Point(dvx, dvy) * self.geo.derotm
        return (b.x - a.x, b.y - a.y)

    def resized_rect_v(self, rv0, h, pv, keep_ratio=False):
        if keep_ratio and len(h) == 2 and rv0.width > 0 and rv0.height > 0:
            # 모서리 핸들: 반대쪽 모서리를 고정하고 가로세로 비율 유지
            ax = rv0.x1 if "w" in h else rv0.x0
            ay = rv0.y1 if "n" in h else rv0.y0
            s = max(abs(pv.x - ax) / rv0.width, abs(pv.y - ay) / rv0.height, 6 / min(rv0.width, rv0.height))
            w, hh = rv0.width * s, rv0.height * s
            x0 = ax - w if "w" in h else ax
            y0 = ay - hh if "n" in h else ay
            return fitz.Rect(x0, y0, x0 + w, y0 + hh)
        x0, y0, x1, y1 = rv0.x0, rv0.y0, rv0.x1, rv0.y1
        if "w" in h:
            x0 = pv.x
        if "e" in h:
            x1 = pv.x
        if "n" in h:
            y0 = pv.y
        if "s" in h:
            y1 = pv.y
        r = fitz.Rect(min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1))
        if r.width < 6:
            r.x1 = r.x0 + 6
        if r.height < 6:
            r.y1 = r.y0 + 6
        return r

    def apply_resize(self, o, h, rv0, pv):
        if o.kind in LINE_KINDS:
            p = fitz.Point(pv) * self.geo.derotm
            if h == "p0":
                o.p0 = (p.x, p.y)
            else:
                o.p1 = (p.x, p.y)
            return
        r = self.resized_rect_v(rv0, h, pv, keep_ratio=(o.kind == "image"))
        if o.kind == "text":
            self.scale_text(o, h, rv0, r)
            return
        newp = rect_v2p(r, self.geo)
        if o.kind == "highlight":
            oldp = rect_v2p(rv0, self.geo)
            sx = newp.width / oldp.width if oldp.width else 1.0
            sy = newp.height / oldp.height if oldp.height else 1.0
            o.rects = [(newp.x0 + (a - oldp.x0) * sx, newp.y0 + (b - oldp.y0) * sy,
                        newp.x0 + (c - oldp.x0) * sx, newp.y0 + (d - oldp.y0) * sy)
                       for a, b, c, d in o.rects]
        else:
            o.rect = tuple(newp)

    def scale_text(self, o, h, rv0, r):
        """텍스트 상자 크기 조절 = 글자 크기 조절. 잡은 핸들 반대편 모서리는 제자리에 둔다"""
        sw = r.width / rv0.width if rv0.width else 1.0
        sh = r.height / rv0.height if rv0.height else 1.0
        s = sw if h in ("e", "w") else sh if h in ("n", "s") else (sw + sh) / 2
        o.size = float(min(300, max(4, round(o.size * s))))
        w = rv0.width * s if not o.auto_w else 10.0        # 줄바꿈 폭이 정해진 글은 폭도 같은 비율로
        rv = fitz.Rect(rv0.x0, rv0.y0, rv0.x0 + w, rv0.y0 + 10)
        o.rect = tuple(rect_v2p(rv, self.geo))
        lay = text_layout(o, self.geo)
        dx = rv0.x1 - lay.x1 if "w" in h else 0.0
        dy = rv0.y1 - lay.y1 if "n" in h else 0.0
        o.rect = tuple(rect_v2p(fitz.Rect(rv.x0 + dx, rv.y0 + dy, rv.x1 + dx, rv.y1 + dy), self.geo))
        self.load_props(o)

    def nudge(self, dx, dy, step):
        o = self.sel_obj()
        if o is None:
            return "break"
        pre = self.snapshot(False)
        dp = self.delta_v2p(dx * step, dy * step)
        o.shift(dp[0], dp[1])
        self.commit(pre, None)
        return "break"

    # ---------------------------------------------------------- 개체 생성
    def current_font_spec(self):
        return self.fonts.get(self.font_var.get()) or default_spec()

    @staticmethod
    def set_obj_font(o, spec):
        o.font_kind, o.font_value, o.font_label = spec.kind, spec.value, spec.label

    def resolve_font(self, spec, text):
        """글꼴이 글자를 지원하지 않으면 한글 글꼴로 대체. 실패 시 None"""
        if spec.supports(text):
            return spec
        fb = korean_fallback()
        if fb is not None and fb.supports(text):
            self.set_status("선택한 글꼴에 없는 글자가 있어 '%s'(으)로 대체했습니다." % fb.label)
            return fb
        messagebox.showwarning(APP_TITLE, "선택한 글꼴이 입력한 글자를 지원하지 않습니다.\n"
                               "다른 글꼴(예: 맑은 고딕)을 선택하세요.")
        return None

    def add_obj(self, o, msg):
        pre = self.snapshot(False)
        self.layers[self.cur].append(o)
        self.sel_id = o.id
        self.commit(pre, msg)
        self.load_props(o)
        self.sync_layer_selection()
        if not self.keep_tool.get():
            self.tool.set("select")
            self.on_tool_change()
            self.set_status(msg + " · 선택 도구로 전환됨 (이동/크기조절/수정 가능)")
        self.canvas.focus_set()

    def cur_size(self):
        try:
            return max(4.0, float(self.size_var.get()))
        except (tk.TclError, ValueError):
            return 14.0

    def cur_weight(self):
        n = self.weight_var.get()
        return WEIGHT_NAMES.index(n) if n in WEIGHT_NAMES else 0

    def create_text(self, p0, p1):
        """텍스트 도구로 클릭(또는 드래그)한 자리에서 바로 입력 시작"""
        rv = fitz.Rect(p0, p1).normalize()
        self.start_inline_edit(None, fitz.Point(rv.x0, rv.y0))

    # ---- 페이지 위 바로 입력 (인라인 편집기)
    def _editor_style(self, o=None):
        """입력창에 쓸 (Tk 글꼴, 글자색, 배경색, 정렬). o가 있으면 그 개체, 없으면 속성 패널 값"""
        if o is not None:
            label = o.font_label if o.font_kind == "file" else (spec_for(o).label or o.font_value)
            size, wt, color, bg, align = o.size, o.weight, o.color, o.bg, o.align
        else:
            label = self.current_font_spec().label
            size, wt, color = self.cur_size(), self.cur_weight(), self.colors["text"]
            bg = None if self.bg_none.get() else self.colors["text_bg"]
            align = {"왼쪽": 0, "가운데": 1, "오른쪽": 2}[self.align_var.get()]
        f = tkfont.Font(self, family=tk_family(label), size=-max(4, int(round(size * self.zoom))),
                        weight="bold" if wt >= 2 else "normal")
        return f, color, bg or "#FFFFFF", ("left", "center", "right")[align]

    def start_inline_edit(self, o, pv):
        """o=None 이면 새 글(pv = 왼쪽 위, 화면 좌표 V), 아니면 기존 텍스트 개체를 그 자리에서 수정"""
        self.finish_inline_edit()
        if self.doc is None:
            return
        if o is not None:
            rv = text_layout(o, self.geo)
            pad = TEXT_PAD + o.size * weight_ratio(o) / 2
            pv = fitz.Point(rv.x0 + pad, rv.y0 + pad)
        else:
            pv = fitz.Point(pv.x + TEXT_PAD, pv.y + TEXT_PAD)
        f, fg, bg, just = self._editor_style(o)
        ipx, ipy = ui.px(4), ui.px(2)               # 입력창 안쪽 여백 (글자가 테두리에 붙지 않게)
        t = tk.Text(self.canvas, wrap="none", undo=True, bd=0, padx=ipx, pady=ipy, relief="flat",
                    font=f, fg=fg, bg=bg, insertbackground=fg, insertwidth=2,
                    highlightthickness=1, highlightcolor=ui.ACCENT, highlightbackground=ui.ACCENT,
                    width=1, height=1)
        t.tag_configure("al", justify=just)
        if o is not None:
            t.insert("1.0", o.text)
            t.edit_reset()
            self.canvas.itemconfig("o%d" % o.id, state="hidden")
            self.canvas.delete("sel")
        cx, cy = self.v2c(pv.x, pv.y)
        # 여백만큼 왼쪽 위로 옮겨 놓아 확정 뒤 글자 위치가 그대로이게
        win = self.canvas.create_window(cx - 1 - ipx, cy - 1 - ipy, anchor="nw", window=t, tags="editor")
        self._ed = {"w": t, "win": win, "font": f, "obj": o, "page": self.cur, "pv": pv, "pad": (ipx, ipy)}
        t.bind("<Control-Return>", lambda e: (self.finish_inline_edit(), "break")[1])
        t.bind("<Escape>", lambda e: (self.finish_inline_edit(cancel=True), "break")[1])
        t.bind("<KeyRelease>", lambda e: self._inline_fit())
        t.bind("<<Paste>>", lambda e: self.after_idle(self._inline_fit))
        t.bind("<FocusOut>", lambda e, w=t: self.after(80, lambda: self._inline_focus_out(w)))
        self._inline_fit()
        t.mark_set("insert", "end-1c")
        t.focus_set()
        self.set_status("입력 중 - Enter=줄바꿈 · Ctrl+Enter 또는 바깥 클릭=확정 · Esc=취소")

    def _inline_fit(self):
        """입력한 글에 맞춰 입력창 크기를 늘리고 줄인다"""
        ed = self._ed
        if ed is None:
            return
        t, f = ed["w"], ed["font"]
        t.tag_add("al", "1.0", "end")
        lines = t.get("1.0", "end-1c").split("\n")
        ipx, ipy = ed.get("pad", (0, 0))
        w = max(f.measure(l) for l in lines) + f.measure("M") + 4 + 2 * ipx
        h = len(lines) * f.metrics("linespace") + 4 + 2 * ipy
        self.canvas.itemconfig(ed["win"], width=max(w, 20), height=h)

    def _inline_restyle(self):
        """입력 중에 속성 패널(글꼴·크기·굵기·색·정렬)을 바꾸면 입력창에도 반영"""
        ed = self._ed
        if ed is None:
            return
        f, fg, bg, just = self._editor_style(None)
        ed["font"] = f
        ed["w"].config(font=f, fg=fg, bg=bg, insertbackground=fg)
        ed["w"].tag_configure("al", justify=just)
        self._inline_fit()

    def _inline_focus_out(self, w):
        ed = self._ed
        if ed is None or ed["w"] is not w:
            return
        try:
            fw = self.focus_get()
        except (KeyError, tk.TclError):
            fw = None
        if fw is None or fw is w:          # 다른 프로그램으로 잠시 전환 -> 계속 입력
            return
        try:
            prop = getattr(fw, "jp_prop", False) or getattr(fw.winfo_toplevel(), "jp_prop", False)
        except (KeyError, tk.TclError):
            prop = False
        if prop or (isinstance(fw, (ttk.Combobox, ttk.Spinbox, tk.Spinbox, ttk.Entry))
                    and fw is not self.page_entry):
            return                           # 입력 중 속성 카드 조작(크기 칸·글꼴 목록 등) -> 계속 입력
        self.finish_inline_edit()

    def finish_inline_edit(self, cancel=False):
        """입력 확정(또는 취소). 새 글이면 레이어 개체를 만들고, 기존 글이면 내용을 바꾼다"""
        ed = self._ed
        if ed is None:
            return
        self._ed = None
        text = ed["w"].get("1.0", "end-1c")
        try:
            self.canvas.delete(ed["win"])
            ed["w"].destroy()
        except tk.TclError:
            pass
        self.after_idle(self.ime.sync)          # 입력창이 없어졌으니 IME 문맥도 초점에 맞춘다
        o = ed["obj"]
        if self.doc is None or ed["page"] != self.cur or self.page_img is None:
            return
        if cancel:
            self.draw_overlays()
            self.set_status("입력 취소됨")
            return
        if o is None:
            if text.strip():
                self.make_text_obj(text, ed["pv"])
            else:
                self.draw_overlays()
                self.set_status("빈 글은 추가하지 않았습니다")
            return
        if text == o.text:
            self.draw_overlays()
            return
        if not text.strip():
            pre = self.snapshot(False)
            self.layers[self.cur] = [x for x in self.layers[self.cur] if x.id != o.id]
            self.sel_id = None
            self.commit(pre, "내용을 모두 지워 텍스트 개체를 삭제했습니다 (Ctrl+Z로 복구)")
            return
        spec = self.resolve_font(spec_for(o), text)
        if spec is None:
            self.draw_overlays()
            return
        pre = self.snapshot(False)
        self.set_obj_font(o, spec)
        o.text = text
        self.commit(pre, "텍스트 수정됨")

    def make_text_obj(self, text, pv):
        spec = self.resolve_font(self.current_font_spec(), text)
        if spec is None:
            self.draw_overlays()
            return
        rv = fitz.Rect(pv.x - TEXT_PAD, pv.y - TEXT_PAD, pv.x + 20, pv.y + 20)
        o = Obj("text", rect=tuple(rect_v2p(rv, self.geo)), text=text, size=self.cur_size(),
                align={"왼쪽": 0, "가운데": 1, "오른쪽": 2}[self.align_var.get()], weight=self.cur_weight(),
                color=self.colors["text"], bg=None if self.bg_none.get() else self.colors["text_bg"],
                auto_w=True)
        self.set_obj_font(o, spec)
        pad = o.size * weight_ratio(o) / 2                # 굵은 글은 글자 자리가 입력창과 같도록
        rv = fitz.Rect(rv.x0 - pad, rv.y0 - pad, rv.x1, rv.y1)
        o.rect = tuple(rect_v2p(rv, self.geo))
        lay = text_layout(o, self.geo)                 # 페이지 오른쪽 밖으로 나가면 당겨 넣기
        if lay.x1 > self.geo.vw - 2:
            nx0 = max(2.0, rv.x0 - (lay.x1 - (self.geo.vw - 2)))
            rv = fitz.Rect(nx0, rv.y0, nx0 + rv.width, rv.y1)
            o.rect = tuple(rect_v2p(rv, self.geo))
        self.add_obj(o, "텍스트 추가됨")

    def create_highlight(self, p0, p1):
        page = self.doc[self.cur]
        urect = rect_v2p(fitz.Rect(p0, p1).normalize(), self.geo)
        words = [w for w in page.get_text("words")
                 if urect.contains(fitz.Point((w[0] + w[2]) / 2, (w[1] + w[3]) / 2))]
        if words:                                        # 글자 위 -> 줄 단위로 맞춰 붙기
            groups = {}
            for w in words:
                key = (w[5], w[6])
                r = fitz.Rect(w[:4])
                groups[key] = (groups[key] | r) if key in groups else r
            rects = [tuple(r) for r in groups.values()]
            msg = "글자 마커 추가됨"
        else:
            rects = [tuple(urect)]
            msg = "영역 마커 추가됨"
        o = Obj("highlight", rects=rects, color=self.colors["hl"],
                opacity=min(1.0, max(0.05, self.hl_opacity_var.get() / 100.0)))
        self.add_obj(o, msg)

    def create_shape(self, kind, p0, p1):
        kw = dict(stroke=self.colors["stroke"], fill=None if self.fill_none.get() else self.colors["fill"],
                  width=float(self.width_var.get()), opacity=min(1.0, max(0.05, self.opacity_var.get() / 100.0)))
        if kind in LINE_KINDS:
            a, b = fitz.Point(p0) * self.geo.derotm, fitz.Point(p1) * self.geo.derotm
            o = Obj(kind, p0=(a.x, a.y), p1=(b.x, b.y), **kw)
        else:
            o = Obj(kind, rect=tuple(rect_v2p(fitz.Rect(p0, p1).normalize(), self.geo)), **kw)
        self.add_obj(o, "%s 추가됨" % KIND_LABEL[kind])

    # ---------------------------------------------------------- 선택 / 속성
    def select_obj(self, o):
        self.sel_id = o.id if o else None
        if o:
            self.load_props(o)
        self.draw_selection()
        self.sync_layer_selection()

    def load_props(self, o):
        """선택한 개체의 값을 오른쪽 속성 패널에 표시"""
        self._loading = True
        try:
            if o.kind == "text":
                if o.font_label in self.fonts:
                    self.font_var.set(o.font_label)
                self.size_var.set(int(round(o.size)))
                self.align_var.set({0: "왼쪽", 1: "가운데", 2: "오른쪽"}.get(o.align, "왼쪽"))
                self.weight_var.set(WEIGHT_NAMES[o.weight] if 0 <= o.weight < len(WEIGHTS) else WEIGHT_NAMES[0])
                self._set_color("text", o.color)
                self.bg_none.set(o.bg is None)
                if o.bg:
                    self._set_color("text_bg", o.bg)
            elif o.kind == "highlight":
                self._set_color("hl", o.color)
                self.hl_opacity_var.set(int(round(o.opacity * 100)))
            elif o.kind == "image":
                pass
            else:
                self._set_color("stroke", o.stroke)
                self.fill_none.set(o.fill is None)
                if o.fill:
                    self._set_color("fill", o.fill)
                self.width_var.set(o.width)
                self.opacity_var.set(int(round(o.opacity * 100)))
        finally:
            self._loading = False

    def _set_color(self, key, hexv):
        self.colors[key] = hexv
        self.swatches[key].refresh()

    def on_prop_var(self, *_a):
        if self._loading:
            return
        if self._ed is not None:
            self.after_idle(self._inline_restyle)
        if self.sel_obj() is None:
            return
        if self._prop_job:
            self.after_cancel(self._prop_job)
        self._prop_job = self.after(350, self.apply_props)

    def apply_props(self):
        self._prop_job = None
        o = self.sel_obj()
        if o is None:
            return
        pre = self.snapshot(False)
        if self.props_to_obj(o):
            self.commit(pre, "속성 변경")

    def props_to_obj(self, o):
        before = o.sig()
        try:
            if o.kind == "text":
                spec = self.fonts.get(self.font_var.get())
                size = max(4.0, float(self.size_var.get()))
                align = {"왼쪽": 0, "가운데": 1, "오른쪽": 2}[self.align_var.get()]
                if spec is not None:
                    spec = self.resolve_font(spec, o.text)
                    if spec is not None:
                        self.set_obj_font(o, spec)
                o.size, o.align, o.weight = size, align, self.cur_weight()
                o.color = self.colors["text"]
                o.bg = None if self.bg_none.get() else self.colors["text_bg"]
            elif o.kind == "highlight":
                op = min(1.0, max(0.05, self.hl_opacity_var.get() / 100.0))
                o.color, o.opacity = self.colors["hl"], op
            elif o.kind == "image":
                return False
            else:
                w = max(0.1, float(self.width_var.get()))
                op = min(1.0, max(0.05, self.opacity_var.get() / 100.0))
                o.stroke = self.colors["stroke"]
                o.fill = None if self.fill_none.get() else self.colors["fill"]
                o.width, o.opacity = w, op
        except (tk.TclError, ValueError):
            return False
        return o.sig() != before

    # ---------------------------------------------------------- 레이어 목록 / 조작
    def layer_label(self, o):
        """레이어 행 이름 (표시/숨김 눈과 종류 아이콘은 행에 따로 그린다)"""
        return o.label()

    @staticmethod
    def layer_color(o):
        """레이어 행 종류 아이콘 색 = 개체 색"""
        if o.kind in ("text", "highlight"):
            return o.color
        return None if o.kind == "image" else o.stroke

    def refresh_layer_list(self):
        self._syncing_layers = True
        try:
            self.layer_tree.delete(*self.layer_tree.get_children())
            n = 0
            if self.doc is not None and self.cur < len(self.layers):
                for o in reversed(self.layers[self.cur]):
                    self.layer_tree.insert("", "end", iid=str(o.id), text=self.layer_label(o), kind=o.kind,
                                           color=self.layer_color(o), visible=o.visible)
                n = len(self.layers[self.cur])
            self.layer_count.configure(text="· %d" % n)
            if self.sel_id is not None and self.layer_tree.exists(str(self.sel_id)):
                self.layer_tree.selection_set(str(self.sel_id))
        finally:
            self._syncing_layers = False
        self._sync_enabled()
        if self._pref_rows() != getattr(self, "_lay_pref_rows", None):
            self._layout_right()            # 4·5번째 행이 생기면 레이어 카드를 그만큼 늘린다
        else:
            self._size_layer_list()         # 목록 높이 = 행 수 (도구 줄이 바로 아래)

    def sync_layer_selection(self):
        self._syncing_layers = True
        try:
            if self.sel_id is not None and self.layer_tree.exists(str(self.sel_id)):
                self.layer_tree.selection_set(str(self.sel_id))
                self.layer_tree.see(str(self.sel_id))
            else:
                self.layer_tree.selection_remove(self.layer_tree.selection())
        finally:
            self._syncing_layers = False

    def on_layer_select(self, _e=None):
        if self._syncing_layers or self.doc is None:
            return
        sel = self.layer_tree.selection()
        if not sel:
            return
        oid = int(sel[0])
        if oid == self.sel_id:          # 이미 선택된 개체면 (가상 이벤트 지연 도착) 무시
            return
        for o in self.layers[self.cur]:
            if o.id == oid:
                self.tool.set("select")
                self.canvas.config(cursor="arrow")
                self.sel_id = oid
                self.load_props(o)
                self.draw_selection()
                return

    def need_sel(self):
        self.finish_inline_edit()
        o = self.sel_obj()
        if o is None:
            self.set_status("먼저 개체를 선택하세요 (캔버스에서 클릭하거나 레이어 목록에서 선택)")
        return o

    def delete_obj(self):
        o = self.need_sel()
        if o is None:
            return
        pre = self.snapshot(False)
        self.layers[self.cur] = [x for x in self.layers[self.cur] if x.id != o.id]
        self.sel_id = None
        self.commit(pre, "개체 삭제됨 (Ctrl+Z로 복구)")

    def reorder(self, how):
        o = self.need_sel()
        if o is None:
            return
        lst = self.layers[self.cur]
        i = lst.index(o)
        j = {"up": i + 1, "down": i - 1, "front": len(lst) - 1, "back": 0}[how]
        j = max(0, min(len(lst) - 1, j))
        if j == i:
            return
        pre = self.snapshot(False)
        lst.pop(i)
        lst.insert(j, o)
        self.commit(pre, "레이어 순서 변경")

    def toggle_visible(self):
        o = self.need_sel()
        if o is None:
            return
        pre = self.snapshot(False)
        o.visible = not o.visible
        self.commit(pre, "표시" if o.visible else "숨김 (저장 시 PDF에도 포함되지 않음)")

    def rename_obj(self):
        o = self.need_sel()
        if o is None:
            return
        cur = o.label()                     # 지금 보이는 이름을 채워 두고 전체 선택
        n = ui.ask_string(self, APP_TITLE, "레이어 이름 (비우면 기본 이름)", initialvalue=cur,
                          heading="레이어 이름 변경")
        if n is None:
            return
        n = n.strip()
        if not o.name and n == cur:         # 기본 이름 그대로 확인 -> 이름 없음 유지
            return
        pre = self.snapshot(False)
        o.name = n
        self.commit(pre, None)

    def edit_text_selected(self):
        o = self.need_sel()
        if o is None:
            return
        if o.kind != "text":
            self.set_status("텍스트 개체만 내용을 수정할 수 있습니다.")
            return
        self.edit_text(o)

    def edit_text(self, o):
        """기존 텍스트를 팝업 없이 그 자리에서 수정"""
        if not o.visible:
            self.set_status("숨긴 개체입니다. 먼저 '표시 / 숨김'으로 보이게 하세요.")
            return
        self.start_inline_edit(o, None)

    def duplicate_obj(self):
        o = self.need_sel()
        if o is None:
            return
        pre = self.snapshot(False)
        n = o.clone()
        n.shift(12, 12)
        lst = self.layers[self.cur]
        lst.insert(lst.index(o) + 1, n)
        self.sel_id = n.id
        self.commit(pre, "개체 복제됨")

    def copy_obj(self):
        o = self.need_sel()
        if o is None:
            return
        self._clip = (o.to_dict(), self.cur)
        self._clip_seq = clipboard_seq()
        self._paste_n = 0
        self.set_status("복사됨 - 원하는 페이지에서 붙여넣기(Ctrl+V)")

    def paste_obj(self):
        """Ctrl+V: 개체를 복사한 뒤 새로 캡처(클립보드 변경)했으면 캡처 이미지, 아니면 복사한 개체"""
        if self.doc is None:
            return
        self.finish_inline_edit()
        if not self._clip or clipboard_seq() != getattr(self, "_clip_seq", None):
            data = clipboard_image()
            if data:
                self.paste_image(data)
                return
        if not self._clip:
            self.set_status("붙여 넣을 것이 없습니다 - 화면을 캡처(Win+Shift+S)하거나 개체를 복사(Ctrl+C)하세요")
            return
        d, page = self._clip
        n = Obj.from_dict(d)
        Obj._counter += 1
        n.id = Obj._counter
        self._paste_n += 1
        if page == self.cur:
            n.shift(12 * self._paste_n, 12 * self._paste_n)
        pre = self.snapshot(False)
        self.layers[self.cur].append(n)
        self.sel_id = n.id
        self.commit(pre, "붙여넣기 완료")

    def paste_image(self, data):
        """캡처 이미지를 지금 보이는 화면 가운데에 이미지 레이어로 붙인다.
        크기는 캡처한 화면 크기 그대로(현재 확대 비율 기준), 페이지보다 크면 페이지 안으로 줄인다."""
        try:
            png, pw, ph = to_png(data)
        except Exception as e:
            messagebox.showerror(APP_TITLE, "클립보드 이미지를 읽을 수 없습니다:\n%s" % e)
            return
        key = store_image(png)
        w, h = pw / self.zoom, ph / self.zoom
        s = min(1.0, self.geo.vw * 0.9 / w, self.geo.vh * 0.9 / h)
        w, h = w * s, h * s
        cw, ch = self.canvas.winfo_width(), self.canvas.winfo_height()
        c = self.c2v(self.canvas.canvasx(cw / 2), self.canvas.canvasy(ch / 2))
        x0 = min(max(c.x - w / 2, 0), self.geo.vw - w)
        y0 = min(max(c.y - h / 2, 0), self.geo.vh - h)
        o = Obj("image", rect=tuple(rect_v2p(fitz.Rect(x0, y0, x0 + w, y0 + h), self.geo)), img=key,
                img_rot=self.geo.rot)
        self.add_obj(o, "이미지 붙여넣기 완료 (%dx%d px)" % (pw, ph))

    def copy_to_all_pages(self):
        o = self.need_sel()
        if o is None:
            return
        if len(self.doc) < 2:
            return
        if not messagebox.askyesno(APP_TITLE, "선택한 개체를 다른 모든 페이지(%d쪽)에 같은 위치로 복사할까요?\n"
                                   "(Ctrl+Z로 취소 가능)" % (len(self.doc) - 1)):
            return
        pre = self.snapshot(False)
        for i in range(len(self.doc)):
            if i != self.cur:
                self.layers[i].append(o.clone())
        self.commit(pre, "모든 페이지에 복사됨")
        for i in range(len(self.doc)):
            if i != self.cur:
                self.update_thumb(i)

    # ---------------------------------------------------------- 페이지 편집
    def need_doc(self):
        self.finish_inline_edit()
        if self.doc is None:
            messagebox.showinfo(APP_TITLE, "먼저 PDF를 열어주세요.")
            return False
        return True

    def delete_selected(self):
        if not self.need_doc():
            return
        sel = self.selected_pages()
        if not sel:
            return
        if len(sel) >= len(self.doc):
            messagebox.showwarning(APP_TITLE, "모든 페이지를 삭제할 수는 없습니다.")
            return
        if not messagebox.askyesno(APP_TITLE, "선택한 %d페이지를 삭제할까요?\n(Ctrl+Z로 취소 가능)" % len(sel)):
            return
        self.push_undo(structural=True)
        for i in reversed(sel):
            self.doc.delete_page(i)
            del self.layers[i]
        self.refresh_thumbs(select=[min(sel[0], len(self.doc) - 1)])
        self.set_status("%d페이지 삭제됨" % len(sel))

    def rotate_selected(self):
        if not self.need_doc():
            return
        sel = self.selected_pages() or [self.cur]
        self.push_undo(structural=True)
        for i in sel:
            p = self.doc[i]
            p.set_rotation((p.rotation + 90) % 360)
        self.refresh_thumbs(select=sel)

    def apply_order(self, order, new_sel):
        self.push_undo(structural=True)
        self.doc.select(order)
        self.layers = [self.layers[o] for o in order]
        self.refresh_thumbs(select=new_sel)

    def move_selected(self, d):
        if not self.need_doc():
            return
        sel = self.selected_pages()
        if not sel:
            return
        n = len(self.doc)
        s = set(sel)
        order = list(range(n))
        if d < 0:
            for i in range(1, n):
                if order[i] in s and order[i - 1] not in s:
                    order[i - 1], order[i] = order[i], order[i - 1]
        else:
            for i in range(n - 2, -1, -1):
                if order[i] in s and order[i + 1] not in s:
                    order[i], order[i + 1] = order[i + 1], order[i]
        if order == list(range(n)):
            return
        self.apply_order(order, [k for k, o in enumerate(order) if o in s])

    def move_to(self):
        if not self.need_doc():
            return
        sel = self.selected_pages()
        if not sel:
            return
        n = len(self.doc)
        t = ui.ask_integer(self, APP_TITLE, "선택한 페이지를 몇 번째 위치로 옮길까요? (1~%d)" % n,
                           minvalue=1, maxvalue=n, initialvalue=sel[0] + 1, heading="페이지 위치 이동")
        if not t:
            return
        s = set(sel)
        rest = [i for i in range(n) if i not in s]
        pos = min(t - 1, len(rest))
        order = rest[:pos] + sel + rest[pos:]
        self.apply_order(order, list(range(pos, pos + len(sel))))

    def insert_blank(self):
        if not self.need_doc():
            return
        sel = self.selected_pages()
        at = (max(sel) if sel else self.cur) + 1
        r = self.doc[self.cur].rect
        self.push_undo(structural=True)
        self.doc.new_page(pno=at, width=r.width, height=r.height)
        self.layers.insert(at, [])
        self.refresh_thumbs(select=[at])

    def insert_images(self):
        if not self.need_doc():
            return
        files = filedialog.askopenfilenames(parent=self, title="이미지 선택",
                                            filetypes=[("이미지", "*.png *.jpg *.jpeg *.bmp *.gif *.tif *.tiff")])
        if not files:
            return
        sel = self.selected_pages()
        at = (max(sel) if sel else self.cur) + 1
        self.push_undo(structural=True)
        try:
            for k, f in enumerate(files):
                pix = fitz.Pixmap(f)
                w, h = (842, 595) if pix.width > pix.height else (595, 842)
                pg = self.doc.new_page(pno=at + k, width=w, height=h)
                pg.insert_image(pg.rect, filename=f, keep_proportion=True)
                self.layers.insert(at + k, [])
        except Exception as e:
            self.undo(quiet=True)
            messagebox.showerror(APP_TITLE, "이미지 삽입 실패:\n%s" % e)
            return
        self.refresh_thumbs(select=list(range(at, at + len(files))))

    def insert_pdfs(self, where):
        if not self.need_doc():
            return
        files = filedialog.askopenfilenames(parent=self, title="삽입할 PDF 선택",
                                            filetypes=[("PDF", "*.pdf")])
        if not files:
            return
        sel = self.selected_pages()
        at = len(self.doc) if where == "end" else (max(sel) if sel else self.cur) + 1
        self.insert_pdf_files(files, at, ask_range=len(files) == 1)

    def insert_pdf_files(self, files, at, ask_range=False, select=None):
        """PDF 파일들의 페이지를 at 위치(0~페이지 수)에 차례로 넣는다 - 실행 취소 한 번으로 되돌림.
        ask_range: 여러 쪽짜리면 가져올 범위를 묻는다. select: 넣은 뒤 고를 페이지 (기본 = 넣은 페이지).
        넣은 페이지 수를 돌려준다 (실제로 넣은 파일 수는 self.inserted_files)"""
        self.finish_inline_edit()
        self.inserted_files = 0
        at = max(0, min(int(at), len(self.doc)))
        first = at
        nfiles = 0
        was_modified = self.modified
        self.push_undo(structural=True)
        try:
            for f in files:
                src = self.open_pdf_file(f)
                if src is None:
                    continue
                if ask_range and len(src) > 1:
                    txt = ui.ask_string(self, APP_TITLE, "가져올 페이지 범위 (예: 1-3,5)\n비워두면 전체 %d쪽"
                                        % len(src), heading="가져올 페이지")
                    if txt and txt.strip():
                        idx = [i for _, g in parse_ranges(txt, len(src)) for i in g]
                        src.select(idx)
                self.doc.insert_pdf(src, start_at=at)
                self.layers[at:at] = [[] for _ in range(len(src))]
                at += len(src)
                nfiles += 1
                src.close()
        except Exception as e:
            self.undo(quiet=True)
            messagebox.showerror(APP_TITLE, "삽입 실패:\n%s" % e)
            return 0
        if at == first:                         # 하나도 못 넣음: 실행 취소 기록·수정 표시를 되돌린다
            self.undo_stack.pop()
            self.modified = was_modified
            self.update_title()                 # 상단 바 실행 취소 아이콘 상태도 다시
            return 0
        self.inserted_files = nfiles
        self.refresh_thumbs(select=select if select is not None else list(range(first, at)))
        self.set_status("%d페이지 삽입됨" % (at - first))
        return at - first

    # ---------------------------------------------------------- 파일 끌어다 놓기
    # 빈 화면에 놓기 = 열기 / 페이지 목록에 놓기 = 파란 선 자리에 페이지 추가 /
    # 페이지 화면 왼쪽 절반 = 열기, 오른쪽 절반 = 선택한 페이지 뒤에 추가. 작업 파일(.pdfedit)은 열기만.
    def _drop_blocked(self):
        """대화상자가 떠 있거나(Tk grab 창 · 윈도 기본 대화상자) 놓은 파일을 처리하는 중이면 놓기 금지"""
        if getattr(self, "_drop_busy", False) or jp_drop.native_modal():
            return True
        try:
            return self.grab_current() is not None
        except (KeyError, tk.TclError):
            return False

    def _drop_tick(self):
        """끌어다 놓기 상태를 화면에 반영한다. OLE 콜백 안에서는 Tk를 부를 수 없어(jp_drop 설명)
        여기서 짧은 간격으로 살핀다: 끄는 중 30ms, 평소 120ms"""
        st = self.dropst
        try:
            st.blocked = self._drop_blocked()
            st.regions = self._drop_regions()
            why = st.take_rejected()            # WM_DROPFILES 로 놓았지만 받지 않음 (커서로 알릴 수 없었던 경우)
            if why:
                self.set_status({"type": "PDF(.pdf)나 작업 파일(.pdfedit)만 놓을 수 있습니다",
                                 "place": "여기에는 놓을 수 없습니다 · 페이지 목록이나 페이지 화면에 놓으세요"}.get(
                                     why, "대화상자를 닫은 뒤 다시 놓으세요"))
            d = st.take_drop()
            if d is not None and st.blocked:        # 놓은 직후 대화상자가 떴으면 처리하지 않는다
                self._drop_clear()
            elif d is not None:
                self._drop_clear()
                st.blocked = self._drop_busy = True             # 처리(대화상자 포함)가 끝날 때까지 새 놓기 금지
                self.after(1, lambda: self._drop_run(*d))
            elif st.active and st.pos is not None:
                scrolled = self._drop_ui is not None and self._drop_ui[0] == "pages" and self._drop_autoscroll()
                now = time.time()
                # 위치가 그대로여도 0.5초마다 다시 살핀다 (그 사이 파일이 지워졌는지 등)
                if st.seq != self._drop_seen or scrolled or now - self._drop_show_t > 0.5:
                    self._drop_seen = st.seq
                    self._drop_show_t = now
                    self._drop_show(st.files, st.pos[0], st.pos[1])
            elif self._drop_ui is not None:
                self._drop_clear()
        finally:
            try:
                self.after(30 if (st.active or self._drop_ui is not None) else 120, self._drop_tick)
            except tk.TclError:                 # 창이 닫히는 중
                pass

    def _drop_regions(self):
        """놓을 수 있는 화면 사각형 (DropState.regions) - 문서가 없으면 창 어디든(None),
        있으면 페이지 목록 · 페이지 화면 위만. 콜백이 Tk 없이 위치만으로 바로 판단하게 미리 적어 둔다"""
        if self.doc is None:
            return None
        out = []
        for w in (self.page_card, self.canvas):
            try:
                if w.winfo_ismapped():
                    x0, y0 = w.winfo_rootx(), w.winfo_rooty()
                    out.append((x0, y0, x0 + w.winfo_width(), y0 + w.winfo_height()))
            except (KeyError, tk.TclError):
                pass
        return out

    def _drop_files(self, files):
        """drop_targets(files) - 끄는 동안 위치가 바뀔 때마다 파일을 다시 살피지 않게 0.5초 보관
        (그 사이 파일이 지워지면 0.5초 안에 알아챈다)"""
        key, now = tuple(files), time.time()
        c = self._drop_tcache
        if c is None or c[0] != key or now - c[1] > 0.5:
            c = self._drop_tcache = (key, now, drop_targets(files))
        return c[2]

    @staticmethod
    def _over_widget(w, x, y):
        """화면 좌표 (x, y)가 위젯 w의 화면 사각형 안인지 (위에 다른 창이 덮여 있어도 자리로만 판정)"""
        try:
            if not w.winfo_ismapped():
                return False
            x0, y0 = w.winfo_rootx(), w.winfo_rooty()
            return x0 <= x < x0 + w.winfo_width() and y0 <= y < y0 + w.winfo_height()
        except (KeyError, tk.TclError):
            return False

    def _drop_zone(self, files, x, y):
        """화면 좌표 (x, y)에 놓으면 할 일 -> (종류, 넣을 위치, 목록 안 y)
        종류: open 열기 / add 선택 뒤에 추가 / pages 목록 자리에 추가 / none 놓을 수 없는 곳 / gone 파일이 없어짐.
        문서가 있으면 페이지 목록·페이지 화면 위에서만 받는다 (도구 레일 등에서 실수로 문서가 바뀌지 않게)"""
        opens, pdfs = self._drop_files(files)
        if not opens:
            return ("gone", None, None)
        if self.doc is None:
            return ("open", None, None)
        if self._over_widget(self.page_card, x, y):
            if not pdfs:
                return ("open", None, None)
            ty = y - self.tree.winfo_rooty()
            return ("pages", self.tree.drop_index(ty), ty)
        if not self._over_widget(self.canvas, x, y):
            return ("none", None, None)
        if not pdfs or x < self.canvas.winfo_rootx() + self.canvas.winfo_width() // 2:
            return ("open", None, None)
        sel = self.selected_pages()
        return ("add", (max(sel) if sel else self.cur) + 1, None)

    def _drop_autoscroll(self):
        """페이지 목록 위·아래 끝 가까이에 머무르면 목록을 스크롤 (끝에 깊이 · 오래 머무를수록 빨리)"""
        st = self.dropst
        now = time.time()
        if st.pos is None or now - self._drop_scroll_t < 0.06:
            return False
        if self._drop_edge_since is None:
            self._drop_edge_since = now
        dwell = now - self._drop_edge_since
        boost = 0 if dwell < 0.8 else 2 if dwell < 2.0 else 5
        moved = self.tree.drop_scroll(st.pos[1] - self.tree.winfo_rooty(), boost)
        if moved is None:                       # 끝 가까이가 아님 -> 머문 시간 처음부터
            self._drop_edge_since = None
        if moved:
            self._drop_scroll_t = now
            return True
        return False

    def _drop_status(self, msg):
        """끄는 동안의 안내 (5초 뒤 지우기 없이 계속)"""
        if self._status_job is not None:
            try:
                self.after_cancel(self._status_job)
            except (tk.TclError, ValueError):
                pass
            self._status_job = None
        self.status.config(text=msg)

    @staticmethod
    def _drop_more(opens):
        """열 첫 파일 뒤에 이어 붙일 PDF 수 (작업 파일은 붙이지 않음)"""
        return sum(1 for f in opens[1:] if f.lower().endswith(".pdf"))

    def _drop_show(self, files, x, y):
        st = self.dropst
        zone = self._drop_zone(files, x, y)
        opens, pdfs = self._drop_files(files)
        kind, at = zone[0], zone[1]
        st.target_ok = kind != "gone"           # 파일이 없어졌으면 OLE 커서도 '금지'로 (놓을 수 없는 자리는 regions)
        if kind == "pages":
            self.tree.show_drop(at)
        else:
            self.tree.clear_drop()
            self._drop_edge_since = None
        self._drop_ui = zone
        if kind == "gone":                      # 끄는 사이 파일이 지워지거나 옮겨짐
            self._drop_clear_canvas()
            self._drop_status("끌어온 파일을 찾을 수 없습니다")
            return
        single = self.doc is None or not pdfs
        c = self.canvas
        key = (single, kind if kind != "pages" else None, c.winfo_width(), c.winfo_height(),
               c.canvasx(0), c.canvasy(0), tuple(opens), self.cur)
        if key != self._drop_cv_key:
            self._drop_cv_key = key
            self._drop_draw(single, kind, opens, pdfs)
        name = os.path.basename(opens[0])
        more = self._drop_more(opens)
        tail = " · 나머지 %d개는 뒤에 이어 붙입니다" % more if more else ""
        nf = " (파일 %d개)" % len(pdfs) if len(pdfs) > 1 else ""
        skip = len(opens) - len(pdfs)           # 페이지로 넣을 때 빠지는 작업 파일
        if skip:
            nf += " · 작업 파일 %d개 제외" % skip
        if kind == "open":
            msg = ("놓으면 엽니다: %s%s" if self.doc is None else "놓으면 지금 문서를 닫고 엽니다: %s%s") % (name, tail)
        elif kind == "add":
            msg = "놓으면 %d페이지 뒤에 넣습니다%s" % (at, nf)     # 원하는 자리 안내는 화면 칸에 (좁은 창에서 잘리지 않게)
        elif kind == "pages":
            n = len(self.doc)
            where = ("맨 앞에" if at == 0 else "맨 뒤에" if at >= n else "%d페이지와 %d페이지 사이에" % (at, at + 1))
            msg = "놓으면 %s 넣습니다%s" % (where, nf)
        else:
            msg = "여기에는 놓을 수 없습니다 · 페이지 목록이나 페이지 화면에 놓으세요"
        self._drop_status(msg)

    def _drop_draw(self, single, kind, opens, pdfs):
        """페이지 화면 위 놓기 안내: 한 칸(열기) 또는 두 칸(왼쪽 열기 / 오른쪽 페이지 추가)"""
        c = self.canvas
        T = "dropui"
        c.delete(T)
        if not self._drop_hidden:               # 캔버스 위 위젯(빈 화면 버튼·입력 상자)은 그림보다 위에 떠서 숨긴다
            self._drop_hidden = [i for i in c.find_all()
                                 if c.type(i) == "window" and c.itemcget(i, "state") != "hidden"]
            for i in self._drop_hidden:
                c.itemconfigure(i, state="hidden")
        P = ui.px
        x0, y0 = c.canvasx(0), c.canvasy(0)
        W, H = c.winfo_width(), c.winfo_height()
        c.create_rectangle(x0, y0, x0 + W, y0 + H, fill=ui.CANVAS, outline="", tags=T)
        name = os.path.basename(opens[0])
        more = self._drop_more(opens)
        tail = "\n외 %d개는 뒤에 이어 붙입니다" % more if more else ""
        if single:
            sub = name + tail
            if self.doc is not None:
                sub = "지금 문서를 닫고 엽니다\n" + sub
            zones = [((x0, y0, x0 + W, y0 + H), "open", "놓으면 열립니다", sub, kind == "open")]
        else:
            sel = self.selected_pages()
            after = (max(sel) if sel else self.cur) + 1
            nf = "\n파일 %d개" % len(pdfs) if len(pdfs) > 1 else ""
            if len(opens) > len(pdfs):
                nf += "\n작업 파일 %d개 제외" % (len(opens) - len(pdfs))
            zones = [((x0, y0, x0 + W / 2.0, y0 + H), "open", "열기",
                      "지금 문서를 닫고 엽니다\n" + name + tail, kind == "open"),
                     ((x0 + W / 2.0, y0, x0 + W, y0 + H), "file-pdf-insert", "페이지 추가",
                      "%d페이지 뒤에 넣습니다%s\n원하는 자리는 왼쪽 페이지 목록에" % (after, nf), kind == "add")]
        m = P(12)
        for (a, b, a2, b2), icon, title, sub, on in zones:
            c.create_rectangle(a + m, b + m, a2 - m, b2 - m, fill=ui.TINT if on else ui.CANVAS,
                               outline=ui.ACCENT if on else ui.STRONG, width=max(2, P(2)), dash=(8, 6), tags=T)
            mx, my = (a + a2) / 2.0, (b + b2) / 2.0 - P(20)
            c.create_image(mx, my - P(46), image=ui.icon(icon, ui.ACCENT if on else ui.MUTED, 40), tags=T)
            c.create_text(mx, my, text=title, font=ui.font(18, True), fill=ui.ACCENT if on else ui.TEXT2, tags=T)
            c.create_text(mx, my + P(24), text=sub, font=ui.font(13), fill=ui.TEXT2 if on else ui.MUTED,
                          width=max(P(120), int(a2 - a) - P(64)), justify="center", anchor="n", tags=T)
        c.tag_raise(T)

    def _drop_clear_canvas(self):
        """페이지 화면 위 놓기 안내만 지우고 숨겼던 위젯을 되돌린다"""
        c = self.canvas
        c.delete("dropui")
        for i in self._drop_hidden:
            try:
                c.itemconfigure(i, state="normal")
            except tk.TclError:
                pass
        self._drop_hidden = []
        self._drop_cv_key = None

    def _drop_clear(self):
        self._drop_clear_canvas()
        self.tree.clear_drop()
        self._drop_seen = -1
        self._drop_edge_since = None
        self._drop_tcache = None
        if self._drop_ui is not None:
            self._drop_ui = None
            self._clear_status()

    def _drop_run(self, files, x, y):
        """놓은 파일 처리: 놓은 자리에 따라 열기 / 그 자리에 페이지 추가"""
        try:
            self._drop_tcache = None            # 놓는 순간의 파일 상태로 다시 판단
            zone = self._drop_zone(files, x, y)
            if zone[0] == "gone":
                self.set_status("놓은 파일을 찾을 수 없습니다")
                return
            if zone[0] == "none":               # (WM_DROPFILES 는 끄는 동안 막을 수 없어 여기서 거른다)
                self.set_status("여기에는 놓을 수 없습니다 · 페이지 목록이나 페이지 화면에 놓으세요")
                return
            opens, pdfs = self._drop_files(files)
            try:                                # 탐색기에서 놓았으므로 이 창을 앞으로 (대화상자가 뒤에 숨지 않게)
                self.lift()
                self.focus_force()
            except tk.TclError:
                pass
            if zone[0] == "open":
                self.drop_open(opens)
            else:
                self.drop_insert(pdfs, zone[1], skipped=len(opens) - len(pdfs))
        finally:
            self._drop_tcache = None
            self._drop_busy = False

    def drop_open(self, files):
        """끌어다 놓은 파일 열기: 이름 순으로 처음 열리는 파일을 열고, 그 뒤 PDF는 이어 붙인다"""
        if not files or not self.confirm_discard():
            return
        for k, f in enumerate(files):           # 깨진 파일이면 다음 파일로
            self.open_path(f, checked=True)
            if self.doc is not None and self.path == f:
                break
        else:
            return
        rest = [g for g in files[k + 1:] if g.lower().endswith(".pdf")]
        if not rest:
            return
        n = self.insert_pdf_files(rest, len(self.doc), select=[0])
        if n:
            self.set_status("문서를 열고 파일 %d개(%d페이지)를 뒤에 이어 붙였습니다" % (self.inserted_files, n))

    def drop_insert(self, pdfs, at, skipped=0):
        """끌어다 놓은 PDF의 모든 페이지를 at 자리에 넣는다 (범위는 묻지 않음 - Ctrl+Z로 한 번에 되돌림).
        skipped: 함께 놓았지만 페이지로 넣을 수 없어 뺀 작업 파일 수 (안내만)"""
        if not pdfs or not self.need_doc():
            return
        n_before = len(self.doc)
        at = max(0, min(int(at), n_before))
        n = self.insert_pdf_files(pdfs, at)
        if n:
            where = "맨 앞에" if at == 0 else ("맨 뒤에" if at == n_before else "%d페이지 뒤에" % at)
            k = self.inserted_files
            self.set_status("%s %d페이지를 넣었습니다%s%s" % (where, n, " (파일 %d개)" % k if k > 1 else "",
                                                          " · 작업 파일 %d개 제외" % skipped if skipped else ""))

    # ---------------------------------------------------------- 분할 / 추출
    def save_pages(self, indices, path):
        new = fitz.open()
        for a, b in group_contiguous(indices):
            new.insert_pdf(self.doc, from_page=a, to_page=b)
        for k, idx in enumerate(indices):
            apply_objects(new[k], self.layers[idx])
        save_doc(new, path, subset=self.has_file_fonts([self.layers[i] for i in indices]), inplace=True)
        new.close()

    def split_dialog(self):
        if not self.need_doc():
            return
        n = len(self.doc)
        sel = self.selected_pages()
        P = ui.px
        win = ui.Dialog(self, APP_TITLE, heading="분할 / 추출",
                        sub="레이어 개체는 분할된 PDF에 합쳐져 저장됩니다.")
        mode = tk.StringVar(value="sel")
        rng = tk.StringVar(value="1-%d" % max(1, n // 2))
        every = tk.IntVar(value=1)
        fr = tk.Frame(win.body, bg=ui.PANEL)
        fr.pack(fill="x")
        ui.Radio(fr, "선택한 %d페이지를 새 PDF 1개로 추출" % len(sel), mode, "sel").grid(
            row=0, column=0, columnspan=2, sticky="w", pady=P(4))
        ui.Radio(fr, "페이지 범위별로 분할 (범위마다 파일 1개)", mode, "ranges").grid(
            row=1, column=0, columnspan=2, sticky="w", pady=P(4))
        ui.label(fr, "예: 1-3, 4-6, 7", 13, fg=ui.TEXT2).grid(row=2, column=0, sticky="e", padx=(P(28), P(10)))
        ent = ui.Entry(fr, width=220, textvariable=rng)
        ent.grid(row=2, column=1, sticky="w", pady=(0, P(4)))
        ent.entry.bind("<FocusIn>", lambda e: mode.set("ranges"), add="+")
        ui.Radio(fr, "N쪽씩 분할", mode, "every").grid(row=3, column=0, sticky="w", pady=P(4))
        spin = ui.SpinBox(fr, every, 1, max(1, n), 1, width=96)
        spin.grid(row=3, column=1, sticky="w", pady=P(4))
        spin.entry.bind("<FocusIn>", lambda e: mode.set("every"), add="+")
        ui.Radio(fr, "1쪽씩 전부 분할", mode, "each").grid(row=4, column=0, columnspan=2, sticky="w", pady=P(4))

        def run():
            try:
                base = os.path.splitext(os.path.basename(self.path))[0] if self.path else "문서"
                m = mode.get()
                if m == "sel":
                    if not sel:
                        messagebox.showinfo(APP_TITLE, "왼쪽 목록에서 페이지를 선택하세요.", parent=win)
                        return
                    out = filedialog.asksaveasfilename(parent=win, defaultextension=".pdf",
                                                       initialfile="%s_추출.pdf" % base,
                                                       filetypes=[("PDF", "*.pdf")])
                    if not out:
                        return
                    self.save_pages(sel, out)
                    messagebox.showinfo(APP_TITLE, "저장 완료:\n%s" % out, parent=win)
                    win.destroy()
                    return
                if m == "ranges":
                    parts = parse_ranges(rng.get(), n)
                elif m == "every":
                    k = max(1, int(every.get()))
                    parts = [("%d-%d" % (s + 1, min(s + k, n)), list(range(s, min(s + k, n))))
                             for s in range(0, n, k)]
                else:
                    parts = [(str(i + 1), [i]) for i in range(n)]
                folder = filedialog.askdirectory(parent=win, title="저장할 폴더 선택")
                if not folder:
                    return
                for label, idx in parts:
                    self.save_pages(idx, unique_path(os.path.join(folder, "%s_p%s.pdf" % (base, label))))
                messagebox.showinfo(APP_TITLE, "%d개 파일 저장 완료:\n%s" % (len(parts), folder), parent=win)
                win.destroy()
            except (ValueError, tk.TclError) as e:
                messagebox.showerror(APP_TITLE, str(e), parent=win)
            except Exception as e:
                messagebox.showerror(APP_TITLE, "분할 실패:\n%s" % e, parent=win)

        win.run, win.mode = run, mode            # (점검용)
        win.button("실행", run, kind="primary", icon="split")
        win.button("닫기", win.destroy)
        win.show(modal=True)
        return win


def selftest(logpath):
    """exe 안에 필요한 부품(PDF 엔진, 글꼴 축소, 투명 PNG, 작업파일 입출력)이 다 들어 있는지 점검.
    사용: JP-PDF EDITOR.exe --selftest 결과.txt"""
    import tempfile
    lines, state = [], {"ok": True}

    def chk(name, cond, extra=""):
        state["ok"] = state["ok"] and bool(cond)
        lines.append("%s %s %s" % ("OK  " if cond else "FAIL", name, extra))

    try:
        chk("실행 환경", True, "python %s / %s / frozen=%s" % (
            sys.version.split()[0], fitz.__doc__.split(":")[0], bool(getattr(sys, "frozen", False))))
        spec = default_spec()
        chk("글꼴 탐색", len(FONTS) > 0, "%d개, 기본=%s" % (len(FONTS), spec.label))
        tmp = tempfile.mkdtemp()
        doc = fitz.open()
        pg = doc.new_page(width=400, height=300)
        pg.insert_text((40, 60), "Selftest page", fontsize=14)
        objs = [
            Obj("text", rect=(30, 100, 230, 140), text="한글 테스트 텍스트", size=14, color="#0000CC",
                bg="#FFFF99", font_kind=spec.kind, font_value=spec.value, font_label=spec.label),
            Obj("highlight", rects=[(38, 44, 140, 66)], color="#FFFF00", opacity=0.4),
            Obj("rect", rect=(250, 30, 330, 80), stroke="#FF0000", width=2, opacity=1.0),
            Obj("oval", rect=(20, 160, 120, 210), stroke="#008000", fill="#CCFFCC", width=2, opacity=0.7),
            Obj("arrow", p0=(180, 250), p1=(330, 200), stroke="#800080", width=3, opacity=1.0),
            Obj("text", rect=(250, 100, 260, 110), text="굵게 Bold", size=16, weight=2, auto_w=True,
                font_kind=spec.kind, font_value=spec.value, font_label=spec.label),
            Obj("rrect", rect=(140, 160, 220, 200), stroke="#0000FF", fill="#DDEEFF", width=2),
            Obj("triangle", rect=(240, 220, 300, 280), stroke="#FF8800", width=2),
            Obj("darrow", p0=(20, 280), p1=(160, 280), stroke="#000000", width=2)]
        apply_objects(doc[0], objs)
        out = os.path.join(tmp, "selftest.pdf")
        save_doc(doc, out, subset=(spec.kind == "file"), inplace=True)
        size = os.path.getsize(out)
        txt = "".join(fitz.open(out)[0].get_text().split())
        ko_ok = spec.supports("한글")
        chk("레이어 합쳐 PDF 저장", "Selftestpage" in txt and (not ko_ok or "한글테스트텍스트" in txt),
            "%d KB" % (size // 1024))
        if spec.kind == "file":
            chk("글꼴 축소(fontTools)", size < os.path.getsize(spec.value) * 0.5,
                "글꼴 %d KB -> PDF %d KB" % (os.path.getsize(spec.value) // 1024, size // 1024))
        geo = PageGeo(fitz.open(out)[0])
        root = tk.Tk()
        root.withdraw()
        res = render_obj_png(objs[3], geo, 1.5)
        img = tk.PhotoImage(data=res[0])
        chk("투명 PNG 개체 렌더(Tk)", img.width() > 10 and img.height() > 10, "%dx%d" % (img.width(), img.height()))
        # v2.0: 내장 SVG 아이콘·둥근 카드 모양이 그려지는지 (exe 안에서도)
        ui.init(root, 1.0)
        n_ok, n_all, rr = ui.self_check(root)
        chk("v2.0 아이콘·카드 렌더", n_all >= 50 and n_ok == n_all and rr == (40, 30),
            "아이콘 %d/%d" % (n_ok, n_all))
        root.destroy()
        # v2.0: 새 화면 전체가 만들어지고 예전 이름(tree·layer_tree·status 등)이 그대로 있는지
        app = PDFEditor()
        app.withdraw()
        app.update_idletasks()
        names = ("tree", "layer_tree", "page_entry", "page_total", "zoom_lbl", "status", "coord_lbl",
                 "canvas", "font_cb", "swatches", "rail", "props_card", "layers_card")
        missing = [k for k in names if not hasattr(app, k)]
        chk("v2.0 화면 구성", not missing and set(app.swatches) == set(app.colors),
            "없음: %s" % ", ".join(missing) if missing else "부품 %d개" % len(names))
        # 사용 설명서: 모든 장이 만들어지고 쓴 아이콘이 다 있는지
        no_icon = jp_manual.missing_icons()
        man = jp_manual.ManualWindow(app, APP_VERSION)
        n_marks = sum(1 for _sid, mk in man.marks if mk in man.text.mark_names())
        man.q.set("PDF로 저장")
        man.run_query()
        chk("사용 설명서", not no_icon and n_marks == len(jp_manual.MANUAL) and len(man.hits) > 0,
            "아이콘 없음: %s" % ", ".join(no_icon) if no_icon else
            "%d장, '%s' %d건" % (n_marks, man.q.get(), len(man.hits)))
        man.close()
        # 끌어다 놓기: 창에 등록됐는지 + 받을 파일 고르기(이름 순, 2 < 10)
        p2, p10 = os.path.join(tmp, "d2.pdf"), os.path.join(tmp, "d10.pdf")
        for p in (p2, p10):
            dd = fitz.open()
            dd.new_page()
            dd.save(p)
            dd.close()
        _opens, pdfs = drop_targets([p10, os.path.join(tmp, "x.txt"), p2])
        chk("끌어다 놓기", (app.drop_mode in ("ole", "dropfiles") or sys.platform != "win32") and pdfs == [p2, p10],
            "등록 %s, 파일 %d개" % (app.drop_mode, len(pdfs)))
        app.destroy()
        lay = json.dumps([o.to_dict() for o in objs], ensure_ascii=False)
        back = [Obj.from_dict(d) for d in json.loads(lay)]
        zp = os.path.join(tmp, "t.pdfedit")
        with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("layers.json", lay)
        with zipfile.ZipFile(zp) as z:
            back2 = [Obj.from_dict(d) for d in json.loads(z.read("layers.json").decode("utf-8"))]
        chk("작업파일(.pdfedit) 입출력", [o.sig() for o in objs] == [o.sig() for o in back2] == [o.sig() for o in back])
        # v1.1: 텍스트 상자가 글자 크기에 맞춰지는지 (크기 2배 -> 상자 높이·폭 약 2배)
        t = Obj("text", rect=(10, 10, 20, 20), text="크기 연동", size=12, auto_w=True,
                font_kind=spec.kind, font_value=spec.value, font_label=spec.label)
        a = text_layout(t, geo)
        t.size = 24
        b = text_layout(t, geo)
        chk("텍스트 상자 = 글자 크기 연동", 1.7 < b.height / a.height < 2.3 and 1.7 < b.width / a.width < 2.3,
            "12pt %.0fx%.0f -> 24pt %.0fx%.0f" % (a.width, a.height, b.width, b.height))
        t.weight = 3
        c = text_layout(t, geo)
        chk("굵기 지정 시 상자 여유", c.width > b.width, "%.1f -> %.1f" % (b.width, c.width))
        old = Obj.from_dict({"kind": "text", "rect": [0, 0, 50, 20], "text": "x"})
        chk("구버전 작업파일 호환 (굵기 없음)", old.weight == 0)
        # v1.2: 캡처 이미지(클립보드 비트맵) -> PNG -> 이미지 레이어
        import struct
        bw_, bh_ = 30, 20
        px = b"".join(bytes([255, 120, 0, 0]) for _ in range(bw_ * bh_))        # 32비트, 알파 0
        dib = struct.pack("<IiiHHIIiiII", 40, bw_, bh_, 1, 32, 0, len(px), 2835, 2835, 0, 0) + px
        png, pw_, ph_ = to_png(dib_to_bmp(dib))
        chk("클립보드 비트맵 -> PNG", (pw_, ph_) == (bw_, bh_) and not fitz.Pixmap(png).alpha,
            "%dx%d" % (pw_, ph_))
        key = store_image(png)
        d3 = fitz.open()
        p3 = d3.new_page(width=200, height=100)
        p3.set_rotation(90)
        apply_objects(p3, [Obj("image", rect=(20, 20, 80, 60), img=key)])
        chk("이미지 레이어 PDF 합치기", len(p3.get_images()) == 1)
        chk("클립보드 읽기 API", clipboard_seq() is not None)
    except Exception as e:
        import traceback
        chk("예외 없이 완료", False, repr(e) + "\n" + traceback.format_exc())
    lines.append("SELFTEST " + ("PASS" if state["ok"] else "FAIL"))
    with open(logpath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    return 0 if state["ok"] else 1


def main():
    if len(sys.argv) >= 3 and sys.argv[1] == "--selftest":
        sys.exit(selftest(sys.argv[2]))
    try:  # Windows 고해상도 화면에서 선명하게
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    arg = sys.argv[1] if len(sys.argv) > 1 else None
    PDFEditor(arg).mainloop()


if __name__ == "__main__":
    main()
