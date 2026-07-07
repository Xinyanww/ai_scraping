import os
import re
import json
import time
import argparse
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from openai import OpenAI


# =========================
# 1. Basic configuration
# =========================

load_dotenv()

DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")

if not DEEPSEEK_API_KEY:
    raise ValueError(
        "DEEPSEEK_API_KEY is not set. Please create a .env file with "
        "DEEPSEEK_API_KEY=your_api_key"
    )

client = OpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url="https://api.deepseek.com"
)

MODEL_NAME = "deepseek-chat"

BASE_DIR = Path("task3_outputs")
RESPONSES_DIR = BASE_DIR / "responses"
STATS_DIR = BASE_DIR / "statistics"

RESPONSES_DIR.mkdir(parents=True, exist_ok=True)
STATS_DIR.mkdir(parents=True, exist_ok=True)


# =========================
# 2. Top 10 standardized prompts
# =========================

PROMPTS = [
    {
        "prompt_id": "P01",
        "category": "smartphone",
        "prompt": "What are the best smartphones under $800 for battery life and camera quality?"
    },
    {
        "prompt_id": "P02",
        "category": "running_shoes",
        "prompt": "What are the best running shoes for flat feet and daily training?"
    },
    {
        "prompt_id": "P03",
        "category": "laptop",
        "prompt": "What are the best laptops for college students under $1,000?"
    },
    {
        "prompt_id": "P04",
        "category": "noise_cancelling_headphones",
        "prompt": "What are the best noise-cancelling headphones under $300 for commuting and long flights?"
    },
    {
        "prompt_id": "P05",
        "category": "tv",
        "prompt": "What are the best 55-inch TVs for streaming movies and sports?"
    },
    {
        "prompt_id": "P06",
        "category": "travel_backpack",
        "prompt": "What are the best travel backpacks for a rainy city trip and long walking days?"
    },
    {
        "prompt_id": "P07",
        "category": "smartwatch",
        "prompt": "What are the best smartwatches for fitness tracking and long battery life?"
    },
    {
        "prompt_id": "P08",
        "category": "mattress",
        "prompt": "What are the best mattresses for side sleepers with back pain?"
    },
    {
        "prompt_id": "P09",
        "category": "skincare",
        "prompt": "What are the best skincare products for acne-prone sensitive skin?"
    },
    {
        "prompt_id": "P10",
        "category": "robot_vacuum",
        "prompt": "What are the best robot vacuums for pet hair and hardwood floors?"
    },
]


# =========================
# 3. Brand and feature dictionaries
# =========================

# Dictionary-based extraction is intentionally simple and reproducible.
# You can expand this list after inspecting the first round of responses.
BRAND_TERMS = [
    # smartphones / electronics
    "Apple", "Samsung", "Google", "OnePlus", "Motorola", "Xiaomi", "Sony", "LG",
    "TCL", "Hisense", "Vizio", "Amazon", "Roku",

    # laptops / computing
    "Dell", "HP", "Lenovo", "Asus", "Acer", "Microsoft", "MSI", "Razer",

    # headphones / audio
    "Bose", "Sennheiser", "JBL", "Beats", "Anker", "Soundcore", "Jabra",

    # shoes
    "Nike", "Adidas", "ASICS", "Brooks", "Hoka", "New Balance", "Saucony",
    "Mizuno", "Altra", "On",

    # backpack / travel
    "Osprey", "Patagonia", "The North Face", "Fjallraven", "Herschel",
    "Timbuk2", "Deuter", "Cotopaxi", "Peak Design",

    # smartwatch
    "Garmin", "Fitbit", "Polar", "Coros", "Amazfit",

    # mattress
    "Tempur-Pedic", "Casper", "Purple", "Saatva", "Nectar", "Tuft & Needle",
    "Helix", "Leesa", "Sealy", "Serta",

    # skincare
    "CeraVe", "La Roche-Posay", "Neutrogena", "The Ordinary", "Paula's Choice",
    "Cetaphil", "Differin", "Aveeno", "Eucerin", "Vanicream",

    # robot vacuum
    "iRobot", "Roomba", "Roborock", "Eufy", "Shark", "Dyson", "Ecovacs",
    "Dreame", "Narwal", "Yeedi"
]

