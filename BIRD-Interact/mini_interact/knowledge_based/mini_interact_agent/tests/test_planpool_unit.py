"""Unit tests for batch_run_bird_interact/planpool.py (no API, no DB).
Run: PYTHONPATH=<agent dir> python tests/test_planpool_unit.py"""
import json
from batch_run_bird_interact import planpool as pp
from batch_run_bird_interact.sample_status import SampleStatus


def S():
    return SampleStatus(idx=0, original_data={})


def test_generate_ordering_and_ids():
    s = S()
    obs = pp.pool_generate(s, 'pool_generate([{"question":"Q-b","phrase":"b","rank":2},'
                              '{"question":"Q-a","phrase":"a","rank":1},{"question":"Q-c","phrase":"c","rank":2}])')
    assert "Pool generated" in obs, obs
    assert [i["id"] for i in s.pool["items"]] == [0, 1, 2]
    assert [i["question"] for i in pp.pending_items(s.pool)] == ["Q-a", "Q-b", "Q-c"]  # rank, then id


def test_generate_argument_variants():
    for arg in ["""'[{"question":"Q","phrase":"p","rank":1}]'""",           # quoted JSON
                """\"\"\"[{"question":"Q","phrase":"p","rank":1}]\"\"\"""",  # triple quoted
                """[{'question':'Q','phrase':'p','rank':1}]""",              # python literal
                """{"question":"Q","phrase":"p","rank":1}"""]:              # single object
        s = S(); pp.pool_generate(s, f"pool_generate({arg})")
        assert len(s.pool["items"]) == 1, arg
    s = S(); pp.pool_generate(s, "pool_generate([])")
    assert s.pool["generated"] and not s.pool["items"]                      # empty pool allowed


def test_generate_errors():
    s = S()
    assert pp.pool_generate(s, "pool_generate(not json)").startswith("Error") and not s.pool["generated"]
    assert pp.pool_generate(s, 'pool_generate([{"phrase":"x"}])').startswith("Error")  # missing question
    pp.pool_generate(s, 'pool_generate([{"question":"Q","rank":1}])')
    assert pp.pool_generate(s, 'pool_generate([{"question":"Q2","rank":1}])').startswith("Error: the pool was already")
    assert len(s.pool["items"]) == 1


def test_next_pop_and_answer():
    s = S()
    pp.pool_generate(s, 'pool_generate([{"question":"Q2","rank":2},{"question":"Q1","rank":1}])')
    it = pp.pop_next(s)
    assert it["question"] == "Q1" and it["status"] == "asked"
    obs = pp.record_answer(s, it["id"], "<s>yes</s>")
    assert "User's Response: <s>yes</s>" in obs and "1 pending" in obs
    assert pp.pop_next(s)["question"] == "Q2"


def test_add_and_drop():
    s = S()
    pp.pool_generate(s, 'pool_generate([{"question":"Q1","rank":1},{"question":"Q2","rank":2}])')
    obs = pp.pool_add(s, 'pool_add({"question":"Qnew","phrase":"n","rank":1})')
    assert "Added item #2" in obs
    assert [i["question"] for i in pp.pending_items(s.pool)] == ["Q1", "Qnew", "Q2"]
    assert "Dropped item #0" in pp.pool_drop(s, 'pool_drop(0, "answered already")')
    assert s.pool["items"][0]["drop_reason"] == "answered already"
    assert pp.pool_drop(s, 'pool_drop(0, "again")').startswith("Error: item #0 is already dropped")
    assert pp.pool_drop(s, 'pool_drop(9, "x")').startswith("Error: no pool item")
    assert "Dropped item #1" in pp.pool_drop(s, "pool_drop('#1')")          # quoted / hashed id, no reason
    assert pp.pool_add(s, "pool_add(oops)").startswith("Error")
    v = pp.pool_view(s)
    assert "[dropped]" in v and "#2" in v and "1 pending" in v


def test_precheck_rules():
    s = S()
    assert pp.precheck(s, "ask('x')").startswith("Error: ask(...) is disabled")
    assert "Generate the clarification pool first" in pp.precheck(s, "submit('SELECT 1')")
    assert pp.precheck(s, "pool_next()").startswith("Error: pool not generated")
    assert pp.precheck(s, "get_schema()") is None
    pp.pool_generate(s, 'pool_generate([{"question":"Q1","rank":1}])')
    assert "1 pending item(s) (#0)" in pp.precheck(s, "submit('SELECT 1')")
    assert pp.precheck(s, "pool_next()") is None
    it = pp.pop_next(s); pp.record_answer(s, it["id"], "a")
    assert pp.precheck(s, "submit('SELECT 1')") is None                    # gate opens
    assert pp.precheck(s, "pool_next()").startswith("Error: no pending")
    # budget-forced submission bypasses the gate (Mini-Interact adaptation)
    s2 = S(); pp.pool_generate(s2, 'pool_generate([{"question":"Q","rank":1}])'); s2.force_submit = True
    assert pp.precheck(s2, "submit('SELECT 1')") is None
    # an empty pool opens the gate immediately
    s3 = S(); pp.pool_generate(s3, "pool_generate([])")
    assert pp.precheck(s3, "submit('SELECT 1')") is None


def test_state_isolation_and_serialisable():
    a, b = S(), S()
    pp.pool_generate(a, 'pool_generate([{"question":"A1","rank":1}])')
    assert b.pool is None and pp.pool_view(b).startswith("Pool not generated")
    pp.pool_generate(b, 'pool_generate([{"question":"B1","rank":1},{"question":"B2","rank":2}])')
    assert len(a.pool["items"]) == 1 and len(b.pool["items"]) == 2
    json.dumps(a.__dict__)  # saved to results.jsonl


if __name__ == "__main__":
    n = 0
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn(); n += 1; print("PASS", name)
    print(f"{n} unit tests passed")
