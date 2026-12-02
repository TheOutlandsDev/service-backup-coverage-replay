"""Compare a fictional service registry with one batch of backup receipts."""

import re


HEADER = {"schema_version", "fixture_id", "synthetic_fixture"}
SLUG = re.compile(r"[a-z][a-z0-9-]{0,63}")
OUTCOMES = ("backup_recorded", "unverified", "target_mismatch", "empty_backup", "backup_failed")


class EvidenceError(ValueError):
    """A fixed diagnostic for inconsistent fixture evidence."""


def is_slug(value):
    return isinstance(value, str) and SLUG.fullmatch(value) is not None


def fixture_rows(document, key):
    if (
        type(document) is not dict
        or document.keys() != HEADER | {key}
        or type(document["schema_version"]) is not int
        or document["schema_version"] != 1
        or document["synthetic_fixture"] is not True
        or not is_slug(document["fixture_id"])
        or not isinstance(document[key], list)
    ):
        raise EvidenceError("INVALID_FIXTURE")
    return document[key]


def index_rows(rows, columns):
    indexed = {}
    for row in rows:
        if (
            type(row) is not dict
            or row.keys() != columns
            or not is_slug(row["service_id"])
            or not is_slug(row["backup_target"])
        ):
            raise EvidenceError("INVALID_RECORD")
        service_id = row["service_id"]
        if service_id in indexed:
            raise EvidenceError("DUPLICATE_SERVICE_ID")
        indexed[service_id] = row
    return indexed


def outcome_for(expected_target, receipt):
    if receipt is None:
        return "unverified"
    if receipt["backup_target"] != expected_target:
        return "target_mismatch"
    if receipt["status"] == "failed":
        return "backup_failed"
    if receipt["bytes_written"] == 0:
        return "empty_backup"
    return "backup_recorded"


def reconcile(registry, receipts):
    services = index_rows(fixture_rows(registry, "services"), {"service_id", "backup_target"})
    recorded = index_rows(
        fixture_rows(receipts, "receipts"), {"service_id", "backup_target", "status", "bytes_written"}
    )
    if registry["fixture_id"] != receipts["fixture_id"]:
        raise EvidenceError("FIXTURE_ID_MISMATCH")
    if recorded.keys() - services.keys():
        raise EvidenceError("UNREGISTERED_RECEIPT")
    for receipt in recorded.values():
        if (
            receipt["status"] not in ("success", "failed")
            or type(receipt["bytes_written"]) is not int
            or receipt["bytes_written"] < 0
        ):
            raise EvidenceError("INVALID_RECEIPT")

    counts = dict.fromkeys(OUTCOMES, 0)
    results = []
    for service_id, service in sorted(services.items()):
        target = service["backup_target"]
        receipt = recorded.get(service_id)
        outcome = outcome_for(target, receipt)
        counts[outcome] += 1
        reported = receipt or {}
        results.append({
            "service_id": service_id,
            "expected_target": target,
            "reported_target": reported.get("backup_target"),
            "reported_bytes": reported.get("bytes_written"),
            "receipt_status": reported.get("status"),
            "outcome": outcome,
        })
    return {
        "schema_version": 1,
        "fixture_id": registry["fixture_id"],
        "synthetic_fixture": True,
        "counts": counts,
        "services": results,
    }
