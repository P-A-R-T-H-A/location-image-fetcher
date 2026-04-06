"""Demo: fetch images from Pexels and classify them as nature landscape or not."""

from dotenv import load_dotenv
from pexels_client import PexelsClient, extract_photos
from classifier import ImageClassifier
from detector import detect

load_dotenv()


def run_demo():
    pexels = PexelsClient()

    # --- AI classifier (accurate, costs tokens) ---
    print("=== AI classifier: 'iceland' (landscape orientation) ===\n")
    classifier = ImageClassifier()
    photos = extract_photos(pexels.search_photos(query="iceland", orientation="landscape", per_page=3))

    for photo in photos:
        result = classifier.classify(photo["src"]["large"])
        label = "NATURE" if result["is_nature_landscape"] else "NORMAL"
        print(f"  [{label}] {result['confidence']} — {result['category']}: {result['reason']}")
        print(f"  {photo['url']}\n")

    # --- Free detector (no AI, uses alt text + avg_color) ---
    print("=== Free detector: mixed queries ===\n")
    queries = [
        ("mountain waterfall", "landscape"),
        ("city street portrait", "portrait"),
        ("coffee shop", None),
    ]

    for query, orientation in queries:
        photos = extract_photos(pexels.search_photos(query=query, orientation=orientation, per_page=5))
        results = [detect(p) for p in photos]
        nature_count = sum(1 for r in results if r["is_nature_landscape"])
        print(f"  '{query}': {nature_count}/{len(photos)} detected as nature landscape")
        for photo, result in zip(photos, results):
            label = "NATURE" if result["is_nature_landscape"] else "NORMAL"
            print(f"    [{label}] {result['confidence']} — alt: {photo['alt'][:60]}")
        print()


if __name__ == "__main__":
    run_demo()
