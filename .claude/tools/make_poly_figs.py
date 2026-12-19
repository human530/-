"""三段多項式講義的圖：直接算座標輸出 SVG（字夠大、印出來不糊）。

usage: python3 .claude/tools/make_poly_figs.py   → 寫到 數學/img/
"""
import math, os

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "數學", "img")
FONT = "Noto Sans CJK TC, Noto Sans CJK SC, sans-serif"
INK, AX, BLUE, RED, GREEN, GRAY = "#1f2328", "#57606a", "#1f5f8b", "#a0281a", "#1a7f37", "#8c959f"
_clip = [0]


class Panel:
    def __init__(self, x0, y0, w, h, xr, yr):
        self.x0, self.y0, self.w, self.h = x0, y0, w, h
        self.xmin, self.xmax = xr
        self.ymin, self.ymax = yr
        _clip[0] += 1
        self.cid = f"c{_clip[0]}"
        self.parts = [f'<clipPath id="{self.cid}"><rect x="{x0}" y="{y0}" width="{w}" height="{h}"/></clipPath>']

    def X(self, x):
        return self.x0 + (x - self.xmin) / (self.xmax - self.xmin) * self.w

    def Y(self, y):
        return self.y0 + (self.ymax - y) / (self.ymax - self.ymin) * self.h

    def axes(self, xlabel="x", ylabel="y", yaxis=True):
        ax = []
        if self.ymin < 0 < self.ymax:
            y = self.Y(0)
            ax.append(f'<line x1="{self.x0}" y1="{y:.1f}" x2="{self.x0 + self.w}" y2="{y:.1f}" stroke="{AX}" stroke-width="2.5" marker-end="url(#arr)"/>')
            ax.append(self.text(self.xmax, 0, xlabel, dx=-14, dy=34, size=26, color=AX, raw=True))
        if yaxis and self.xmin < 0 < self.xmax:
            x = self.X(0)
            ax.append(f'<line x1="{x:.1f}" y1="{self.y0 + self.h}" x2="{x:.1f}" y2="{self.y0}" stroke="{AX}" stroke-width="2.5" marker-end="url(#arr)"/>')
            ax.append(self.text(0, self.ymax, ylabel, dx=-26, dy=22, size=26, color=AX, raw=True))
        self.parts += ax

    def curve(self, f, a=None, b=None, color=BLUE, width=5, dash=None, n=400):
        a = self.xmin if a is None else a
        b = self.xmax if b is None else b
        pts = []
        for i in range(n + 1):
            x = a + (b - a) * i / n
            pts.append(f"{self.X(x):.1f},{self.Y(f(x)):.1f}")
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(f'<polyline clip-path="url(#{self.cid})" points="{" ".join(pts)}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="round" stroke-linecap="round"{d}/>')

    def seg(self, x1, y1, x2, y2, color=RED, width=4, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.parts.append(f'<line clip-path="url(#{self.cid})" x1="{self.X(x1):.1f}" y1="{self.Y(y1):.1f}" x2="{self.X(x2):.1f}" y2="{self.Y(y2):.1f}" stroke="{color}" stroke-width="{width}" stroke-linecap="round"{d}/>')

    def dot(self, x, y, color=RED, r=8):
        self.parts.append(f'<circle cx="{self.X(x):.1f}" cy="{self.Y(y):.1f}" r="{r}" fill="{color}" stroke="#fff" stroke-width="2"/>')

    def text(self, x, y, s, dx=0, dy=0, size=26, color=INK, anchor="start", weight="normal", raw=False):
        t = (f'<text x="{self.X(x) + dx:.1f}" y="{self.Y(y) + dy:.1f}" font-family="{FONT}" font-size="{size}" '
             f'fill="{color}" text-anchor="{anchor}" font-weight="{weight}">{s}</text>')
        if raw:
            return t
        self.parts.append(t)

    def title(self, s, size=28, color=INK, dy=-14):
        self.parts.append(f'<text x="{self.x0 + self.w / 2:.1f}" y="{self.y0 + dy:.1f}" font-family="{FONT}" font-size="{size}" '
                          f'fill="{color}" text-anchor="middle" font-weight="bold">{s}</text>')

    def svg(self):
        return "\n".join(self.parts)


def write(name, w, h, panels, extra=""):
    head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
            f'<path d="M0,0 L10,5 L0,10 z" fill="{AX}"/></marker></defs>')
    body = "\n".join(p.svg() for p in panels)
    open(os.path.join(OUT, name), "w", encoding="utf-8").write(head + body + extra + "</svg>\n")
    print("wrote", name)


