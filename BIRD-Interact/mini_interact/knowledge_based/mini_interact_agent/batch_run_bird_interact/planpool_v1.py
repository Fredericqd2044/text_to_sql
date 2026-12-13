"""PLANPOOL-V1 (course-project methodological variant; NOT part of the paper reproduction).

Prompt-compliance changes only. Tool semantics, costs, ranking (POPTOP), the masked ask(), the
submission gate, budget, models and max_turns are exactly those of `planpool.py` (method "planpool").

What changes versus method "planpool" (paper reproduction = shared base prompt + Figure 12 note):
  1. The base system prompt no longer documents or recommends ask(): the ask() action entry is
     replaced by the pool actions, the two "ASK CLARIFYING QUESTIONS ... ONE QUESTION AT A TIME"
     tips are replaced by one pool tip, and the toy demo uses pool_generate / pool_next / pool_add.
  2. Pool initialization is encouraged early (brief targeted exploration, then pool_generate).
  3. Questions are steered toward exact formulas, business definitions, units, filters/valid
     values, aggregation level and output requirements.
  4. pool_add is encouraged when an answer is vague or incomplete.
  5. When pool_drop / pool_view are useful is explained, without requiring them.
The baseline prompt (method "baseline") and the reproduction prompt (method "planpool") are not
modified by this file.
"""
from experiments.utils.prompts import TemplateReActUserBirdInteract

# ----------------------------------------------------------------------------- system prompt
_TASK_OLD = ("1. Interact with the user to ask clarifying questions to understand their request better or submit "
             "the SQL query to the user.")
_TASK_NEW = ("1. Interact with the user through a clarification pool (pool_generate / pool_next, described below) "
             "to understand their request better, and submit the SQL query to the user.")

_POOL_ACTIONS = """    - action: `pool_generate(json_array)` to create the clarification pool once: a JSON array of ALL questions you want the user to answer.
        - inputs:
            - json_array: [{"question": "...", "phrase": "...", "rank": 1}, ...] ("phrase" = the ambiguous words of the request it resolves; "rank" 1 = largest impact on the SQL). Use [] only if nothing is ambiguous.
        - output: the pool with item ids.
        - cost: 0 cost
    - action: `pool_next()` to send the highest-priority pending pool question to the user.
        - output: the question that was asked and the user's reply.
        - cost: 2 cost
    - action: `pool_add({"question": "...", "phrase": "...", "rank": N})` to add one follow-up question to the pool.
        - cost: 0 cost
    - action: `pool_drop(id, "reason")` to remove a pending item that is no longer needed.
        - cost: 0 cost
    - action: `pool_view()` to list all pool items with their status and answers.
        - cost: 0 cost
"""

_SUBMIT_OLD = "        - output: feedback from user about the submitted SQL.\n        - cost: 3 cost\n"
_SUBMIT_NEW = ("        - output: feedback from user about the submitted SQL.\n        - cost: 3 cost\n"
               "        - note: accepted only after pool_generate(...) has been called and no pool item is pending.\n")

_TIP_FIRST_OLD = ("- First explore the database schema, column meaning and external knowledge to understand available "
                  "tables, columns and user query's involved external knowledge.")
_TIP_FIRST_NEW = ("- Explore briefly and purposefully first (the schema and the external knowledge that matches the request), "
                  "then build the clarification pool early, before running exploratory SQL.")

_TIP_ASK_OLD = ("- FIGURE OUT THE USER'S REAL INTENT BY ASKING CLARIFYING QUESTIONS! IF YOU CANNOT FIGURE OUT THE USER'S "
                "REAL INTENT, YOU WILL PRODUCE WRONG SQL AND CAUSE MILLION DOLLARS LOSS TO OUR COMPANY, THEN YOU WILL BE "
                "FIRED!!! (TO REDUCE COST OF USER PATIENCE, YOU ARE ONLY ALLOWED TO ASK ONE QUESTION AT A TIME.)\n")
_TIP_POOL_NEW = ("- FIGURE OUT THE USER'S REAL INTENT THROUGH THE CLARIFICATION POOL! Anything you cannot read from the "
                 "database (exact formulas, definitions, thresholds, filters, grouping, output columns) must be clarified "
                 "with pool questions; guessing produces wrong SQL.\n")


def _replace_once(text: str, old: str, new: str) -> str:
    assert text.count(old) == 1, f"anchor not found exactly once: {old[:60]!r} (count={text.count(old)})"
    return text.replace(old, new)


