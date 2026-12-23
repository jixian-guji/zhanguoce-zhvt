# -*- coding: utf-8 -*-
r"""《戰國策》竖排雕版 2 册 + 独立总目 生成器（2026-12-23）。

与《古文觀止》同套定稿：
  · 主干 zhvt-5ju-2lie：每段只写一行 \hspace*{2em}…\\，折列全交 class；末段 \par 收尾。
  · 外观：宫墙红 #9A2E2E 版框 + class 原生 title 框钤印（鱼尾上方）+ 书口 18pt/16pt \hfil 居中。
  · 底本：战国策_清洗/战国策_原文_清洗.txt（已清除 vRain 标记与白话，33 卷 499 篇 936 段）。
  · 简繁 opencc s2t；正文现代标点 → 圆圈句读（\ju 圆圈 / \dou 顿点）。
  · 篇名去 vRain 末尾「第N」序号（去后最长 17 字，入 21 字列容量）。
  · 分册：上册东周~齐六（13 卷），下册楚一~中山（20 卷）。
"""
import pathlib
import re
import shutil
import subprocess
import sys

import opencc

BASE = pathlib.Path(__file__).resolve().parent
ROOT = BASE.parent
OUT = ROOT / "源码"
SRC = pathlib.Path("C:/Users/Administrator/Desktop/LaTex/战国策_清洗/战国策_原文_清洗.txt")
SEAL = ROOT / "模板" / "yshs.png"
FONT_PATH = "C:/Users/Administrator/Desktop/LaTex/fonts/"
MAIN_FONT_PATH = "C:/Users/Administrator/texmf/fonts/opentype/public/GenRyuMin2TW/"
XIELATEX = "xelatex"

CN = "一二三四五六七八九十"
UPPER_LAST = "齐六"  # 上册止于此卷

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