# 1. 微分＝切線斜率
def fig_tangent():
    f = lambda x: x * x - 2 * x + 2
    df = lambda x: 2 * x - 2
    p = Panel(30, 20, 600, 420, (-1.3, 3.5), (-0.6, 5.6))
    p.axes()
    p.curve(f)
    for a, col, lab, dx, dy in [(-0.25, RED, "下坡：f′(x)＜0", 14, -6), (1, GREEN, "頂點：f′(1)＝0", -80, 46), (2.6, RED, "爬坡：f′(x)＞0", -250, -10)]:
        t = lambda x, a=a: f(a) + df(a) * (x - a)
        p.seg(a - 0.75, t(a - 0.75), a + 0.75, t(a + 0.75), color=col, width=4)
        p.dot(a, f(a), color=col)
        p.text(a, f(a), lab, dx=dx, dy=dy, size=27, color=col, weight="bold")
    p.text(1.0, 5.15, "y＝x²−2x＋2", size=27, color=BLUE, weight="bold", anchor="middle")
    p.text(1.0, 4.5, "f′(x)＝2x−2", size=27, color=BLUE, anchor="middle")
    write("數3-0_微分是切線斜率.svg", 660, 460, [p])


# 2. 餘式＝割線／切線
def fig_remainder():
    f = lambda x: 0.25 * x ** 3 - 1.1 * x ** 2 + 0.6 * x + 3.2
    df = lambda x: 0.75 * x ** 2 - 2.2 * x + 0.6
    L = Panel(40, 80, 440, 360, (-0.9, 4.6), (-0.7, 5.2))
    L.axes()
    L.curve(f)
    a, b = 2.0, 4.0
    m = (f(b) - f(a)) / (b - a)
    L.seg(-0.9, f(a) + m * (-0.9 - a), 4.6, f(a) + m * (4.6 - a), color=RED, width=4)
    for x, s in [(a, "a"), (b, "b")]:
        L.seg(x, 0, x, f(x), color=GRAY, width=2.5, dash="8 6")
        L.dot(x, f(x), color=RED)
        L.text(x, 0, s, dx=-8, dy=34, size=28, color=INK, weight="bold")
    L.text(a, f(a), "(a, f(a))", dx=-14, dy=-8, size=24, anchor="end")
    L.text(b, f(b), "(b, f(b))", dx=-118, dy=-6, size=24)
    L.title("除以 (x−a)(x−b)：餘式＝割線", color=RED, dy=-30)
    R = Panel(560, 80, 440, 360, (-0.9, 4.6), (-0.7, 5.2))
    R.axes()
    R.curve(f)
    a = 1.0
    R.seg(-0.9, f(a) + df(a) * (-0.9 - a), 4.6, f(a) + df(a) * (4.6 - a), color=RED, width=4)
    R.seg(a, 0, a, f(a), color=GRAY, width=2.5, dash="8 6")
    R.dot(a, f(a), color=RED)
    R.text(a, 0, "a", dx=-8, dy=34, size=28, weight="bold")
    R.text(a, f(a), "(a, f(a))", dx=12, dy=-18, size=24)
    R.title("除以 (x−a)²：餘式＝切線", color=RED, dy=-30)
    write("數3-1_餘式是割線與切線.svg", 1040, 470, [L, R])


