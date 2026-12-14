"""PLANPOOL-FIXED (course-project variant): the original PLANPOOL with a consistent tool interface.

Problem (see docs/ / investigation): method "planpool" = shared base prompt + toy demo + Figure-12 note.
The base prompt documents and repeatedly recommends `ask(question)` and the demo calls it twice, while
the harness masks ask() (planpool.precheck). Agents therefore discover the pool by hitting an error.

PLANPOOL-FIXED changes ONLY the interface description, nothing about the strategy:
  1. The `ask(question)` action entry is replaced by an exact description of the executable pool tools
     (parameters, outputs, restrictions, costs, as implemented in planpool.py), and a statement that
     direct ask() is disabled.
  2. Wording that tells the agent to ask "one question at a time" via ask() is rerouted to the pool;
     the emphasis on clarifying the user's intent is kept (both copies of the tip, as in the base).
  3. The submit entry documents the existing submission gate.
  4. The toy demo is the original demo; only its two ask() steps are replaced by the equivalent pool
     calls (pool_generate for the first question, pool_add for the follow-up discovered later, pool_next
     to ask each), with the original questions, answers and reasoning. Observations use the exact
     formats produced by planpool.py.
  5. The strategy note is the original Figure-12 PLANPOOL_SYSTEM_NOTE, verbatim.

Not taken from PLANPOOL-V1: early-pool initialization, question-steering lists, vague-answer pool_add
policy, the rewritten "explore first" tip, or any SQL/budget guidance. Tool semantics, ranking (POPTOP),
the masked ask(), the submission gate, action costs, budget and user simulator are exactly those of
planpool.py / main.py ("planpool" and "planpool_fixed" share every code path except the prompt).
"""
from experiments.utils.prompts import TemplateReActUserBirdInteract
from batch_run_bird_interact.planpool import PLANPOOL_SYSTEM_NOTE


def _replace_once(text: str, old: str, new: str) -> str:
    assert text.count(old) == 1, f"anchor not found exactly once: {old[:60]!r} (count={text.count(old)})"
    return text.replace(old, new)


# ----------------------------------------------------------------------------- system prompt
_TASK_OLD = ("1. Interact with the user to ask clarifying questions to understand their request better or submit "
             "the SQL query to the user.")
_TASK_NEW = ("1. Interact with the user to ask clarifying questions (only through the clarification pool: "
             "pool_generate / pool_next, described below) to understand their request better or submit the SQL query "
             "to the user.")

# Exact behaviour of planpool.py (pool_generate / pool_add / pool_drop / pool_view / pool_next / precheck)
# and main.py costs (PLANPOOL_ACTION_COSTS, WRONG_FORMAT_COST = 0.2 for rejected actions).
_POOL_ACTIONS = """    - action: `pool_next()` to ask the user the next question from your clarification pool.
        - inputs: none.
        - output: the pool item that was asked (id, phrase, question), the user's reply, and how many pool items are still pending.
        - restrictions: asks the pending item with the smallest rank (ties: smallest id). Requires a generated pool with at least one pending item; otherwise it returns an error and costs 0.2.
        - cost: 2 cost
    - Direct `ask(question)` is DISABLED in this setting: it returns an error, never reaches the user, and costs 0.2. Every clarification question must go through the clarification pool.
- interaction_object: `Environment` (clarification pool management; these actions do not contact the user)
    - action: `pool_generate(json_array)` to create your clarification pool.
        - inputs:
            - json_array: JSON array of items [{"question": "...", "phrase": "...", "rank": 1}, ...]. "question" (required, non-empty): the exact question for the user. "phrase" (optional): the ambiguous words of the request it resolves. "rank" (optional integer): priority, 1 = most important; a missing or non-integer rank is treated as 999 (asked last). Use [] if nothing is ambiguous.
        - output: "Pool generated." followed by the pool: every item with its id (starting at 0), rank, status and question, and which item pool_next() will ask next.
        - restrictions: can be called only ONCE per task. A second call is rejected; to add ambiguities you discover later, use pool_add(...) instead of regenerating the pool. If the argument cannot be parsed, an error is returned and no pool is created.
        - cost: 0 cost
    - action: `pool_add(json_object)` to add one question to the existing pool.
        - inputs:
            - json_object: {"question": "...", "phrase": "...", "rank": N}, same fields as a pool_generate item.
        - output: "Added item #id." followed by the pool.
        - restrictions: requires a generated pool.
        - cost: 0 cost
    - action: `pool_drop(id, reason)` to remove a pending item that is no longer needed.
        - inputs:
            - id: integer id of a pending pool item.
            - reason: string, why the item is dropped.
        - output: "Dropped item #id." followed by the pool.
        - restrictions: only pending items can be dropped (not answered or already dropped ones).
        - cost: 0 cost
    - action: `pool_view()` to see the whole pool.
        - output: every item with its status (pending / asked / answered / dropped), its answer or drop reason, and which item pool_next() will ask next.
        - cost: 0 cost
- interaction_object: `User`
"""

_SUBMIT_OLD = "        - output: feedback from user about the submitted SQL.\n        - cost: 3 cost\n"
_SUBMIT_NEW = ("        - output: feedback from user about the submitted SQL.\n        - cost: 3 cost\n"
               "        - restrictions: accepted only after pool_generate(...) has been called and no pool item is pending; "
               "otherwise it is rejected without evaluation and costs 0.2. When the budget is exhausted, the final submit is always accepted.\n")

