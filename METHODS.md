# Methods

The [fictional registry](fixtures/service-registry.json) defines each service and its expected backup target. The [receipt batch](fixtures/backup-receipts.json) records the target, reported status, and byte count for each service that has a receipt. The checker joins by service ID, then compares the declared targets.

| Service | Receipt evidence | Expected result |
| --- | --- | --- |
| Catalog | Matching target, success, 4,096 bytes | `backup_recorded` |
| Notes | No receipt in the batch | `unverified` |
| Queue | Success with 512 bytes for a different target | `target_mismatch` |
| Status | Matching target and success with zero bytes | `empty_backup` |

The checker requires both inputs to declare the same fictional fixture ID and schema version. It rejects duplicate service IDs, receipts for unregistered services, and invalid byte counts. A matching receipt with an explicit failure status is reported as `backup_failed`. The runner compares the observed report with the [frozen result](fixtures/replay.expected.json).

`backup_recorded` means the supplied receipt reports success for the expected target with a positive byte count. A restore test is needed to verify recoverability. The replay reads the two JSON inputs and reports what they say about coverage for this batch.
