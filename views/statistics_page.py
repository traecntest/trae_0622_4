from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGroupBox, QGridLayout,
    QFrame, QProgressBar
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from utils import AppTheme
from services import StatisticsService

import matplotlib
matplotlib.use('QtAgg')
import matplotlib.font_manager as fm
try:
    fm.fontManager.__init__()
except Exception:
    pass
_chinese_font = None
for _fname in ['WenQuanYi Zen Hei', 'Droid Sans Fallback', 'Noto Sans CJK SC', 'SimHei', 'Microsoft YaHei']:
    try:
        _found = fm.findfont(fm.FontProperties(family=_fname), fallback_to_default=False)
        if _found and 'DejaVu' not in _found:
            _chinese_font = _fname
            break
    except Exception:
        continue
if _chinese_font is None:
    for _fp in fm.findSystemFonts():
        try:
            _prop = fm.FontProperties(fname=_fp)
            _name_lower = _prop.get_name().lower()
            if any(c in _name_lower for c in ['cjk', 'hei', 'song', 'kai', 'yuan', 'wenquan', 'droid', 'noto']):
                _chinese_font = _prop.get_name()
                break
        except Exception:
            pass
_font_list = [_chinese_font, 'DejaVu Sans'] if _chinese_font else ['DejaVu Sans']
matplotlib.rcParams['font.sans-serif'] = _font_list
matplotlib.rcParams['axes.unicode_minus'] = False
import warnings
warnings.filterwarnings('ignore', category=UserWarning)
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams['font.sans-serif'] = _font_list
plt.rcParams['axes.unicode_minus'] = False


