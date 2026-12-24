# -*- coding: utf-8 -*-
r"""《莊子》竖排雕版 1 册 + 独立总目 生成器（2026-12-24）。

与《淮南子》《戰國策》同套定稿：
  · 主干 zhvt-5ju-2lie：每段只写一行 \hspace*{2em}…\\，折列全交 class；末段 \par 收尾。
  · 外观：宫墙红 #9A2E2E 版框 + class 原生 title 框钤印（鱼尾上方）+ 书口 18pt/16pt \hfil 居中。
  · 底本：C:/git/core-books/子书/莊子.txt（UTF-8，33 篇 65,555 汉字，已繁体）。
  · 校勘括号：成对（甲）〔乙〕取乙；单独〔丙〕/（丁）取括号内文字；
    逐条记入 生成脚本/校勘对照表.txt（174 处处理点 / 242 处括号对）。
  · 字形检查：GenRyuMin2TW-SB 无字形的扩展区字 → □，逐条记入 生成脚本/缺字清单.txt。
  · 标点 → 圆圈句读（\ju 圆圈 / \dou 顿点）；书口纯篇名，正文/目录篇题带「第N」。
"""
import collections
import pathlib
import re
import shutil
import subprocess
import sys

FONT_PATH = "C:/Users/Administrator/Desktop/LaTex/fonts/"
MAIN_FONT_PATH = "C:/Users/Administrator/texmf/fonts/opentype/public/GenRyuMin2TW/"
FONT_FILE = pathlib.Path(MAIN_FONT_PATH) / "GenRyuMin2TW-SB.otf"
XIELATEX = "xelatex"
BOX = "□"

BASE = pathlib.Path(__file__).resolve().parent
ROOT = BASE.parent
OUT = ROOT / "源码"
SRC = pathlib.Path("C:/git/core-books/子书/莊子.txt")
SEAL = ROOT / "模板" / "yshs.png"

# ────────────────────── 导言模板 ──────────────────────
PREAMBLE = r"""\documentclass{zhvt-classic}
\usepackage{xcolor}
\usepackage{graphicx}
\definecolor{gongqianghong}{HTML}{9A2E2E}
\ExplSyntaxOn
\color_set:nnn { gongqianghong } { HTML } { 9A2E2E }
\ExplSyntaxOff
\zhvtset{
  grid color       = gongqianghong,
  main font        = GenRyuMin2TW-SB,
  main font path   = @MAIN_FONTPATH@,
  jiazhu font      = GenRyuMin2TW-M,
  jiazhu font path = @MAIN_FONTPATH@,
  shukou page number chars = 5,
  shukou title chars = 4,
}

\newCJKfontfamily{\qijifont}[Path=@FONTPATH@, Extension=.ttf, RawFeature={vertical:+vert:+vhal}]{qiji-combo}

\title{莊子}[莊~~子]
\author{戰國·莊周　撰}
\maker{闲叟漫记·重製}

\ExplSyntaxOn
\AtBeginDocument{
  \dim_set:Nn \l__zhvt_shukou_chapter_title_start_dim
    { \l__zhvt_shukou_title_height_dim + \l__zhvt_font_size_dim * 2 }
  \dim_set:Nn \l__zhvt_shukou_page_number_start_dim
    { \l__zhvt_shukou_chapter_title_start_dim + \l__zhvt_shukou_chapter_title_height_dim }
}
\NewDocumentCommand { \smartclear } { } {
  \int_compare:nNnTF { \value{thisframe} } = { 2 }
    { \newpage\newpage }
    { \clearpage }
}
% 篇题命令：#1=篇题（含「第N」，如「逍遙遊第一」）#2=书口篇名（如「逍遙遊」）
% 目录条目＝「篇题补至 8 字位 + 1em + 汉字页码」，沿用 class 27.2pt 与 14.4mm 列距
\NewDocumentCommand { \pian } { mm } {
  \par
  \skip_horizontal:n { \l__zhvt_font_size_dim * 2 }
  { \color{gongqianghong}\fontsize{21pt}{27.2pt}\selectfont #1 }
  \par
  \tl_set:Nn \l__zhvt_chapter_title_tl { #2 }
  \tl_set:Nn \l_tmpc_tl { #1 }
  \int_step_inline:nn { 8 - \str_count:n { #1 } }
    { \tl_put_right:Nn \l_tmpc_tl { 　 } }
  \tl_set:Nx \l_tmpb_tl { \zhnum { page } }
  \tl_put_left:Nn \l_tmpb_tl { \hspace { 1em } }
  \tl_put_left:Nn \l_tmpb_tl { \l_tmpc_tl }
  \tl_put_left:Nn \l_tmpb_tl { \par \hspace { 0.5em } \fontsize{27.2pt}{14.4mm}\selectfont }
  \addtocontents { toc } { \l_tmpb_tl }
}
\ExplSyntaxOff

\begin{document}
\xeCJKDeclareCharClass{CJK}{"25A1}

\ExplSyntaxOn
\cs_set_protected:Npn \__zhvt_set_shukou_content: {
  % ★ 钤印：class 原生 title 框（鱼尾上方），古文觀止定稿方案
  \setstaticcontents * { title } {
    \vbox_to_ht:nn { \l__zhvt_baseline_skip_dim } {
      \vskip 14.2pt
      \hbox_to_wd:nn { \l__zhvt_shukou_title_height_dim } {
        \hfil
        \rotatebox [ origin = c ] { 90 } {
          \includegraphics [ width = 7mm , height = 33.8mm ] { yshs.png }
        }
        \hfil
      }
    }
  }
  \setdynamiccontents * { chapter }
  { \color{gongqianghong} \vbox { \vskip 8.2pt \hbox to \l__zhvt_shukou_chapter_title_height_dim
      { \hfil \fontsize{18pt}{18pt}\selectfont \l__zhvt_title_str \quad \l__zhvt_chapter_title_tl \hfil } } }
  \setdynamiccontents * { page~number }
  { \color{gongqianghong} \vbox { \vskip 9.2pt \hbox to \l__zhvt_shukou_page_number_height_dim
      { \hfil \fontsize{16pt}{16pt}\selectfont \zhnum { page } \hfil } } }
}
\__zhvt_set_shukou_content:
\ExplSyntaxOff

\maketitle
\tableofcontents
"""