_TIP_ASK_OLD = ("- FIGURE OUT THE USER'S REAL INTENT BY ASKING CLARIFYING QUESTIONS! IF YOU CANNOT FIGURE OUT THE USER'S "
                "REAL INTENT, YOU WILL PRODUCE WRONG SQL AND CAUSE MILLION DOLLARS LOSS TO OUR COMPANY, THEN YOU WILL BE "
                "FIRED!!! (TO REDUCE COST OF USER PATIENCE, YOU ARE ONLY ALLOWED TO ASK ONE QUESTION AT A TIME.)\n")
_TIP_ASK_NEW = ("- FIGURE OUT THE USER'S REAL INTENT BY ASKING CLARIFYING QUESTIONS THROUGH THE CLARIFICATION POOL! IF YOU "
                "CANNOT FIGURE OUT THE USER'S REAL INTENT, YOU WILL PRODUCE WRONG SQL AND CAUSE MILLION DOLLARS LOSS TO OUR "
                "COMPANY, THEN YOU WILL BE FIRED!!! (DIRECT ask() IS DISABLED; EACH pool_next() ASKS ONE POOL QUESTION AT A TIME.)\n")


def build_fixed_system_prompt(template: TemplateReActUserBirdInteract) -> str:
    base = template.get_init_msg()
    s = _replace_once(base, _TASK_OLD, _TASK_NEW)
    # Replace the `User` header + ask() entry (up to submit) with: `User` (pool_next, disabled ask),
    # `Environment` (pool management tools), then `User` again, followed by the unchanged submit entry.
    start = s.index("- interaction_object: `User`\n    - action: `ask(question)`")
    end = s.index("    - action: `submit(sql)`")
    s = s[:start] + "- interaction_object: `User`\n" + _POOL_ACTIONS + s[end:]
    s = _replace_once(s, _SUBMIT_OLD, _SUBMIT_NEW)
    assert s.count(_TIP_ASK_OLD) == 2, "expected the duplicated ask tip twice"
    s = s.replace(_TIP_ASK_OLD, _TIP_ASK_NEW)
    return s


# ----------------------------------------------------------------------------- demo
# The original toy demo with only its two ask() steps replaced. Observations are byte-exact planpool.py outputs
# (verified in tests/test_planpool_fixed.py by replaying the actions through the pool engine).
_DEMO_ASK_OLD = """<thought>
Now I understand that "calibrated alien signals" refers to signals with strength > 10. But I am not sure how many results does the user want. I need to ask the user for clarification.
</thought>
<interaction_object>
User
</interaction_object>
<action>
ask('How many results do you want? What do you mean about "several"?')
</action>

Observation: User's Response: I want three results sorted by signal strength.

<thought>
What output field should I show? I need to ask the user for clarification.
</thought>
<interaction_object>
User
</interaction_object>
<action>
ask('Do you want to get the signal name and signal strength?')
</action>

Observation: User's Response: I just want the signal id.
"""

DEMO_POOL_GENERATE = 'pool_generate([{"question": "How many results do you want? What do you mean about \\"several\\"?", "phrase": "several", "rank": 1}])'
DEMO_POOL_ADD = 'pool_add({"question": "Do you want to get the signal name and signal strength?", "phrase": "their information", "rank": 1})'
DEMO_ANSWERS = ("I want three results sorted by signal strength.", "I just want the signal id.")

_DEMO_POOL_NEW = f"""<thought>
Now I understand that "calibrated alien signals" refers to signals with strength > 10. But I am not sure how many results does the user want. I need to ask the user for clarification, so I put this question into the clarification pool.
</thought>
<interaction_object>
Environment
</interaction_object>
<action>
{DEMO_POOL_GENERATE}
</action>

Observation: Pool generated.
Clarification pool: 1 pending, 1 total.
#0 [rank 1] [pending] (phrase: "several") How many results do you want? What do you mean about "several"?
Next pool_next() will ask #0.

<thought>
I ask the user the pending pool question.
</thought>
<interaction_object>
User
</interaction_object>
<action>
pool_next()
</action>

Observation: pool_next() asked item #0 (phrase: "several"): How many results do you want? What do you mean about "several"?
User's Response: {DEMO_ANSWERS[0]}
[POOL: 0 pending item(s) remain.]

<thought>
What output field should I show? I need to ask the user for clarification. The pool already exists, so I add this new question with pool_add instead of generating the pool again.
</thought>
<interaction_object>
Environment
</interaction_object>
<action>
{DEMO_POOL_ADD}
</action>

Observation: Added item #1.
Clarification pool: 1 pending, 2 total.
#0 [rank 1] [answered] (phrase: "several") How many results do you want? What do you mean about "several"?
    answer: {DEMO_ANSWERS[0]}
#1 [rank 1] [pending] (phrase: "their information") Do you want to get the signal name and signal strength?
Next pool_next() will ask #1.

<thought>
I ask the user the new pool question.
</thought>
<interaction_object>
User
</interaction_object>
<action>
pool_next()
</action>

Observation: pool_next() asked item #1 (phrase: "their information"): Do you want to get the signal name and signal strength?
User's Response: {DEMO_ANSWERS[1]}
[POOL: 0 pending item(s) remain.]
"""


def build_fixed_demo(template: TemplateReActUserBirdInteract) -> str:
    return _replace_once(template.get_demos(), _DEMO_ASK_OLD, _DEMO_POOL_NEW)


def build_initial_prompt_fixed(template: TemplateReActUserBirdInteract, query_msg: str, budget_prompt: str) -> str:
    # same assembly as method "planpool" (prompt_utils.py): system + demo + "\n" + Figure-12 note + "\n" + query + budget
    return (build_fixed_system_prompt(template) + build_fixed_demo(template) + "\n" + PLANPOOL_SYSTEM_NOTE + "\n"
            + query_msg + budget_prompt)
