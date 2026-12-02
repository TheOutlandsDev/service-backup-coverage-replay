"""Run the fictional backup coverage example against its frozen expectations."""

import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from backup_coverage import EvidenceError, reconcile


def unique_fields(pairs):
    document = dict(pairs)
    if len(document) != len(pairs):
        raise EvidenceError("DUPLICATE_JSON_FIELD")
    return document


def read_fixture(name):
    with (ROOT / "fixtures" / name).open(encoding="utf-8") as fixture:
        return json.load(fixture, object_pairs_hook=unique_fields)


def main():
    try:
        observed = reconcile(read_fixture("service-registry.json"), read_fixture("backup-receipts.json"))
        expected = read_fixture("replay.expected.json")
    except EvidenceError as error:
        print(json.dumps({"error": str(error)}), file=sys.stderr)
        return 2
    except (OSError, ValueError):
        print(json.dumps({"error": "FIXTURE_READ_ERROR"}), file=sys.stderr)
        return 2

    print(json.dumps(observed, indent=2))
    if observed != expected:
        print("Observed results differ from the frozen expectations.", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
