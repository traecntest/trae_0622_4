from typing import List, Dict, Optional
from datetime import datetime
from models import SessionLocal, ExamPaper, Question, StudyRecord


class ExamService:
    def __init__(self):
        self.db = SessionLocal()

    def create_exam_paper(self, title: str, year: int = None, subject: str = "数学一",
                          total_score: int = 150, duration: int = 180,
                          description: str = None) -> ExamPaper:
        paper = ExamPaper(
            title=title,
            year=year,
            subject=subject,
            total_score=total_score,
            duration=duration,
            description=description
        )
        self.db.add(paper)
        self.db.commit()
        return paper

    def submit_exam(self, user_id: int, paper_id: int,
                    answers: Dict[int, str], time_spent: int) -> Dict:
        questions = self.db.query(Question).filter(
            Question.exam_paper_id == paper_id
        ).order_by(Question.question_number).all()

        correct_count = 0
        total_score = 0
        max_score = 0
        wrong_question_ids = []
        details = []

        for q in questions:
            user_answer = answers.get(q.id, "")
            is_correct = user_answer.strip().lower() == (q.correct_answer or "").strip().lower()
            max_score += q.score
            if is_correct:
                correct_count += 1
                total_score += q.score

            record = StudyRecord(
                user_id=user_id,
                exam_paper_id=paper_id,
                question_id=q.id,
                action="answer" if is_correct else "wrong_answer",
                is_correct=1 if is_correct else 0,
                time_spent=time_spent // len(questions) if questions else 0
            )
            self.db.add(record)

            details.append({
                "question_id": q.id,
                "question_number": q.question_number,
                "is_correct": is_correct,
                "user_answer": user_answer,
                "correct_answer": q.correct_answer,
                "score": q.score if is_correct else 0
            })

            if not is_correct:
                wrong_question_ids.append(q.id)

        self.db.commit()

        return {
            "total_score": total_score,
            "max_score": max_score,
            "correct_count": correct_count,
            "total_count": len(questions),
            "accuracy": round(correct_count / len(questions) * 100, 2) if questions else 0,
            "wrong_question_ids": wrong_question_ids,
            "details": details,
            "time_spent": time_spent
        }

    def get_study_records(self, user_id: int, limit: int = 50) -> List[StudyRecord]:
        return self.db.query(StudyRecord).filter(
            StudyRecord.user_id == user_id
        ).order_by(StudyRecord.created_at.desc()).limit(limit).all()

    def close(self):
        self.db.close()
