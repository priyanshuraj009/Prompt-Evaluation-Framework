# 📊 Prompt Evaluation & Response Scoring Framework

A lightweight "LLM-as-judge" framework: define a set of prompts + evaluation
criteria, automatically generate responses, score them on multiple quality
dimensions, and view results in an interactive dashboard. Runs entirely on
Google Gemini's **free tier**.

## How it works

1. **`prompts.json`** — a list of test cases, each with:
   - `id`: a short identifier
   - `prompt`: the prompt to send to the model
   - `criteria`: what a "good" response should look like

2. **`run_eval.py`**:
   - For each prompt, calls Gemini (`gemini-1.5-flash`) to generate a response (the "model under test").
   - Calls Gemini **again**, this time acting as an impartial **judge**, scoring the response on:
     - **relevance** – does it address the prompt?
     - **clarity** – is it easy to understand?
     - **correctness** – is it accurate / aligned with the criteria?
     - **conciseness** – no unnecessary filler?
   - Each metric is scored 1–5, plus a short text feedback.
   - Saves everything to `results.json` and `results.csv`.

3. **`dashboard.py`** — a Streamlit dashboard that shows:
   - Overall average scores per metric (bar chart)
   - Per-prompt score table
   - Expandable details for each prompt (full response + judge feedback)

## Tech stack

- Python 3.9+
- google-generativeai (Gemini API client — used for both generation and judging)
- pandas + Streamlit (dashboard)

## Setup & Run

### 1. Install dependencies

```bash
git clone <your-repo-url>
cd 03-prompt-eval-framework
pip install -r requirements.txt
```

### 2. Get a free Gemini API key

- https://aistudio.google.com/app/apikey

### 3. Configure your API key

```bash
cp .env.example .env
```

Edit `.env`:

```
GEMINI_API_KEY=your_actual_key_here
```

### 4. (Optional) Edit `prompts.json`

Add/remove test cases. Each entry needs `id`, `prompt`, and `criteria`.

### 5. Run the evaluation

```bash
python run_eval.py
```

This will print progress and create `results.json` + `results.csv`.

### 6. View the dashboard

```bash
streamlit run dashboard.py
```

## Notes / Free-tier tips

- The script sleeps ~1.5s between API calls to stay comfortably within free-tier
  rate limits. Increase `SLEEP_BETWEEN_CALLS` in `run_eval.py` if you hit limits.
- `results.json`/`results.csv` are git-ignored by default since they're generated —
  remove them from `.gitignore` if you want to commit example results.
- You can point `GEN_MODEL` and `JUDGE_MODEL` (top of `run_eval.py`) at different
  models if you want — e.g. comparing two model versions against the same judge.

## How to extend this

- Use it to **compare two prompt versions** for the same task: add both as
  separate entries with the same criteria, then compare their average scores.
- Use it to **regression-test** your AI app's prompts before deploying changes —
  run it in CI and fail if average scores drop below a threshold.
- Add new metrics (e.g. "tone", "safety") by extending `METRICS` and updating
  the judge prompt in `judge_response()`.
