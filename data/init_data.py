import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from models.database import init_db, SessionLocal
from models import User, ExamPaper, Question, KnowledgePoint, WrongQuestion, StudyRecord
from services.ebbinghaus_service import EbbinghausService
from datetime import datetime, timedelta
import hashlib


def _hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()


def init_test_data():
    init_db()
    db = SessionLocal()

    try:
        if db.query(User).count() > 0:
            print("数据库已存在数据，跳过初始化")
            return

        print("正在初始化测试数据...")

        user = User(
            username="testuser",
            email="test@example.com",
            password_hash=_hash_password("123456"),
            is_active=True
        )
        db.add(user)
        db.flush()

        kp_data = [
            ("高等数学", "极限与连续"),
            ("高等数学", "导数与微分"),
            ("高等数学", "中值定理"),
            ("高等数学", "不定积分"),
            ("高等数学", "定积分"),
            ("高等数学", "二重积分"),
            ("高等数学", "级数收敛"),
            ("高等数学", "微分方程"),
            ("线性代数", "行列式"),
            ("线性代数", "矩阵"),
            ("线性代数", "向量"),
            ("线性代数", "线性方程组"),
            ("线性代数", "特征值与特征向量"),
            ("概率论", "随机事件与概率"),
            ("概率论", "随机变量及其分布"),
            ("概率论", "随机变量的数字特征"),
        ]

        kp_map = {}
        for category, name in kp_data:
            kp = KnowledgePoint(name=name, category=category, description=f"{category} - {name}")
            db.add(kp)
            db.flush()
            kp_map[name] = kp.id

        paper1 = ExamPaper(
            title="2024年全国硕士研究生招生考试数学（一）",
            year=2024,
            subject="数学一",
            total_score=150,
            duration=180,
            description="2024年考研数学一真题"
        )
        db.add(paper1)
        db.flush()

        paper2 = ExamPaper(
            title="2023年全国硕士研究生招生考试数学（一）",
            year=2023,
            subject="数学一",
            total_score=150,
            duration=180,
            description="2023年考研数学一真题"
        )
        db.add(paper2)
        db.flush()

        questions_paper1 = [
            {
                "question_number": 1,
                "question_type": "选择题",
                "content": "设函数 $f(x) = \\frac{x^2 - 1}{x - 1}$，则 $\\lim_{x \\to 1} f(x)$ 的值为：",
                "options": "A. 0\nB. 1\nC. 2\nD. 不存在",
                "correct_answer": "C",
                "analysis": "将分子因式分解：$x^2-1=(x-1)(x+1)$，约去公因子$(x-1)$，得$f(x)=x+1$，所以极限为$1+1=2$。",
                "knowledge_point_ids": str(kp_map["极限与连续"]),
                "difficulty": 2,
                "score": 5
            },
            {
                "question_number": 2,
                "question_type": "选择题",
                "content": "函数 $f(x) = x^3 - 3x$ 在区间 $[-2, 2]$ 上的最大值为：",
                "options": "A. 2\nB. 4\nC. -2\nD. 0",
                "correct_answer": "A",
                "analysis": "求导得$f'(x)=3x^2-3=3(x-1)(x+1)$，驻点$x=\\pm1$。比较$f(-2)=-2, f(-1)=2, f(1)=-2, f(2)=2$，最大值为2。",
                "knowledge_point_ids": str(kp_map["导数与微分"]),
                "difficulty": 2,
                "score": 5
            },
            {
                "question_number": 3,
                "question_type": "选择题",
                "content": "设函数 $f(x)$ 在 $[0, 1]$ 上连续，在 $(0, 1)$ 内可导，且 $f(0) = 0, f(1) = 1$，则至少存在一点 $\\xi \\in (0, 1)$，使得：",
                "options": "A. $f'(\\xi) = 0$\nB. $f'(\\xi) = 1$\nC. $f(\\xi) = \\xi$\nD. $f'(\\xi) = 2$",
                "correct_answer": "B",
                "analysis": "由拉格朗日中值定理，存在$\\xi\\in(0,1)$，使得$f'(\\xi)=\\frac{f(1)-f(0)}{1-0}=\\frac{1-0}{1}=1$。",
                "knowledge_point_ids": str(kp_map["中值定理"]),
                "difficulty": 3,
                "score": 5
            },
            {
                "question_number": 4,
                "question_type": "选择题",
                "content": "计算 $\\int \\frac{1}{x^2 + 1} dx$：",
                "options": "A. $\\ln(x^2+1) + C$\nB. $\\arctan x + C$\nC. $\\frac{1}{x} + C$\nD. $x + C$",
                "correct_answer": "B",
                "analysis": "这是基本积分公式：$\\int\\frac{1}{x^2+1}dx = \\arctan x + C$。",
                "knowledge_point_ids": str(kp_map["不定积分"]),
                "difficulty": 1,
                "score": 5
            },
            {
                "question_number": 5,
                "question_type": "填空题",
                "content": "计算定积分 $\\int_0^1 x^2 dx = $ ______",
                "options": "",
                "correct_answer": "1/3",
                "analysis": "$\\int_0^1 x^2 dx = \\frac{x^3}{3}|_0^1 = \\frac{1}{3} - 0 = \\frac{1}{3}$。",
                "knowledge_point_ids": str(kp_map["定积分"]),
                "difficulty": 1,
                "score": 5
            },
            {
                "question_number": 6,
                "question_type": "选择题",
                "content": "级数 $\\sum_{n=1}^{\\infty} \\frac{1}{n^2}$ 的敛散性为：",
                "options": "A. 发散\nB. 条件收敛\nC. 绝对收敛\nD. 无法判断",
                "correct_answer": "C",
                "analysis": "这是p-级数，p=2>1，由p-级数判别法知$\\sum\\frac{1}{n^2}$收敛，且为正项级数，故绝对收敛。",
                "knowledge_point_ids": str(kp_map["级数收敛"]),
                "difficulty": 2,
                "score": 5
            },
            {
                "question_number": 7,
                "question_type": "选择题",
                "content": "微分方程 $y' + y = 0$ 的通解为：",
                "options": "A. $y = Ce^x$\nB. $y = Ce^{-x}$\nC. $y = Cx$\nD. $y = C$",
                "correct_answer": "B",
                "analysis": "分离变量：$\\frac{dy}{y}=-dx$，积分得$\\ln|y|=-x+C_1$，即$y=Ce^{-x}$。",
                "knowledge_point_ids": str(kp_map["微分方程"]),
                "difficulty": 2,
                "score": 5
            },
            {
                "question_number": 8,
                "question_type": "选择题",
                "content": "设行列式 $D = \\begin{vmatrix} 1 & 2 \\\\ 3 & 4 \\end{vmatrix}$，则 $D$ 的值为：",
                "options": "A. -2\nB. 2\nC. -10\nD. 10",
                "correct_answer": "A",
                "analysis": "二阶行列式$\\begin{vmatrix}a&b\\\\c&d\\end{vmatrix}=ad-bc=1\\times4-2\\times3=4-6=-2$。",
                "knowledge_point_ids": str(kp_map["行列式"]),
                "difficulty": 1,
                "score": 5
            },
            {
                "question_number": 9,
                "question_type": "填空题",
                "content": "设矩阵 $A = \\begin{pmatrix} 1 & 0 \\\\ 0 & 2 \\end{pmatrix}$，则 $A$ 的特征值为 ______",
                "options": "",
                "correct_answer": "1,2",
                "analysis": "对角矩阵的特征值就是对角线上的元素，即$\\lambda_1=1, \\lambda_2=2$。",
                "knowledge_point_ids": str(kp_map["特征值与特征向量"]),
                "difficulty": 1,
                "score": 5
            },
            {
                "question_number": 10,
                "question_type": "解答题",
                "content": "计算二重积分 $\\iint_D xydxdy$，其中 $D$ 是由 $y = x, y = 0, x = 1$ 所围成的区域。",
                "options": "",
                "correct_answer": "1/8",
                "analysis": "D可表示为：$0\\leq x\\leq1, 0\\leq y\\leq x$\n\n$\\iint_D xydxdy = \\int_0^1 dx \\int_0^x xydy$\n$= \\int_0^1 x\\cdot\\frac{y^2}{2}|_0^x dx = \\int_0^1 \\frac{x^3}{2}dx$\n$= \\frac{1}{2}\\cdot\\frac{x^4}{4}|_0^1 = \\frac{1}{8}$",
                "knowledge_point_ids": str(kp_map["二重积分"]),
                "difficulty": 3,
                "score": 10
            },
        ]

        for q in questions_paper1:
            question = Question(exam_paper_id=paper1.id, **q)
            db.add(question)

        questions_paper2 = [
            {
                "question_number": 1,
                "question_type": "选择题",
                "content": "设随机变量 $X \\sim N(0, 1)$，则 $E(X^2)$ 的值为：",
                "options": "A. 0\nB. 1\nC. 2\nD. 3",
                "correct_answer": "B",
                "analysis": "因为$X\\sim N(0,1)$，所以$E(X)=0, D(X)=1$。由$D(X)=E(X^2)-[E(X)]^2$，得$E(X^2)=D(X)+[E(X)]^2=1+0=1$。",
                "knowledge_point_ids": str(kp_map["随机变量的数字特征"]),
                "difficulty": 2,
                "score": 5
            },
            {
                "question_number": 2,
                "question_type": "选择题",
                "content": "设 $A, B$ 是两个随机事件，$P(A) = 0.5, P(B) = 0.6, P(A \\cup B) = 0.8$，则 $P(AB)$ 为：",
                "options": "A. 0.2\nB. 0.3\nC. 0.4\nD. 0.5",
                "correct_answer": "B",
                "analysis": "由加法公式$P(A\\cup B)=P(A)+P(B)-P(AB)$，得$P(AB)=P(A)+P(B)-P(A\\cup B)=0.5+0.6-0.8=0.3$。",
                "knowledge_point_ids": str(kp_map["随机事件与概率"]),
                "difficulty": 2,
                "score": 5
            },
            {
                "question_number": 3,
                "question_type": "选择题",
                "content": "向量组 $\\alpha_1=(1,0,0), \\alpha_2=(0,1,0), \\alpha_3=(1,1,0)$ 的秩为：",
                "options": "A. 1\nB. 2\nC. 3\nD. 0",
                "correct_answer": "B",
                "analysis": "$\\alpha_3=\\alpha_1+\\alpha_2$，而$\\alpha_1,\\alpha_2$线性无关，所以向量组的秩为2。",
                "knowledge_point_ids": str(kp_map["向量"]),
                "difficulty": 2,
                "score": 5
            },
            {
                "question_number": 4,
                "question_type": "填空题",
                "content": "设矩阵 $A = \\begin{pmatrix} 1 & 2 \\\\ 3 & 4 \\end{pmatrix}$，则 $|A| = $ ______",
                "options": "",
                "correct_answer": "-2",
                "analysis": "$|A| = 1\\times4 - 2\\times3 = 4 - 6 = -2$。",
                "knowledge_point_ids": str(kp_map["矩阵"]),
                "difficulty": 1,
                "score": 5
            },
            {
                "question_number": 5,
                "question_type": "解答题",
                "content": "求线性方程组 $\\begin{cases} x_1 + x_2 = 1 \\\\ x_1 - x_2 = 3 \\end{cases}$ 的解。",
                "options": "",
                "correct_answer": "x1=2,x2=-1",
                "analysis": "两式相加：$2x_1=4 \\Rightarrow x_1=2$\n代入第一式：$2+x_2=1 \\Rightarrow x_2=-1$\n所以解为：$x_1=2, x_2=-1$",
                "knowledge_point_ids": str(kp_map["线性方程组"]),
                "difficulty": 2,
                "score": 10
            },
            {
                "question_number": 6,
                "question_type": "选择题",
                "content": "设随机变量 $X$ 服从参数为 $\\lambda$ 的泊松分布，则 $E(X)$ 为：",
                "options": "A. $\\lambda$\nB. $\\lambda^2$\nC. $\\frac{1}{\\lambda}$\nD. $\\sqrt{\\lambda}$",
                "correct_answer": "A",
                "analysis": "泊松分布$P(\\lambda)$的期望和方差都等于参数$\\lambda$，即$E(X)=\\lambda$。",
                "knowledge_point_ids": str(kp_map["随机变量及其分布"]),
                "difficulty": 1,
                "score": 5
            },
        ]

        for q in questions_paper2:
            question = Question(exam_paper_id=paper2.id, **q)
            db.add(question)

        db.flush()

        all_questions = db.query(Question).order_by(Question.id).all()
        qid_map = {q.question_number: q.id for q in all_questions if q.exam_paper_id == paper1.id}
        qid_map2 = {q.question_number + 10: q.id for q in all_questions if q.exam_paper_id == paper2.id}
        qid_map.update(qid_map2)

        wrong_questions_data = [
            (3, "A", "中值定理应用不熟练", "概念模糊", "not_understand", "https://www.bilibili.com/video/BV1xxx"),
            (6, "A", "级数判别法记错", "公式记忆", "doubtful", None),
            (10, "1/4", "积分区域划分错误", "计算错误", "not_understand", None),
            (11, "C", "期望公式混淆", "概念模糊", "doubtful", "https://www.bilibili.com/video/BV1yyy"),
            (13, "C", "向量组秩的概念不清", "概念模糊", "not_understand", None),
            (15, "x1=1,x2=0", "消元法计算错误", "计算错误", "doubtful", None),
        ]

        for (num_key, user_ans, reason, tags, status, video) in wrong_questions_data:
            q_id = qid_map.get(num_key)
            if not q_id:
                continue

            if status == "mastered":
                review_count = 5
                next_review = EbbinghausService.calculate_next_review(5, datetime.now())
            elif status == "doubtful":
                review_count = 2
                next_review = datetime.now() - timedelta(days=1)
            else:
                review_count = 1
                next_review = datetime.now() - timedelta(hours=2)

            wq = WrongQuestion(
                user_id=user.id,
                question_id=q_id,
                user_answer=user_ans,
                error_reason=reason,
                error_tags=tags,
                master_status=status,
                review_count=review_count,
                next_review_time=next_review,
                related_video_url=video,
                notes=f"需要复习{reason}"
            )
            db.add(wq)

            record = StudyRecord(
                user_id=user.id,
                question_id=q_id,
                action="wrong_added",
                is_correct=0
            )
            db.add(record)

        db.commit()

        print("测试数据初始化完成！")
        print(f"  - 用户: testuser / 123456")
        print(f"  - 试卷: {db.query(ExamPaper).count()} 套")
        print(f"  - 题目: {db.query(Question).count()} 道")
        print(f"  - 知识点: {db.query(KnowledgePoint).count()} 个")
        print(f"  - 错题: {db.query(WrongQuestion).count()} 道")

    except Exception as e:
        db.rollback()
        print(f"初始化出错: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    init_test_data()
