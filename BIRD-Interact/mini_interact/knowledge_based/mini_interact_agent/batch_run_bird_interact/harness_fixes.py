"""Shared harness fixes (course project, `--harness_fixes`). Applied identically to every method.

Motivation (dev80_v1): ~38% of failures were final SQL that does not execute, 73-77/80 runs ended in a
forced submit, wrong output-column counts and lost clarified facts recurred, and V1 rarely tested SQL.

  F1 schema in prompt     the DB schema (CREATE TABLE + 3 sample rows, same text get_schema() returns)
                          is appended to the initial prompt, so column names need not be guessed.
  F2 submit checklist     a short note: test the final SQL with execute(), select only requested columns,
                          apply every clarified fact. Same text for all methods.
  F3 pre-submit check     a (non-forced) submit is first run against a fresh DB copy. If it errors / times
                          out it is NOT evaluated: the error is returned and only WRONG_FORMAT_COST is
                          charged. An empty SELECT result is bounced once per sample (resubmitting the same
                          or any query after that is evaluated normally).
  F4 last-good fallback   the harness remembers the agent's last SQL that executed without error. On a
                          forced submit whose SQL fails to execute, or when the agent does not submit once
                          the budget is depleted, that SQL is submitted instead (if any).
  F5 low-budget warning   once remaining budget <= LOW_BUDGET, the next observation carries a note to
                          finalize, with a recap of the user's clarification answers so far.
The reference SQL / test cases are never consulted by any of this.
"""
import re
from typing import List, Optional, Tuple

from src.envs.bird_interact_env.test_case_utils_sqlite.db_utils import execute_queries

LOW_BUDGET = 6.0  # ~ one test execute + one submit + slack

SUBMIT_CHECKLIST = """
[SYSTEM NOTE: Submission checklist.
- Before submit(...), run your final SQL once with execute(...) and check the result: it runs, it is not empty unless that is expected, and it has exactly the columns the user asked for (no extra helper columns), in the requested order.
- Make sure every fact the user told you (formulas, thresholds, filters, grouping, ordering, limits, rounding) appears in the SQL.
- Use only table and column names that exist in the schema below.
- A submitted query that fails to execute is returned to you with the error and is not evaluated (cost 0.2), so fix it and submit again.
- Keep enough budget for a final execute + submit; you will be warned when the budget is low.]
"""


def schema_block(schema_text: str) -> str:
    return ("\n[DATABASE SCHEMA (identical to the output of get_schema(); you do not need to call get_schema())]\n"
            + schema_text.strip() + "\n[END OF DATABASE SCHEMA]\n")


def initial_prompt_suffix(schema_text: str) -> str:
    return SUBMIT_CHECKLIST + schema_block(schema_text)


def dry_run(sql: str, db_path: str, reset_and_reconnect) -> Tuple[bool, Optional[list], str]:
    """Run sql on a freshly reset DB copy. Returns (ok, result, error_message)."""
    conn, _ = reset_and_reconnect(db_path)
    result, error, timeout, msg = execute_queries(sql, db_path, conn, return_error=True)
    if error:
        return False, None, (msg or "").strip() or "SQL execution error"
    if timeout:
        return False, None, "SQL execution timed out (30 s)"
    return True, result, ""


def _strip_notes(obs: str) -> str:
    return re.split(r"\n*\[SYSTEM NOTE:|\n*\[POOL:", obs or "")[0].strip()


def clarification_recap(status) -> List[Tuple[str, str]]:
    """(question, answer) pairs the user has answered so far, from the trace."""
    pairs = []
    pool = getattr(status, "pool", None)
    if pool and pool.get("items"):
        for it in pool["items"]:
            if it.get("status") == "answered" and it.get("answer"):
                pairs.append((it["question"], _strip_notes(it["answer"])))
        return pairs
    for t in status.interaction_history:
        a = t.get("action") or ""
        if a.startswith("ask("):
            q = a[4:-1].strip().strip("\"'")
            o = _strip_notes(t.get("observation") or "")
            if "Response:" in o:
                o = o.split("Response:", 1)[1].strip()
            if o and not o.startswith("Error"):
                pairs.append((q, o))
    return pairs


def format_recap(status, limit: int = 300) -> str:
    pairs = clarification_recap(status)
    if not pairs:
        return ""
    lines = [f"  - Q: {q[:limit]}\n    A: {a[:limit]}" for q, a in pairs]
    return "\nClarifications the user gave (your SQL must reflect all of them):\n" + "\n".join(lines)


def low_budget_note(status) -> str:
    return (f"\n[SYSTEM NOTE: LOW BUDGET ({status.remaining_budget:.1f} left; submit costs 3). Stop exploring and asking. "
            f"Finalize now: execute your final SQL once if you have not, then submit it." + format_recap(status) + "]")


def bounce_error(err: str, status) -> str:
    return ("Error: submission rejected (pre-submit check): your SQL failed to execute and was NOT evaluated.\n"
            f"Database error: {err[:600]}\nFix the query (check table/column names against the schema) and submit again."
            + format_recap(status))


def bounce_empty(status) -> str:
    return ("Error: submission rejected (pre-submit check): your SQL returned 0 rows and was NOT evaluated. "
            "Check filter values (exact spelling/case of categorical values, date formats, thresholds) and join keys. "
            "If an empty result is really intended, submit again and it will be evaluated." + format_recap(status))
