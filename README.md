# Fire AI Assignment: Rules vs Statistics vs LLMs

This repository implements a hybrid architecture combining **Deterministic Rules**, **Statistical Anomaly Detection**, and **LLMs (Gemini 2.5 Flash)** for two core tasks:
- **Project A:** Indian Income-Tax Engine (FY 24-25 & FY 25-26) & Hinglish Prompt Parser
- **Project B:** NYC 311 Data-Quality & Anomaly Detection Layer

## Setup & Installation
1. Install the required dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Create a `.env` file in the root directory and add your Gemini API key:
   ```env
   GEMINI_API_KEY=your_api_key_here
   ```

## How to Run
- **Run Full Pipeline & Verify All Metrics:**
  ```bash
  python run_all.py
  ```
- **Generate Decision Matrix & AI Usage Note:**
  ```bash
  python upgrade_100.py
  ```
- **Run Unit Tests:**
  ```bash
  python -m project_a.test_suite
  ```

## Project Deliverables
- `RESULTS_A.md` & `RESULTS_B.md`: Reproduced metrics and benchmark results.
- `DECISION_MATRIX.md`: Architectural breakdown of when to use Rules, Statistics, or LLMs.
- `AI_USAGE.md`: Log of AI tools used and hallucinations/errors caught during development.
