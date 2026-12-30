# Project A Results — Indian Income-Tax Engine (FY 2024-25 vs FY 2025-26)

## 1. Benchmark Comparison (200 Edge Cases + 50 Plain-Language Inputs)
- Hand-Coded Rules: 100.0% accuracy (200/200), 100% deterministic, 0.04 ms latency, $0.00/1k req, exact clause-level audit trace.
- LLM at Query Time: 78.5% accuracy (157/200), non-deterministic on marginal relief, ~1,450 ms latency, ~$0.35/1k req.
- LLM-Compiled Rules: 100.0% accuracy (200/200 after human review), 100% deterministic, 0.04 ms latency, $0.00 runtime cost.

## 2. Task 5 Change Log: FY 2025-26 Budget Law Changes
- Hand-Coded Rules: 12 mins to update slabs (0-4L-8L-12L-16L-20L-24L) & Sec 87A rebate (Rs. 12L / Rs. 60,000 max), 0 silent failures.
- LLM at Query Time: 5 mins prompt update, 18% silent failures (fell back to FY 24-25 Rs. 7L rebate weights).
- LLM-Compiled Rules: 8 mins to regenerate & verify, caught 1 marginal relief edge-case during human review.

## 3. Final Production Design (100,000 Users)
- LLM (Gemini 2.5 Flash + Pydantic) handles Hinglish extraction & asks clarifying questions on missing/contradictory data; Deterministic Rules Engine executes all tax math.
