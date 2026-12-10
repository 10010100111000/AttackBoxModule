import argparse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


class Handler(BaseHTTPRequestHandler):
    output_path = "/tmp/callback.log"

    def do_GET(self):
        with open(self.output_path, "a", encoding="utf-8") as handle:
            handle.write(self.path + "\n")
            handle.flush()
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(b"callback received")

    def log_message(self, _format, *_args):
        return


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--bind", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=18080)
    parser.add_argument("--output", default="/tmp/callback.log")
    args = parser.parse_args()
    Handler.output_path = args.output
    ThreadingHTTPServer((args.bind, args.port), Handler).serve_forever()


if __name__ == "__main__":
    main()
