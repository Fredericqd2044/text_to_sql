"""PLANPOOL for the Mini-Interact text-ReAct agent.

Reproduces PLANPOOL from "Beyond Correctness: Resolving Underspecification in Agentic
Text-to-SQL" (arXiv 2610.02739v1): Section 4, Algorithm 1, Appendix B ("the base ask(question)
action is masked at the harness level, and user clarification is instead mediated exclusively
through pool_next()") and Appendix C (pool_generate / pool_next / pool_view / pool_drop /
pool_add; each item gets a unique id on insertion). The system note is Figure 12, verbatim.

Pool state is a plain dict stored on each SampleStatus (`status.pool`), so samples never share
state and the pool is saved with the rest of the results.

Mini-Interact adaptations (not in the paper, which uses no action costs):
  * pool_next costs the same as ask (2); pool_generate/view/drop/add cost 0.
  * A masked ask(), a gated submit(), or a pool_next() with nothing pending is not executed and
    costs WRONG_FORMAT_COST, like any other invalid action in the original harness.
  * When the budget is exhausted the original harness forces a final submit; the submission gate
    is lifted in that case so PLANPOOL is not failed by the budget rule alone.
"""
import ast
import json
import re
from typing import Any, Dict, List, Optional, Tuple

# Figure 12 of the paper, verbatim (line breaks from the PDF layout joined).
PLANPOOL_SYSTEM_NOTE = """[SYSTEM NOTE: Follow a POOL-ASK strategy.
1. First, explore the database as much as you need to understand the request.
2. When ready, call pool_generate(<json_array>) with a JSON array of ALL ambiguities you want to clarify. Format:
[{"question": "...", "phrase": "...", "rank": 1}, ...]
Fields:
- "question": the exact clarification question for the user
- "phrase": the ambiguous phrase/term from the request this resolves
- "rank": priority (1 = most important, largest impact on SQL)
3. After pool_generate, call pool_next() each time you are ready to receive the next answer.
4. Between pool_next() calls, you may use these OPTIONAL pool management tools:
- pool_view() -- see the full pool status (all items + answers)
- pool_drop(id, "reason") -- drop a pending item that is now unnecessary
- pool_add({"question": "...", "phrase": "...", "rank": N}) -- add a new item
5. When all pool items are answered or dropped, submit your final SQL.]
"""

# Adaptation: pool_next costs the same as ask; internal pool management is free.
PLANPOOL_ACTION_COSTS = {
    "pool_next": 2,
    "pool_generate": 0,
    "pool_view": 0,
    "pool_drop": 0,
    "pool_add": 0,
}
LOCAL_POOL_ACTIONS = ("pool_generate", "pool_view", "pool_drop", "pool_add")
# Methods that use the pool machinery. "planpool_v1" (planpool_v1.py) and "planpool_fixed"
# (planpool_fixed.py) change only the prompt.
POOL_METHODS = ("planpool", "planpool_v1", "planpool_fixed")


# ----------------------------------------------------------------------------- state
def new_pool() -> Dict[str, Any]:
    return {"generated": False, "next_id": 0, "items": []}


def _ensure(status) -> Dict[str, Any]:
    if getattr(status, "pool", None) is None:
        status.pool = new_pool()
    return status.pool


def pending_items(pool: Dict[str, Any]) -> List[Dict[str, Any]]:
    """Pending items in priority order: rank ascending, then insertion id."""
    items = [it for it in pool["items"] if it["status"] == "pending"]
    return sorted(items, key=lambda it: (it["rank"], it["id"]))


def _insert(pool: Dict[str, Any], question: str, phrase: str, rank: Any) -> Dict[str, Any]:
    try:
        rank = int(rank)
    except (TypeError, ValueError):
        rank = 999  # unranked items go last
    item = {"id": pool["next_id"], "question": str(question).strip(), "phrase": str(phrase or "").strip(),
            "rank": rank, "status": "pending", "answer": None, "drop_reason": None}
    pool["next_id"] += 1
    pool["items"].append(item)
    return item


# ----------------------------------------------------------------------------- parsing
def _call_body(action: str, name: str) -> str:
    m = re.search(rf"{name}\((.*)\)", action, re.DOTALL)
    return m.group(1).strip() if m else ""


def _parse_json_like(raw: str) -> Any:
    """Parse a JSON array/object argument; tolerate one layer of quoting or Python literals."""
    candidates = [raw]
    for q in ('"""', "'''", '"', "'"):
        if raw.startswith(q) and raw.endswith(q) and len(raw) >= 2 * len(q):
            candidates.append(raw[len(q):-len(q)])
    for c in candidates:
        try:
            return json.loads(c)
        except Exception:
            pass
        try:
            v = ast.literal_eval(c)
            if isinstance(v, str):
                return json.loads(v)
            return v
        except Exception:
            pass
    raise ValueError("could not parse JSON argument")


def _item_fields(obj: Any) -> Tuple[str, str, Any]:
    if not isinstance(obj, dict) or not str(obj.get("question", "")).strip():
        raise ValueError('each item must be an object with a non-empty "question"')
    return obj["question"], obj.get("phrase", ""), obj.get("rank", 999)


# ----------------------------------------------------------------------------- rendering
def _fmt_item(it: Dict[str, Any]) -> str:
    s = f'#{it["id"]} [rank {it["rank"]}] [{it["status"]}] (phrase: "{it["phrase"]}") {it["question"]}'
    if it["status"] == "answered":
        s += f"\n    answer: {it['answer']}"
    elif it["status"] == "dropped":
        s += f"\n    drop reason: {it['drop_reason']}"
    return s


