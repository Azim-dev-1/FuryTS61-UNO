"""Opt-in Windows global shortcuts for system volume controls."""
import ctypes as ct
import ctypes.wintypes as wt
import sys
import threading

MOD_ALT=0x0001
MOD_CONTROL=0x0002
MOD_SHIFT=0x0004
MOD_NOREPEAT=0x4000
WM_HOTKEY=0x0312
WM_QUIT=0x0012

ACTIONS=("volume_up","volume_down","mute")
DEFAULT_BINDINGS=(
    {"action":"volume_up","shortcut":""},
    {"action":"volume_down","shortcut":""},
    {"action":"mute","shortcut":""},
)
MODIFIERS=("CTRL","ALT","SHIFT")
KEYS=("SPACE","TAB","ESC","BACKSPACE","INSERT","DELETE","HOME","END","PGUP","PGDN",
      "UP","DOWN","LEFT","RIGHT")
KEY_VK={"SPACE":0x20,"TAB":0x09,"ESC":0x1b,"BACKSPACE":0x08,"INSERT":0x2d,
        "DELETE":0x2e,"HOME":0x24,"END":0x23,"PGUP":0x21,"PGDN":0x22,
        "UP":0x26,"DOWN":0x28,"LEFT":0x25,"RIGHT":0x27}
ACTION_VK={"volume_up":0xaf,"volume_down":0xae,"mute":0xad}
MOD_FLAGS={"CTRL":MOD_CONTROL,"ALT":MOD_ALT,"SHIFT":MOD_SHIFT}
MOD_ORDER=("CTRL","ALT","SHIFT")

def normalize_shortcut(value):
    if not isinstance(value,str) or len(value)>64:
        raise ValueError("Combinación no compatible.")
    if not value.strip():
        return ""
    parts=[part.strip().upper() for part in value.split("+")]
    if any(not part for part in parts) or len(set(parts))!=len(parts):
        raise ValueError("Combinación no compatible.")
    modifiers=[part for part in parts if part in MODIFIERS]
    keys=[part for part in parts if part not in MODIFIERS]
    if not modifiers or len(keys)!=1:
        raise ValueError("Usa Ctrl, Alt o Shift junto con una tecla.")
    key=keys[0]
    if not (key in KEYS or len(key)==1 and (key.isascii() and key.isalnum()) or
            key.startswith("F") and key[1:].isdigit() and 1<=int(key[1:])<=24):
        raise ValueError("Combinación no compatible.")
    return "+".join([*(modifier for modifier in MOD_ORDER if modifier in modifiers),key])

def key_virtual_code(key):
    if key in KEY_VK:
        return KEY_VK[key]
    if len(key)==1 and key.isascii() and key.isalnum():
        return ord(key)
    if key.startswith("F") and key[1:].isdigit() and 1<=int(key[1:])<=24:
        return 0x70+int(key[1:])-1
    raise ValueError("Unsupported hotkey key.")

def validate_bindings(bindings):
    if not isinstance(bindings,(list,tuple)) or len(bindings)!=len(ACTIONS):
        raise ValueError("Configuración de atajos inválida.")
    result=[]
    used=set()
    for binding in bindings:
        if not isinstance(binding,dict) or set(binding)!={"action","shortcut"}:
            raise ValueError("Configuración de atajos inválida.")
        action=binding["action"]
        shortcut=normalize_shortcut(binding["shortcut"])
        if action not in ACTIONS:
            raise ValueError("Configuración de atajos inválida.")
        if shortcut:
            if shortcut in used:
                raise ValueError("Cada combinación debe ser distinta.")
            used.add(shortcut)
        result.append({"action":action,"shortcut":shortcut})
    return result

def validate_config(enabled,bindings):
    if type(enabled) is not bool:
        raise ValueError("Configuración de atajos inválida.")
    return enabled,validate_bindings(bindings)

