"""Native main and floating windows; no model or webpage can execute desktop tools."""
import sys
import threading
from .dependencies import DOWNLOADS, webview2_available
from .server import Server


def run_desktop(port=0, floating=False):
    if sys.platform == 'win32' and not webview2_available():
        import ctypes
        import webbrowser
        answer = ctypes.windll.user32.MessageBoxW(None,
            'Pybe needs Microsoft Edge WebView2 Runtime to display its desktop window.\nOpen the official download page now? Install the Evergreen Runtime, then reopen Pybe.',
            'Pybe — missing desktop runtime', 0x00000004 | 0x00000040)
        if answer == 6:
            webbrowser.open(DOWNLOADS['webview2'])
        return
    try:
        import webview
    except ImportError:
        raise SystemExit('Desktop support is missing. Install with: python -m pip install ".[desktop]". Use --browser only if you want browser mode.')
    server = Server(port)
    base = 'http://127.0.0.1:' + str(server.server_port)
    url = base + '/#' + server.token
    windows = []
    floating_window = [None]
    stopping = [False]

    def open_floating():
        if floating_window[0] is not None:
            floating_window[0].show()
            floating_window[0].restore()
            return {'opened': True}
        window = webview.create_window('Pybe · Floating assistant', base + '/?floating=1#' + server.token,
                                       width=420, height=620, min_size=(340, 400), on_top=True,
                                       background_color='#f5f5ef', text_select=True)
        floating_window[0] = window
        windows.append(window)
        def closed():
            floating_window[0] = None
        window.events.closed += closed
        return {'opened': True}

    server.desktop_action = open_floating
    webview.settings['OPEN_EXTERNAL_LINKS_IN_BROWSER'] = True
    webview.settings['ALLOW_DOWNLOADS'] = True
    webview.settings['ALLOW_FILE_URLS'] = False
    main = webview.create_window('Pybe PA', url, width=1180, height=820, min_size=(720, 550),
                                 background_color='#f5f5ef', text_select=True)
    windows.append(main)
    def closing():
        if not stopping[0]:
            stopping[0] = True
            for window in list(windows):
                if window is not main:
                    try:
                        window.destroy()
                    except Exception:
                        pass
        return True
    main.events.closing += closing
    worker = threading.Thread(target=server.serve_forever, daemon=True)
    worker.start()
    try:
        webview.start(open_floating if floating else None, gui='edgechromium' if sys.platform == 'win32' else None,
                      private_mode=True)
    finally:
        server.shutdown()
        server.server_close()
        worker.join(timeout=5)
