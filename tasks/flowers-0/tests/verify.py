"""The actual verifier is installed only after the buyer has finished."""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from marketlab.engine import Market, world


def verify():
    m = Market(json.loads(Path(__file__).with_name("case.json").read_text()))
    if json.loads(Path("/srv/market/market.json").read_text()) != world(m.case):
        raise RuntimeError(
            "The container does not match the expected market. Discard this trial."
        )
    for obj in json.loads(Path("/srv/market/journal.json").read_text()):
        m.step(obj)
    result = m.grade()
    print(json.dumps(result))
    return int(result["verified"])


if __name__ == "__main__":
    try:
        score = verify()
    except (ValueError, KeyError, TypeError, OSError):
        print("No valid submission.")
        score = 0
    Path("/logs/verifier/reward.txt").write_text(str(score) + "\n")
