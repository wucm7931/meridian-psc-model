# -*- coding: utf-8 -*-
"""把 v4 正文组装为 PLOS Computational Biology 结构（v5_plos），并把引用键换成编号。"""
import io, os, re, glob

# 稿件根目录：优先环境变量 PSC_ROOT，否则向上找含 v5_plos 的那一级
# （本脚本既可能放在稿件目录的 py\ 下，也可能放在仓库的 code\python\ 下）。
_HERE = os.path.dirname(os.path.abspath(__file__))
_UP = os.path.dirname(os.path.dirname(_HERE))
ROOT = os.environ.get("PSC_ROOT") or (_UP if os.path.isdir(os.path.join(_UP, "v5_plos")) else os.path.dirname(_UP))
_BRO = os.path.dirname(ROOT)          # 与稿件目录并列的上一代目录

V4 = os.path.join(ROOT, "v4")
V5 = os.path.join(ROOT, "v5_plos")
MAN = os.path.join(V5, "manuscript")
os.makedirs(MAN, exist_ok=True)
os.makedirs(os.path.join(V5, "refs"), exist_ok=True)

SOURCES = [
    os.path.join(_BRO, "v12_paper2", "refs", "_paper2_refs_resolved.tsv"),
    os.path.join(_BRO, "v12_paper2", "refs", "_paper2_refs.tsv"),
    os.path.join(ROOT, "refs", "paper2_refs_new_20261212.tsv"),
    os.path.join(ROOT, "refs", "paper2_refs_cited.tsv"),
]
db = {}
_NOTE_MARK = ("**", "沿用", "新增", "作废", "KEEP", "中文(未纳入)", "未纳入", "内部报告", "（")


def pick_citation(parts):
    """从一行 TSV 里选题录：**先看像不像题录，再看长短**。

    旧规则是"取最长的一列"，会把第 5 列的中文注释（例如"沿用（+3.08 mM…见 v4 §9.2）"）
    当成题录写进参考文献——2026-12-15 真实发生过（c367 第 47 条）。故改为：
    优先含四位年份且不以注释词开头的列；都不合格才退回最长。
    """
    cand = [p.strip() for p in parts[1:] if len(p.strip()) > 20]
    if not cand:
        return ""

    def score(s):
        has_year = re.search(r"(19|20)\d{2}", s) is not None
        is_note = any(s.startswith(m) for m in _NOTE_MARK) or "**新增**" in s or "**沿用**" in s
        return (1 if (has_year and not is_note) else 0, len(s))

    return sorted(cand, key=score, reverse=True)[0]


for src in SOURCES:
    if not os.path.exists(src):
        continue
    for ln in io.open(src, encoding="utf-8", errors="replace").read().split("\n"):
        if not ln.strip():
            continue
        parts = ln.split("\t")
        if len(parts) < 2:
            continue
        key = parts[0].strip()
        if key.lower() in ("paper2_key", "key", "c_key"):
            continue
        cit = pick_citation(parts)
        if cit and (key not in db or len(cit) > len(db[key])):
            db[key] = cit

# 手工补两条（来源：download4-cn 逐页转录的题录页）
db["CN-JMD"] = ("蒋敏达, 王崇行, 徐定海, 等. 气功对经络感传显现的初步观察. "
                "上海中医药杂志 1979;(4). DOI:10.16305/j.1007-1334.1979.04.026")
db["CN-WSL"] = ("吴善令, 赵裕民, 罗勇, 等. 用放射性同位素示踪技术研究经络实质. "
                "中国核情报中心, 北京 (技术报告, 未同行评议; 数据跨 1984–1986).")
db["CN-ZCB-1990"] = ("朱崇斌. 不同刺激方法和参数对循经感传速度与激发时间的影响. "
                    "安徽中医学院学报 1990;9(4):44.")

# 上游题录显式更正（依据：原文 PDF 首页文章编号 0255-2930(2014)01-0061-04，
# 即起始页 61、篇幅 4 页，故页码为 61–64；上游 v12_paper2 写作 61–65，与本文同长，
# 在"后读同键取更长"规则下无法被覆盖，只能在此更正）。
db["c367"] = ("周新异, 刘娟, 吴巧凤, 等. 不同状态下艾灸对穴位局部细胞外钾离子浓度的影响. "
              "*中国针灸* 2014;34(1):61–64.")

# 内部工作注混进题录的三条（2026-12-15 输出端扫描发现）：方括号里的中文批注、"备选:"第二条题录、
# GB/T 7714 的 [J] 文献类型标识。批注本身保留在来源 TSV 里，不影响内部可追溯性，只是不进参考文献表。
db["c98"] = ("经络研究组（陕西中医学院）. 对20例经络敏感人的实验观察. "
             "陕西中医学院学报 1979;(2):35–37. DOI:10.13424/j.cnki.jsctcm.1979.02.010.")
db["g216"] = ("张保真. 关于经络线路皮肤反应和循经感传形态生理学问题的讨论"
              "——轴索反射接力联动一说的建议. *西安医学院学报* 1980.")
db["c48"] = ("Luff SE, Young SB, McLachlan EM. Proportions and structure of contacting and "
             "non-contacting varicosities in the perivascular plexus of the rat tail artery. "
             "*J Comp Neurol* 1995;361(4):699–709.")

ORDER = ["paper2_01_introduction.md",
         "paper2_02_model.md", "paper2_03_thresholds.md", "paper2_04_bistability.md",
         "paper2_05_velocity.md", "paper2_06_phenomenology.md", "paper2_07_why_middle.md",
         "paper2_08_noncircular.md",
         "paper2_09_predictions.md", "paper2_10_limitations.md",
         "paper2_11_methods.md"]

