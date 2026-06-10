import asyncio
import json
import random
import time
import uuid
from datetime import datetime, timedelta
from pathlib import Path

from openai import AsyncOpenAI
from pydantic import BaseModel, Field


class Review(BaseModel):
    rating: float = Field(ge=0.5, le=5.0, multiple_of=0.5)
    text: str


class ProductReview(BaseModel):
    rating: float = Field(ge=0.5, le=5.0, multiple_of=0.5)
    text: str
    created_at: datetime
    is_verified: bool = Field(default=False)
    user_profile_id: uuid.UUID
    product_id: uuid.UUID


class ReviewList(BaseModel):
    reviews: list[Review]


TOTAL = 24381  # came from wc -l product_names.jsonl
# ========================= CONFIGURATION =========================

BASE = Path(__file__).parent
INPUT_FILE = BASE / "product_names.jsonl"
OUTPUT_FILE = BASE / "products_with_reviews.jsonl"
CHECKPOINT_FILE = BASE / "checkpoint.txt"
IDS_FILE = BASE / "ids.txt"

# Ollama OpenAI-compatible endpoint (change IP if needed)
OLLAMA_BASE_URL = "http://192.168.1.3:11434/v1"  # ← Change to your Windows IP
MODEL = "llama3.2"

MAX_CONCURRENT = 8
REVIEWS_PER_CALL = 8
TEMPERATURE = 0.85
NUM_CTX = 4000
MAX_TOKENS = 4000
DELAY_BETWEEN_BATCHES = 1.5
# ================================================================


def rand():
    t = random.randint(0, 8)
    t = 0 if t > 7 else t
    return t


def save_checkpoint(n: int):
    with open(CHECKPOINT_FILE, "w") as f:
        f.write(str(n))


def write_into_file(review: ProductReview, path: str):
    with open(path, "a") as f:
        f.write(review.model_dump_json() + "\n")


def random_datetime(start: datetime, end: datetime) -> datetime:
    delta = int((end - start).total_seconds())
    return start + timedelta(seconds=random.randint(0, delta))


user_uuids = [uuid.UUID(line) for line in IDS_FILE.read_text().splitlines()]


now = datetime.now()


def compose_full_review(review: Review, product_id: uuid.UUID) -> ProductReview:
    fullReview = ProductReview(
        rating=review.rating,
        text=review.text,
        created_at=random_datetime(now - timedelta(days=730), now),
        is_verified=random.choice([True, False]),
        user_profile_id=random.choice(user_uuids),
        product_id=product_id,
    )
    return fullReview


client = AsyncOpenAI(
    base_url=OLLAMA_BASE_URL,
    api_key="ollama",  # Can be anything when using Ollama
)


async def generate_multiple_reviews(product: dict, count: int):
    prompt = f"""Write {count} different casual, realistic customer reviews for this clothing product.

Product: {product.get("name")}
Category: {product.get("category")}

Sound like a normal customer: can be happy, disappointed, picky, excited, or neutral.
Use casual everyday language, short sentences, and slang sometimes."""

    try:
        response = await client.chat.completions.parse(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": "You are generating authentic customer reviews.",
                },
                {"role": "user", "content": prompt},
            ],
            temperature=TEMPERATURE,
            max_tokens=MAX_TOKENS,
            extra_body={"num_ctx": NUM_CTX, "num_predict": MAX_TOKENS},
            response_format=ReviewList,
        )
        prompt_tokens = response.usage.prompt_tokens
        completion_tokens = response.usage.completion_tokens
        total = response.usage.total_tokens  # same as sum of both
        print(
            f"prompt: {prompt_tokens}, completion: {completion_tokens}, total: {total}"
        )

        return response.choices[0].message.parsed

    except Exception as e:
        print(f"Error generating review: {e}")
        return None


async def main():
    print(f"Using model: {MODEL}")
    print(f"Endpoint: {OLLAMA_BASE_URL}\n")

    async def flush():
        if not batch:
            return
        t = time.perf_counter()
        results_list = await asyncio.gather(
            *[generate_multiple_reviews(p, c) for p, c, _ in batch],
            return_exceptions=True,
        )
        elapsed = time.perf_counter() - t
        print(
            f"Batch of {len(batch)} took {elapsed:.2f}s ({elapsed / len(batch):.2f}s per item)"
        )

        for (product, _, idx), results in zip(batch, results_list):
            if not results or isinstance(results, Exception):
                continue
            for review in results.reviews:
                write_into_file(
                    compose_full_review(review, uuid.UUID(product["id"])), OUTPUT_FILE
                )
        save_checkpoint(batch[-1][2] + 1)
        print(f"Processed up to {batch[-1][2] + 1}/{TOTAL}")
        batch.clear()

    try:
        checkpoint = (
            int(CHECKPOINT_FILE.read_text().strip())
            if CHECKPOINT_FILE.exists()
            else 0
        )

        with open(INPUT_FILE) as f:
            lines = [line for line in f if line.strip()]

        batch = []  # (product, count, file_index)

        for i, line in enumerate(lines):
            if i < checkpoint:
                continue
            count = rand()
            if count == 0:
                print(f"Skipped {i + 1}/{TOTAL} (no reviews needed)")
                continue
            batch.append((json.loads(line), count, i))
            if len(batch) == MAX_CONCURRENT:
                await flush()

        await flush()  # Flush any remaining items
    except KeyboardInterrupt:
        await flush()  # Flush current batch before exiting
        print("Process interrupted. Progress saved.")


if __name__ == "__main__":
    asyncio.run(main())
