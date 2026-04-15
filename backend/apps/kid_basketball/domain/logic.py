from typing import List, Optional
import math

class TrainingDomain:
    @staticmethod
    def calculate_score(actual_count: int, target_count: int) -> int:
        if target_count <= 0:
            return 0
        score = int((actual_count / target_count) * 100)
        return max(0, min(score, 100))

    @staticmethod
    def score_to_star(score: int) -> int:
        if score >= 80:
            return 5
        if score >= 60:
            return 4
        if score >= 40:
            return 3
        if score >= 20:
            return 2
        return 1

    @staticmethod
    def calculate_radar_averages(scores: List[int]) -> int:
        if not scores:
            return 0
        return round(sum(scores) / len(scores))

    @staticmethod
    def generate_trace_id() -> str:
        import uuid
        return str(uuid.uuid4())
