# -*- coding: utf-8 -*-
"""JP-PDF EDITOR - 파일 끌어다 놓기 (Windows, ctypes만 사용 - 추가 라이브러리 없음)

탐색기에서 파일을 끌어다 창에 놓을 수 있게 한다.
- 기본: OLE 끌어놓기 대상(IDropTarget)을 창에 등록한다. 끄는 동안의 위치도 받으므로
  놓을 자리를 미리 보여 줄 수 있다.
- 관리자 권한으로 실행했거나 OLE를 쓸 수 없으면: WM_DROPFILES (놓을 때 한 번만 알림)
- Windows가 아니면 아무것도 하지 않는다.

중요: OLE · 창 메시지 콜백은 Tk 이벤트 처리 한가운데서 불린다. 여기서 tkinter를 부르면 _tkinter가
기억해 둔 스레드 상태가 지워져, 같은 이벤트 처리에서 다음 파이썬 콜백이 불릴 때 프로그램이 죽을 수 있다
("PyEval_RestoreThread: NULL tstate"). 그래서 콜백은 DropState 값만 바꾸고, 화면 처리는 Tk 쪽이
after로 상태를 살펴(poll) 한다.
"""

import ctypes
import sys

DROPEFFECT_NONE, DROPEFFECT_COPY = 0, 1


class DropState(object):
    """창 하나의 끌어다 놓기 상태 (콜백이 쓰고 Tk 쪽이 읽는다)

    accept(files) -> bool : 받을 파일인지 - 파이썬만으로 판단할 것 (콜백 안에서 불린다, Tk 호출 금지)
    guard() -> bool       : (선택) 지금 놓기를 막을지 - 콜백 안에서도 불린다 (Tk 호출 금지, 예: native_modal)
    blocked               : Tk 쪽이 갱신 (모달 대화상자가 떠 있는 동안 True -> '놓을 수 없음' 커서)
    target_ok             : Tk 쪽이 갱신 (끄는 사이 파일이 없어지면 False - 들어올 때마다 True로)
    regions               : Tk 쪽이 갱신 - 놓을 수 있는 화면 사각형 [(x0, y0, x1, y1), ...], None 이면 창 어디든.
                            콜백이 위치만으로 바로 판단한다 (Tk 쪽 살핌을 기다리면 경계에서 늦는다)
    rejected              : WM_DROPFILES 로 놓았지만 받지 않은 이유 'type' / 'blocked' / 'place' (Tk 쪽이 안내)
    active, files, pos    : 지금 끌고 있는 파일과 화면 좌표
    seq                   : 무언가 바뀔 때마다 1씩 늘어남 (Tk 쪽이 다시 그릴지 판단)
    dropped               : 놓은 (files, x, y) - Tk 쪽이 take_drop()으로 꺼내 처리
    """

    def __init__(self, accept, guard=None):
        self.accept = accept
        self.guard = guard
        self.blocked = False
        self.target_ok = True
        self.regions = None
        self.rejected = None
        self.active = False
        self.ok = False
        self.files = []
        self.pos = None
        self.seq = 0
        self.dropped = None

    # ---- 콜백 쪽 (Tk 호출 금지)
    def _free(self):
        """지금 놓아도 되는지 (Tk 쪽 표시 + 콜백에서 바로 확인)"""
        if self.blocked:
            return False
        try:
            return not (self.guard and self.guard())
        except Exception:
            return True

    def in_regions(self, x, y):
        r = self.regions
        return r is None or any(x0 <= x < x1 and y0 <= y < y1 for x0, y0, x1, y1 in r)

    def on_enter(self, files, x, y):
        self.files = list(files)
        self.target_ok = True
        try:
            ok = bool(self.files) and self._free() and bool(self.accept(self.files))
        except Exception:
            ok = False
        self.ok = self.active = ok              # 받을 파일이면 놓을 수 없는 자리여도 안내는 보인다
        self.pos = (x, y)
        self.seq += 1
        return ok and self.in_regions(x, y)

    def on_over(self, x, y):
        if (x, y) != self.pos:
            self.pos = (x, y)
            self.seq += 1
        return self.ok and self.target_ok and self._free() and self.in_regions(x, y)

    def on_leave(self):
        self.active = False
        self.seq += 1

    def on_drop(self, x, y):
        ok = self.ok and self.target_ok and self._free() and self.in_regions(x, y)
        self.active = False
        self.pos = (x, y)
        self.seq += 1
        if ok:
            self.dropped = (list(self.files), x, y)
        return ok

    def on_dropfiles(self, files, x, y):
        """WM_DROPFILES: 끄는 동안의 알림 없이 놓을 때 한 번 (커서로 거절을 알릴 수 없어 이유를 남긴다)"""
        if self.on_enter(files, x, y) and self.on_drop(x, y):
            return True
        if self.ok:
            self.rejected = "place"             # 받을 파일이지만 놓을 수 없는 자리
        else:
            self.rejected = "blocked" if files and not self._free() else "type"
        self.active = False
        self.seq += 1
        return False

    # ---- Tk 쪽
    def take_drop(self):
        d, self.dropped = self.dropped, None
        return d

    def take_rejected(self):
        r, self.rejected = self.rejected, None
        return r


