# INVALID — do not analyse as experimental results
pilot10_v1 (started 2026-12-12 ~16:30 local) is invalid due to API failures. Not a method result.
- OpenRouter returned HTTP 402 from 16:31:37 (≈1 min after launch): the account's credit balance ran out
  (/api/v1/credits: total_credits $0.0087 vs total_usage $0.20). The key's own $50 limit was not the constraint.
- main.py turns failed API calls into the agent's "action" text ("Error: Exception during processing ...
  APIStatusError 402 ..."). These were executed as unknown environment actions and charged budget.
  0/10 tasks finished for either method, so there is no valid success or failure signal.
- Successful calls: baseline agent 33; planpool agent 49 (≈3–5 turns per sample). Spend ≈ $0.055 (key usage delta).
- Stopped manually by the assistant after the 402 errors were found in the logs (see STOPPED_402). All traces are kept unchanged.
