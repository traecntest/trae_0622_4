from typing import List, Optional
from models import SessionLocal, Question, ExamPaper, KnowledgePoint


class QuestionService:
    def __init__(self):
        self.db = SessionLocal()

    def get_all_exam_papers(self) -> List[ExamPaper]:
        return self.db.query(ExamPaper).order_by(ExamPaper.year.desc()).all()

    def get_exam_paper_by_id(self, paper_id: int) -> Optional[ExamPaper]:
        return self.db.query(ExamPaper).filter(ExamPaper.id == paper_id).first()

    def get_questions_by_paper(self, paper_id: int) -> List[Question]:
        return self.db.query(Question).filter(
            Question.exam_paper_id == paper_id
        ).order_by(Question.question_number).all()

    def get_question_by_id(self, question_id: int) -> Optional[Question]:
        return self.db.query(Question).filter(Question.id == question_id).first()

    def get_all_knowledge_points(self) -> List[KnowledgePoint]:
        return self.db.query(KnowledgePoint).order_by(KnowledgePoint.category, KnowledgePoint.name).all()

    def get_knowledge_points_by_ids(self, kp_ids: str) -> List[KnowledgePoint]:
        if not kp_ids:
            return []
        ids = [int(x) for x in kp_ids.split(",") if x.strip()]
        return self.db.query(KnowledgePoint).filter(KnowledgePoint.id.in_(ids)).all()

    def check_answer(self, question_id: int, user_answer: str) -> bool:
        question = self.get_question_by_id(question_id)
        if not question:
            return False
        correct = question.correct_answer.strip().lower()
        user = user_answer.strip().lower()
        return correct == user

    def add_question(self, paper_id: int, content: str, correct_answer: str,
                     question_type: str = "选择题", question_number: int = None,
                     options: str = None, analysis: str = None,
                     knowledge_point_ids: str = None, difficulty: int = 3,
                     score: int = 5) -> Question:
        if question_number is None:
            existing = self.get_questions_by_paper(paper_id)
            question_number = len(existing) + 1
        question = Question(
            exam_paper_id=paper_id,
            question_number=question_number,
            question_type=question_type,
            content=content,
            options=options,
            correct_answer=correct_answer,
            analysis=analysis,
            knowledge_point_ids=knowledge_point_ids,
            difficulty=difficulty,
            score=score
        )
        self.db.add(question)
        self.db.commit()
        return question

    def close(self):
        self.db.close()