class StatisticsPage(QWidget):
    def __init__(self, user_id: int, parent=None):
        super().__init__(parent)
        self.user_id = user_id
        self.stats_service = StatisticsService()
        self._init_ui()
        self.refresh_data()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        top_bar = QFrame()
        top_bar.setStyleSheet(f"background-color: {AppTheme.CARD_COLOR}; border-bottom: 1px solid {AppTheme.BORDER_COLOR};")
        top_layout = QHBoxLayout(top_bar)
        top_layout.setContentsMargins(20, 12, 20, 12)

        title_label = QLabel("数据统计")
        title_label.setProperty("title", True)
        top_layout.addWidget(title_label)

        top_layout.addStretch()

        refresh_btn = QLabel("点击下方图表刷新数据")
        refresh_btn.setStyleSheet(f"color: {AppTheme.TEXT_SECONDARY};")
        top_layout.addWidget(refresh_btn)

        layout.addWidget(top_bar)

        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(20, 15, 20, 15)
        content_layout.setSpacing(15)

        stats_group = QGroupBox("学习概览")
        stats_grid = QGridLayout(stats_group)

        self.total_wrong_label = self._create_stat_card("错题总数", "0", AppTheme.PRIMARY_COLOR)
        self.mastered_label = self._create_stat_card("已掌握", "0", AppTheme.SUCCESS_COLOR)
        self.not_understand_label = self._create_stat_card("未懂", "0", AppTheme.DANGER_COLOR)
        self.doubtful_label = self._create_stat_card("存疑", "0", AppTheme.WARNING_COLOR)
        self.today_label = self._create_stat_card("今日答题", "0", AppTheme.INFO_COLOR)
        self.accuracy_label = self._create_stat_card("今日正确率", "0%", AppTheme.SUCCESS_COLOR)

        stats_grid.addWidget(self.total_wrong_label, 0, 0)
        stats_grid.addWidget(self.mastered_label, 0, 1)
        stats_grid.addWidget(self.not_understand_label, 0, 2)
        stats_grid.addWidget(self.doubtful_label, 0, 3)
        stats_grid.addWidget(self.today_label, 0, 4)
        stats_grid.addWidget(self.accuracy_label, 0, 5)

        content_layout.addWidget(stats_group)

        charts_row = QHBoxLayout()
        charts_row.setSpacing(15)

        radar_group = QGroupBox("薄弱知识点雷达图")
        radar_layout = QVBoxLayout(radar_group)
        self.radar_canvas = FigureCanvas(Figure(figsize=(5, 4)))
        radar_layout.addWidget(self.radar_canvas)
        charts_row.addWidget(radar_group, 1)

        bar_group = QGroupBox("掌握率分布")
        bar_layout = QVBoxLayout(bar_group)
        self.bar_canvas = FigureCanvas(Figure(figsize=(5, 4)))
        bar_layout.addWidget(self.bar_canvas)
        charts_row.addWidget(bar_group, 1)

        content_layout.addLayout(charts_row, 1)

        line_group = QGroupBox("近7日学习情况")
        line_layout = QVBoxLayout(line_group)
        self.line_canvas = FigureCanvas(Figure(figsize=(10, 3.5)))
        line_layout.addWidget(self.line_canvas)
        content_layout.addWidget(line_group)

        weak_group = QGroupBox("⚠ 薄弱知识点提醒")
        weak_layout = QVBoxLayout(weak_group)
        self.weak_content = QLabel()
        self.weak_content.setWordWrap(True)
        self.weak_content.setStyleSheet("font-size: 14px; line-height: 1.8;")
        weak_layout.addWidget(self.weak_content)
        content_layout.addWidget(weak_group)

        from PySide6.QtWidgets import QScrollArea
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.NoFrame)
        scroll.setWidget(content)
        layout.addWidget(scroll, 1)

    def _create_stat_card(self, title, value, color):
        frame = QFrame()
        frame.setStyleSheet(f"""
            QFrame {{
                background-color: {AppTheme.CARD_COLOR};
                border-radius: 8px;
                border: 1px solid {AppTheme.BORDER_COLOR};
            }}
        """)
        v_layout = QVBoxLayout(frame)
        v_layout.setContentsMargins(15, 15, 15, 15)
        v_layout.setSpacing(6)

        title_label = QLabel(title)
        title_label.setStyleSheet(f"color: {AppTheme.TEXT_SECONDARY}; font-size: 12px;")

        value_label = QLabel(str(value))
        value_label.setFont(QFont("Arial", 20, QFont.Bold))
        value_label.setStyleSheet(f"color: {color};")

        v_layout.addWidget(title_label)
        v_layout.addWidget(value_label)
        v_layout.addStretch()
        return frame

    def refresh_data(self):
        stats = self.stats_service.get_user_statistics(self.user_id)

        self._update_stat_card(self.total_wrong_label, str(stats["total_wrong"]))
        self._update_stat_card(self.mastered_label, str(stats["mastered"]))
        self._update_stat_card(self.not_understand_label, str(stats["not_understand"]))
        self._update_stat_card(self.doubtful_label, str(stats["doubtful"]))
        self._update_stat_card(self.today_label, str(stats["today_answered"]))
        self._update_stat_card(self.accuracy_label, f"{stats['today_accuracy']}%")

        kp_analysis = self.stats_service.get_knowledge_point_analysis(self.user_id)
        self._draw_radar_chart(kp_analysis)
        self._draw_bar_chart(kp_analysis)

        weekly_data = self.stats_service.get_weekly_study_data(self.user_id)
        self._draw_line_chart(weekly_data)

        weak_points = self.stats_service.get_weak_points(self.user_id, 5)
        self._show_weak_points(weak_points)

    def _update_stat_card(self, card_widget, value_text):
        layout = card_widget.layout()
        for i in range(layout.count()):
            item = layout.itemAt(i)
            widget = item.widget()
            if isinstance(widget, QLabel) and widget.font().pointSize() >= 14:
                widget.setText(value_text)
                break

    def _draw_radar_chart(self, kp_data):
        self.radar_canvas.figure.clear()
        ax = self.radar_canvas.figure.add_subplot(111, projection='polar')

        if not kp_data:
            ax.set_title("暂无数据")
            self.radar_canvas.draw()
            return

        top_kp = kp_data[:6]
        labels = [d["name"] for d in top_kp]
        values = [max(d["wrong_count"], 1) for d in top_kp]

        num_vars = len(labels)
        angles = np.linspace(0, 2 * np.pi, num_vars, endpoint=False).tolist()
        values += values[:1]
        angles += angles[:1]

        ax.fill(angles, values, alpha=0.25, color=AppTheme.PRIMARY_COLOR)
        ax.plot(angles, values, 'o-', linewidth=2, color=AppTheme.PRIMARY_COLOR)
        ax.set_xticks(angles[:-1])
        ax.set_xticklabels(labels, fontsize=9)
        ax.set_yticklabels([])
        ax.set_title("知识点薄弱程度", fontsize=12, pad=15)

        self.radar_canvas.figure.tight_layout()
        self.radar_canvas.draw()

    def _draw_bar_chart(self, kp_data):
        self.bar_canvas.figure.clear()
        ax = self.bar_canvas.figure.add_subplot(111)

        if not kp_data:
            ax.set_title("暂无数据")
            self.bar_canvas.draw()
            return

        top_kp = kp_data[:8]
        labels = [d["name"] for d in top_kp]
        master_rates = [d["master_rate"] for d in top_kp]

        bars = ax.barh(labels, master_rates, color=AppTheme.PRIMARY_COLOR, alpha=0.7)
        ax.set_xlim(0, 100)
        ax.set_xlabel("掌握率 (%)")
        ax.set_title("各知识点掌握率", fontsize=12, pad=10)
        ax.invert_yaxis()

        for bar, rate in zip(bars, master_rates):
            ax.text(bar.get_width() + 1, bar.get_y() + bar.get_height() / 2,
                    f"{rate}%", va='center', fontsize=9)

        self.bar_canvas.figure.tight_layout()
        self.bar_canvas.draw()

    def _draw_line_chart(self, weekly_data):
        self.line_canvas.figure.clear()
        ax = self.line_canvas.figure.add_subplot(111)

        labels = weekly_data["labels"]
        answered = weekly_data["answered"]
        correct = weekly_data["correct"]

        x = range(len(labels))
        ax.plot(x, answered, 'o-', label="答题数", color=AppTheme.PRIMARY_COLOR, linewidth=2)
        ax.plot(x, correct, 's-', label="正确数", color=AppTheme.SUCCESS_COLOR, linewidth=2)
        ax.fill_between(x, answered, alpha=0.1, color=AppTheme.PRIMARY_COLOR)

        ax.set_xticks(list(x))
        ax.set_xticklabels(labels)
        ax.set_ylabel("题数")
        ax.set_title("近7日学习趋势", fontsize=12, pad=10)
        ax.legend()
        ax.grid(True, alpha=0.3)

        self.line_canvas.figure.tight_layout()
        self.line_canvas.draw()

    def _show_weak_points(self, weak_points):
        if not weak_points:
            self.weak_content.setText("太棒了！暂无明显薄弱知识点，请继续保持！")
            self.weak_content.setStyleSheet(f"font-size: 14px; color: {AppTheme.SUCCESS_COLOR};")
            return

        html = ""
        for i, wp in enumerate(weak_points, 1):
            html += (
                f"<p style='margin: 8px 0;'>"
                f"<b style='color:{AppTheme.DANGER_COLOR};'>{i}. {wp['name']}</b>："
                f"错题 {wp['wrong_count']} 道，已掌握 {wp['mastered']} 道，"
                f"掌握率 <b>{wp['master_rate']}%</b>"
                f"</p>"
            )
        html += "<p style='color: #7f8c8d; font-size: 12px; margin-top: 10px;'>建议优先复习以上薄弱知识点，可前往「我的错题本」进行针对性训练。</p>"
        self.weak_content.setText(html)

    def closeEvent(self, event):
        self.stats_service.close()
        super().closeEvent(event)