TOC_PREAMBLE_EXTRA = r"""
\RenewDocumentCommand \tableofcontents { } {
  \clearpage
  目錄
  \input{mulu.toc}
  \clearpage
}
"""


def head():
    return PREAMBLE.replace("@FONTPATH@", FONT_PATH).replace("@MAIN_FONTPATH@", MAIN_FONT_PATH)


# ────────────────────── 校勘括号 → 定本 ──────────────────────
PAIR = re.compile(r"（([^（）〔〕]{0,30})）\s*〔([^（）〔〕]{0,30})〕")
SOLO_SIX = re.compile(r"〔([^〔〕]{0,30})〕")
SOLO_ROUND = re.compile(r"（([^（）]{0,30})）")


def resolve_jiaokan(s, log, pian_name):
    """按用户确认：成对（甲）〔乙〕取乙；单独括号取内文；逐条记对照表。"""
    def ctx(orig, tok):
        i = orig.find(tok)
        if i < 0:
            return orig[:80]
        a, b = max(0, i - 18), min(len(orig), i + len(tok) + 18)
        return ("…" if a else "") + orig[a:b] + ("…" if b < len(orig) else "")

    def r_pair(m):
        a, b = m.group(1), m.group(2)
        log.append((pian_name, "（%s）〔%s〕" % (a, b), "校改 取「%s」" % b, ctx(s, m.group())))
        return b

    s = PAIR.sub(r_pair, s)

    def r_six(m):
        log.append((pian_name, "〔%s〕" % m.group(1), "补文 取「%s」" % m.group(1), ctx(s, m.group())))
        return m.group(1)

    s = SOLO_SIX.sub(r_six, s)

    def r_round(m):
        log.append((pian_name, "（%s）" % m.group(1), "圆括号 取「%s」" % m.group(1), ctx(s, m.group())))
        return m.group(1)

    s = SOLO_ROUND.sub(r_round, s)
    return s


# ────────────────────── 字形检查 + 句读 ──────────────────────
def load_cmap():
    from fontTools.ttLib import TTFont
    return TTFont(str(FONT_FILE)).getBestCmap()


def is_han(c):
    o = ord(c)
    return (0x3400 <= o <= 0x4DBF or 0x4E00 <= o <= 0x9FFF or 0x20000 <= o <= 0x323AF)


