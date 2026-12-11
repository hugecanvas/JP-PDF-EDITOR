"""JP-PDF EDITOR 화면 점검용 스크린샷 도구 (개발용).

사용:
  python tools/ui_shot.py OUT.png [--state shape|text|highlight|select|empty]
                         [--size 1600x1000] [--scale 1.0] [--wait 2500]

- 샘플 PDF(5쪽)를 만들어 열고, 레이어 개체 4개(텍스트·형광펜·둥근 사각형·화살표)를 얹은 뒤
  지정한 상태로 만들어 창을 캡처한다.
- --scale 1.5 는 Windows 화면 배율 150%를 흉내 낸다(tk scaling 변경).
  --scale 1.0 을 주면 실제 화면 배율과 상관없이 100%로 고정한다 (생략하면 실제 배율).
- PIL(Pillow)이 있어야 캡처할 수 있다 (앱 자체는 PIL을 쓰지 않는다).
"""
import argparse
import ctypes
import os
import sys
import tkinter as tk

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)

ap = argparse.ArgumentParser()
ap.add_argument("out")
ap.add_argument("--state", default="shape")
ap.add_argument("--size", default="1600x1000")
ap.add_argument("--scale", type=float, default=None)
ap.add_argument("--wait", type=int, default=2500)
ap.add_argument("--name", default="_ui_sample.pdf", help="샘플 PDF 파일 이름 (출력 폴더에 만든다)")
args = ap.parse_args()

try:
    ctypes.windll.shcore.SetProcessDpiAwareness(1)
except Exception:
    pass

if args.scale is not None:                  # 화면 배율 흉내: 1인치 = 96*scale 픽셀
    _orig_init = tk.Tk.__init__

    def _scaled_init(self, *a, **k):
        _orig_init(self, *a, **k)
        self.tk.call("tk", "scaling", 96.0 * args.scale / 72.0)

    tk.Tk.__init__ = _scaled_init

import fitz  # noqa: E402
from PIL import ImageGrab  # noqa: E402
import pdf_editor as pe  # noqa: E402

out = os.path.abspath(args.out)
os.makedirs(os.path.dirname(out), exist_ok=True)
sample = os.path.join(os.path.dirname(out), args.name)
if not os.path.exists(sample):
    doc = fitz.open()
    font = "C:/Windows/Fonts/malgun.ttf"
    for n in range(1, 6):
        pg = doc.new_page(width=595, height=842)
        pg.insert_font(fontname="mg", fontfile=font)
        pg.draw_rect(fitz.Rect(0, 0, 595, 90), color=None, fill=(0.12, 0.2, 0.36))
        pg.insert_text((50, 55), "2026 사업 계획서  ·  %d / 5" % n, fontname="mg", fontsize=20, color=(1, 1, 1))
        y = 140
        pg.insert_text((50, y), "%d. 개요" % n, fontname="mg", fontsize=16, color=(0.1, 0.1, 0.1))
        y += 30
        for i in range(14):
            pg.insert_text((50, y), "본 문서는 오프라인 PDF 편집기의 화면 시안 확인용 샘플 문단입니다. 줄 %d" % (i + 1),
                           fontname="mg", fontsize=11, color=(0.25, 0.25, 0.25))
            y += 20
        pg.draw_rect(fitz.Rect(50, y + 10, 545, y + 170), color=(0.8, 0.8, 0.8), fill=(0.95, 0.96, 0.98))
        for k, h in enumerate([60, 110, 80, 140, 100]):
            x = 90 + k * 85
            pg.draw_rect(fitz.Rect(x, y + 160 - h, x + 45, y + 160), color=None, fill=(0.2, 0.45, 0.8))
        y += 200
        for i in range(8):
            pg.insert_text((50, y), "세부 항목 %d — 일정, 예산, 담당자 정보가 여기에 들어갑니다." % (i + 1),
                           fontname="mg", fontsize=11, color=(0.25, 0.25, 0.25))
            y += 20
    doc.save(sample)

w, h = (int(v) for v in args.size.lower().split("x"))
app = pe.PDFEditor(None if args.state == "empty" else sample)
app.state("normal")
app.geometry("%dx%d+0+0" % (w, h))


def prepare():
    if args.state == "empty" or app.doc is None:
        return
    spec = pe.default_spec()
    page = app.layers[0]
    txt = pe.Obj("text", rect=(330, 110, 540, 140), text="검토 완료", size=16, color="#C0392B", bg=None,
                 auto_w=True, weight=2, font_kind=spec.kind, font_value=spec.value, font_label=spec.label)
    hl = pe.Obj("highlight", rects=[(48, 172, 420, 188)], color="#FFE34D", opacity=0.45)
    rr = pe.Obj("rrect", rect=(40, 455, 555, 625), stroke="#E8590C", width=2.5, opacity=1.0)
    ar = pe.Obj("arrow", p0=(520, 700), p1=(440, 640), stroke="#E8590C", width=3, opacity=1.0)
    page.extend([hl, txt, rr, ar])
    app.render()
    app.refresh_layer_list()
    if args.state == "shape":
        app.tool.set("select")
        app.on_tool_change()
        app.select_obj(rr)
    elif args.state == "text":
        app.tool.set("select")
        app.on_tool_change()
        app.select_obj(txt)
    elif args.state == "highlight":
        app.tool.set("highlight")
        app.on_tool_change()
    elif args.state == "select":
        app.tool.set("select")
        app.on_tool_change()
        app.select_obj(None)


def grab():
    app.update_idletasks()
    app.update()
    x, y = app.winfo_rootx(), app.winfo_rooty()
    ww, hh = app.winfo_width(), app.winfo_height()
    ImageGrab.grab(bbox=(x, y, x + ww, y + hh), all_screens=True).save(out)
    print("saved", out, ww, hh, "ui=%.2f" % getattr(app, "ui", 1.0))
    app.modified = False
    app.destroy()


app.after(args.wait // 2, prepare)
app.after(args.wait, grab)
app.lift()
app.attributes("-topmost", True)
app.mainloop()
