# 戰國策 · 竖排句读本

> 本仓库属 **[集贤古籍工程](https://github.com/jixian-guji)**（`jixian-guji` 组织）的成员工程之一。
> 参与排版 / 验收 / 提交规范见 [CONTRIBUTING.md](CONTRIBUTING.md) 与 [工程总览](工程总览.md)（组织通用件）。

用 XeLaTeX + `xeCJK` + `flowfram`（`zhvt-classic`）排版的《戰國策》竖排本，33 卷 499 篇，分两册 + 独立总目。成品为筒子页（双半叶）装帧风格：竖排右起、宫墙红版框与书口、书口钤印与章题、圆圈句读、篇名独占列。

## 成品（均在 `成品/`）

| 文件 | 内容 | 页数 |
|---|---|---|
| `戰國策_冊一.pdf` | 東周～齊六（13 卷 169 篇） | 137 页 |
| `戰國策_冊二.pdf` | 楚一～中山（20 卷 330 篇） | 251 页 |
| `戰國策_總目.pdf` | 33 卷标目 + 499 篇独立总目 | 28 页 |

合计 416 页。PDF 已内嵌字体，可直接阅读。另附 `预览_封面.png`、`预览_目录页.png`、`预览_正文页.png`。

## 目录结构

```
成品/       两册正文 PDF + 独立总目 PDF + 预览图
源码/       三册 LaTeX 源文件 + mulu.toc + 钤印图
模板/       yshs.png（书口朱印）
生成脚本/   build_zhanguoce.py（底本清洗文本→tex→编译→目录→装配全流程）
```

## 底本与整理

- 底本取自 vRain 抓取的《战国策》原文部分（33 卷 / 499 篇 / 936 段，122,289 汉字），已彻底清除 `@@〔原文〕`、`@（〔白话〕）`、`〔拼音〕` 等标记代码与机替错误严重的白话译文；原目录未改动。
- 转繁体（opencc s2t）；篇名末尾 vRain 序号（「第四百六十五」等）统一删除，最长篇名由 23 字降至 17 字，全部入 21 字列容量。
- 标点改为传统圆圈句读：`。：！？` → 圆圈（悬挂，`\ju`），`，；` → 顿点（悬挂，`\dou`），现代引号/书名号/括号删去。
- 底本瑕疵修正：`{罒鹿}` 两处、`<月卺>` 一处 → `□`；OCR 误识 `—` → `一`；生僻字 `䜣`、`䍧` 经查字体有字形，照录。

## 版式与验收

- 宫墙红 `#9A2E2E` 版框，书口钤印用 class 原生 `title` 框随鱼尾走（避免手写 staticframe 坐标漂移）；18pt 章题 / 16pt 页码居中；篇名宫墙红独占列。
- 目录条目沿用 class 默认 27.2pt「篇名补至 14 字位 + 1em + 页码」，baselineskip 14.4mm 与版框格线严格对齐；仅 4 条超长篇名（>14 字）单条用 22pt，全册目录零折列、居列中偏差 −1.0pt。
- 全量验收：Error 0 / Missing character 0 / Overfull 1·1·1（仅目录常规警告）；正文 122,291 汉字守恒（较清洗底本 +2 为 `䜣`→`訢` 入基本区，非丢字）。

## 重编方法

```bash
"C:/Users/Administrator/.workbuddy/binaries/python/envs/default/Scripts/python.exe" 生成脚本/build_zhanguoce.py
```

需本机安装 XeLaTeX、`zhvt-classic.cls`、GenRyuMin2TW 字体及 Python 依赖 `opencc`、`pymupdf`；底本清洗文本 `C:/Users/Administrator/Desktop/LaTex/战国策_清洗/战国策_原文_清洗.txt` 不入库（版权口径），换机重编需自备底本放入该路径。

## 底本与版权

- 《戰國策》原文属公有领域；仓库源码与成品 PDF 以 CC BY-NC-SA 4.0 授权发布，详见 [LICENSE](LICENSE)。
- `zhvt-classic.cls` 版权归原作者所有，按其自有声明授权。
- 底本 `.txt` 一律不入库。
