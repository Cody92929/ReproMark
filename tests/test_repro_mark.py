import json

import pytest

from conftest import address


@pytest.fixture
def trial(contract, direct_bob, direct_charlie):
    policy = {"title": "Search latency", "dataset_sha256": "a" * 64,
              "procedure_sha256": "b" * 64, "requirements": ["Complete three warm runs."],
              "metrics": {"latency": 8, "recall": 0},
              "witnesses": [address(direct_bob), address(direct_charlie)],
              "minimum_reruns": 1, "submit_seconds": 60, "review_seconds": 60}
    contract.register_benchmark("search", json.dumps(policy))
    contract.open_trial(0, "baseline", run("c"))
    return contract


def run(artifact, latency=100, recall=900):
    return json.dumps({"artifact_sha256": artifact * 64, "readings": {"latency": latency, "recall": recall},
                       "evidence": ["Procedure log shows three completed warm runs."]})


def rerun(c, vm, witness, artifact="d", **readings):
    with vm.prank(witness):
        return c.submit_rerun(0, run(artifact, **readings))


def assess(c, model, verdict="VALID", line=1):
    digest = json.loads(c.get_trial(0))["baseline_hash"]
    model(verdict, line)
    assert c.assess_baseline(0, digest) == verdict


def test_inclusive_tolerance_and_mixed_outcome(trial, direct_vm, direct_bob, direct_charlie, model, warp):
    a = rerun(trial, direct_vm, direct_bob, latency=108)
    b = rerun(trial, direct_vm, direct_charlie, "e", recall=899)
    warp(60)
    assess(trial, model)
    assert trial.assess_rerun(0, address(direct_bob), a) == "MATCHED"
    with pytest.raises(Exception, match="reviews are pending"):
        trial.finalize_trial(0)
    assert trial.assess_rerun(0, address(direct_charlie), b) == "DIVERGED"
    assert trial.finalize_trial(0) == "MIXED"
    detail = json.loads(trial.get_rerun(0, address(direct_charlie)))
    assert detail["review"]["outside_tolerance"] == ["recall"]


def test_duplicate_artifact_and_baseline_copy_rejected(trial, direct_vm, direct_bob, direct_charlie):
    with pytest.raises(Exception, match="copied baseline"):
        rerun(trial, direct_vm, direct_bob, "c")
    rerun(trial, direct_vm, direct_bob)
    with pytest.raises(Exception, match="duplicate rerun artifact"):
        rerun(trial, direct_vm, direct_charlie)


def test_no_review_before_submission_closes(trial, model):
    with pytest.raises(Exception, match="review is closed"):
        assess(trial, model)


def test_semantic_gate_ignores_numeric_match(trial, direct_vm, direct_bob, model, warp):
    a = rerun(trial, direct_vm, direct_bob)
    warp(60)
    assess(trial, model)
    model("INVALID", 1)
    assert trial.assess_rerun(0, address(direct_bob), a) == "UNQUALIFIED"
    assert direct_vm.run_validator()
    assert not direct_vm.run_validator(leader_result='{"line":1,"verdict":"VALID"}')
    assert trial.finalize_trial(0) == "INSUFFICIENT"


def test_unverified_baseline_and_review_expiry(trial, warp):
    warp(60)
    with pytest.raises(Exception, match="baseline review is pending"):
        trial.finalize_trial(0)
    warp(120)
    assert trial.finalize_trial(0) == "BASELINE_UNVERIFIED"


def test_numeric_drift_is_not_model_controlled(trial, direct_vm, direct_bob, model, warp):
    a = rerun(trial, direct_vm, direct_bob, latency=109)
    warp(60)
    assess(trial, model)
    assert trial.assess_rerun(0, address(direct_bob), a) == "DIVERGED"
    assert trial.finalize_trial(0) == "DIVERGED"