def check_glyphs(s, cmap, log, pian_name):
    bad = sorted({c for c in s if is_han(c) and ord(c) not in cmap})
    if not bad:
        return s
    log.append((pian_name, " ".join("%s(U+%04X)" % (c, ord(c)) for c in bad),
                "字体缺字形→□", s[:80]))
    for c in bad:
        s = s.replace(c, BOX)
    return s


def to_judu(s):
    """现代标点 → 传统圆圈句读（同前两书）。"""
    for ch in "“”‘’「」『』《》（）()…—〔〕":
        s = s.replace(ch, "")
    s = s.replace("：", "。").replace("！", "。").replace("？", "。")
    s = s.replace("；", "、").replace("，", "、")
    s = s.replace(":", "。").replace("!", "。").replace("?", "。")
    s = s.replace(",", "、").replace(".", "。")
    # 清理校勘替换可能产生的连续标点
    s = s.replace("、、", "、").replace("。。", "。").replace("、。", "。").replace("。、", "。")
    return s


def han_count(s):
    return sum(1 for c in s if "\u4e00" <= c <= "\u9fff")


# ────────────────────── 底本解析 ──────────────────────
TITLE_RE = re.compile(r"^(.+?)第([一二三四五六七八九十百]+)$")


def parse():
    lines = open(SRC, encoding="utf-8").read().splitlines()
    cmap = load_cmap()
    pian_list = []
    jk_log = []
    glyph_log = []
    cur = None
    for l in lines:
        t = l.strip().replace("\ufeff", "")
        if not t or t == "莊子":
            continue
        m = TITLE_RE.match(t)
        if m and len(t) < 16:
            cur = {"full": t, "short": m.group(1), "paras": []}
            pian_list.append(cur)
            continue
        if cur is None:
            continue
        s = resolve_jiaokan(t, jk_log, cur["full"])
        s = check_glyphs(s, cmap, glyph_log, cur["full"])
        s = to_judu(s)
        if s:
            cur["paras"].append(s)
    return pian_list, jk_log, glyph_log


def body_lines(parts):
    out = []
    npara = 0
    nchar = 0
    for p in parts:
        out.append("\\pian{%s}{%s}" % (p["full"], p["short"]))
        nz = [x for x in p["paras"] if x]
        for k, para in enumerate(nz):
            out.append("\\hspace*{2em}%s%s" % (para, "\\\\" if k < len(nz) - 1 else "\\par"))
            npara += 1
            nchar += han_count(para)
    return out, npara, nchar


def compile_tex(tex_path, jobname):
    cwd = str(tex_path.parent)
    log = ""
    for _ in range(2):
        r = subprocess.run([XIELATEX, "-interaction=nonstopmode", "-jobname", jobname,
                            "-output-directory", cwd, str(tex_path)],
                           capture_output=True, cwd=cwd)
        log = r.stdout.decode("utf-8", "ignore") + r.stderr.decode("utf-8", "ignore")
    pdf = pathlib.Path(cwd) / (jobname + ".pdf")
    if pdf.exists():
        try:
            import pymupdf
            with pymupdf.open(str(pdf)) as d:
                pages = len(d)
        except Exception:
            pages = -1
    else:
        pages = -1
    return pages, log


DIGITS = "零一二三四五六七八九"