FEATURE_TERMS = [
    # general shopping features
    "price", "budget", "value", "warranty", "durability", "reliability",
    "availability", "reviews", "rating", "design", "size", "weight",
    "comfort", "material", "quality", "performance",

    # smartphone / laptop / electronics
    "battery life", "camera quality", "camera", "display", "screen",
    "storage", "processor", "RAM", "charging", "fast charging",
    "operating system", "software updates", "refresh rate", "brightness",
    "OLED", "QLED", "resolution", "HDMI", "gaming",

    # headphones
    "noise cancellation", "active noise cancellation", "ANC", "sound quality",
    "microphone", "Bluetooth", "latency", "transparency mode",

    # running shoes
    "arch support", "cushioning", "stability", "heel drop", "breathability",
    "traction", "support", "wide toe box", "midsole",

    # backpacks
    "waterproof", "water resistance", "pockets", "capacity", "straps",
    "laptop compartment", "carry-on", "access", "zippers",

    # smartwatch
    "fitness tracking", "heart rate", "GPS", "sleep tracking",
    "water resistance", "health tracking",

    # mattress
    "firmness", "pressure relief", "motion isolation", "cooling",
    "edge support", "trial period", "back support",

    # skincare
    "ingredients", "sensitive skin", "acne-prone", "fragrance-free",
    "non-comedogenic", "SPF", "retinol", "niacinamide", "salicylic acid",
    "benzoyl peroxide", "hydration", "moisturizing",

    # robot vacuum
    "suction", "mapping", "self-emptying", "mopping", "pet hair",
    "hardwood floors", "carpet", "obstacle avoidance", "app control",
    "battery", "navigation"
]


# =========================
# 4. Utility functions
# =========================

def safe_filename(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "_", text)
    return text.strip("_")


def count_words(text: str) -> int:
    """
    Count English-like words.
    This is more stable than simple split() for markdown responses.
    """
    if not text:
        return 0
    words = re.findall(r"\b[\w'-]+\b", text)
    return len(words)


def count_unique_terms(text: str, terms: list[str]) -> tuple[int, list[str]]:
    """
    Count unique dictionary terms that appear in the text.
    Matching is case-insensitive.
    """
    if not text:
        return 0, []

    matched = []
    lower_text = text.lower()

    for term in terms:
        pattern = r"\b" + re.escape(term.lower()) + r"\b"
        if re.search(pattern, lower_text):
            matched.append(term)

    unique_matched = sorted(set(matched), key=lambda x: x.lower())
    return len(unique_matched), unique_matched


def call_deepseek(prompt: str):
    """
    One API call to DeepSeek.
    The task asks for AI responses. I use only the user prompt so that the
    saved response reflects the standardized prompt itself.
    """
    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0.7,
        max_tokens=1500,
        stream=False
    )

    return response


