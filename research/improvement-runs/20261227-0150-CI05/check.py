"""Check the framing boundary of the fixed Lean trace comparator."""
import itertools
import os
from pathlib import Path
import subprocess
import tempfile


def check_trace():
    lean = os.environ.get("LEAN", "lean")
    verifier = Path(__file__).with_name("Replay.lean")
    lines = [f'{{"id":{item}}}'.encode() for item in range(540)]
    canonical = b"\n".join(lines) + b"\n"
    cases = {
        "canonical": (canonical, True),
        "no terminal LF": (canonical[:-1], True),
        "CRLF": (canonical.replace(b"\n", b"\r\n"), True),
        "extra blank record": (canonical + b"\n", False),
        "order changed": (b"\n".join([lines[1], lines[0], *lines[2:]]) + b"\n", False),
        "last record absent": (b"\n".join(lines[:-1]) + b"\n", False),
    }
    with tempfile.TemporaryDirectory() as root:
        reference = Path(root) / "ref.jsonl"
        candidate = Path(root) / "candidate.jsonl"
        reference.write_bytes(canonical)
        for case, (contents, expected) in cases.items():
            candidate.write_bytes(contents)
            result = subprocess.run(
                [lean, "--run", str(verifier), str(reference), str(candidate)],
                text=True, capture_output=True, check=False,
            )
            assert "depends on axioms: [propext]" in result.stdout, result
            assert (result.returncode == 0) == expected, (case, result)
            print(f"{case}: lines_equal={expected}, bytes_equal={canonical == contents}")


def check_split():
    cases = separated = 0
    for legs in itertools.product(itertools.product(range(1, 4), ("A", "B")), repeat=3):
        for target in range(1, 10):
            amounts_only = set()
            asset_a = set()
            for mask in range(1, 1 << len(legs)):
                selected = [leg for index, leg in enumerate(legs) if mask & (1 << index)]
                if sum(amount for amount, _ in selected) == target:
                    amounts_only.add(mask)
                    if all(asset == "A" for _, asset in selected):
                        asset_a.add(mask)
            assert asset_a <= amounts_only
            assert (len(asset_a) > 1) <= (len(amounts_only) > 1)
            separated += len(amounts_only) > 1 and len(asset_a) <= 1
            cases += 1
    assert cases == 1944 and separated > 0
    print(f"WCQ-420: cases={cases}, only_line_amount_ambiguous={separated}")


if __name__ == "__main__":
    check_trace()
    check_split()