def zhnum(n):
    """页码整数 → 汉字数字（≤999），与 class 的 zhnum 一致。"""
    if n < 10:
        return DIGITS[n]
    if n < 20:
        return "十" + (DIGITS[n % 10] if n % 10 else "")
    if n < 100:
        return DIGITS[n // 10] + "十" + (DIGITS[n % 10] if n % 10 else "")
    h, rem = n // 100, n % 100
    if rem == 0:
        return DIGITS[h] + "百"
    if rem < 10:
        return DIGITS[h] + "百零" + DIGITS[rem]
    if rem < 20:
        return DIGITS[h] + "百一十" + (DIGITS[rem % 10] if rem % 10 else "")
    return DIGITS[h] + "百" + DIGITS[rem // 10] + "十" + (DIGITS[rem % 10] if rem % 10 else "")


def fix_toc_pages(pdf_path, toc_path, skip_pages=3):
    """从正文 PDF 回查每篇篇题实际所在物理页，写回 .toc（避免页末篇题取页码时机偏移）。"""
    import pymupdf
    with pymupdf.open(str(pdf_path)) as d:
        texts = ["".join(p.get_text().split()) for p in d]
    lines = toc_path.read_text(encoding="utf-8").splitlines()
    out, fixed = [], 0
    for line in lines:
        m = re.match(r"^(.*\\selectfont\s*)(.+?)(\s*\\hspace\s*\{1em\})(\S+)$", line)
        if not m:
            out.append(line)
            continue
        title = "".join(m.group(2).split())
        hits = [i for i, t in enumerate(texts, 1) if i > skip_pages and title in t]
        correct = zhnum(hits[0]) if hits else m.group(4)
        if correct != m.group(4):
            fixed += 1
        out.append(m.group(1) + m.group(2) + m.group(3) + correct)
    toc_path.write_text("\n".join(out) + "\n", encoding="utf-8")
    return fixed


def write_report(path, title, log, note):
    lines = [title, "底本：C:/git/core-books/子书/莊子.txt", note,
             "共 %d 处记录。" % len(log), "=" * 72, ""]
    c = collections.Counter(x[2].split(" ")[0] for x in log)
    for k, v in c.most_common():
        lines.append("  %s：%d 处" % (k, v))
    lines += ["", "-" * 72, ""]
    for i, (pian, token, action, ctx) in enumerate(log, 1):
        lines.append("%3d. [%s] %s → %s" % (i, pian, token, action))
        lines.append("     上下文：%s" % ctx)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main():
    sample = None
    if len(sys.argv) > 2 and sys.argv[1] == "--sample":
        sample = int(sys.argv[2])
    parts, jk_log, glyph_log = parse()
    n_para = sum(len(p["paras"]) for p in parts)
    print("篇数 = %d | 正文段 = %d | 校勘处理 = %d | 缺字形 = %d"
          % (len(parts), n_para, len(jk_log), len(glyph_log)))
    write_report(BASE / "校勘对照表.txt", "《莊子》底本校勘括号处理对照表（取校订字，不臆造）",
                 jk_log, "成对（甲）〔乙〕取乙；单独〔丙〕/（丁）取括号内文字；原括号体例见上下文。")
    write_report(BASE / "缺字清单.txt", "《莊子》字体缺字形清单",
                 glyph_log, "GenRyuMin2TW-SB 无字形的扩展区字统一替换为 □。")

    shutil.copyfile(SEAL, OUT / "yshs.png")

    if sample:
        small = [dict(parts[0])]
        small[0]["paras"] = small[0]["paras"][:sample]
        body, npara, nchar = body_lines(small)
        tex = head() + "\n" + "\n".join(body) + "\n\\end{document}\n"
        out = OUT / "样张.tex"
        out.write_text(tex, encoding="utf-8")
        pages, lg = compile_tex(out, "zz_sample")
        print("样张 → %s（%d 段 %d 汉字，%d 页）" % (out.name, npara, nchar, pages))
        return

    body, npara, nchar = body_lines(parts)
    tex = head() + "\n" + "\n".join(body) + "\n\\end{document}\n"
    out = OUT / "莊子.tex"
    out.write_text(tex, encoding="utf-8")
    pages, lg = compile_tex(out, "zz1")
    over = len(re.findall("Overfull", lg))
    missing = len(re.findall("Missing character", lg))
    err = len(re.findall(r"^!", lg, re.M))
    print("正文: %d 篇 %d 段 %d 汉字 → %d 页 (Overfull %d / Missing %d / Error %d)"
          % (len(parts), npara, nchar, pages, over, missing, err))
    toc_path = OUT / "zz1.toc"
    if toc_path.exists():
        fixed = fix_toc_pages(OUT / "zz1.pdf", toc_path, skip_pages=3)
        print("目录页码回查修正 %d 处" % fixed)
    toc_entries = toc_path.read_text(encoding="utf-8").splitlines() if toc_path.exists() else []

    (OUT / "mulu.toc").write_text("\n".join(toc_entries) + "\n", encoding="utf-8")
    mulu = (head()
            .replace("\n\\tableofcontents\n", "\n" + TOC_PREAMBLE_EXTRA + "\n\\tableofcontents\n")
            + "\n" + r"\end{document}" + "\n")
    mulu_path = OUT / "莊子_總目.tex"
    mulu_path.write_text(mulu, encoding="utf-8")
    pages, lg = compile_tex(mulu_path, "zz_mulu")
    print("總目: %d 条 → %d 页 (Overfull %d / Error %d)"
          % (len(toc_entries), pages, len(re.findall("Overfull", lg)),
             len(re.findall(r"^!", lg, re.M))))


if __name__ == "__main__":
    main()