class WindowsVolumeHotkeys:
    def __init__(self):
        self.thread=None
        self.thread_id=None
        self.ready=None
        self.start_error=None
        self.runtime_error=None
        self.bindings=[]

    def start(self,bindings):
        if sys.platform!="win32":
            raise RuntimeError("Global volume hotkeys are currently available on Windows only.")
        self.stop()
        checked=validate_bindings(bindings)
        active=[binding for binding in checked if binding["shortcut"]]
        if not active:
            raise ValueError("Asigna al menos una combinación antes de activar los atajos.")
        self.bindings=active
        self.ready=threading.Event()
        self.start_error=None
        self.runtime_error=None
        self.thread=threading.Thread(target=self._run,name="UNO volume hotkeys",daemon=True)
        self.thread.start()
        if not self.ready.wait(3):
            self.stop()
            raise RuntimeError("Windows did not start the hotkey listener in time.")
        if self.start_error:
            error=self.start_error
            self.thread.join(1)
            self.thread=None
            raise RuntimeError(error)

    def stop(self):
        thread=self.thread
        if thread is None:
            return
        if thread.is_alive() and self.thread_id:
            user32=ct.WinDLL("user32",use_last_error=True)
            user32.PostThreadMessageW.argtypes=[wt.DWORD,wt.UINT,wt.WPARAM,wt.LPARAM]
            user32.PostThreadMessageW.restype=wt.BOOL
            if not user32.PostThreadMessageW(self.thread_id,WM_QUIT,0,0):
                thread.join(.1)
                if thread.is_alive():
                    raise ct.WinError(ct.get_last_error())
        thread.join(2)
        if thread.is_alive():
            raise RuntimeError("Windows volume hotkeys did not stop cleanly.")
        self.thread=None
        self.thread_id=None
        self.ready=None
        self.bindings=[]

    def _run(self):
        user32=None
        registered=[]
        ready_signaled=False
        try:
            user32=ct.WinDLL("user32",use_last_error=True)
            kernel32=ct.WinDLL("kernel32",use_last_error=True)
            user32.RegisterHotKey.argtypes=[wt.HWND,ct.c_int,wt.UINT,wt.UINT]
            user32.RegisterHotKey.restype=wt.BOOL
            user32.UnregisterHotKey.argtypes=[wt.HWND,ct.c_int]
            user32.UnregisterHotKey.restype=wt.BOOL
            user32.GetMessageW.argtypes=[ct.POINTER(wt.MSG),wt.HWND,wt.UINT,wt.UINT]
            user32.GetMessageW.restype=ct.c_int
            user32.PeekMessageW.argtypes=[ct.POINTER(wt.MSG),wt.HWND,wt.UINT,wt.UINT,wt.UINT]
            user32.PeekMessageW.restype=wt.BOOL
            kernel32.GetCurrentThreadId.restype=wt.DWORD
            self.thread_id=kernel32.GetCurrentThreadId()
            msg=wt.MSG()
            user32.PeekMessageW(ct.byref(msg),None,0,0,0)
            for index,binding in enumerate(self.bindings,1):
                parts=binding["shortcut"].split("+")
                key=parts[-1]
                modifiers=0
                for modifier in parts[:-1]:
                    modifiers|=MOD_FLAGS[modifier]
                if not user32.RegisterHotKey(None,index,modifiers|MOD_NOREPEAT,key_virtual_code(key)):
                    error=ct.get_last_error()
                    if error==1409:
                        raise RuntimeError("La combinación está ocupada por Windows u otra app.")
                    raise ct.WinError(error)
                registered.append(index)
            self.ready.set()
            ready_signaled=True
            while True:
                result=user32.GetMessageW(ct.byref(msg),None,0,0)
                if result==0:
                    break
                if result==-1:
                    raise ct.WinError(ct.get_last_error())
                if msg.message==WM_HOTKEY:
                    index=int(msg.wParam)-1
                    if 0<=index<len(self.bindings):
                        self._send_action(user32,ACTION_VK[self.bindings[index]["action"]])
        except Exception as exc:
            if ready_signaled:
                self.runtime_error=str(exc)
            else:
                self.start_error=str(exc)
        finally:
            if user32 is not None:
                for index in reversed(registered):
                    if not user32.UnregisterHotKey(None,index) and not self.runtime_error:
                        self.runtime_error=str(ct.WinError(ct.get_last_error()))
            if not ready_signaled and self.ready is not None:
                self.ready.set()

    @staticmethod
    def _send_action(user32,key):
        from macro_studio import INPUT, keyboard_input
        user32.SendInput.argtypes=[wt.UINT,ct.POINTER(INPUT),ct.c_int]
        user32.SendInput.restype=wt.UINT
        events=(INPUT*2)(keyboard_input(key),keyboard_input(key,True))
        if user32.SendInput(2,events,ct.sizeof(INPUT))!=2:
            raise ct.WinError(ct.get_last_error())
