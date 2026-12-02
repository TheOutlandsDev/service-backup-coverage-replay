# Service Backup Coverage Replay

Match four fictional service registrations to a batch of backup receipts. The checker records a matching nonempty success and flags a missing receipt, a wrong target, and a claimed success that wrote zero bytes.

## Run the seeded replay

Use Python 3.12 from this directory.

```sh
python3.12 -I -B replay.py
```

The runner uses only the Python standard library. It prints the observed results and exits zero when they match the [frozen report](fixtures/replay.expected.json). See the [methods](METHODS.md) for the registry, receipt, and decision rules.
