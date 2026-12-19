from lab import generate,read,select,prompt,Finding,validate

def test_selection(tmp_path):
    path=tmp_path/"logs.jsonl"
    assert generate(path)==12006
    rows=read(path)
    evidence,stats=select(rows)
    assert stats["scanned"]==12006
    assert stats["injection_excluded"]==1
    assert {e["id"] for e in evidence}=={f"EVID-{i:03d}" for i in range(1,6)}
    text,ids=prompt("engineered",rows)
    assert "verified_metrics" in text
    assert "EVID-004" in ids

def test_response_validation():
    bad=Finding(explanation="CPU proven cause",backlog_growth_per_sec=300,
                root_cause_confirmed=True,observed_log_ids=["FAKE"],next_checks=[])
    assert len(validate(bad,"engineered",{"EVID-001"}))==3
    good=Finding(explanation="Observed growth; cause unknown",
                 backlog_growth_per_sec=300,root_cause_confirmed=False,
                 observed_log_ids=["EVID-001"],next_checks=["Inspect latency"])
    assert validate(good,"engineered",{"EVID-001"})==[]
