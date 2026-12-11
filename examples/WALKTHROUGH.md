# ReproMark walkthrough

Serialize the matching object or array from `scenario.json` as a JSON string for each `_json` input. Use separate test accounts where called for.

1. Register a benchmark with the example configuration and real witness addresses. Open a trial with the sample baseline.
2. The two witnesses submit distinct rerun artifacts before the cutoff. Save the returned rerun hashes.
3. After submission closes, assess the baseline by digest. Call `assess_rerun` for both witnesses.
4. Call `finalize_trial`. If all dossiers pass the procedure review, the samples produce an inclusive latency match and a recall divergence, yielding `MIXED`.
