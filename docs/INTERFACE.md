# ReproMark interface

Constructor takes zero arguments. IDs start at zero. JSON inputs and JSON views use strings. Deadlines use Unix seconds.

## Lifecycle

- A benchmark fixes dataset and procedure hashes, requirements, witnesses and per-metric tolerances. Readings are signed integers in the units chosen by the benchmark author.
- An invited witness can submit one rerun per trial. Baseline and rerun artifact digests must be distinct. Digests bind submissions and represent caller attestations.
- The baseline must pass semantic compliance review before reruns can qualify. Reviews cite submitted evidence. The contract computes the metric verdict after a successful review.
- The contract computes absolute deltas and compares them with inclusive tolerances. Enough qualified reruns are required. Matching and divergent qualified runs produce `MIXED`.

## Public methods

- `register_benchmark(reference, config_json)` — transaction
- `open_trial(benchmark_id, reference, baseline_json)` — transaction
- `submit_rerun(trial_id, rerun_json)` — transaction
- `assess_baseline(trial_id, baseline_hash)` — transaction
- `assess_rerun(trial_id, witness, rerun_hash)` — transaction
- `finalize_trial(trial_id)` — transaction
- `counts()` — read
- `get_benchmark(benchmark_id)` — read
- `get_trial(trial_id)` — read
- `get_rerun(trial_id, witness)` — read
