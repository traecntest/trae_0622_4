import re


class MathRenderer:
    LATEX_PATTERN = re.compile(r'\$([^$]+)\$')

    @classmethod
    def render_to_html(cls, text: str) -> str:
        if not text:
            return ""
        html = text.replace('\n', '<br>')
        html = cls.LATEX_PATTERN.sub(lambda m: f'<span style="color:#2c3e50;font-style:italic;font-family:serif;">{m.group(1)}</span>', html)
        return html

    @classmethod
    def extract_latex(cls, text: str) -> list:
        if not text:
            return []
        return cls.LATEX_PATTERN.findall(text)

    @classmethod
    def format_question_text(cls, text: str) -> str:
        html = """
        <div style="font-size:14px; line-height:1.8; color:#2c3e50; padding:10px;">
            {content}
        </div>
        """
        return html.format(content=cls.render_to_html(text))

    @classmethod
    def format_analysis_text(cls, text: str) -> str:
        html = """
        <div style="font-size:13px; line-height:1.8; color:#27ae60; padding:10px; background:#f8fff8;">
            <b>解析：</b>{content}
        </div>
        """
        return html.format(content=cls.render_to_html(text))
