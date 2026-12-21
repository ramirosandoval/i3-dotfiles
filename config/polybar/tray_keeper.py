#!/usr/bin/env python3
"""Return stray tray icons to the bar.

When Polybar closes or reloads, X11 leaves its tray icons at the top-left corner
of the screen. Most apps dock again by themselves; Chrome does not. This waits
for X11 events (no polling) and asks the tray to adopt any icon left behind.
"""
import ctypes as c
import fcntl
import os
from pathlib import Path
import select

STRUCTURE_NOTIFY, SUBSTRUCTURE_NOTIFY = 1 << 17, 1 << 19
REPARENT_NOTIFY, CLIENT_MESSAGE = 21, 33
VIEWABLE = 2
SETTLE_SECONDS = 2


class ClientMessage(c.Structure):
    _fields_ = [('type', c.c_int), ('serial', c.c_ulong), ('send_event', c.c_int),
                ('display', c.c_void_p), ('window', c.c_ulong), ('message_type', c.c_ulong),
                ('format', c.c_int), ('data', c.c_long * 5)]


class Reparent(c.Structure):
    _fields_ = [('type', c.c_int), ('serial', c.c_ulong), ('send_event', c.c_int),
                ('display', c.c_void_p), ('event', c.c_ulong), ('window', c.c_ulong),
                ('parent', c.c_ulong)]


class Event(c.Union):
    _fields_ = [('type', c.c_int), ('client', ClientMessage), ('reparent', Reparent), ('pad', c.c_long * 24)]


class Attributes(c.Structure):
    _fields_ = [('x', c.c_int), ('y', c.c_int), ('width', c.c_int), ('height', c.c_int),
                ('border_width', c.c_int), ('depth', c.c_int), ('visual', c.c_void_p),
                ('root', c.c_ulong), ('window_class', c.c_int), ('bit_gravity', c.c_int),
                ('win_gravity', c.c_int), ('backing_store', c.c_int), ('backing_planes', c.c_ulong),
                ('backing_pixel', c.c_ulong), ('save_under', c.c_int), ('colormap', c.c_ulong),
                ('map_installed', c.c_int), ('map_state', c.c_int), ('all_event_masks', c.c_long),
                ('your_event_mask', c.c_long), ('do_not_propagate_mask', c.c_long),
                ('override_redirect', c.c_int), ('screen', c.c_void_p)]


ErrorHandler = c.CFUNCTYPE(c.c_int, c.c_void_p, c.c_void_p)
ignore_errors = ErrorHandler(lambda display, error: 0)


def load():
    x = c.CDLL('libX11.so.6')
    window, display, pointer = c.c_ulong, c.c_void_p, c.c_void_p
    for name, result, arguments in (
        ('XOpenDisplay', display, [c.c_char_p]),
        ('XDefaultRootWindow', window, [display]),
        ('XInternAtom', c.c_ulong, [display, c.c_char_p, c.c_int]),
        ('XGetSelectionOwner', window, [display, c.c_ulong]),
        ('XSelectInput', c.c_int, [display, window, c.c_long]),
        ('XNextEvent', c.c_int, [display, pointer]),
        ('XPending', c.c_int, [display]),
        ('XConnectionNumber', c.c_int, [display]),
        ('XSendEvent', c.c_int, [display, window, c.c_int, c.c_long, pointer]),
        ('XSync', c.c_int, [display, c.c_int]),
        ('XFree', c.c_int, [pointer]),
        ('XGetWindowAttributes', c.c_int, [display, window, pointer]),
        ('XQueryTree', c.c_int, [display, window, pointer, pointer, pointer, pointer]),
        ('XListProperties', c.POINTER(c.c_ulong), [display, window, pointer]),
        ('XSetErrorHandler', pointer, [ErrorHandler]),
    ):
        function = getattr(x, name)
        function.restype, function.argtypes = result, arguments
    x.XSetErrorHandler(ignore_errors)
    return x


class Keeper:
    def __init__(self):
        self.x = load()
        self.display = self.x.XOpenDisplay(None)
        if not self.display:
            raise SystemExit('No X11 display')
        self.root = self.x.XDefaultRootWindow(self.display)
        self.selection, self.opcode, self.xembed, self.manager = (
            self.x.XInternAtom(self.display, name, 0)
            for name in (b'_NET_SYSTEM_TRAY_S0', b'_NET_SYSTEM_TRAY_OPCODE', b'_XEMBED_INFO', b'MANAGER'))

    def is_icon(self, window):
        attributes = Attributes()
        if not self.x.XGetWindowAttributes(self.display, window, c.byref(attributes)) or attributes.map_state != VIEWABLE:
            return False
        count = c.c_int()
        properties = self.x.XListProperties(self.display, window, c.byref(count))
        if not properties:
            return False
        found = self.xembed in properties[:count.value]
        self.x.XFree(properties)
        return found

    def stray_icons(self):
        root, parent, children, count = c.c_ulong(), c.c_ulong(), c.POINTER(c.c_ulong)(), c.c_uint()
        if not self.x.XQueryTree(self.display, self.root, c.byref(root), c.byref(parent), c.byref(children), c.byref(count)):
            return []
        windows = children[:count.value] if children else []
        if children:
            self.x.XFree(children)
        return [window for window in windows if self.is_icon(window)]

    def dock_strays(self):
        tray = self.x.XGetSelectionOwner(self.display, self.selection)
        if not tray:
            return
        for icon in self.stray_icons():
            event = Event()
            event.client.type = CLIENT_MESSAGE
            event.client.window = tray
            event.client.message_type = self.opcode
            event.client.format = 32
            event.client.data[2] = icon
            self.x.XSendEvent(self.display, tray, 0, 0, c.byref(event))
        self.x.XSync(self.display, 0)

    def relevant(self, event):
        if event.type == REPARENT_NOTIFY:
            return event.reparent.parent == self.root
        return event.type == CLIENT_MESSAGE and event.client.message_type == self.manager

    def run(self):
        self.x.XSelectInput(self.display, self.root, STRUCTURE_NOTIFY | SUBSTRUCTURE_NOTIFY)
        connection = self.x.XConnectionNumber(self.display)
        event, waiting = Event(), True
        while True:
            if not self.x.XPending(self.display):
                ready = select.select([connection], [], [], SETTLE_SECONDS if waiting else None)[0]
                if not ready:
                    self.dock_strays()
                    waiting = False
                    continue
                if not self.x.XPending(self.display):
                    continue
            self.x.XNextEvent(self.display, c.byref(event))
            waiting = self.relevant(event) or waiting


def main():
    directory = Path(os.environ.get('XDG_RUNTIME_DIR', str(Path.home() / '.cache'))) / 'polybar'
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / 'tray-keeper.lock').open('w') as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            return
        Keeper().run()


if __name__ == '__main__':
    main()
