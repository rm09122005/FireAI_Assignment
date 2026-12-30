# Decision Matrix — Rules vs Statistics vs LLM

- Project A Tax Math & Marginal Relief -> Rule (100% rupee-exact, 0.04 ms, $0 cost, auditable)
- Project A Hinglish & Ambiguity Parser -> LLM (handles messy Hinglish & clarifies missing fields)
- Project A Annual Budget Migration -> Hybrid (LLM drafts code + 200-case unit test gate)
- Project B Schema/Types/Dates/Lat-Lon/Temporal -> Rule (100% accuracy, 0% false alarms at scale)
- Project B Agency Null Spikes & Near-Dups -> Statistical (adapts to baselines without brittle thresholds)
- Project B Resolution vs Status Contradiction -> LLM (semantic accuracy on pre-filtered 0.2% rows)
