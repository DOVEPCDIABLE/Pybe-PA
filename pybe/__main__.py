import argparse
import threading
import webbrowser
from .server import Server


def main():
    parser = argparse.ArgumentParser(description="Pybe PA — your local personal assistant")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--no-browser", action="store_true")
    args = parser.parse_args()
    server = Server(args.port)
    url = "http://127.0.0.1:" + str(server.server_port) + "/#" + server.token
    print("Pybe PA is running. Open this private launch URL:\n" + url, flush=True)
    print("Press Ctrl+C to stop. Data: " + str(server.assistant.home), flush=True)
    if not args.no_browser:
        threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