# 3. 限定範圍的最值三情況
def fig_interval():
    f = lambda x: 0.55 * (x - 2) ** 2 + 1.6
    cases = [((3.0, 4.6), "頂點在範圍左邊", "一路上升：比兩端點"),
             ((0.9, 4.3), "頂點在範圍內", "頂點＋較遠的端點"),
             ((-0.6, 1.2), "頂點在範圍右邊", "一路下降：比兩端點")]
    panels = []
    for i, ((lo, hi), t1, t2) in enumerate(cases):
        p = Panel(30 + i * 360, 92, 320, 300, (-1.2, 5.2), (-0.8, 6.3))
        p.axes(yaxis=True)
        p.curve(f, color=GRAY, width=3)
        p.curve(f, lo, hi, color=BLUE, width=7)
        p.seg(lo, 0, hi, 0, color=GREEN, width=9)
        p.seg(2, 0, 2, f(2), color=GRAY, width=2, dash="6 6")
        xs = [lo, hi] + ([2] if lo < 2 < hi else [])
        vals = [(f(x), x) for x in xs]
        (ymax, xmax), (ymin, xmin) = max(vals), min(vals)
        p.dot(xmax, ymax, color=RED, r=9)
        p.text(xmax, ymax, "最大", dx=-24, dy=-16, size=25, color=RED, weight="bold")
        p.dot(xmin, ymin, color=BLUE, r=9)
        p.text(xmin, ymin, "最小", dx=-24, dy=38, size=25, color=BLUE, weight="bold")
        p.title(t1, size=28, dy=-48)
        p.title(t2, size=24, color=GREEN, dy=-14)
        panels.append(p)
    write("數3-2_區間最值三情況.svg", 1080, 410, panels)


# 4. 三次函數四型
def fig_cubic4():
    specs = [(lambda x: 0.45 * x ** 3 + 0.6 * x, "a＞0，ap≥0", "一路上升"),
             (lambda x: 0.45 * x ** 3 - 1.6 * x, "a＞0，ap＜0", "一峰一谷"),
             (lambda x: -0.45 * x ** 3 - 0.6 * x, "a＜0，ap≥0", "一路下降"),
             (lambda x: -0.45 * x ** 3 + 1.6 * x, "a＜0，ap＜0", "一谷一峰")]
    panels = []
    for i, (f, t1, t2) in enumerate(specs):
        col, row = i % 2, i // 2
        p = Panel(40 + col * 450, 80 + row * 330, 380, 230, (-2.6, 2.6), (-3.2, 3.2))
        p.axes(xlabel="", ylabel="")
        p.curve(f, width=6)
        p.dot(0, 0, color=GREEN, r=8)
        p.title(f'{t1}：<tspan fill="{RED}">{t2}</tspan>', size=29, dy=-20)
        panels.append(p)
    extra = (f'<text x="520" y="{80 + 330 + 230 + 40}" font-family="{FONT}" font-size="24" fill="{AX}" text-anchor="middle">'
             f'綠點＝對稱中心；a 決定右端往哪走，ap 決定有沒有起伏</text>')
    write("數3-3_三次函數四型.svg", 920, 700, panels, extra)


# 5. 對稱中心與峰谷
def fig_center():
    f = lambda x: x ** 3 - 6 * x ** 2 + 9 * x + 1
    p = Panel(40, 30, 620, 420, (-0.5, 4.5), (-1.6, 7.6))
    p.axes()
    p.curve(f)
    p.seg(1.3, 3 - 3 * (1.3 - 2), 2.68, 3 - 3 * (2.68 - 2), color=GREEN, width=4, dash="10 7")
    p.seg(1, 5, 3, 1, color=GRAY, width=2.5, dash="5 6")
    p.dot(1, 5, color=RED, r=9)
    p.dot(3, 1, color=BLUE, r=9)
    p.dot(2, 3, color=GREEN, r=10)
    p.text(1, 5, "峰 (1, 5)", dx=-56, dy=-22, size=28, color=RED, weight="bold")
    p.text(2.9, 0.22, "谷 (3, 1)", size=28, color=BLUE, weight="bold", anchor="end")
    p.text(2, 3, "對稱中心 (2, 3)", dx=24, dy=10, size=28, color=GREEN, weight="bold")
    p.text(0.2, 2.0, "中心的切線", size=25, color=GREEN)
    p.text(0.2, 1.35, "斜率 p＝−3", size=25, color=GREEN)
    p.text(0.15, 6.9, "y＝x³−6x²＋9x＋1", size=27, color=BLUE, weight="bold")
    write("數3-3_對稱中心與峰谷.svg", 700, 480, [p])


