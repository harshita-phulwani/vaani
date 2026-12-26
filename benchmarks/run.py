"""Do simulated callers finish their task, in each language, as recognition gets worse?

The baseline is the same agent with exact keyword matching. Latency covers the
agent's own thinking time, not speech recognition or synthesis.
Run: python benchmarks/run.py [--quick]
"""
import argparse
import json
import random
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from vaani import Agent, Store
from vaani.callers import OPENING, call
from vaani.text import LANGUAGES

NOISE = (0.0, 0.2, 0.4)


def play(job):
    language, noise, fuzzy, count = job
    rng = random.Random(f"{language}-{noise}")  # both agents face the same seed
    return [call(language, rng.choice(["complaint", "status", "scheme"]), rng, noise, fuzzy) for _ in range(count)]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--quick", action="store_true", help="fewer calls, and do not save results")
    quick = parser.parse_args().quick
    count = 60 if quick else 1000
    jobs = [(l, n, f, count) for l in LANGUAGES for n in NOISE for f in (True, False)]
    with ProcessPoolExecutor(max_workers=4) as pool:
        played = dict(zip(jobs, pool.map(play, jobs)))
    done = lambda *key: round(sum(r == "done" for r, _ in played[(*key, count)]) / count, 4)
    outcomes = Counter(r for (_, n, f, _), rows in played.items() if f and n == 0.2 for r, _ in rows)
    rng, times = random.Random(1), []
    for _ in range(300 if quick else 3000):
        agent = Agent(Store())
        said = rng.choice(OPENING[rng.choice(LANGUAGES)]["complaint"])
        start = time.perf_counter()
        agent.turn(said)
        times.append((time.perf_counter() - start) * 1000)
        agent.store.close()
    results = {
        "calls_per_cell": count, "noise_levels": NOISE,
        "completed": {l: {str(n): done(l, n, True) for n in NOISE} for l in LANGUAGES},
        "completed_exact_matching": {l: {str(n): done(l, n, False) for n in NOISE} for l in LANGUAGES},
        "outcomes_at_20pct_noise": {k: round(v / (count * len(LANGUAGES)), 4) for k, v in outcomes.most_common()},
        "agent_latency_ms": {"p50": round(sorted(times)[len(times) // 2], 2), "p95": round(sorted(times)[int(len(times) * 0.95)], 2)},
    }
    print(json.dumps(results, indent=2))
    if not quick:
        (Path(__file__).parent / "results.json").write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    assert min(v["0.0"] for v in results["completed"].values()) > 0.95
