import re
import io
import base64
import hashlib
import os

try:
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.font_manager as fm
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
                _nl = _prop.get_name().lower()
                if any(k in _nl for k in ['cjk', 'hei', 'song', 'kai', 'yuan', 'wenquan', 'droid', 'noto']):
                    _chinese_font = _prop.get_name()
                    break
            except Exception:
                pass
    _font_list = [_chinese_font, 'DejaVu Sans'] if _chinese_font else ['DejaVu Sans']
    matplotlib.rcParams['font.sans-serif'] = _font_list
    matplotlib.rcParams['axes.unicode_minus'] = False
    from matplotlib.figure import Figure
    import warnings
    warnings.filterwarnings('ignore', category=UserWarning)
    _MATPLOTLIB_OK = True
except Exception:
    _MATPLOTLIB_OK = False

_INLINE_LATEX = re.compile(r'\$([^$]+)\$')
_DISPLAY_LATEX = re.compile(r'\$\$(.+?)\$\$', re.DOTALL)

_LATEX_CACHE = {}


def _render_latex_to_png(latex_str: str, fontsize: int = 16, display: bool = False) -> str | None:
    cache_key = hashlib.md5(f"{latex_str}|{fontsize}|{display}".encode('utf-8')).hexdigest()
    if cache_key in _LATEX_CACHE:
        return _LATEX_CACHE[cache_key]
    if not _MATPLOTLIB_OK:
        return None

    try:
        processed_latex = latex_str
        dpi = 150
        fig = Figure(figsize=(8, 2))
        ax = fig.add_axes([0, 0, 1, 1])
        ax.set_axis_off()

        env_pattern = re.compile(r'\\begin\{[^}]+\}')
        has_env = bool(env_pattern.search(processed_latex))

        if display:
            style = r'\displaystyle'
            if has_env:
                t = ax.text(0.5, 0.5, f'{style} {processed_latex}', fontsize=fontsize,
                            ha='center', va='center', usetex=False,
                            transform=ax.transAxes)
            else:
                t = ax.text(0.5, 0.5, f'${style} {processed_latex}$', fontsize=fontsize,
                            ha='center', va='center', usetex=False,
                            transform=ax.transAxes)
        else:
            if has_env:
                t = ax.text(0.5, 0.5, f'{processed_latex}', fontsize=fontsize,
                            ha='center', va='center', usetex=False,
                            transform=ax.transAxes)
            else:
                t = ax.text(0.5, 0.5, f'${processed_latex}$', fontsize=fontsize,
                            ha='center', va='center', usetex=False,
                            transform=ax.transAxes)

        fig.canvas.draw()
        try:
            bbox = t.get_window_extent(renderer=fig.canvas.get_renderer())
        except Exception:
            try:
                bbox = t.get_window_extent()
            except Exception:
                try:
                    from matplotlib.transforms import Bbox
                    fig_bbox = fig.get_tightbbox(fig.canvas.get_renderer()
                        if hasattr(fig.canvas, 'get_renderer') else None)
                    bbox = Bbox.from_bounds(
                        fig_bbox.x0, fig_bbox.y0,
                        max(fig_bbox.width, 0.5), max(fig_bbox.height, 0.3)
                    )
                except Exception:
                    bbox = None

        if bbox is not None:
            w_in = bbox.width / dpi + 0.15
            h_in = bbox.height / dpi + 0.12
        else:
            w_in = len(latex_str) * 0.15 + 0.5
            h_in = 1.0

        fig.set_size_inches(max(w_in, 0.5), max(h_in, 0.3))

        buf = io.BytesIO()
        fig.savefig(buf, format='png', dpi=dpi, bbox_inches='tight',
                    pad_inches=0.05, transparent=True, facecolor='none')
        img_b64 = base64.b64encode(buf.getvalue()).decode('utf-8')
        buf.close()

        _LATEX_CACHE[cache_key] = img_b64
        return img_b64
    except Exception:
        try:
            import traceback
            traceback.print_exc()
        except Exception:
            pass
        return None


def _escape_html(s: str) -> str:
    return (s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')
            .replace('"', '&quot;').replace("'", '&#39;'))