# 6. 奇穿偶彈
def fig_multiplicity():
    specs = [(lambda x: 0.9 * x, "(x−a)：穿過"), (lambda x: 0.75 * x * x, "(x−a)²：彈回"), (lambda x: 0.6 * x ** 3, "(x−a)³：變平再穿過")]
    panels = []
    for i, (f, t) in enumerate(specs):
        p = Panel(30 + i * 350, 70, 300, 250, (-1.8, 1.8), (-1.6, 1.8))
        p.axes(xlabel="", yaxis=False)
        p.curve(f, width=6)
        p.dot(0, 0, color=RED, r=9)
        p.text(0, 0, "a", dx=-8, dy=40, size=28, weight="bold")
        p.title(t, size=29, color=RED, dy=-20)
        panels.append(p)
    write("數3-3_奇穿偶彈.svg", 1060, 340, panels)


# 7. 二次不等式：大於取兩邊、小於取中間
def fig_quad_ineq():
    f = lambda x: x * x - x - 6
    p = Panel(30, 40, 700, 400, (-4.2, 5.2), (-8.0, 9.5))
    p.axes(yaxis=False)
    p.curve(f, -4.2, -2, color=GREEN, width=6)
    p.curve(f, 3, 5.2, color=GREEN, width=6)
    p.curve(f, -2, 3, color=RED, width=6)
    p.seg(-4.2, 0, -2, 0, color=GREEN, width=10)
    p.seg(3, 0, 5.2, 0, color=GREEN, width=10)
    p.seg(-2, 0, 3, 0, color=RED, width=10)
    p.dot(-2, 0, color=INK, r=7)
    p.dot(3, 0, color=INK, r=7)
    p.text(-2, 0, "α", dx=-30, dy=40, size=30, weight="bold")
    p.text(3, 0, "β", dx=12, dy=40, size=30, weight="bold")
    p.text(0.5, 7.6, "y＞0：取兩邊", size=29, color=GREEN, weight="bold", anchor="middle")
    p.text(0.5, 6.1, "x＜α 或 x＞β", size=27, color=GREEN, anchor="middle")
    p.text(0.5, -3.4, "y＜0：取中間", size=29, color=RED, weight="bold", anchor="middle")
    p.text(0.5, -4.9, "α＜x＜β", size=27, color=RED, anchor="middle")
    p.text(5.1, -6.6, "y＝(x−α)(x−β)", size=27, color=BLUE, anchor="end", weight="bold")
    write("數3-4_二次不等式圖形.svg", 760, 470, [p])


# 8. 穿根法（標根畫波浪）
def fig_wave():
    g = lambda x: (x + 2) * (x - 1) ** 2 * (x - 3)
    s = lambda x: math.copysign(abs(g(x)) ** 0.42, g(x))
    p = Panel(40, 70, 860, 250, (-3.6, 4.3), (-3.3, 3.3))
    p.axes(xlabel="x", yaxis=False)
    p.curve(s, width=5)
    for r in (-2, 1, 3):
        p.dot(r, 0, color=INK, r=8)
    p.text(-2, 0, "−2", dx=-8, dy=40, size=30, anchor="end", weight="bold")
    p.text(1, 0, "1", dy=-14, size=30, anchor="middle", weight="bold")
    p.text(3, 0, "3", dx=8, dy=40, size=30, weight="bold")
    for xm, sign, col in [(-3.0, "＋", GREEN), (-0.5, "－", RED), (2.0, "－", RED), (3.75, "＋", GREEN)]:
        p.text(xm, 1.9 if sign == "＋" else -1.3, sign, size=40, color=col, anchor="middle", weight="bold")
    p.text(3.0, 3.0, "從右上開始", size=25, color=BLUE, anchor="end")
    p.text(1, 0, "二次：彈回", dy=-56, size=25, color=RED, anchor="middle")
    p.text(-2, 0, "一次：穿過", dx=12, dy=-16, size=25, color=AX)
    p.text(3, 0, "一次：穿過", dx=-12, dy=-16, size=25, color=AX, anchor="end")
    p.title("(x＋2)(x−1)²(x−3) 的正負", size=29, dy=-28)
    write("數3-4_穿根法.svg", 940, 340, [p])


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for fn in [fig_tangent, fig_remainder, fig_interval, fig_cubic4, fig_center, fig_multiplicity, fig_quad_ineq, fig_wave]:
        fn()
