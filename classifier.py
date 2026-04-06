"""Image classifier using Claude vision to detect nature landscapes."""

import json
import os
import anthropic


SYSTEM_PROMPT = """You are an expert image analyst specializing in photography classification.
Your job is to determine whether an image is a nature landscape or a normal/everyday photo.

Nature landscape: outdoor scenes dominated by natural elements — mountains, forests, rivers,
oceans, deserts, fields, sky, waterfalls, caves, glaciers, etc. Minimal or no human presence.

Normal photo: portraits, urban scenes, indoor shots, cityscapes, food, animals in close-up,
sports, events, products, architecture, or any image where nature is not the dominant subject.

Respond ONLY with valid JSON in this exact format:
{
  "is_nature_landscape": true or false,
  "confidence": "high" | "medium" | "low",
  "category": "one short label, e.g. mountain, forest, beach, portrait, cityscape, food, etc.",
  "reason": "one sentence explaining your classification"
}"""


class ImageClassifier:
    def __init__(self, api_key: str | None = None):
        self.client = anthropic.Anthropic(
            api_key=api_key or os.environ["ANTHROPIC_API_KEY"]
        )

    def classify(self, image_url: str) -> dict:
        """Classify an image as nature landscape or normal photo.

        Args:
            image_url: Publicly accessible URL of the image.

        Returns:
            dict with keys: is_nature_landscape, confidence, category, reason
        """
        response = self.client.messages.create(
            model="claude-opus-4-6",
            max_tokens=256,
            system=SYSTEM_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "image",
                            "source": {"type": "url", "url": image_url},
                        },
                        {"type": "text", "text": "Classify this image."},
                    ],
                }
            ],
        )

        text = next(b.text for b in response.content if b.type == "text")
        return json.loads(text)

    def classify_batch(self, image_urls: list[str]) -> list[dict]:
        """Classify multiple images, returning results in the same order."""
        results = []
        for url in image_urls:
            try:
                result = self.classify(url)
            except Exception as e:
                result = {
                    "is_nature_landscape": None,
                    "confidence": None,
                    "category": None,
                    "reason": f"Error: {e}",
                }
            results.append(result)
        return results
