"""含數學式的講義：Markdown（$...$ / $$...$$ LaTeX）→ KaTeX 排版 → A4 PDF。

分數一律寫直立式：原稿用 $\\dfrac{a}{b}$，Obsidian 會直接顯示；
轉 PDF 時先把數學式換成佔位符，跑 handout-pdf 的 build_handout.py，
再用 KaTeX 把數學式排好塞回去，最後交給 render_pdf.js 輸出。

usage: python3 .claude/tools/build_math_handout.py SRC.md OUT.pdf "封面小標" "頁尾標籤"

需求：node、playwright（環境內建）、katex（第一次會自動 npm install 到 KATEX_DIR）。
寫原稿注意：表格裡的絕對值用 \\lvert x \\rvert，不要用 |，否則 Obsidian 表格會斷。
"""
import glob, json, os, re, subprocess, sys, tempfile

SRC, OUT_PDF, KICKER, FOOTER = sys.argv[1:5]
VAULT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
KATEX_DIR = os.environ.get("KATEX_DIR", os.path.expanduser("~/.cache/katex-handout"))
SCRIPTS = os.environ.get("HANDOUT_SCRIPTS") or next(iter(sorted(glob.glob(
    os.path.expanduser("~/.claude/plugins/**/handout-pdf/scripts"), recursive=True))), None)
if not SCRIPTS:
    sys.exit("找不到 handout-pdf 的 scripts 目錄，請設定 HANDOUT_SCRIPTS")

katex_pkg = os.path.join(KATEX_DIR, "node_modules", "katex")
if not os.path.isdir(katex_pkg):
    os.makedirs(KATEX_DIR, exist_ok=True)
    subprocess.run(["npm", "install", "--prefix", KATEX_DIR, "katex@0.16"], check=True)

text = open(SRC, encoding="utf-8").read()
maths = []

def stash(m):
    tex, display = (m.group(1), True) if m.group(1) is not None else (m.group(2), False)
    maths.append({"tex": tex.strip(), "display": display})
    return f"KTXMATH{len(maths) - 1:04d}X"

text = re.sub(r"\$\$(.+?)\$\$|\$(?!\s)([^$\n]+?)(?<!\s)\$", stash, text, flags=re.S)

tmp = tempfile.mkdtemp(prefix="mathhandout-")
tmp_md = os.path.join(tmp, os.path.basename(SRC))
tmp_html = os.path.join(tmp, "out.html")
open(tmp_md, "w", encoding="utf-8").write(text)
env = dict(os.environ, VAULT_ROOT=VAULT)
subprocess.run(["python3", os.path.join(SCRIPTS, "build_handout.py"), tmp_md, tmp_html, KICKER], check=True, env=env)

js = r"""
const katex = require(process.argv[1]);
const items = JSON.parse(require('fs').readFileSync(0, 'utf8'));
let bad = 0;
const out = items.map(({tex, display}) => {
  try { return katex.renderToString(tex, {displayMode: display, throwOnError: true, output: 'html'}); }
  catch (e) { bad++; console.error('KaTeX 錯誤：' + tex + '\n  ' + e.message);
    return katex.renderToString(tex, {displayMode: display, throwOnError: false, output: 'html'}); }
});
process.stdout.write(JSON.stringify(out));
if (bad) process.exitCode = 3;
"""
res = subprocess.run(["node", "-e", js, katex_pkg], input=json.dumps(maths), capture_output=True, text=True)
sys.stderr.write(res.stderr)
if res.returncode not in (0, 3):
    sys.exit("KaTeX 執行失敗")
rendered = json.loads(res.stdout)

html = open(tmp_html, encoding="utf-8").read()
# 行間公式（$$…$$）自己就佔一整行，後面再接 <br> 會多出一行空白，所以拿掉那個 <br>
def put_back(m):
    i = int(m.group(1))
    return rendered[i] + ("" if maths[i]["display"] else (m.group(2) or ""))
html = re.sub(r"KTXMATH(\d{4})X(\s*<br\s*/?>)?", put_back, html)
css = os.path.join(katex_pkg, "dist", "katex.min.css")
extra = (f'<link rel="stylesheet" href="file://{css}">'
         "<style>.katex{font-size:1.08em}.katex-display{margin:1.5mm 0}"
         "td .katex,th .katex{font-size:1em}"
         "p:has(.mfrac),li:has(.mfrac),td:has(.mfrac){line-height:2 !important}"
         ".katex:has(.mfrac){display:inline-block;margin:.28em 0}"
         "main>p,.callout.success p{break-inside:avoid}</style>")
html = html.replace("</head>", extra + "</head>", 1)
open(tmp_html, "w", encoding="utf-8").write(html)

subprocess.run(["node", os.path.join(SCRIPTS, "render_pdf.js"), tmp_html, os.path.abspath(OUT_PDF), FOOTER], check=True)
print("ok", OUT_PDF, f"{len(maths)} 個數學式", "（有 KaTeX 錯誤，見上方）" if res.returncode == 3 else "")