# --- 编号：按正文出现顺序 ---
num = {}
for f in ORDER:
    s = io.open(os.path.join(V4, f), encoding="utf-8").read()
    for m in re.finditer(r"\[([A-Za-z0-9\-]+)\]", s):
        k = m.group(1)
        if k not in num:
            num[k] = len(num) + 1

CIT = re.compile(r"(?:\[[A-Za-z0-9\-]+\])+")


def sub_cits(text):
    def rep(m):
        keys = re.findall(r"\[([A-Za-z0-9\-]+)\]", m.group(0))
        ns = []
        for k in keys:
            if k in num:
                ns.append(str(num[k]))
        if not ns:
            return m.group(0)
        seen = []
        for n in ns:
            if n not in seen:
                seen.append(n)
        return "[" + ",".join(seen) + "]"
    return CIT.sub(rep, text)


def demote(text):
    out = []
    for ln in text.split("\n"):
        if ln.startswith("#"):
            out.append("#" + ln)
        else:
            out.append(ln)
    return "\n".join(out)


def clean(text):
    """去掉写作脚手架（'本节回答第 N 问'、'本节自检'、分隔线），并压缩空行。"""
    keep = []
    for ln in text.split("\n"):
        t = ln.strip()
        if re.match(r"^\*\*本节回答第.*\*\*$", t):
            continue
        if t.startswith("**本节自检**"):
            continue
        if t in ("---", "***", "___"):
            continue
        keep.append(ln)
    s = "\n".join(keep)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip() + "\n"


def strip_scripts(text):
    """正文里"脚本 `py/xxx.py`"这类制图/制表指针不进投稿稿；代码可得性在 Methods 与 S1 Code 统一声明。"""
    prev = None
    while prev != text:
        prev = text
        text = re.sub(r"。\s*脚本\s*`py/[^`]+`（[^）]*）", "。", text)
        text = re.sub(r"。\s*脚本\s*`py/[^`]+`。", "。", text)
        text = re.sub(r"（脚本\s*`py/[^`]+`[^）]*）", "。", text)
        text = re.sub(r"[，,]\s*脚本\s*`py/[^`]+`）", "）", text)
        text = re.sub(r"。\s*脚本\s*`py/[^`]+`", "。", text)
        text = re.sub(r"（\s*[，,]?\s*脚本\s*`py/[^`]+`\s*）", "", text)
    text = text.replace("。。", "。").replace("；。", "。")
    return text


def read(f):
    return io.open(os.path.join(V4, f), encoding="utf-8").read()


def write(name, text):
    io.open(os.path.join(MAN, name), "w", encoding="utf-8").write(text)


# --- Results ---
res = ["# Results", ""]
for f in ORDER[1:8]:
    res.append(strip_scripts(demote(clean(sub_cits(read(f))))))
    res.append("")
write("03_results.md", "\n".join(res))

# --- Introduction ---
write("02_introduction.md", "# Introduction\n\n" + demote(clean(sub_cits(read(ORDER[0])))))

# --- Discussion ---
disc_head = """# Discussion

本文的结论可以压成三句话：（i）循经感传的速度不是任取的，它被两件事夹住——下面有补足通量的下限、上面有"两域一回合"的几何上限；（ii）上限只由支配域与反射潜伏构成，不含任何拟合参数，因此可被"测到更快"直接否证；（iii）五个实测速度由同一个参数（预充深度）在有限区间内给出，跨度由 $(1-\\rho)$ 的几何而非速率决定。

下面先列可以被推翻的预言（Discussion 第一部分），再列本文自己最可能失效的地方（第二部分）。两节都按“若相反，被推翻的是什么”写，而不是按“应当观察到”写。
"""
disc = [disc_head, ""]
for f in ORDER[8:10]:
    disc.append(demote(clean(sub_cits(read(f)))))
    disc.append("")
write("04_discussion.md", "\n".join(disc))

# --- Methods ---
write("05_methods.md", "# Materials and Methods\n\n" + demote(clean(sub_cits(read(ORDER[10])))))

# --- References ---
lines = ["# References", ""]
for k, n in sorted(num.items(), key=lambda kv: kv[1]):
    lines.append("%d. %s" % (n, db.get(k, "（题录缺，key=%s）" % k)))
write("06_references.md", "\n".join(lines) + "\n")

# --- S1：源文件写键名，这里换成编号（S1 不再手改编号）---
S1SRC = os.path.join(V5, "S1_Text_src.md")
if os.path.exists(S1SRC):
    s1 = io.open(S1SRC, encoding="utf-8").read()

    def _s1rep(m):
        k = m.group(1)
        return "[%d]" % num[k] if k in num else m.group(0)

    s1n = re.sub(r"\[([A-Za-z0-9\-]+)\]", _s1rep, s1)
    io.open(os.path.join(V5, "S1_Text.md"), "w", encoding="utf-8", newline="\n").write(s1n)
    left = re.findall(r"\[c\d+\]", s1n)
    print("S1: 键名残留 %d" % len(left))

# --- audit ---
miss = [k for k in num if k not in db or db[k].startswith("（")]
io.open(os.path.join(V5, "refs", "refs_map.tsv"), "w", encoding="utf-8").write(
    "num\tkey\tcitation\n" + "\n".join("%d\t%s\t%s" % (n, k, db.get(k, "")) for k, n in sorted(num.items(), key=lambda kv: kv[1])))
print("refs=%d, 无题录=%d" % (len(num), len(miss)))
print("NOENTRY:", ",".join(miss))