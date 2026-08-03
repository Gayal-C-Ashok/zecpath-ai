import json
import os
import re
from collections import Counter
from utils.logger import logger


class SemanticMatcher:
    """Day 12 & 18: semantic matching with model fallback for offline use."""

    _instance = None
    _model = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._model = None
            logger.info("Initializing SemanticMatcher...")
            try:
                from sentence_transformers import SentenceTransformer

                cls._instance._model = SentenceTransformer("all-MiniLM-L6-v2", device="cpu")
                logger.info("Semantic model loaded successfully.")
            except Exception as exc:
                logger.warning(
                    "Falling back to heuristic similarity because sentence-transformers is unavailable: %s",
                    exc,
                )
        return cls._instance

    @staticmethod
    def _normalize_text(text: str) -> list[str]:
        """Split text into lowercase alphanumeric tokens."""
        return re.findall(r"\b[\w'-]+\b", text.lower())

    @classmethod
    def _fallback_similarity(cls, text1: str, text2: str) -> float:
        """Compute a simple overlap-based similarity score as a fallback."""
        tokens1 = cls._normalize_text(text1)
        tokens2 = cls._normalize_text(text2)
        if not tokens1 or not tokens2:
            return 0.0

        counts1 = Counter(tokens1)
        counts2 = Counter(tokens2)
        shared = sum(min(counts1[token], counts2[token]) for token in set(counts1) | set(counts2))
        total = len(tokens1) + len(tokens2)
        score = (shared / total) * 100.0 if total else 0.0
        return round(score, 2)

    def compute_similarity(self, text1: str, text2: str) -> float:
        """Compute semantic similarity between two texts and return a score 0-100."""
        if not text1 or not text2:
            return 0.0
        if not text1.strip() or not text2.strip():
            return 0.0

        if self._model is not None:
            try:
                from sentence_transformers.util import cos_sim

                embeddings1 = self._model.encode(text1, convert_to_tensor=True)
                embeddings2 = self._model.encode(text2, convert_to_tensor=True)
                cosine_scores = cos_sim(embeddings1, embeddings2)
                score = float(cosine_scores[0][0].item()) * 100.0
                return max(0.0, min(100.0, score))
            except Exception as exc:
                logger.warning("Semantic model inference failed; using fallback similarity: %s", exc)

        return self._fallback_similarity(text1, text2)


def generate_sample(input_file1: str, input_file2: str, output_path: str | None = None) -> str:
    """Generate a sample semantic similarity output file."""
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    output_path = output_path or os.path.join(root_dir, "data", "processed_data", "day12_sample.json")

    if os.path.exists(input_file1) and os.path.exists(input_file2):
        with open(input_file1, "r", encoding="utf-8", errors="ignore") as handle:
            text1 = handle.read()
        with open(input_file2, "r", encoding="utf-8", errors="ignore") as handle:
            text2 = handle.read()

        matcher = SemanticMatcher()
        score = matcher.compute_similarity(text1, text2)

        result = {
            "text1_preview": text1[:120] + "...",
            "text2_preview": text2[:120] + "...",
            "semantic_similarity_score": round(score, 2),
        }

        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as handle:
            json.dump(result, handle, indent=4)

        logger.info("Day 12 sample saved to %s", output_path)
        print(f"Day 12 sample generated at: {output_path}")
        return output_path

    print("Input files not found.")
    return ""


if __name__ == "__main__":
    root_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
    file1 = os.path.join(root_dir, "data", "raw_data", "maintenance_engineer.txt")
    file2 = os.path.join(root_dir, "data", "raw_data", "senior_maintenance_engineer.txt")
    generate_sample(file1, file2)