def _wrap_math_img(base64_png: str, alt_text: str, inline: bool = True,
                   valign: str = 'middle') -> str:
    display_style = "display:inline;" if inline else "display:block;margin:8px auto;"
    vert = f"vertical-align:{valign};" if inline else ""
    alt = _escape_html(alt_text)
    return (f'<img src="data:image/png;base64,{base64_png}" '
            f'alt="{alt}" title="{alt}" style="{vert}{display_style} '
            f'max-height:36px; margin: 2px 1px;" />')


class MathRenderer:
    LATEX_PATTERN = _INLINE_LATEX

    @classmethod
    def render_to_html(cls, text: str, fontsize: int = 16) -> str:
        if not text:
            return ""

        parts = []
        last = 0

        def _handle_match(m, inline=True):
            nonlocal parts, last
            start, end = m.span()
            if start > last:
                parts.append(_escape_html(text[last:start]))
            latex = m.group(1).strip()
            b64 = _render_latex_to_png(latex, fontsize=fontsize, display=not inline)
            if b64:
                parts.append(_wrap_math_img(b64, latex, inline=inline, valign='middle'))
            else:
                if inline:
                    parts.append(f'<i style="font-family:serif;">{_escape_html(latex)}</i>')
                else:
                    parts.append(f'<div style="text-align:center;font-family:serif;font-style:italic;margin:6px 0;">{_escape_html(latex)}</div>')
            return m.group(0)

        def _sub_display(m):
            _handle_match(m, inline=False)
            return ""

        def _sub_inline(m):
            _handle_match(m, inline=True)
            return ""

        import re as _re
        remaining = text
        while True:
            dm = _DISPLAY_LATEX.search(remaining)
            im = _INLINE_LATEX.search(remaining)
            if not dm and not im:
                parts.append(_escape_html(remaining))
                break
            if dm and (not im or dm.start() < im.start()):
                m = dm
                parts.append(_escape_html(remaining[:m.start()]))
                latex = m.group(1).strip()
                b64 = _render_latex_to_png(latex, fontsize=fontsize + 2, display=True)
                if b64:
                    parts.append(_wrap_math_img(b64, latex, inline=False))
                else:
                    parts.append(f'<div style="text-align:center;font-family:serif;font-style:italic;margin:6px 0;">{_escape_html(latex)}</div>')
                remaining = remaining[m.end():]
            else:
                m = im
                parts.append(_escape_html(remaining[:m.start()]))
                latex = m.group(1).strip()
                b64 = _render_latex_to_png(latex, fontsize=fontsize, display=False)
                if b64:
                    parts.append(_wrap_math_img(b64, latex, inline=True, valign='middle'))
                else:
                    parts.append(f'<i style="font-family:serif;">{_escape_html(latex)}</i>')
                remaining = remaining[m.end():]

        html = ''.join(parts).replace('\n', '<br>')
        return html

    @classmethod
    def extract_latex(cls, text: str) -> list:
        if not text:
            return []
        results = []
        results.extend(_DISPLAY_LATEX.findall(text))
        results.extend(_INLINE_LATEX.findall(text))
        return results

    @classmethod
    def format_question_text(cls, text: str) -> str:
        html = """
        <div style="font-size:15px; line-height:2.0; color:#2c3e50; padding:6px 4px;">
            {content}
        </div>
        """
        return html.format(content=cls.render_to_html(text, fontsize=16))

    @classmethod
    def format_analysis_text(cls, text: str) -> str:
        html = """
        <div style="font-size:14px; line-height:1.9; color:#1e7e34; padding:10px; background:#f8fff8; border-left:3px solid #27ae60; margin-top:8px;">
            <b style="color:#27ae60;">解析：</b>{content}
        </div>
        """
        return html.format(content=cls.render_to_html(text, fontsize=15))

    @classmethod
    def format_option_text(cls, text: str) -> str:
        parts = _escape_html(text).split('.', 1)
        if len(parts) == 2:
            key, body = parts[0], parts[1]
            rendered_body = cls.render_to_html(body, fontsize=14)
            return f'<b>{key}.</b> {rendered_body}'
        return cls.render_to_html(text, fontsize=14)
