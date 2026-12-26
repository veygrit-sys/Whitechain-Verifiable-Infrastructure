"""Offline one-process adapter for the pinned full packet codec."""
import json
from pathlib import Path
import sys

from codec import LIMIT, load, read_pinned, run


def main():
    assert not sys.flags.optimize
    read_pinned(Path(__file__).with_name("codec.py"), "38d006ff08afbbbb39b048993db8590fbc65562f")
    proof = load(sys.argv[1])
    while line := sys.stdin.buffer.readline(2 * LIMIT + 2):
        if len(line) > 2 * LIMIT + 1 or not line.endswith(b"\n"):
            raise SystemExit(2)
        try:
            output = run(proof, json.loads(line))
        except Exception:
            print("reject", flush=True)
        else:
            print(json.dumps(output), flush=True)


if __name__ == "__main__":
    main()