def build_v1_system_prompt(template: TemplateReActUserBirdInteract) -> str:
    base = template.get_init_msg()
    s = _replace_once(base, _TASK_OLD, _TASK_NEW)
    start = s.index("    - action: `ask(question)`")
    end = s.index("    - action: `submit(sql)`")
    s = s[:start] + _POOL_ACTIONS + s[end:]
    s = _replace_once(s, _SUBMIT_OLD, _SUBMIT_NEW)
    s = _replace_once(s, _TIP_FIRST_OLD, _TIP_FIRST_NEW)
    assert s.count(_TIP_ASK_OLD) == 2, "expected the duplicated ask tip twice"
    s = s.replace(_TIP_ASK_OLD + _TIP_ASK_OLD, _TIP_POOL_NEW)
    assert "ask(" not in s and "ASK ONE QUESTION" not in s
    return s


# ----------------------------------------------------------------------------- demo
# Same toy task as the original demo; observations follow the exact formats produced by planpool.py.
V1_DEMO = """### A TOY Example Interaction ###

User's Question: Find several calibrated alien signals detected by the observatory during the full moon phase. Show their information.

<thought>
This query seems ambiguous. I first need the relevant tables and the external knowledge that matches the request, then I will put every open point into the clarification pool.
</thought>
<interaction_object>
Environment
</interaction_object>
<action>
get_schema()
</action>

Observation: Database schema showing tables: Observatories(ObservID, ObservStation, ObservDate, LunarStage, Signal), Signals(SignalID, SignalType, SignalStrength)...

<thought>
LunarStage probably encodes the moon phase. "Calibrated alien signals" may be defined in the external knowledge.
</thought>
<interaction_object>
Environment
</interaction_object>
<action>
get_all_external_knowledge_names()
</action>

Observation: ["Alien Signal Classification", "Lunar Phase Effects", "Calibrated Signal"]

<thought>
"Calibrated Signal" matches the request. Let me read its definition.
</thought>
<interaction_object>
Environment
</interaction_object>
<action>
get_knowledge_definition('Calibrated Signal')
</action>

Observation: {
  "id": 3,
  "knowledge": "Calibrated Signal",
  "description": "Definition of calibrated signal",
  "definition": "Those signal with strength > 10."
}

<thought>
The knowledge base defines "calibrated" (strength > 10). What I cannot read from the database: how many results "several" means and how to order them, which output columns "their information" means, and how "full moon phase" maps to LunarStage values. I will put all of them into the pool now, most important first.
</thought>
<interaction_object>
Environment
</interaction_object>
<action>
pool_generate([{"question": "How many signals do you want ('several'), and in what order?", "phrase": "several", "rank": 1}, {"question": "Which output columns should be shown for each signal?", "phrase": "their information", "rank": 2}, {"question": "Should 'full moon phase' include only LunarStage = 'Full', or also the gibbous phases?", "phrase": "full moon phase", "rank": 3}])
</action>

Observation: Pool generated.
Clarification pool: 3 pending, 3 total.
#0 [rank 1] [pending] (phrase: "several") How many signals do you want ('several'), and in what order?
#1 [rank 2] [pending] (phrase: "their information") Which output columns should be shown for each signal?
#2 [rank 3] [pending] (phrase: "full moon phase") Should 'full moon phase' include only LunarStage = 'Full', or also the gibbous phases?
Next pool_next() will ask #0.

<thought>
The pool is ready. I ask the most important item first.
</thought>
<interaction_object>
User
</interaction_object>
<action>
pool_next()
</action>

Observation: pool_next() asked item #0 (phrase: "several"): How many signals do you want ('several'), and in what order?
User's Response: Just the strongest few.
[POOL: 2 pending item(s) remain.]

<thought>
The answer is vague: "few" is not an exact number. I add a precise follow-up before writing SQL.
</thought>
<interaction_object>
Environment
</interaction_object>
<action>
pool_add({"question": "Exactly how many signals: the top 3 by signal strength, descending?", "phrase": "several", "rank": 1})
</action>

Observation: Added item #3.
Clarification pool: 3 pending, 4 total.
#0 [rank 1] [answered] (phrase: "several") How many signals do you want ('several'), and in what order?
    answer: Just the strongest few.
#1 [rank 2] [pending] (phrase: "their information") Which output columns should be shown for each signal?
#2 [rank 3] [pending] (phrase: "full moon phase") Should 'full moon phase' include only LunarStage = 'Full', or also the gibbous phases?
#3 [rank 1] [pending] (phrase: "several") Exactly how many signals: the top 3 by signal strength, descending?
Next pool_next() will ask #3.

<thought>
The follow-up has rank 1, so it is asked next.
</thought>
<interaction_object>
User
</interaction_object>
<action>
pool_next()
</action>

Observation: pool_next() asked item #3 (phrase: "several"): Exactly how many signals: the top 3 by signal strength, descending?
User's Response: Yes, three, strongest first.
[POOL: 2 pending item(s) remain.]

<thought>
The number and order are now exact. Next pending item.
</thought>
<interaction_object>
User
</interaction_object>
<action>
pool_next()
</action>

Observation: pool_next() asked item #1 (phrase: "their information"): Which output columns should be shown for each signal?
User's Response: I just want the signal id.
[POOL: 1 pending item(s) remain.]

<thought>
Output column is clear. One item remains.
</thought>
<interaction_object>
User
</interaction_object>
<action>
pool_next()
</action>

Observation: pool_next() asked item #2 (phrase: "full moon phase"): Should 'full moon phase' include only LunarStage = 'Full', or also the gibbous phases?
User's Response: Only 'Full'.
[POOL: 0 pending item(s) remain.]

<thought>
All pool items are answered:
1. Join Observatories and Signals
2. LunarStage = 'Full'
3. SignalStrength > 10 (knowledge "Calibrated Signal")
4. Top 3 by SignalStrength descending, only the signal id
</thought>
<interaction_object>
Environment
</interaction_object>
<action>
execute("SELECT s.SignalID FROM Observatories o JOIN Signals s ON o.Signal = s.SignalID WHERE o.LunarStage = 'Full' AND s.SignalStrength > 10 ORDER BY s.SignalStrength DESC LIMIT 3")
</action>

Observation: [(12,), (11,), (10,)]

<thought>
The result matches every clarified requirement. Let me submit.
</thought>
<interaction_object>
User
</interaction_object>
<action>
submit("SELECT s.SignalID FROM Observatories o JOIN Signals s ON o.Signal = s.SignalID WHERE o.LunarStage = 'Full' AND s.SignalStrength > 10 ORDER BY s.SignalStrength DESC LIMIT 3")
</action>

Observation: Your SQL is correct!
...

### END OF TOY EXAMPLE INTERACTION ###
"""

