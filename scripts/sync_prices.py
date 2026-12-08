#!/usr/bin/env python3
"""Sync public LLM API prices from BerriAI/litellm into prices.json."""

import json
import os
import urllib.request
from datetime import datetime, timezone

LITELLM_URL = "https://raw.githubusercontent.com/BerriAI/litellm/main/model_prices_and_context_window.json"
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
PRICES_PATH = os.path.join(REPO_ROOT, "prices.json")

IGNORE_SUBSTRINGS = (
    "embedding",
    "image",
    "audio",
    "realtime",
    "tts",
    "whisper",
    "robotics",
    "live",
    "moderation",
    "transcribe",
    "search",
    "computer-use",
)

TOP_LEVEL_PREFIXES = ("claude-", "gpt-", "o1", "o3", "o4")

PINNED_FALLBACK = {
    "gemini-4-neon": [3.0, 0.15, 15.0],
    "gemini-4-carbon": [4.0, 0.2, 20.0],
    "gemini-4-argon": [4.0, 0.2, 20.0],
    "gemini-4-hydrogen": [1.5, 0.075, 7.5],
    "gemini-pro-orchestrator": [3.0, 0.15, 15.0],
    "claude-opus-5-5": [4.0, 0.2, 20.0],
    "claude-sonnet-5-5": [2.0, 0.1, 10.0],
}


def should_ignore(name):
    low = name.lower()
    return any(tok in low for tok in IGNORE_SUBSTRINGS)


def extract_rates(entry):
    in_cost = entry.get("input_cost_per_token")
    out_cost = entry.get("output_cost_per_token")
    if not isinstance(in_cost, (int, float)) or not isinstance(out_cost, (int, float)):
        return None
    if in_cost <= 0 or out_cost <= 0:
        return None
    in_m = round(float(in_cost) * 1_000_000, 4)
    out_m = round(float(out_cost) * 1_000_000, 4)
    cache_raw = entry.get("cache_read_input_token_cost")
    if isinstance(cache_raw, (int, float)) and cache_raw > 0:
        cache_m = round(float(cache_raw) * 1_000_000, 4)
    else:
        cache_m = round(in_m * 0.1, 4)
    return [in_m, cache_m, out_m]


def norm_key(name):
    return name.lower().strip().replace(".", "-")


def fetch_litellm_catalog():
    req = urllib.request.Request(LITELLM_URL, headers={"User-Agent": "agy-usage-sync/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def build_models(catalog):
    models = {}

    # 1. Prefer direct gemini/<name> entries (official Google AI Studio / Gemini API)
    for raw_key, entry in catalog.items():
        if not isinstance(entry, dict) or not raw_key.startswith("gemini/"):
            continue
        name = raw_key[len("gemini/"):]
        if "/" in name or ":" in name or not name.startswith("gemini-"):
            continue
        if should_ignore(name):
            continue
        rates = extract_rates(entry)
        if rates:
            models[norm_key(name)] = rates

    # 2. Top-level gemini-*, claude-*, gpt-*, o1/o3/o4* entries
    for raw_key, entry in catalog.items():
        if not isinstance(entry, dict) or "/" in raw_key or ":" in raw_key:
            continue
        low = raw_key.lower()
        if should_ignore(low):
            continue
        if low.startswith("gemini-"):
            k = norm_key(low)
            if k not in models:
                rates = extract_rates(entry)
                if rates:
                    models[k] = rates
        elif low.startswith(TOP_LEVEL_PREFIXES):
            rates = extract_rates(entry)
            if rates:
                models[norm_key(low)] = rates

    # 3. Sync orchestrator with gemini-4-neon if present, and ensure fallback entries exist
    if "gemini-4-neon" in models:
        models["gemini-pro-orchestrator"] = list(models["gemini-4-neon"])
    for k, v in PINNED_FALLBACK.items():
        if k not in models:
            models[k] = list(v)

    return dict(sorted(models.items()))


def main():
    catalog = fetch_litellm_catalog()
    models = build_models(catalog)

    existing_models = None
    if os.path.isfile(PRICES_PATH):
        try:
            with open(PRICES_PATH, "r", encoding="utf-8") as f:
                existing_data = json.load(f)
            existing_models = existing_data.get("models")
        except Exception:
            existing_models = None

    if existing_models == models:
        print(f"No price changes ({len(models)} models).")
        return 0

    payload = {
        "_updated": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        "_source": "BerriAI/litellm",
        "_unit": "USD per 1M tokens: [input, cache_read, output]",
        "models": models,
    }
    with open(PRICES_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
        f.write("\n")

    prev_cnt = len(existing_models) if isinstance(existing_models, dict) else 0
    print(f"Updated prices.json: {prev_cnt} -> {len(models)} models.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
