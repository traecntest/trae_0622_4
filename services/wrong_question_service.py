from typing import List, Optional
from datetime import datetime
from models import SessionLocal, WrongQuestion, Question, KnowledgePoint, StudyRecord
from services.ebbinghaus_service import EbbinghausService


class WrongQuestionService:
    def __init__(self):
        self.db = SessionLocal()

    def add_wrong_question(self, user_id: int, question_id: int,
                           user_answer: str = None, error_reason: str = None,
                           error_tags: str = None, master_status: str = "not_understand",
                           related_video_url: str = None, notes: str = None) -> WrongQuestion:
        existing = self.db.query(WrongQuestion).filter(
            WrongQuestion.user_id == user_id,
            WrongQuestion.question_id == question_id
        ).first()

        if existing:
            existing.review_count += 1
            existing.last_review_time = datetime.now()
            existing.next_review_time = EbbinghausService.calculate_next_review(
                existing.review_count
            )
            if master_status:
                existing.master_status = master_status
            if user_answer:
                existing.user_answer = user_answer
            self.db.commit()
            return existing

        wq = WrongQuestion(
            user_id=user_id,
            question_id=question_id,
            user_answer=user_answer,
            error_reason=error_reason,
            error_tags=error_tags,
            master_status=master_status,
            review_count=1,
            next_review_time=EbbinghausService.calculate_next_review(1),
            related_video_url=related_video_url,
            notes=notes
        )
        self.db.add(wq)

        record = StudyRecord(
            user_id=user_id,
            question_id=question_id,
            action="wrong_added",
            is_correct=0
        )
        self.db.add(record)
        self.db.commit()
        return wq

    def get_wrong_questions(self, user_id: int, status: str = None,
                            knowledge_point_id: int = None,
                            only_due: bool = False) -> List[WrongQuestion]:
        query = self.db.query(WrongQuestion).filter(
            WrongQuestion.user_id == user_id,
            WrongQuestion.is_archived == False
        )
        if status:
            query = query.filter(WrongQuestion.master_status == status)
        if only_due:
            query = query.filter(WrongQuestion.next_review_time <= datetime.now())
        if knowledge_point_id:
            question_ids = [
                wq.question_id for wq in query.all()
                if wq.question and str(knowledge_point_id) in (wq.question.knowledge_point_ids or "")
            ]
            query = query.filter(WrongQuestion.question_id.in_(question_ids))
        return query.order_by(WrongQuestion.created_at.desc()).all()

    def get_wrong_question_by_id(self, wq_id: int) -> Optional[WrongQuestion]:
        return self.db.query(WrongQuestion).filter(WrongQuestion.id == wq_id).first()

    def update_master_status(self, wq_id: int, status: str) -> bool:
        wq = self.get_wrong_question_by_id(wq_id)
        if not wq:
            return False
        wq.master_status = status
        wq.review_count += 1
        wq.last_review_time = datetime.now()
        if status == "mastered":
            wq.next_review_time = EbbinghausService.calculate_next_review(wq.review_count)
        else:
            wq.next_review_time = EbbinghausService.calculate_next_review(0)
        self.db.commit()
        return True

    def update_notes(self, wq_id: int, notes: str) -> bool:
        wq = self.get_wrong_question_by_id(wq_id)
        if not wq:
            return False
        wq.notes = notes
        self.db.commit()
        return True

    def update_video_url(self, wq_id: int, url: str) -> bool:
        wq = self.get_wrong_question_by_id(wq_id)
        if not wq:
            return False
        wq.related_video_url = url
        self.db.commit()
        return True

    def archive_wrong_question(self, wq_id: int) -> bool:
        wq = self.get_wrong_question_by_id(wq_id)
        if not wq:
            return False
        wq.is_archived = True
        self.db.commit()
        return True

    def get_due_review_count(self, user_id: int) -> int:
        return self.db.query(WrongQuestion).filter(
            WrongQuestion.user_id == user_id,
            WrongQuestion.is_archived == False,
            WrongQuestion.next_review_time <= datetime.now()
        ).count()

    def get_wrong_questions_grouped_by_knowledge(self, user_id: int) -> dict:
        result = {}
        wqs = self.get_wrong_questions(user_id)
        for wq in wqs:
            if not wq.question:
                continue
            kp_ids = wq.question.knowledge_point_ids or ""
            for kp_id in kp_ids.split(","):
                if not kp_id.strip():
                    continue
                kp = self.db.query(KnowledgePoint).filter(KnowledgePoint.id == int(kp_id)).first()
                kp_name = kp.name if kp else f"知识点{kp_id}"
                if kp_name not in result:
                    result[kp_name] = []
                result[kp_name].append(wq)
        return result

    def close(self):
        self.db.close()