def render_pool(pool: Dict[str, Any]) -> str:
    if not pool["generated"]:
        return "Pool not generated yet. Call pool_generate(<json_array>) first."
    pend = pending_items(pool)
    lines = [f"Clarification pool: {len(pend)} pending, {len(pool['items'])} total."]
    lines += [_fmt_item(it) for it in sorted(pool["items"], key=lambda it: it["id"])]
    if pend:
        lines.append(f"Next pool_next() will ask #{pend[0]['id']}.")
    else:
        lines.append("No pending items: you may submit your final SQL.")
    return "\n".join(lines)


# ----------------------------------------------------------------------------- operations
def pool_generate(status, action: str) -> str:
    pool = _ensure(status)
    if pool["generated"]:
        return "Error: the pool was already generated. Use pool_add(...) to add items or pool_drop(...) to remove them."
    try:
        arr = _parse_json_like(_call_body(action, "pool_generate"))
        if isinstance(arr, dict):
            arr = [arr]
        if not isinstance(arr, list):
            raise ValueError("argument must be a JSON array")
        fields = [_item_fields(o) for o in arr]
    except Exception as e:
        return (f'Error: invalid pool_generate argument ({e}). Expected a JSON array like '
                f'[{{"question": "...", "phrase": "...", "rank": 1}}, ...]. The pool was not created.')
    for q, p, r in fields:
        _insert(pool, q, p, r)
    pool["generated"] = True
    return "Pool generated.\n" + render_pool(pool)


def pool_view(status, action: str = "") -> str:
    return render_pool(_ensure(status))


def pool_drop(status, action: str) -> str:
    pool = _ensure(status)
    if not pool["generated"]:
        return "Error: pool not generated yet. Call pool_generate(<json_array>) first."
    body = _call_body(action, "pool_drop")
    m = re.match(r"""\s*['"]?#?(\d+)['"]?\s*(?:,\s*(.*))?$""", body, re.DOTALL)
    if not m:
        return 'Error: expected pool_drop(id, "reason").'
    iid, reason = int(m.group(1)), (m.group(2) or "").strip()
    reason = reason.strip("'\"") if reason else ""
    for it in pool["items"]:
        if it["id"] == iid:
            if it["status"] != "pending":
                return f"Error: item #{iid} is already {it['status']}; only pending items can be dropped."
            it["status"], it["drop_reason"] = "dropped", reason or "(no reason given)"
            return f"Dropped item #{iid}.\n" + render_pool(pool)
    return f"Error: no pool item with id #{iid}."


def pool_add(status, action: str) -> str:
    pool = _ensure(status)
    if not pool["generated"]:
        return "Error: pool not generated yet. Call pool_generate(<json_array>) first."
    try:
        obj = _parse_json_like(_call_body(action, "pool_add"))
        q, p, r = _item_fields(obj)
    except Exception as e:
        return f'Error: invalid pool_add argument ({e}). Expected {{"question": "...", "phrase": "...", "rank": N}}.'
    it = _insert(pool, q, p, r)
    return f"Added item #{it['id']}.\n" + render_pool(pool)


def handle_local_action(status, action: str) -> str:
    """pool_generate / pool_view / pool_drop / pool_add (no user involvement)."""
    name = action.split("(")[0].strip()
    return {"pool_generate": pool_generate, "pool_view": pool_view,
            "pool_drop": pool_drop, "pool_add": pool_add}[name](status, action)


def pop_next(status) -> Optional[Dict[str, Any]]:
    """POPTOP: take the highest-priority pending item; it is marked 'asked' until answered."""
    pool = _ensure(status)
    pend = pending_items(pool)
    if not pool["generated"] or not pend:
        return None
    pend[0]["status"] = "asked"
    return pend[0]


def record_answer(status, item_id: int, answer: str) -> str:
    """Store the simulator's reply and build the observation shown to the agent."""
    pool = _ensure(status)
    it = next(i for i in pool["items"] if i["id"] == item_id)
    it["status"], it["answer"] = "answered", answer
    remaining = len(pending_items(pool))
    return (f"pool_next() asked item #{it['id']} (phrase: \"{it['phrase']}\"): {it['question']}\n"
            f"User's Response: {answer}\n"
            f"[POOL: {remaining} pending item(s) remain.]")


# ----------------------------------------------------------------------------- harness rules
def precheck(status, action: str) -> Optional[str]:
    """Harness rules applied before an action is charged or executed.

    Returns an error observation if the action must NOT execute (charged as an invalid action),
    or None if it may proceed.
    """
    name = action.split("(")[0].strip()
    pool = _ensure(status)
    if name == "ask":
        return ("Error: ask(...) is disabled in this setting. Ask the user only through the clarification pool: "
                "call pool_generate(<json_array>) and then pool_next().")
    if name == "submit" and not getattr(status, "force_submit", False):
        if not pool["generated"]:
            return ("Error: submission rejected. Generate the clarification pool first with pool_generate(<json_array>) "
                    "(an empty array [] if you are certain nothing is ambiguous).")
        pend = pending_items(pool)
        if pend:
            ids = ", ".join(f"#{it['id']}" for it in pend)
            return (f"Error: submission rejected. The clarification pool still has {len(pend)} pending item(s) ({ids}). "
                    f"Ask them with pool_next() or remove them with pool_drop(id, \"reason\") before submitting.\n"
                    + render_pool(pool))
    if name == "pool_next":
        if not pool["generated"]:
            return "Error: pool not generated yet. Call pool_generate(<json_array>) first."
        if not pending_items(pool):
            return "Error: no pending pool items. All items are answered or dropped; you may submit your final SQL."
    return None
