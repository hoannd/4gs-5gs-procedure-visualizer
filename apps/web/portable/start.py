#!/usr/bin/env python3
"""Show this copy of PSIM in the browser. It needs no Internet.

Only this computer can open the page. The program needs Python 3.8 or newer
and no other package. Press Ctrl+C to stop it.
"""

import argparse
import functools
import http.server
import pathlib
import sys
import webbrowser

SITE = pathlib.Path(__file__).resolve().parent / "site"
ADDRESS = "127.0.0.1"
PORT = 8765


class SiteHandler(http.server.SimpleHTTPRequestHandler):
    """Send the files of this copy."""

    # Windows can have another type for `.js`, and a browser then refuses it.
    extensions_map = {  # noqa: RUF012
        ".css": "text/css",
        ".html": "text/html",
        ".js": "text/javascript",
        ".json": "application/json",
        ".md": "text/plain; charset=utf-8",
        "": "application/octet-stream",
    }

    def end_headers(self):
        """Ask the browser to compare its files with this copy each time."""
        self.send_header("Cache-Control", "no-cache")
        super().end_headers()

    def log_message(self, format, *args):  # noqa: A002
        """Write nothing for a request."""


def open_server(port):
    """Listen on the port, or on a free one when a program has it."""
    handler = functools.partial(SiteHandler, directory=str(SITE))
    try:
        return http.server.ThreadingHTTPServer((ADDRESS, port), handler)
    except OSError:
        return http.server.ThreadingHTTPServer((ADDRESS, 0), handler)


def main():
    """Serve the files until the person stops the program."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--port", type=int, default=PORT)
    parser.add_argument(
        "--no-browser", action="store_true", help="only write the address"
    )
    args = parser.parse_args()
    if not (SITE / "index.html").is_file():
        sys.exit("The directory `site` is missing. Unpack the whole ZIP file.")
    with open_server(args.port) as server:
        url = f"http://{ADDRESS}:{server.server_address[1]}/"
        sys.stdout.write(f"PSIM: {url}\nCtrl+C stops it.\n")
        sys.stdout.flush()
        if not args.no_browser:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            sys.stdout.write("\n")


if __name__ == "__main__":
    main()
