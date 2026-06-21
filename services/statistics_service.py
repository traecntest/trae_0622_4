from typing import List, Dict, Tuple
from datetime import datetime, timedelta
from collections import defaultdict
from models import SessionLocal, WrongQuestion, StudyRecord, KnowledgePoint, Question


class StatisticsService:
    def __init__(self):
        self.db = SessionLocal()

    def get_user_statistics(self, user_id: int) -> Dict:
        total_wrong = self.db.query(WrongQuestion).filter(
            WrongQuestion.user_id == user_id,
            WrongQuestion.is_archived == False
        ).count()

        mastered = self.db.query(WrongQuestion).filter(
            WrongQuestion.user_id == user_id,
            WrongQuestion.is_archived == False,
            WrongQuestion.master_status == "mastered"
        ).count()

        not_understand = self.db.query(WrongQuestion).filter(
            WrongQuestion.user_id == user_id,
            WrongQuestion.is_archived == False,
            WrongQuestion.master_status == "not_understand"
        ).count()

        doubtful = self.db.query(WrongQuestion).filter(
            WrongQuestion.user_id == user_id,
            WrongQuestion.is_archived == False,
            WrongQuestion.master_status == "doubtful"
        ).count()

        today_records = self.db.query(StudyRecord).filter(
            StudyRecord.user_id == user_id,
            StudyRecord.created_at >= datetime.now().date()
        ).all()

        today_answered = len([r for r in today_records if r.action in ("answer", "wrong_answer")])
        today_correct = len([r for r in today_records if r.is_correct == 1])

        return {
            "total_wrong": total_wrong,
            "mastered": mastered,
            "not_understand": not_understand,
            "doubtful": doubtful,
            "master_rate": round(mastered / total_wrong * 100, 2) if total_wrong > 0 else 0,
            "today_answered": today_answered,
            "today_correct": today_correct,
            "today_accuracy": round(today_correct / today_answered * 100, 2) if today_answered > 0 else 0
        }

    def get_knowledge_point_analysis(self, user_id: int) -> List[Dict]:
        wqs = self.db.query(WrongQuestion).filter(
            WrongQuestion.user_id == user_id,
            WrongQuestion.is_archived == False
        ).all()

        kp_stats = defaultdict(lambda: {"total": 0, "mastered": 0, "wrong_count": 0})

        for wq in wqs:
            if not wq.question:
                continue
            kp_ids = wq.question.knowledge_point_ids or ""
            for kp_id in kp_ids.split(","):
                if not kp_id.strip():
                    continue
                kp = self.db.query(KnowledgePoint).filter(KnowledgePoint.id == int(kp_id)).first()
                kp_name = kp.name if kp else f"知识点{kp_id}"
                kp_stats[kp_name]["total"] += 1
                kp_stats[kp_name]["wrong_count"] += 1
                if wq.master_status == "mastered":
                    kp_stats[kp_name]["mastered"] += 1

        result = []
        for kp_name, stats in kp_stats.items():
            result.append({
                "name": kp_name,
                "total": stats["total"],
                "mastered": stats["mastered"],
                "wrong_count": stats["wrong_count"],
                "master_rate": round(stats["mastered"] / stats["total"] * 100, 2) if stats["total"] > 0 else 0,
                "weakness_score": stats["wrong_count"] - stats["mastered"]
            })

        result.sort(key=lambda x: x["weakness_score"], reverse=True)
        return result

    def get_weekly_study_data(self, user_id: int) -> Dict:
        week_ago = datetime.now() - timedelta(days=7)
        records = self.db.query(StudyRecord).filter(
            StudyRecord.user_id == user_id,
            StudyRecord.created_at >= week_ago
        ).all()

        daily_data = defaultdict(lambda: {"answered": 0, "correct": 0})
        for r in records:
            day = r.created_at.strftime("%m-%d")
            if r.action in ("answer", "wrong_answer"):
                daily_data[day]["answered"] += 1
            if r.is_correct == 1:
                daily_data[day]["correct"] += 1

        labels = []
        answered_values = []
        correct_values = []
        for i in range(6, -1, -1):
            day = (datetime.now() - timedelta(days=i)).strftime("%m-%d")
            labels.append(day)
            answered_values.append(daily_data[day]["answered"])
            correct_values.append(daily_data[day]["correct"])

        return {
            "labels": labels,
            "answered": answered_values,
            "correct": correct_values
        }

    def get_weak_points(self, user_id: int, top_n: int = 5) -> List[Dict]:
        analysis = self.get_knowledge_point_analysis(user_id)
        return analysis[:top_n]

    def close(self):
        self.db.close()
