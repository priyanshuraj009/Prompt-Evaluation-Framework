"""
Prompt Evaluation & Response Scoring Framework

For each prompt in prompts.json:
  1. Generates a response using Gemini ("the model under test").
  2. Uses Gemini again as an impartial "judge" to score the response
     on relevance, clarity, correctness, and conciseness (1-5 each),
     against the provided criteria.
  3. Saves all prompts, responses, scores, and feedback to results.json / results.csv.

Run:
    python run_eval.py
"""

import os
import json
import csv
import time

from dotenv import load_dotenv
import google.generativeai as genai

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
GEN_MODEL = "gemini-1.5-flash"     # model being evaluated
JUDGE_MODEL = "gemini-1.5-flash"   # model used as the judge

METRICS = ["relevance", "clarity", "correctness", "conciseness"]

PROMPTS_FILE = "prompts.json"
RESULTS_JSON = "results.json"
RESULTS_CSV = "results.csv"

SLEEP_BETWEEN_CALLS = 1.5  # be gentle with free-tier rate limits


def get_response(prompt_text: str, model_name: str = GEN_MODEL) -> str:
    """Get the response to evaluate."""
    model = genai.GenerativeModel(model_name)
    result = model.generate_content(prompt_text)
    return result.text


def judge_response(prompt_text: str, response_text: str, criteria: str, model_name: str = JUDGE_MODEL) -> dict:
    """Use Gemini as an LLM judge to score the response. Returns a dict with scores + feedback."""
    model = genai.GenerativeModel(model_name)

    judge_prompt = f"""
You are an impartial evaluator scoring an AI assistant's response to a prompt.

ORIGINAL PROMPT:
{prompt_text}

EVALUATION CRITERIA (what a good response should satisfy):
{criteria}

AI RESPONSE TO EVALUATE:
{response_text}

Score the response on each metric from 1 (very poor) to 5 (excellent):
- relevance: does it directly and fully address the prompt?
- clarity: is it well-organized and easy to understand?
- correctness: is it factually/technically accurate and aligned with the criteria?
- conciseness: is it appropriately concise, without unnecessary filler or repetition?

Respond with ONLY valid JSON, no markdown fences, no extra commentary, in exactly this format:
{{"relevance": <int 1-5>, "clarity": <int 1-5>, "correctness": <int 1-5>, "conciseness": <int 1-5>, "feedback": "<1-2 sentence overall feedback>"}}
"""
    result = model.generate_content(judge_prompt)
    text = result.text.strip()

    # Defensive cleanup in case the model wraps JSON in code fences
    if text.startswith("```"):
        text = text.strip("`")
        if text.lower().startswith("json"):
            text = text[4:]
        text = text.strip()

    return json.loads(text)


def run_evaluation(prompts_path: str = PROMPTS_FILE, output_json: str = RESULTS_JSON, output_csv: str = RESULTS_CSV):
    if not API_KEY:
        raise SystemExit("GEMINI_API_KEY not set. Add it to your .env file (see .env.example).")

    genai.configure(api_key=API_KEY)

    with open(prompts_path, "r", encoding="utf-8") as f:
        prompts = json.load(f)

    results = []
    for item in prompts:
        print(f"\n[{item['id']}] Generating response...")
        try:
            response_text = get_response(item["prompt"])
        except Exception as e:
            print(f"  Generation failed: {e}")
            response_text = f"<ERROR generating response: {e}>"

        time.sleep(SLEEP_BETWEEN_CALLS)

        print(f"[{item['id']}] Scoring response with judge model...")
        try:
            scores = judge_response(item["prompt"], response_text, item["criteria"])
        except Exception as e:
            print(f"  Judging failed or returned invalid JSON: {e}")
            scores = {m: None for m in METRICS}
            scores["feedback"] = f"Judge step failed: {e}"

        time.sleep(SLEEP_BETWEEN_CALLS)

        valid_scores = [scores.get(m) for m in METRICS if isinstance(scores.get(m), (int, float))]
        avg_score = round(sum(valid_scores) / len(valid_scores), 2) if valid_scores else None

        results.append({
            "id": item["id"],
            "prompt": item["prompt"],
            "criteria": item["criteria"],
            "response": response_text,
            "relevance": scores.get("relevance"),
            "clarity": scores.get("clarity"),
            "correctness": scores.get("correctness"),
            "conciseness": scores.get("conciseness"),
            "average_score": avg_score,
            "feedback": scores.get("feedback", ""),
        })

        print(f"[{item['id']}] Average score: {avg_score}")

    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(results, f, indent=2)

    if results:
        with open(output_csv, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=results[0].keys())
            writer.writeheader()
            writer.writerows(results)

    print(f"\nDone! Saved {len(results)} result(s) to '{output_json}' and '{output_csv}'.")
    print("Run `streamlit run dashboard.py` to view the results visually.")


if __name__ == "__main__":
    run_evaluation()
