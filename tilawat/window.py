"""The window of the app, made with what the computer already has: a Chromium browser without its tabs and address bar, or the
WebKit of the system. Nothing is installed for it. It runs in its own process: 0 is a window that was closed, else there was none.
"""
import ctypes
import ctypes.util
import os
import shutil
import subprocess
import sys

BROWSERS = ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "brave-browser", "brave", "microsoft-edge", "microsoft-edge-stable", "vivaldi")
SIZE = 1240, 820


def browser():
    return next(filter(None, map(shutil.which, BROWSERS)), None)


def webkit():
    """GTK, WebKit, and what plays mp3 and mp4 in it; None when one is not there"""
    try:
        gst = ctypes.CDLL("libgstreamer-1.0.so.0")
        gst.gst_init_check(None, None, None)
        gst.gst_element_factory_find.restype = ctypes.c_void_p
        for players in (("mpg123audiodec", "avdec_mp3"), ("avdec_h264", "openh264dec", "vah264dec")):
            if not any(gst.gst_element_factory_find(p.encode()) for p in players):
                return None
        try:
            web = ctypes.CDLL("libwebkit2gtk-4.1.so.0")
        except OSError:
            web = ctypes.CDLL("libwebkit2gtk-4.0.so.37")
        if (web.webkit_get_major_version(), web.webkit_get_minor_version()) < (2, 44):  # older ones do not know the colours of the page
            return None
        return ctypes.CDLL("libgtk-3.so.0"), web, ctypes.CDLL("libgobject-2.0.so.0")
    except OSError:
        return None


def open_webkit(libs, url, icon):
    os.environ.setdefault("WEBKIT_DISABLE_DMABUF_RENDERER", "1")  # else the window stays empty with some Nvidia cards
    gtk, web, gobject = libs
    p = ctypes.c_void_p
    ctypes.CDLL("libglib-2.0.so.0").g_set_prgname(b"rattil")
    if not gtk.gtk_init_check(None, None):
        return 1
    gtk.gtk_window_new.restype = web.webkit_web_view_new.restype = p
    window, view = p(gtk.gtk_window_new(0)), p(web.webkit_web_view_new())
    gtk.gtk_window_set_title(window, "رتّل".encode())
    gtk.gtk_window_set_default_size(window, *SIZE)
    gtk.gtk_window_set_icon_from_file(window, icon.encode(), None)
    gtk.gtk_container_add(window, view)
    closed = ctypes.CFUNCTYPE(None, p, p)(lambda *_: gtk.gtk_main_quit())
    gobject.g_signal_connect_data(window, b"destroy", closed, None, None, 0)
    web.webkit_web_view_load_uri(view, url.encode())
    gtk.gtk_widget_show_all(window)
    gtk.gtk_main()
    return 0


def main():
    url, icon, store = (os.environ[k] for k in ("RATTIL_URL", "RATTIL_ICON", "RATTIL_STORE"))
    if program := browser():
        # Its own store keeps it apart from the person's browser, and makes the program end with the window
        code = subprocess.run([program, f"--app={url}", f"--user-data-dir={store}", "--window-size=%d,%d" % SIZE, "--class=rattil",
                               "--no-first-run", "--no-default-browser-check", "--disable-sync",
                               "--disable-background-networking", "--disable-component-update", "--disable-features=Translate"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode
        if code == 0:
            return 0
    libs = webkit()
    return open_webkit(libs, url, icon) if libs else 1


if __name__ == "__main__":
    if "--check" in sys.argv:
        sys.exit(0 if browser() or webkit() else 1)
    sys.exit(main())
