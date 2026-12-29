"""Only the actions in this table can be triggered by the camera process."""
from datetime import datetime
from pathlib import Path

WIN, CTRL, SHIFT, ALT, TAB = 0x5B,0x11,0x10,0x12,0x09
KEYS = {
    "previous tab":(CTRL,SHIFT,TAB), "next tab":(CTRL,TAB),
    "maximize":(WIN,0x26), "minimize":(WIN,0x28),
    "back":(0xA6,), "forward":(0xA7,),
    "previous window":(ALT,SHIFT,TAB), "next window":(ALT,TAB),
    "desktop left":(WIN,CTRL,0x25), "desktop right":(WIN,CTRL,0x27),
    "task view":(WIN,TAB), "show desktop":(WIN,0x44)
}


def shortcut(action,api):
    # Avoid accidentally combining a swipe with physically held modifier keys.
    if any(api.GetAsyncKeyState(k)&0x8000 for k in (CTRL,SHIFT,ALT,WIN,0x5C)):
        return False
    if action in ("scroll up","scroll down"):
        api.mouse_event(0x0800,0,0,360 if action=="scroll up" else -360,0)
        return True
    keys = KEYS[action]
    held=[]
    try:
        for k in keys:
            flags = int(k in (WIN,0x25,0x26,0x27,0x28,0xA6,0xA7))
            api.keybd_event(k,0,flags,0)
            held.append((k,flags))
    finally:
        for k,flags in reversed(held):
            api.keybd_event(k,0,flags|2,0)
    return True


def screenshot(folder):
    # No clipboard or upload. One full virtual-screen PNG per gesture.
    from PIL import ImageGrab
    dest=Path(folder)/"Hand Gesture Screenshots"
    dest.mkdir(parents=True,exist_ok=True)
    name=datetime.now().strftime("Gesture-%Y%m%d-%H%M%S-%f.png")
    with ImageGrab.grab(all_screens=True) as image:
        image.save(dest/name,compress_level=2)
    return dest/name


class Desktop:
    """Open OS input only on explicit activation. Practice never calls this class."""
    def __init__(self):
        import sys
        self.windows = sys.platform == 'win32'
        if self.windows:
            import win32api
            from gestures import Pointer
            self.pointer = Pointer(win32api)
            self.api = win32api
        else:
            import pyautogui
            self.api = pyautogui
            self.api.PAUSE = 0.01
            self.down = False

    def release(self):
        if self.windows:
            self.pointer.release()
        elif self.down:
            self.api.mouseUp(_pause=False)
            self.down = False

    def apply(self, event):
        import config
        if not event:
            return
        if event.startswith('DO '):
            self.release()
            action = event[3:]
            if action == 'screenshot':
                return 'Saved ' + screenshot(config.PICTURES).name
            if self.windows:
                return action if shortcut(action, self.api) else 'Release modifier keys'
            keys = {'previous tab': ('ctrl','shift','tab'), 'next tab': ('ctrl','tab'),
                    'previous window': ('alt','shift','tab'), 'next window': ('alt','tab'),
                    'back': ('alt','left'), 'forward': ('alt','right')}
            if action in keys:
                self.api.hotkey(*keys[action])
            elif action in ('scroll up','scroll down'):
                self.api.scroll(3 if action == 'scroll up' else -3)
            else:
                return 'Windows only: ' + action
            return action
        if self.windows:
            self.pointer.apply(event)
        elif event.startswith('MOVE '):
            x,y = map(float,event.split()[1:])
            w,h = self.api.size()
            self.api.moveTo(1+round(x*(w-3)),1+round(y*(h-3)))
        elif event == 'DOWN':
            self.api.mouseDown()
            self.down = True
        elif event == 'RELEASE':
            self.release()
        elif event == 'RIGHT':
            self.api.rightClick()