\title{戰國策}[@DISPLAY@][2.2]
\author{西漢·劉向　編訂}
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
% 卷题命令：#1=书口卷名 #2=卷端题；卷标目入目录（独立一列）
\NewDocumentCommand { \juan } { mm } {
  \smartclear
  \tl_set:Nn \l__zhvt_chapter_title_tl { #1 }
  \tl_set:Nn \l_tmpa_tl { #2 }
  \addtocontents { toc } { \par \hspace { 2em } \fontsize{27.2pt}{14.4mm}\selectfont #1 }
  \skip_horizontal:n { \l__zhvt_font_size_dim * 4 }
  \l_tmpa_tl
  \par
  \thispagestyle { empty }
}
% 篇题命令：#1=篇名（已去 vRain 序号）#2=目录字号前缀（仅 4 条超长篇名用 22pt 小字）
% 目录条目＝「篇名补至 14 字位 + 1em + 页码」，沿用 class 默认 27.2pt 字号与
% baselineskip(14.4mm)，与版框格线严格对齐居中；14+1+5=20 字 < 21 字列容量，杜绝折列。
\NewDocumentCommand { \pian } { mm } {
  \par
  \skip_horizontal:n { \l__zhvt_font_size_dim * 2 }
  { \color{gongqianghong}\fontsize{21pt}{27.2pt}\selectfont #1 }
  \par
  \tl_set:Nn \l_tmpc_tl { #1 }
  \int_step_inline:nn { 14 - \str_count:n { #1 } }
    { \tl_put_right:Nn \l_tmpc_tl { 　 } }
  \tl_set:Nx \l_tmpb_tl { \zhnum { page } }
  \tl_put_left:Nn \l_tmpb_tl { \hspace { 1em } }
  \tl_put_left:Nn \l_tmpb_tl { \l_tmpc_tl }
  \tl_put_left:Nn \l_tmpb_tl { \par \hspace { 0.5em } \fontsize{27.2pt}{14.4mm}\selectfont #2 }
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


def head(display):
    return (PREAMBLE.replace("@FONTPATH@", FONT_PATH)
                    .replace("@MAIN_FONTPATH@", MAIN_FONT_PATH)
                    .replace("@DISPLAY@", display))


# ────────────────────── 简繁 + 句读 ──────────────────────
CC = opencc.OpenCC("s2t")


def to_fan(s):
    return CC.convert(s)


def to_judu(s):
    """现代标点 → 传统圆圈句读（同古文觀止，并兼容底本半角 ? ! , . :）。"""
    for ch in "“”‘’《》（）()…—":
        s = s.replace(ch, "")
    s = s.replace("：", "。").replace("！", "。").replace("？", "。")
    s = s.replace("；", "、").replace("，", "、")
    s = s.replace(":", "。").replace("!", "。").replace("?", "。")
    s = s.replace(",", "、").replace(".", "。")
    return s


def han_count(s):
    return sum(1 for c in s if "\u4e00" <= c <= "\u9fff")


# ────────────────────── 底本解析 ──────────────────────
def strip_no(title):
    """去 vRain 末尾「第N」序号。"""
    return re.sub(r"第[一二三四五六七八九十百零〇]+$", "", title).strip()


def parse():
    lines = open(SRC, encoding="utf-8").read().splitlines()
    vols = []
    cur = None
    cur_pian = None
    for l in lines:
        t = l.strip()
        if not t or set(t) == {"="}:
            continue
        if t.startswith("战国策"):
            continue
        if t.startswith("卷") and len(t) <= 5:
            cur = {"name": to_fan(t[1:]), "pians": []}
            vols.append(cur)
            cur_pian = None
            continue
        if t.startswith("【") and t.endswith("】"):
            title = strip_no(t[1:-1])
            cur_pian = {"title": to_fan(title), "paras": []}
            if cur is None:
                cur = {"name": "?", "pians": []}
                vols.append(cur)
            cur["pians"].append(cur_pian)
            continue
        if cur_pian is not None:
            cur_pian["paras"].append(to_judu(to_fan(t)))
    return vols


def split2(vols):
    """上册东周~齐六，下册楚一~中山。"""
    idx = next(i + 1 for i, v in enumerate(vols) if v["name"] == to_fan(UPPER_LAST))
    return [vols[:idx], vols[idx:]]


# ────────────────────── 正文生成 ──────────────────────
def body_lines(part):
    out = []
    npara = 0
    nchar = 0
    for v in part:
        vn = v["name"]
        out.append("\\juan{卷%s}{卷%s}" % (vn, vn))
        for p in v["pians"]:
            toc_size = r"\fontsize{22pt}{14.4mm}\selectfont" if len(p["title"]) > 14 else ""
            out.append("\\pian{%s}{%s}" % (p["title"], toc_size))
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


def main():
    sample = None
    if len(sys.argv) > 2 and sys.argv[1] == "--sample":
        sample = int(sys.argv[2])
    vols = parse()
    n_pian = sum(len(v["pians"]) for v in vols)
    n_para = sum(len(p["paras"]) for v in vols for p in v["pians"])
    print("卷数 = %d | 篇数 = %d | 正文段 = %d" % (len(vols), n_pian, n_para))

    shutil.copyfile(SEAL, OUT / "yshs.png")

    parts = split2(vols)
    print("上册: %d 卷 (%s~%s) | 下册: %d 卷 (%s~%s)"
          % (len(parts[0]), parts[0][0]["name"], parts[0][-1]["name"],
             len(parts[1]), parts[1][0]["name"], parts[1][-1]["name"]))
    if sample:
        small = [dict(parts[0][0])]
        small[0]["pians"] = [dict(p) for p in small[0]["pians"][:sample]]
        body, npara, nchar = body_lines(small)
        tex = head("戰國策　樣張") + "\n" + "\n".join(body) + "\n\\end{document}\n"
        out = OUT / "样张.tex"
        out.write_text(tex, encoding="utf-8")
        pages, log = compile_tex(out, "zg_sample")
        print("样张 → %s（%d 篇 %d 段 %d 汉字，%d 页）" % (out.name, sample, npara, nchar, pages))
        return

    total_han = 0
    toc_entries = []
    for i, part in enumerate(parts, 1):
        body, npara, nchar = body_lines(part)
        total_han += nchar
        tex = head("戰國策　冊" + CN[i - 1]) + "\n" + "\n".join(body) + "\n\\end{document}\n"
        out = OUT / ("戰國策_冊%s.tex" % CN[i - 1])
        out.write_text(tex, encoding="utf-8")
        pages, log = compile_tex(out, "zg%d" % i)
        over = len(re.findall("Overfull", log))
        missing = len(re.findall("Missing character", log))
        err = len(re.findall(r"^!", log, re.M))
        print("冊%s: %d 卷 %d 篇 %d 段 %d 汉字 → %d 页 (Overfull %d / Missing %d / Error %d)"
              % (CN[i - 1], len(part), sum(len(v["pians"]) for v in part),
                 npara, nchar, pages, over, missing, err))
        toc_path = OUT / ("zg%d.toc" % i)
        if toc_path.exists():
            toc_entries.extend(toc_path.read_text(encoding="utf-8").splitlines())

    (OUT / "mulu.toc").write_text("\n".join(toc_entries) + "\n", encoding="utf-8")
    mulu = (head("戰國策　總目")
            .replace("\n\\tableofcontents\n", "\n" + TOC_PREAMBLE_EXTRA + "\n\\tableofcontents\n")
            + "\n" + r"\end{document}" + "\n")
    mulu_path = OUT / "戰國策_總目.tex"
    mulu_path.write_text(mulu, encoding="utf-8")
    pages, log = compile_tex(mulu_path, "zg_mulu")
    print("總目: %d 条 → %d 页 (Overfull %d / Error %d)"
          % (len(toc_entries), pages, len(re.findall("Overfull", log)), len(re.findall(r"^!", log, re.M))))

    print("\n正文汉字合计: %d" % total_han)


if __name__ == "__main__":
    main()
