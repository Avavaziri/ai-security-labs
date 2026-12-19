import argparse

from . import db, server

parser = argparse.ArgumentParser(prog="python -m app", description="Run the AI Security Labs practice app.")
parser.add_argument("--port", type=int, default=8001, help="port on 127.0.0.1 (default 8001)")
parser.add_argument("--reset", action="store_true", help="put the practice data back as it started, then exit")
args = parser.parse_args()

if args.reset:
    db.reset()
    print("Practice data reset.")
else:
    server.run(args.port)
