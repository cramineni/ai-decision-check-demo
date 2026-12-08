"""Step 2: score every sampled essay with one model tier.

Usage examples:
  python3 02_score.py T1 ollama qwen2.5:3b
  python3 02_score.py T2 ollama qwen2.5:7b
  python3 02_score.py T3 anthropic <model-name>     (needs ANTHROPIC_API_KEY set in your shell)
  python3 02_score.py T3 openai <model-name>        (needs OPENAI_API_KEY set in your shell)

Optional 4th argument: a number, to score only that many essays (a test run), e.g.
  python3 02_score.py T1 ollama qwen2.5:3b 3

Same zero-shot prompt for every model, temperature 0, one run per essay.
Writes scores_<tier>.jsonl; safe to stop and restart (finished essays are skipped).
Standard library only. Your API key stays in your shell; this script never prints or saves it.
"""
import json, os, re, sys, time, urllib.request, urllib.error

HERE = os.path.dirname(os.path.abspath(__file__))
RUBRIC = {
    "independent": open(os.path.join(HERE, "rubrics", "rubric_independent.txt")).read(),
    "source": open(os.path.join(HERE, "rubrics", "rubric_source_based.txt")).read(),
}
SYSTEM = ("You are an experienced rater of student argumentative essays, grades 6-12. "
          "Score the essay holistically using the rubric. Reply with one integer from 1 to 6 and nothing else.")


def build_prompt(e):
    source_based = "text" in e.get("task", "").lower() or "source" in e.get("task", "").lower()
    rubric = RUBRIC["source" if source_based else "independent"]
    parts = [rubric.strip(), ""]
    if e.get("assignment"):
        parts += ["ASSIGNMENT GIVEN TO THE STUDENT:", e["assignment"].strip(), ""]
    if source_based and e.get("source_text"):
        parts += ["SOURCE TEXT THE STUDENT WAS GIVEN:", e["source_text"].strip(), ""]
    parts += ["STUDENT ESSAY:", e["text"].strip(), "", "Holistic score (1-6):"]
    return "\n".join(parts)


class RateLimited(Exception):
    """The provider asked us to slow down."""
    def __init__(self, wait):
        self.wait = wait


class NoTemperature(Exception):
    """The model refuses a temperature setting; we retry once without it and record that."""


USE_TEMPERATURE = {"anthropic": True, "openai": True}
PAUSE = {"openai": float(os.environ.get("OPENAI_PAUSE", "2"))}  # seconds between OpenAI calls, to stay under rate limits


def post(url, payload, headers):
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json", **headers})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as x:
        body = x.read().decode(errors="replace")[:600]
        if x.code == 429:
            if "insufficient_quota" in body or "credit" in body.lower() or "billing" in body.lower():
                sys.exit(f"STOP: the account is out of credit or over its spending limit (429): {body}")
            wait = x.headers.get("retry-after")
            raise RateLimited(float(wait) if wait and wait.replace(".", "", 1).isdigit() else None)
        if x.code == 400 and "temperature" in body.lower() and "temperature" in payload:
            raise NoTemperature(body)
        if x.code in (400, 401, 403, 404):  # a setup problem: stop and show it, record nothing
            sys.exit(f"STOP: the service refused the request ({x.code}): {body}")
        raise


def call(backend, model, prompt):
    if backend == "ollama":
        r = post("http://localhost:11434/api/generate",
                 {"model": model, "system": SYSTEM, "prompt": prompt, "stream": False,
                  "options": {"temperature": 0, "seed": 20261206, "num_ctx": 16384}}, {})
        return r.get("response", "")
    if backend == "anthropic":
        # Thinking is always on for this model and counts toward max_tokens, so leave room.
        body = {"model": model, "max_tokens": 2048, "system": SYSTEM,
                "messages": [{"role": "user", "content": prompt}],
                "output_config": {"effort": "medium"}}
        if USE_TEMPERATURE["anthropic"]:
            body["temperature"] = 0
        hdr = {"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01"}
        try:
            r = post("https://api.anthropic.com/v1/messages", body, hdr)
        except NoTemperature as x:
            print("  Note: model refuses temperature; continuing with the provider default. Message:", str(x)[:200])
            USE_TEMPERATURE["anthropic"] = False
            body.pop("temperature")
            r = post("https://api.anthropic.com/v1/messages", body, hdr)
        text = "".join(b.get("text", "") for b in r.get("content", []) if b.get("type") == "text")
        return text if text else f"[no text; stop_reason={r.get('stop_reason')}]"
    if backend == "openai":
        body = {"model": model, "max_completion_tokens": 2048,
                "messages": [{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt}]}
        if USE_TEMPERATURE["openai"]:
            body["temperature"] = 0
        hdr = {"Authorization": "Bearer " + os.environ["OPENAI_API_KEY"]}
        try:
            r = post("https://api.openai.com/v1/chat/completions", body, hdr)
        except NoTemperature as x:
            print("  Note: model refuses temperature; continuing with the provider default. Message:", str(x)[:200])
            USE_TEMPERATURE["openai"] = False
            body.pop("temperature")
            r = post("https://api.openai.com/v1/chat/completions", body, hdr)
        c = r["choices"][0]
        return c["message"].get("content") or f"[no text; finish_reason={c.get('finish_reason')}]"
    sys.exit(f"Unknown backend {backend}")


def parse(reply):
    m = re.search(r"[1-6]", reply or "")
    return int(m.group()) if m else None


def main(tier, backend, model, limit=None):
    os.makedirs(os.path.join(HERE, "scores"), exist_ok=True)
    out_path = os.path.join(HERE, "scores", f"scores_{tier}.jsonl")
    done = set()
    if os.path.exists(out_path):
        with open(out_path) as f:
            done = {r["id"] for r in map(json.loads, filter(str.strip, f)) if r.get("model_score") is not None}
    essays = [json.loads(l) for l in open(os.path.join(HERE, "sample.jsonl"))]
    todo = [e for e in essays if e["id"] not in done]
    if limit:
        todo = todo[:int(limit)]
    print(f"{tier} {backend} {model}: {len(done)} done, {len(todo)} to go")
    start = time.time()
    with open(out_path, "a") as out:
        for n, e in enumerate(todo, 1):
            reply, err = None, None
            for attempt in range(8):
                try:
                    reply = call(backend, model, build_prompt(e))
                    err = None
                    break
                except RateLimited as x:
                    err = "rate limited (429)"
                    pause = x.wait if x.wait else min(15 * 2 ** attempt, 120)
                    print(f"  Rate limited; waiting {pause:.0f} s")
                    time.sleep(pause)
                except (urllib.error.URLError, TimeoutError, KeyError) as x:
                    err = str(x)[:200]
                    time.sleep(5 * (attempt + 1))
            if reply is None and err and err.startswith("rate limited"):
                print("  Still rate limited after 8 tries; stopping. Run the same command again later to continue.")
                break
            if PAUSE.get(backend):
                time.sleep(PAUSE[backend])
            out.write(json.dumps({"id": e["id"], "tier": tier, "backend": backend, "model": model,
                                  "reply": reply, "model_score": parse(reply), "error": err,
                                  "temperature_0": backend == "ollama" or USE_TEMPERATURE.get(backend, True)}) + "\n")
            out.flush()
            if n % 25 == 0:
                rate = (time.time() - start) / n
                print(f"  {n}/{len(todo)}  ~{rate * (len(todo) - n) / 60:.0f} min left")
    print("Finished", out_path)


if __name__ == "__main__":
    if len(sys.argv) not in (4, 5):
        sys.exit(__doc__)
    main(*sys.argv[1:])