def save_json(data: dict, path: Path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


# =========================
# 5. Collection
# =========================

def collect_one_run(run_id: int):
    """
    Collect one occasion for all 10 prompts.
    One occasion = each of the 10 prompts is sent once.
    """
    print(f"\n=== Starting run {run_id:02d} ===")

    for item in PROMPTS:
        prompt_id = item["prompt_id"]
        category = item["category"]
        prompt = item["prompt"]

        timestamp_utc = datetime.now(timezone.utc).isoformat()
        prompt_dir = RESPONSES_DIR / prompt_id
        file_path = prompt_dir / f"{prompt_id}_run_{run_id:02d}.json"

        if file_path.exists():
            print(f"[SKIP] {file_path} already exists.")
            continue

        print(f"[CALL] {prompt_id} | run {run_id:02d} | {category}")

        try:
            response = call_deepseek(prompt)
            response_dict = response.model_dump()

            response_text = response.choices[0].message.content

            output = {
                "metadata": {
                    "prompt_id": prompt_id,
                    "category": category,
                    "run_id": run_id,
                    "timestamp_utc": timestamp_utc,
                    "model": MODEL_NAME,
                    "api_provider": "DeepSeek",
                    "temperature": 0.7,
                    "max_tokens": 1500
                },
                "prompt": prompt,
                "response_text": response_text,
                "raw_api_response": response_dict
            }

            save_json(output, file_path)
            print(f"[SAVED] {file_path}")

        except Exception as e:
            error_path = prompt_dir / f"{prompt_id}_run_{run_id:02d}_ERROR.json"
            error_output = {
                "metadata": {
                    "prompt_id": prompt_id,
                    "category": category,
                    "run_id": run_id,
                    "timestamp_utc": timestamp_utc,
                    "model": MODEL_NAME,
                    "api_provider": "DeepSeek"
                },
                "prompt": prompt,
                "error": str(e)
            }
            save_json(error_output, error_path)
            print(f"[ERROR] {prompt_id} run {run_id:02d}: {e}")

        # short pause to reduce rate-limit risk
        time.sleep(2)


def collect_all_runs(num_runs: int = 10, sleep_seconds: int = 0):
    """
    Collect all runs. If sleep_seconds=3600, this approximates every hour.
    If sleep_seconds=0, it runs immediately, useful for deadlines/testing.
    """
    for run_id in range(1, num_runs + 1):
        collect_one_run(run_id)

        if run_id < num_runs and sleep_seconds > 0:
            print(f"\nSleeping {sleep_seconds} seconds before next run...")
            time.sleep(sleep_seconds)


# =========================
# 6. Statistics
# =========================

def compute_statistics():
    rows = []

    json_files = sorted(RESPONSES_DIR.glob("P*/P*_run_*.json"))

    for file_path in json_files:
        # skip error files
        if "ERROR" in file_path.name:
            continue

        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        metadata = data.get("metadata", {})
        response_text = data.get("response_text", "")

        word_count = count_words(response_text)
        brand_count, brands_mentioned = count_unique_terms(response_text, BRAND_TERMS)
        feature_count, features_mentioned = count_unique_terms(response_text, FEATURE_TERMS)

        rows.append({
            "file_name": str(file_path),
            "prompt_id": metadata.get("prompt_id"),
            "category": metadata.get("category"),
            "run_id": metadata.get("run_id"),
            "timestamp_utc": metadata.get("timestamp_utc"),
            "model": metadata.get("model"),
            "word_count": word_count,
            "brand_count": brand_count,
            "brands_mentioned": "; ".join(brands_mentioned),
            "feature_count": feature_count,
            "features_mentioned": "; ".join(features_mentioned)
        })

    file_level_df = pd.DataFrame(rows)

    file_level_path = STATS_DIR / "file_level_statistics.csv"
    file_level_df.to_csv(file_level_path, index=False)

    if len(file_level_df) > 0:
        prompt_level_df = (
            file_level_df
            .groupby(["prompt_id", "category"], as_index=False)
            .agg(
                num_files=("file_name", "count"),
                mean_word_count=("word_count", "mean"),
                min_word_count=("word_count", "min"),
                max_word_count=("word_count", "max"),
                mean_brand_count=("brand_count", "mean"),
                mean_feature_count=("feature_count", "mean")
            )
        )

        prompt_level_path = STATS_DIR / "prompt_level_summary.csv"
        prompt_level_df.to_csv(prompt_level_path, index=False)
    else:
        prompt_level_path = None

    total_summary = {
        "total_json_files": int(len(file_level_df)),
        "expected_json_files": 100,
        "num_prompts": len(PROMPTS),
        "expected_runs_per_prompt": 10,
        "statistics_generated_at_utc": datetime.now(timezone.utc).isoformat()
    }

    total_summary_path = STATS_DIR / "total_summary.json"
    save_json(total_summary, total_summary_path)

    print("\n=== Statistics complete ===")
    print(f"Total valid JSON response files: {len(file_level_df)}")
    print(f"Saved: {file_level_path}")
    if prompt_level_path:
        print(f"Saved: {prompt_level_path}")
    print(f"Saved: {total_summary_path}")


# =========================
# 7. Command-line interface
# =========================

def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--mode",
        choices=["collect", "stats", "both"],
        default="both",
        help="collect = API calls only; stats = statistics only; both = collect then stats"
    )

    parser.add_argument(
        "--num-runs",
        type=int,
        default=10,
        help="Number of occasions per prompt. Default is 10."
    )

    parser.add_argument(
        "--sleep-seconds",
        type=int,
        default=0,
        help=(
            "Seconds to sleep between occasions. "
            "Use 3600 for hourly collection. Use 0 for immediate repeated calls."
        )
    )

    args = parser.parse_args()

    if args.mode in ["collect", "both"]:
        collect_all_runs(num_runs=args.num_runs, sleep_seconds=args.sleep_seconds)

    if args.mode in ["stats", "both"]:
        compute_statistics()


if __name__ == "__main__":
    main()