_REG = {}          # hwnd -> 등록 정보 (콜백 객체가 사라지지 않게 붙잡아 둔다)

if sys.platform == "win32":
    from ctypes import wintypes as W

    _ole32 = ctypes.WinDLL("ole32")
    _shell32 = ctypes.WinDLL("shell32")      # 따로 불러 argtypes 가 다른 코드와 섞이지 않게
    _user32 = ctypes.WinDLL("user32")

    HRESULT = ctypes.c_long
    LRESULT = ctypes.c_ssize_t
    S_OK = 0
    E_NOINTERFACE = -2147467262                # 0x80004002
    CF_HDROP = 15
    TYMED_HGLOBAL = 1
    DVASPECT_CONTENT = 1
    WM_DROPFILES = 0x0233
    GWLP_WNDPROC = -4

    class GUID(ctypes.Structure):
        _fields_ = [("Data1", ctypes.c_uint32), ("Data2", ctypes.c_uint16), ("Data3", ctypes.c_uint16),
                    ("Data4", ctypes.c_ubyte * 8)]

    def _guid(d1, d2, d3, d4):
        return GUID(d1, d2, d3, (ctypes.c_ubyte * 8)(*d4))

    _IID_IUnknown = bytes(_guid(0, 0, 0, (0xC0, 0, 0, 0, 0, 0, 0, 0x46)))
    _IID_IDropTarget = bytes(_guid(0x122, 0, 0, (0xC0, 0, 0, 0, 0, 0, 0, 0x46)))

    class FORMATETC(ctypes.Structure):
        _fields_ = [("cfFormat", ctypes.c_ushort), ("ptd", ctypes.c_void_p), ("dwAspect", ctypes.c_uint32),
                    ("lindex", ctypes.c_long), ("tymed", ctypes.c_uint32)]

    class STGMEDIUM(ctypes.Structure):
        _fields_ = [("tymed", ctypes.c_uint32), ("hGlobal", ctypes.c_void_p), ("pUnkForRelease", ctypes.c_void_p)]

    _PDWORD = ctypes.POINTER(ctypes.c_uint32)
    # POINTL(8바이트 구조체)을 값으로 받는 자리는 64비트 정수로 받는다 (x64·x86 모두 같은 자리에 같은 크기로 온다)
    _QI = ctypes.WINFUNCTYPE(HRESULT, ctypes.c_void_p, ctypes.c_void_p, ctypes.POINTER(ctypes.c_void_p))
    _REF = ctypes.WINFUNCTYPE(ctypes.c_ulong, ctypes.c_void_p)
    _ENTER = ctypes.WINFUNCTYPE(HRESULT, ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint32, ctypes.c_int64, _PDWORD)
    _OVER = ctypes.WINFUNCTYPE(HRESULT, ctypes.c_void_p, ctypes.c_uint32, ctypes.c_int64, _PDWORD)
    _LEAVE = ctypes.WINFUNCTYPE(HRESULT, ctypes.c_void_p)
    _GETDATA = ctypes.WINFUNCTYPE(HRESULT, ctypes.c_void_p, ctypes.POINTER(FORMATETC), ctypes.POINTER(STGMEDIUM))
    _WNDPROC = ctypes.WINFUNCTYPE(LRESULT, W.HWND, ctypes.c_uint, W.WPARAM, W.LPARAM)
    _ENUMPROC = ctypes.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)

    class _VTBL(ctypes.Structure):
        _fields_ = [("QueryInterface", _QI), ("AddRef", _REF), ("Release", _REF), ("DragEnter", _ENTER),
                    ("DragOver", _OVER), ("DragLeave", _LEAVE), ("Drop", _ENTER)]

    class _COMOBJ(ctypes.Structure):
        _fields_ = [("lpVtbl", ctypes.POINTER(_VTBL))]

    _shell32.DragQueryFileW.argtypes = [ctypes.c_void_p, ctypes.c_uint, ctypes.c_wchar_p, ctypes.c_uint]
    _shell32.DragQueryFileW.restype = ctypes.c_uint
    _shell32.DragQueryPoint.argtypes = [ctypes.c_void_p, ctypes.POINTER(W.POINT)]
    _shell32.DragQueryPoint.restype = W.BOOL
    _shell32.DragFinish.argtypes = [ctypes.c_void_p]
    _shell32.DragFinish.restype = None
    _shell32.DragAcceptFiles.argtypes = [W.HWND, W.BOOL]
    _shell32.DragAcceptFiles.restype = None
    _shell32.IsUserAnAdmin.argtypes = []
    _shell32.IsUserAnAdmin.restype = W.BOOL
    _ole32.OleInitialize.argtypes = [ctypes.c_void_p]
    _ole32.OleInitialize.restype = HRESULT
    _ole32.RegisterDragDrop.argtypes = [W.HWND, ctypes.c_void_p]
    _ole32.RegisterDragDrop.restype = HRESULT
    _ole32.RevokeDragDrop.argtypes = [W.HWND]
    _ole32.RevokeDragDrop.restype = HRESULT
    _ole32.ReleaseStgMedium.argtypes = [ctypes.POINTER(STGMEDIUM)]
    _ole32.ReleaseStgMedium.restype = None
    _user32.ClientToScreen.argtypes = [W.HWND, ctypes.POINTER(W.POINT)]
    _user32.ClientToScreen.restype = W.BOOL
    _kernel32 = ctypes.WinDLL("kernel32")
    _kernel32.GetCurrentThreadId.argtypes = []
    _kernel32.GetCurrentThreadId.restype = W.DWORD
    _user32.EnumThreadWindows.argtypes = [W.DWORD, _ENUMPROC, W.LPARAM]
    _user32.EnumThreadWindows.restype = W.BOOL
    _user32.IsWindowVisible.argtypes = [W.HWND]
    _user32.IsWindowVisible.restype = W.BOOL
    _user32.GetClassNameW.argtypes = [W.HWND, ctypes.c_wchar_p, ctypes.c_int]
    _user32.GetClassNameW.restype = ctypes.c_int
    _user32.CallWindowProcW.argtypes = [ctypes.c_void_p, W.HWND, ctypes.c_uint, W.WPARAM, W.LPARAM]
    _user32.CallWindowProcW.restype = LRESULT
    _SetWindowLong = getattr(_user32, "SetWindowLongPtrW", None) or _user32.SetWindowLongW   # 32비트 파이썬
    _SetWindowLong.argtypes = [W.HWND, ctypes.c_int, ctypes.c_void_p]
    _SetWindowLong.restype = ctypes.c_void_p
    try:
        _user32.ChangeWindowMessageFilterEx.argtypes = [W.HWND, ctypes.c_uint, ctypes.c_uint32, ctypes.c_void_p]
        _user32.ChangeWindowMessageFilterEx.restype = W.BOOL
    except AttributeError:                      # Windows 7 이전
        pass

    def _pt(v):
        """64비트 정수로 받은 POINTL -> (x, y) 화면 좌표"""
        v &= 0xFFFFFFFFFFFFFFFF
        return ctypes.c_int32(v & 0xFFFFFFFF).value, ctypes.c_int32(v >> 32).value

    def native_modal():
        """이 스레드에 윈도 기본 대화상자(메시지 상자 · 파일 열기/저장 창 = 창 종류 #32770)가 떠 있으면 True.
        이런 창은 Tk grab 이 아니라서 grab_current()로 알 수 없고, 떠 있는 동안에도 after 가 돌기 때문에
        따로 막는다. Win32 호출만 쓰므로 놓기 콜백 안에서도 부를 수 있다"""
        found = []

        def cb(h, _l):
            if _user32.IsWindowVisible(h):
                buf = ctypes.create_unicode_buffer(16)
                _user32.GetClassNameW(h, buf, 16)
                if buf.value == "#32770":
                    found.append(h)
                    return False
            return True
        _user32.EnumThreadWindows(_kernel32.GetCurrentThreadId(), _ENUMPROC(cb), 0)
        return bool(found)

    def files_from_hdrop(hdrop):
        """HDROP(끌어온 파일 목록) -> 경로 목록"""
        n = _shell32.DragQueryFileW(hdrop, 0xFFFFFFFF, None, 0)
        out = []
        for i in range(n):
            size = _shell32.DragQueryFileW(hdrop, i, None, 0)
            buf = ctypes.create_unicode_buffer(size + 1)
            if _shell32.DragQueryFileW(hdrop, i, buf, size + 1):
                out.append(buf.value)
        return out

    def files_from_dataobject(pdata):
        """IDataObject* 에서 CF_HDROP(파일 목록)을 꺼낸다. 파일이 아니면 []"""
        if not pdata:
            return []
        vtbl = ctypes.cast(pdata, ctypes.POINTER(ctypes.c_void_p))[0]
        getdata = _GETDATA(ctypes.cast(vtbl, ctypes.POINTER(ctypes.c_void_p))[3])     # IDataObject::GetData
        fmt = FORMATETC(CF_HDROP, None, DVASPECT_CONTENT, -1, TYMED_HGLOBAL)
        stg = STGMEDIUM()
        if getdata(pdata, ctypes.byref(fmt), ctypes.byref(stg)) != S_OK:
            return []
        try:
            return files_from_hdrop(stg.hGlobal) if stg.tymed == TYMED_HGLOBAL else []
        finally:
            _ole32.ReleaseStgMedium(ctypes.byref(stg))

    class _DropTarget(object):
        """IDropTarget COM 객체 (함수표를 ctypes 콜백으로 채운다)"""

        def __init__(self, state):
            self.state = state
            self.refs = 1
            self.vtbl = _VTBL(_QI(self._qi), _REF(self._addref), _REF(self._release), _ENTER(self._enter),
                              _OVER(self._over), _LEAVE(self._leave), _ENTER(self._drop))
            self.obj = _COMOBJ(ctypes.pointer(self.vtbl))
            self.ptr = ctypes.addressof(self.obj)

        @staticmethod
        def _effect(ok, peff):
            allowed = peff[0] if peff else DROPEFFECT_COPY
            return DROPEFFECT_COPY if ok and (allowed & DROPEFFECT_COPY) else DROPEFFECT_NONE

        def _qi(self, this, riid, ppv):
            if riid and ctypes.string_at(riid, 16) in (_IID_IUnknown, _IID_IDropTarget):
                ppv[0] = this
                self.refs += 1
                return S_OK
            ppv[0] = None
            return E_NOINTERFACE

        def _addref(self, this):
            self.refs += 1
            return self.refs

        def _release(self, this):
            self.refs = max(1, self.refs - 1)       # 등록이 풀릴 때까지 파이썬 쪽이 붙잡고 있다
            return self.refs

        def _enter(self, this, pdata, keys, pt, peff):
            ok = False
            try:
                x, y = _pt(pt)
                ok = self.state.on_enter(files_from_dataobject(pdata), x, y)
            except Exception:
                ok = False
            if peff:
                peff[0] = self._effect(ok, peff)
            return S_OK

        def _over(self, this, keys, pt, peff):
            ok = False
            try:
                ok = self.state.on_over(*_pt(pt))
            except Exception:
                ok = False
            if peff:
                peff[0] = self._effect(ok, peff)
            return S_OK

        def _leave(self, this):
            try:
                self.state.on_leave()
            except Exception:
                pass
            return S_OK

        def _drop(self, this, pdata, keys, pt, peff):
            ok = False
            try:
                ok = self.state.on_drop(*_pt(pt))
            except Exception:
                ok = False
            if peff:
                peff[0] = self._effect(ok, peff)
            return S_OK

    def _hwnd(win):
        """창 안 모든 위젯의 부모인 Tk 창 핸들 (끌어다 놓기는 부모 쪽으로 찾아 올라간다)"""
        return int(win.winfo_id())

    def _register_dropfiles(hwnd, state):
        """WM_DROPFILES 방식: 창 프로시저를 가로채 놓은 파일을 받는다"""
        info = {"mode": "dropfiles", "old": None}

        def proc(h, msg, wp, lp):
            if msg == WM_DROPFILES:
                try:
                    files = files_from_hdrop(wp)
                    p = W.POINT()
                    _shell32.DragQueryPoint(wp, ctypes.byref(p))
                    _user32.ClientToScreen(h, ctypes.byref(p))
                    state.on_dropfiles(files, p.x, p.y)
                except Exception:
                    pass
                finally:
                    _shell32.DragFinish(wp)
                return 0
            return _user32.CallWindowProcW(info["old"], h, msg, wp, lp)

        info["proc"] = _WNDPROC(proc)
        _shell32.DragAcceptFiles(hwnd, True)
        try:    # 관리자 권한 창에도 탐색기(보통 권한)에서 놓을 수 있게
            for m in (WM_DROPFILES, 0x004A, 0x0049):        # WM_COPYDATA, WM_COPYGLOBALDATA
                _user32.ChangeWindowMessageFilterEx(hwnd, m, 1, None)
        except Exception:
            pass
        info["old"] = _SetWindowLong(hwnd, GWLP_WNDPROC, ctypes.cast(info["proc"], ctypes.c_void_p))
        if not info["old"]:
            _shell32.DragAcceptFiles(hwnd, False)
            return None
        return info

    def register(win, state, prefer="auto"):
        """Tk 창(win)에 끌어다 놓기를 켠다. 'ole' / 'dropfiles' / None(켜지 못함)
        prefer: 'auto' (관리자 권한이면 dropfiles, 아니면 ole) / 'ole' / 'dropfiles' (점검용)"""
        try:
            hwnd = _hwnd(win)
        except Exception:
            return None
        if hwnd in _REG:
            return _REG[hwnd]["mode"]
        info = None
        if prefer == "auto":
            try:
                prefer = "dropfiles" if _shell32.IsUserAnAdmin() else "ole"
            except Exception:
                prefer = "ole"
        if prefer == "ole" and _ole32.OleInitialize(None) in (0, 1):     # S_OK, S_FALSE(이미 됨)
            t = _DropTarget(state)
            if _ole32.RegisterDragDrop(hwnd, t.ptr) == S_OK:
                info = {"mode": "ole", "target": t}
        if info is None:
            try:
                info = _register_dropfiles(hwnd, state)
            except Exception:
                info = None
        if info is None:
            return None
        _REG[hwnd] = info

        def on_destroy(e, h=hwnd):
            if e.widget is win:
                unregister(h)
        win.bind("<Destroy>", on_destroy, add="+")
        return info["mode"]

    def unregister(hwnd):
        info = _REG.pop(hwnd, None)
        if info is None:
            return
        try:
            if info["mode"] == "ole":
                _ole32.RevokeDragDrop(hwnd)
            else:
                _shell32.DragAcceptFiles(hwnd, False)
                _SetWindowLong(hwnd, GWLP_WNDPROC, info["old"])
        except Exception:
            pass

else:
    def native_modal():
        return False

    def register(win, state, prefer="auto"):
        return None

    def unregister(hwnd):
        pass