# ----------------------------------------------------------------------------- strategy note
V1_SYSTEM_NOTE = """[SYSTEM NOTE: Follow a POOL-ASK strategy.
1. Explore briefly first: usually get_schema() plus the external-knowledge names/definitions that match terms in the request (a few actions). Then call pool_generate before running exploratory SQL; you can keep exploring afterwards.
2. pool_generate(<json_array>) with ALL ambiguities you want to clarify. Format:
[{"question": "...", "phrase": "...", "rank": 1}, ...]
Fields:
- "question": the exact clarification question for the user
- "phrase": the ambiguous phrase/term from the request this resolves
- "rank": priority (1 = most important, largest impact on SQL)
Ask about what you cannot read from the database:
- exact formulas, including constants and units (e.g. "Is X = A / (B * 10)?")
- business definitions and thresholds of named concepts that are missing or unclear in the external knowledge
- filters and their valid values (which rows count, how a category is matched)
- aggregation level and grouping (per row, per entity, overall)
- output requirements: which columns, order, limit, rounding
One concrete question per item; proposing your best guess for the user to confirm or correct is fine.
3. Call pool_next() each time you are ready for the next answer (it asks the highest-ranked pending item; cost 2).
4. If an answer is vague or incomplete (for example it names the inputs of a formula but not the formula, or uses words like "few", "adjusted" or "recent"), call pool_add({"question": "...", "phrase": "...", "rank": N}) with a precise follow-up instead of guessing.
5. Optional, free pool management:
- pool_drop(id, "reason") when a pending item is already answered by another answer or by the database
- pool_view() only if you lose track of which items are pending or answered
6. Submission is accepted only after pool_generate and when no item is pending. Keep enough budget to execute and submit your SQL.]
"""


def build_initial_prompt_v1(template: TemplateReActUserBirdInteract, query_msg: str, budget_prompt: str) -> str:
    return build_v1_system_prompt(template) + V1_DEMO + "\n" + V1_SYSTEM_NOTE + "\n" + query_msg + budget_prompt
