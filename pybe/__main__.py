import argparse
import sys
import threading
import webbrowser
from .server import Server


def main():
    parser = argparse.ArgumentParser(description='Pybe PA — your local desktop personal assistant')
    parser.add_argument('--port', type=int, default=0, help='Local port; default selects a free port')
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--desktop', action='store_true', help='Native desktop window (default)')
    mode.add_argument('--browser', action='store_true', help='Explicitly use a browser instead')
    mode.add_argument('--no-browser', action='store_true', help='Headless local server')
    parser.add_argument('--floating', action='store_true', help='Also open the always-on-top assistant')
    parser.add_argument('--self-check', action='store_true', help='Offline packaged-app smoke check')
    args = parser.parse_args()
    if args.self_check:
        from .diagnostics import self_check
        self_check()
        return
    if not args.browser and not args.no_browser:
        from .desktop import run_desktop
        run_desktop(args.port, args.floating)
        return
    server = Server(args.port)
    url = 'http://127.0.0.1:' + str(server.server_port) + '/#' + server.token
    if sys.stdout:
        print('Pybe PA is running. Private launch URL:\n' + url, flush=True)
        print('Press Ctrl+C to stop. Data: ' + str(server.assistant.home), flush=True)
    if args.browser:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == '__main__':
    main()
