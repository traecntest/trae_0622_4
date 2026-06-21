from datetime import datetime, timedelta


class EbbinghausService:
    REVIEW_INTERVALS = [1, 2, 4, 7, 15, 30, 60]

    @classmethod
    def calculate_next_review(cls, review_count: int, last_review: datetime = None) -> datetime:
        base_time = last_review if last_review else datetime.now()
        interval_index = min(review_count, len(cls.REVIEW_INTERVALS) - 1)
        days = cls.REVIEW_INTERVALS[interval_index]
        return base_time + timedelta(days=days)

    @classmethod
    def get_review_interval_days(cls, review_count: int) -> int:
        interval_index = min(review_count, len(cls.REVIEW_INTERVALS) - 1)
        return cls.REVIEW_INTERVALS[interval_index]

    @classmethod
    def is_due_for_review(cls, next_review_time: datetime) -> bool:
        return datetime.now() >= next_review_time

    @classmethod
    def calculate_memory_strength(cls, review_count: int, last_review_days_ago: int) -> float:
        if review_count == 0:
            return 0.0
        optimal_interval = cls.get_review_interval_days(review_count - 1)
        decay = max(0.0, 1.0 - (last_review_days_ago / (optimal_interval * 2)))
        strength = min(1.0, (review_count / len(cls.REVIEW_INTERVALS)) * decay)
        return round(strength, 2)
