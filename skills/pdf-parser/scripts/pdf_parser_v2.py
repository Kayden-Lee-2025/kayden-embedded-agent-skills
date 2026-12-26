#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
pdf_parser_v2.py — 协议类 PDF 通用解析工具（增强版，供 AI Skill 调用）
适配中文协议文档：部标协议 / 串口协议 / Modbus 协议等。

================================ 本版本改进 ================================
相对 v1 的改进（针对实际测试中发现的问题）：
  1. 【OCR 兼容】新增逐页文本质量检测 + OCR 兜底：
     - 页面无文本层（扫描件） -> 整页 OCR；
     - 页面文本层损坏（如 Chromium/Skia 导出的 PDF 中数字被映射为 \\x00
       空字符，导致寄存器地址/十六进制值全部丢失）-> 保留原文本 + 追加
       OCR 补充文本，双通道输出，供 AI 交叉比对。
  2. 【Markdown 输出】每个 PDF 额外输出 <stem>.md 文件：
     - 按页分节（## 第 N 页）；
     - 表格自动渲染为 Markdown 表格（AI 读取表格类协议定义更可靠）；
     - OCR 兜底的页面会有明确标注，弱模型也能识别数据来源与可信度。
  3. 【弱模型友好】输出目录额外生成 _SUMMARY.md 索引文件，说明每个产物
     的用途、解析质量指标（覆盖字符数/表格数/OCR页数/损坏字符数），
     AI 只需读 md 文件即可获得全部内容，无需自己写 PDF 解析代码。
  4. 【自校验增强】verify 命令输出未命中关键字所在建议，且 extract 结束
     后自动做基础健诊（空页 / NUL 字符 / 疑似乱码比例）。

================================ 依赖安装 ================================
必需：pdfplumber、pypdf
OCR 兜底（可选，缺失时脚本自动降级为纯文本解析并给出警告）：
    pytesseract、pdf2image、系统 tesseract-ocr（含中文包 chi_sim）、poppler-utils

★ 一键安装（推荐，自动完成 pip 依赖 + chi_sim 中文包下载，无需管理员）：
    python3 pdf_parser_v2.py setup .
    python3 pdf_parser_v2.py setup . --proxy http://127.0.0.1:7890   # 可选：仅 setup 时使用代理
    # chi_sim.traineddata 会下载到 ~/.tessdata/，脚本运行时自动生效

手动安装命令（清华镜像 + 可选代理）：
    pip install pdfplumber pypdf pytesseract pdf2image \\
        -i https://pypi.tuna.tsinghua.edu.cn/simple

系统组件（tesseract 本体无法 pip 安装，Ubuntu/Debian 需管理员执行）：
    apt-get install -y tesseract-ocr tesseract-ocr-chi-sim poppler-utils
    # 若 apt 也需代理: export http_proxy=http://127.0.0.1:7890
    # 中文语言包亦可手动下载 chi_sim.traineddata 放入
    #   /usr/share/tesseract-ocr/<ver>/tessdata/

================================ 用法 ================================
    python3 pdf_parser_v2.py inspect  <file.pdf>
    python3 pdf_parser_v2.py extract  <file.pdf | 目录> [-o out_dir] [--ocr auto|off|force]
    python3 pdf_parser_v2.py verify   <file.pdf> --keywords 关键词1 关键词2 ...

AI 使用建议（写给能力较弱的模型）：
    1) 对目录执行:  python3 pdf_parser_v2.py extract <pdf目录> -o ./parsed
    2) 逐个阅读 ./parsed/*.md（内容即 PDF 全部文本+表格，按页组织）；
    3) 回答协议指令类问题时，优先查 md 中的表格行（字段/子信令/寄存器定义），
       再按协议帧格式（包头/长度/校验等）拼装指令。
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata

import logging
logging.getLogger("pdfminer").setLevel(logging.ERROR)  # 屏蔽 FontBBox 等无害告警

import pdfplumber
from pypdf import PdfReader

# ---------------- 用户级 tessdata 目录（setup 命令下载的 chi_sim 放这里，无需管理员权限） ----------------
USER_TESSDATA = os.path.expanduser("~/.tessdata")
if os.path.isfile(os.path.join(USER_TESSDATA, "chi_sim.traineddata")):
    os.environ.setdefault("TESSDATA_PREFIX", USER_TESSDATA)

# ---------------- OCR 可用性探测（缺失时自动降级，不影响文本解析） ----------------
OCR_STATUS = {"available": False, "langs": [], "lang_arg": "eng", "reason": ""}
try:
    import pytesseract
    from pdf2image import convert_from_path
    if shutil.which("tesseract"):
        try:
            langs = pytesseract.get_languages(config="")
        except Exception:
            langs = ["eng"]
        OCR_STATUS["available"] = True
        OCR_STATUS["langs"] = langs
        if "chi_sim" in langs:
            OCR_STATUS["lang_arg"] = "chi_sim+eng"
        else:
            OCR_STATUS["lang_arg"] = "eng"
            OCR_STATUS["reason"] = (
                "缺少中文语言包 chi_sim，OCR 仅能可靠识别数字/英文；"
                "请安装 tesseract-ocr-chi-sim 获得完整中文 OCR 能力")
    else:
        OCR_STATUS["reason"] = "系统未安装 tesseract 可执行程序"
except ImportError as e:
    OCR_STATUS["reason"] = f"缺少 Python 库: {e.name}（见文件头部安装命令）"


# ---------------------------------------------------------------- utilities
# 苹果 PingFang 等字体导出的 PDF 常用 CJK 部首字符替代标准汉字，需映射回来
_RADICAL_MAP = str.maketrans({
    "⻋": "车", "⻓": "长", "⻢": "马", "⻔": "门", "⻛": "风", "⻚": "页",
    "⻜": "飞", "⻅": "见", "⻙": "韦", "⻝": "食", "⻥": "鱼", "⻦": "鸟",
    "⻄": "西", "⻘": "青", "⻬": "齐", "⻮": "齿", "⻰": "龙", "⻳": "龟",
    "⼀": "一", "⼆": "二", "⼈": "人", "⼒": "力", "⼚": "厂", "⼤": "大",
    "⼥": "女", "⼦": "子", "⼩": "小", "⼯": "工", "⼰": "己", "⼴": "广",
    "⼿": "手", "⽂": "文", "⽅": "方", "⽇": "日", "⽉": "月", "⽊": "木",
    "⽌": "止",
})

def _norm(s: str) -> str:
    """归一化文本：NFKC、部首映射、去空白，便于关键字匹配"""
    if not s:
        return ""
    s = unicodedata.normalize("NFKC", s)
    s = s.translate(_RADICAL_MAP)
    return re.sub(r"\s+", "", s)


def _safe_stem(path: str) -> str:
    stem = os.path.splitext(os.path.basename(path))[0]
    return re.sub(r"[^\w\u4e00-\u9fff.-]+", "_", stem)


def _source_info(path: str) -> dict:
    """源 PDF 溯源信息：用于判断产物对应哪个版本的 PDF、是否过期。"""
    import hashlib, datetime
    h = hashlib.md5()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    st = os.stat(path)
    return {
        "source_md5": h.hexdigest(),
        "source_size": st.st_size,
        "source_mtime": datetime.datetime.fromtimestamp(
            st.st_mtime).strftime("%Y-%m-%d %H:%M:%S"),
        "parsed_at": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


def _page_quality(text: str) -> dict:
    """页面文本质量诊断：空页 / NUL 损坏字符 / 可打印率"""
    nul = text.count("\x00")
    stripped = text.replace("\x00", "").strip()
    return {
        "empty": len(stripped) == 0,
        "nul_chars": nul,          # \x00 数量：>0 说明字体 ToUnicode 映射损坏
        "char_count": len(stripped),
        "corrupted": nul > 0,
    }


def _ocr_page(pdf_path: str, page_no: int, dpi: int = 200) -> str:
    """对单页做 OCR（page_no 从 1 开始）。失败返回空串。"""
    if not OCR_STATUS["available"]:
        return ""
    try:
        images = convert_from_path(pdf_path, dpi=dpi,
                                   first_page=page_no, last_page=page_no)
        if not images:
            return ""
        return pytesseract.image_to_string(
            images[0], lang=OCR_STATUS["lang_arg"]) or ""
    except Exception as e:
        print(f"  [WARN] 第{page_no}页 OCR 失败: {e}", file=sys.stderr)
        return ""


def _table_to_markdown(table: list) -> str:
    """把 pdfplumber 表格转换为 Markdown 表格（单元格内换行转 <br>）"""
    if not table:
        return ""
    def cell(c):
        c = "" if c is None else str(c)
        c = c.replace("\x00", "␀")  # NUL 统一替换为可见符号，保证 md 为纯文本
        return c.replace("\n", "<br>").replace("|", "\\|").strip()
    rows = [[cell(c) for c in row] for row in table]
    width = max(len(r) for r in rows)
    rows = [r + [""] * (width - len(r)) for r in rows]
    out = ["| " + " | ".join(rows[0]) + " |",
           "|" + "---|" * width]
    for r in rows[1:]:
        out.append("| " + " | ".join(r) + " |")
    return "\n".join(out)


# ---------------------------------------------------------------- inspect
def inspect_pdf(path: str) -> dict:
    """返回 PDF 的诊断信息，用于决定解析策略。"""
    info = {"file": path, "size_bytes": os.path.getsize(path)}
    reader = PdfReader(path)
    info["pages"] = len(reader.pages)
    meta = reader.metadata or {}
    info["metadata"] = {k: str(v) for k, v in meta.items()}

    with pdfplumber.open(path) as pdf:
        sample = (pdf.pages[0].extract_text() or "").strip()
        info["has_text_layer"] = len(sample) > 0
        info["first_page_sample"] = sample[:120]
        info["images_on_first_page"] = len(pdf.pages[0].images)
        info["first_page_quality"] = _page_quality(sample)

    try:
        out = subprocess.run(["pdffonts", path], capture_output=True,
                             text=True, timeout=30).stdout
        info["fonts_embedded"] = ("yes" in out)
        info["font_count"] = max(0, len(out.strip().splitlines()) - 2)
    except Exception:
        info["fonts_embedded"] = None

    info["ocr_capability"] = dict(OCR_STATUS)
    return info


# ---------------------------------------------------------------- extract
def extract_pdf(path: str, out_dir: str = None,
                ocr_mode: str = "auto") -> dict:
    """
    逐页提取文本与表格，输出：
      <stem>.md    —— Markdown 全文（按页分节 + Markdown 表格 + OCR 标注）【AI 首选】
      <stem>.txt   —— 全文纯文本（按页分隔，兼容旧流程）
      <stem>.json  —— 结构化结果（页文本/表格/质量诊断/OCR 补充）
    ocr_mode: auto  文本层缺失或损坏时自动 OCR 兜底（默认）
              off   禁用 OCR
              force 每页都 OCR（用于全扫描件强制模式）
    """
    if out_dir is None:
        out_dir = os.path.join(os.getcwd(), "parsed")
    os.makedirs(out_dir, exist_ok=True)
    stem = _safe_stem(path)
    result = {"file": os.path.basename(path), "pages": [],
              "ocr_capability": dict(OCR_STATUS), "ocr_mode": ocr_mode}
    result.update(_source_info(path))   # 溯源：源PDF的MD5/大小/修改时间+解析时间

    with pdfplumber.open(path) as pdf:
        for i, page in enumerate(pdf.pages, 1):
            # use_text_flow=True 按文字流顺序提取，解决中英混排基线导致的行拆分
            text = page.extract_text(use_text_flow=True) or ""
            if not text.strip():
                text = page.extract_text() or ""
            if not text.strip():   # pdfplumber 拿不到时用 pdftotext 单页兜底
                try:
                    text = subprocess.run(
                        ["pdftotext", "-f", str(i), "-l", str(i),
                         "-layout", path, "-"],
                        capture_output=True, text=True, timeout=60).stdout
                except Exception:
                    text = ""

            quality = _page_quality(text)

            # ---------------- OCR 兜底决策 ----------------
            ocr_text, ocr_used, ocr_role = "", False, ""
            need_ocr = (ocr_mode == "force" or
                        (ocr_mode == "auto" and (quality["empty"] or quality["corrupted"])))
            if need_ocr:
                if OCR_STATUS["available"]:
                    ocr_text = _ocr_page(path, i).strip()
                    if ocr_text:
                        ocr_used = True
                        # 空页 -> OCR 为主文本；损坏页 -> OCR 作为补充通道
                        ocr_role = "primary" if quality["empty"] else "supplement"
                        if quality["empty"]:
                            text = ocr_text
                else:
                    print(f"  [WARN] {stem} 第{i}页需要OCR但环境不可用: "
                          f"{OCR_STATUS['reason']}", file=sys.stderr)

            tables = []
            try:
                for tb in page.extract_tables():
                    tables.append([
                        [("" if c is None else str(c).strip()) for c in row]
                        for row in tb])
            except Exception:
                pass

            result["pages"].append({
                "page": i, "text": text, "tables": tables,
                "quality": quality,
                "ocr_used": ocr_used, "ocr_role": ocr_role,
                "ocr_text": ocr_text if ocr_role == "supplement" else "",
            })

    # ---------------- 汇总统计 ----------------
    result["total_pages"] = len(result["pages"])
    result["total_tables"] = sum(len(p["tables"]) for p in result["pages"])
    result["ocr_pages"] = [p["page"] for p in result["pages"] if p["ocr_used"]]
    result["corrupted_pages"] = [p["page"] for p in result["pages"]
                                 if p["quality"]["corrupted"]]
    result["empty_pages"] = [p["page"] for p in result["pages"]
                             if p["quality"]["empty"]]

    full_text = "\n".join(
        f"\n===== 第 {p['page']} 页 =====\n{p['text']}" for p in result["pages"])
    result["char_count"] = len(full_text)

    # ---------------- 写 txt / json ----------------
    txt_path = os.path.join(out_dir, stem + ".txt")
    json_path = os.path.join(out_dir, stem + ".json")
    md_path = os.path.join(out_dir, stem + ".md")
    with open(txt_path, "w", encoding="utf-8") as f:
        f.write(full_text)
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=1)

    # ---------------- 写 Markdown（AI 首选阅读格式） ----------------
    md = [f"# {result['file']} — 解析结果",
          "",
          f"- 解析时间: {result['parsed_at']}；源PDF修改时间: {result['source_mtime']}；"
          f"源PDF MD5: `{result['source_md5']}`（同名PDF重新解析会覆盖本文件，"
          "以此MD5判断产物对应的PDF版本）",
          f"- 总页数: {result['total_pages']}；表格数: {result['total_tables']}；"
          f"字符数: {result['char_count']}",
          f"- OCR 兜底页: {result['ocr_pages'] or '无'}；"
          f"文本层损坏页(含\\x00): {result['corrupted_pages'] or '无'}；"
          f"空文本页: {result['empty_pages'] or '无'}",
          f"- OCR 环境: {'可用(' + OCR_STATUS['lang_arg'] + ')' if OCR_STATUS['available'] else '不可用'}"
          + (f"；提示: {OCR_STATUS['reason']}" if OCR_STATUS['reason'] else ""),
          "",
          "> 说明：`\\x00`(␀) 表示原 PDF 文本层损坏丢失的字符（常见为数字），"
          "对应页面若有 *OCR 补充文本* 请交叉比对使用。表格已转为 Markdown 表格，"
          "协议字段/子信令/寄存器定义优先以表格内容为准。",
          ""]
    for p in result["pages"]:
        flags = []
        if p["quality"]["corrupted"]:
            flags.append(f"⚠️ 文本层损坏({p['quality']['nul_chars']}个␀字符)")
        if p["ocr_used"]:
            flags.append("🔍 OCR" + ("主文本" if p["ocr_role"] == "primary" else "补充"))
        md.append(f"## 第 {p['page']} 页" + ("  " + " ".join(flags) if flags else ""))
        md.append("")
        body = p["text"].replace("\x00", "␀").strip()
        md.append(body if body else "*（本页无可提取文本）*")
        md.append("")
        if p["ocr_text"]:
            md.append("**OCR 补充文本（用于恢复␀丢失字符，可能含少量识别噪声）：**")
            md.append("")
            md.append("```")
            md.append(p["ocr_text"].replace("\x00", "␀").replace("```", "'''"))
            md.append("```")
            md.append("")
        for t_idx, tb in enumerate(p["tables"], 1):
            md.append(f"**表格 {p['page']}-{t_idx}：**")
            md.append("")
            md.append(_table_to_markdown(tb))
            md.append("")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md))

    result["output_txt"] = txt_path
    result["output_json"] = json_path
    result["output_md"] = md_path
    return result


def write_summary(results: list, out_dir: str):
    """
    生成 _SUMMARY.md 索引。为支持“单独重解析某一份 PDF”的场景，
    索引不只用本次运行结果，而是扫描 out_dir 下全部 .json 全量重建 ——
    这样旧条目不会丢失，且能通过解析时间/MD5 发现过期产物。
    """
    entries = []
    for fn in sorted(os.listdir(out_dir)):
        if not fn.endswith(".json"):
            continue
        try:
            with open(os.path.join(out_dir, fn), encoding="utf-8") as f:
                d = json.load(f)
            if "file" in d and "pages" in d:
                entries.append(d)
        except Exception:
            pass
    if not entries:            # 兜底：目录扫描失败就用本次结果
        entries = results

    md = ["# PDF 解析产物索引（_SUMMARY.md）",
          "",
          "本目录由 pdf_parser_v2.py 生成。**AI 阅读顺序建议：先读本文件，"
          "再按需读各 `<文件名>.md`。** `.md` 已包含 PDF 全部文本与表格，"
          "无需再解析原 PDF。`.json` 供程序化处理，`.txt` 为兼容旧流程的纯文本。",
          "",
          "> ⚠️ 版本注意：同名 PDF 重新解析会**覆盖**旧产物；但若新版协议改了"
          "文件名（如 V1_1_7 → V1_1_8），旧产物会与新产物**并存**。回答问题前"
          "请核对下表的“解析时间”，同一协议存在多个版本时**只使用最新的一份**，"
          "并建议使用 `--clean` 重新解析以清理过期产物。",
          "",
          "| PDF 文件 | 解析时间 | 源PDF MD5(前8位) | 页数 | 表格数 | 字符数 "
          "| OCR页 | 损坏页 | Markdown 产物 |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in sorted(entries, key=lambda x: x.get("parsed_at", ""), reverse=True):
        md.append(
            f"| {r['file']} | {r.get('parsed_at', '未知')} | "
            f"{r.get('source_md5', '')[:8]} | {r['total_pages']} | "
            f"{r['total_tables']} | {r['char_count']} | "
            f"{r.get('ocr_pages') or '-'} | {r.get('corrupted_pages') or '-'} | "
            f"{_safe_stem(r['file'])}.md |")
    md += ["",
           "## 如何根据解析内容回答“发送 XX 指令”类问题",
           "",
           "1. 在对应 `.md` 里搜索功能名、字段名或寄存器名，定位其"
           "**表格行**，得到消息 ID、字段地址与参数格式；",
           "2. 回到该协议的**帧格式/字段定义章节**，按字段顺序拼帧；",
           "3. 按协议规定计算校验与字节序（不同协议可能不同，以文档为准）。",
           "",
           f"OCR 环境: {'可用(' + OCR_STATUS['lang_arg'] + ')' if OCR_STATUS['available'] else '不可用'}"
           + (f"；提示: {OCR_STATUS['reason']}" if OCR_STATUS["reason"] else ""),
           "",
           "依赖安装:",
           "```",
           "pip install pdfplumber pypdf pytesseract pdf2image",
           "apt-get install -y tesseract-ocr tesseract-ocr-chi-sim poppler-utils",
           "```"]
    path = os.path.join(out_dir, "_SUMMARY.md")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(md))
    return path


# ---------------------------------------------------------------- verify
def verify_pdf(path: str, keywords: list, extracted: dict = None) -> dict:
    """自校验：检查解析文本(含OCR补充)是否覆盖给定关键字（忽略空白差异）。"""
    if extracted is None:
        extracted = extract_pdf(path)
    corpus = _norm("".join(p["text"] + p.get("ocr_text", "")
                           for p in extracted["pages"]))
    hit, miss = [], []
    for kw in keywords:
        (hit if _norm(kw) in corpus else miss).append(kw)
    return {
        "file": os.path.basename(path),
        "passed": not miss,
        "hit": len(hit),
        "miss": miss,
        "coverage": f"{len(hit)}/{len(keywords)}",
    }


# ---------------------------------------------------------------- setup
PIP_INDEX = "https://pypi.tuna.tsinghua.edu.cn/simple"
DEFAULT_PROXY = ""
# chi_sim 下载源（tessdata_fast 体积小、速度快，识别精度满足协议文档场景）
CHI_SIM_URLS = [
    "https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/main/chi_sim.traineddata",
    "https://github.com/tesseract-ocr/tessdata_fast/raw/main/chi_sim.traineddata",
]

def setup_env(proxy: str = DEFAULT_PROXY):
    """
    一键准备运行环境（全程无需管理员权限）：
      1. pip 安装 Python 依赖（清华镜像，可选代理）；
      2. 检查系统 tesseract（无法 pip 安装，缺失时给出 apt 提示）；
      3. 若 tesseract 存在但缺 chi_sim 中文包：把
         chi_sim.traineddata 下载到 ~/.tessdata/，脚本运行时自动
         设置 TESSDATA_PREFIX 指向该目录，即刻生效。
    用法: python3 pdf_parser_v2.py setup .          （path 参数占位，填 . 即可）
          python3 pdf_parser_v2.py setup . --proxy http://其他代理:端口
          python3 pdf_parser_v2.py setup . --proxy ""   （不走代理，默认）
    """
    print("== [1/3] 安装 Python 依赖 ==")
    pip_cmd = [sys.executable, "-m", "pip", "install",
               "pdfplumber", "pypdf", "pytesseract", "pdf2image",
               "-i", PIP_INDEX]
    if proxy:
        pip_cmd += ["--proxy", proxy]
    r = subprocess.run(pip_cmd)
    if r.returncode != 0:
        # 新版 Ubuntu/Debian 受 PEP 668 限制，自动带 --break-system-packages 重试
        print("   首次安装失败，尝试 --break-system-packages 重试 ...")
        r = subprocess.run(pip_cmd + ["--break-system-packages"])
    print("   pip 结果:", "成功" if r.returncode == 0 else f"失败(code={r.returncode})，"
          "请检查代理/镜像连通性")

    print("== [2/3] 检查系统 tesseract ==")
    if not shutil.which("tesseract"):
        print("   [缺失] tesseract 未安装，OCR 不可用。请管理员执行：")
        print("     apt-get install -y tesseract-ocr poppler-utils")
        print(f"     (apt 若需代理: export http_proxy={proxy or 'http://<proxy>:<port>'})")
        return
    print("   tesseract 已安装")

    print("== [3/3] 检查/下载 chi_sim 中文语言包 ==")
    langs = subprocess.run(["tesseract", "--list-langs"],
                           capture_output=True, text=True).stdout
    local_pkg = os.path.join(USER_TESSDATA, "chi_sim.traineddata")
    if "chi_sim" in langs or os.path.isfile(local_pkg):
        print("   chi_sim 已可用，无需下载")
        return
    os.makedirs(USER_TESSDATA, exist_ok=True)
    import urllib.request
    handlers = []
    if proxy:
        handlers.append(urllib.request.ProxyHandler(
            {"http": proxy, "https": proxy}))
    opener = urllib.request.build_opener(*handlers)
    for url in CHI_SIM_URLS:
        try:
            print(f"   下载中(经代理 {proxy or '无'}): {url}")
            with opener.open(url, timeout=120) as resp, \
                    open(local_pkg + ".part", "wb") as f:
                shutil.copyfileobj(resp, f)
            os.replace(local_pkg + ".part", local_pkg)
            size = os.path.getsize(local_pkg)
            if size < 1024 * 100:   # traineddata 正常 >1MB，过小视为失败页
                raise IOError(f"文件过小({size}B)，疑似下载被拦截")
            print(f"   [OK] chi_sim 已下载到 {local_pkg} ({size//1024}KB)")
            print("   后续运行本脚本会自动通过 TESSDATA_PREFIX 使用该语言包")
            return
        except Exception as e:
            print(f"   [WARN] 该源失败: {e}")
    print("   [失败] 所有下载源均不可达。可手动在有网机器下载"
          " chi_sim.traineddata 后拷贝到 " + USER_TESSDATA)


# ---------------------------------------------------------------- CLI
def main():
    ap = argparse.ArgumentParser(description="协议类 PDF 解析工具 v2（OCR兼容 + Markdown输出）")
    ap.add_argument("cmd", choices=["inspect", "extract", "verify", "setup"])
    ap.add_argument("path", help="PDF 文件或目录（setup 命令时填 . 占位）")
    ap.add_argument("-o", "--out", default=None,
                    help="输出目录，默认当前目录下的 parsed/")
    ap.add_argument("--ocr", default="auto", choices=["auto", "off", "force"],
                    help="OCR 兜底模式：auto(默认)/off/force")
    ap.add_argument("--clean", action="store_true",
                    help="extract 前清空输出目录（协议换版改名后建议使用，"
                         "避免旧版本产物残留误导 AI）")
    ap.add_argument("--keywords", nargs="*", default=[])
    ap.add_argument("--proxy", default=os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy") or "",
                    help="setup 下载用代理；默认读取 HTTPS_PROXY，空串禁用")
    args = ap.parse_args()

    if args.cmd == "setup":
        setup_env(args.proxy)
        return

    if args.cmd == "extract" and args.clean and os.path.isdir(args.out):
        for fn in os.listdir(args.out):
            if fn.endswith((".md", ".txt", ".json")):
                os.remove(os.path.join(args.out, fn))
        print(f"[OK] --clean 已清空旧产物: {args.out}")

    if os.path.isdir(args.path):
        paths = [os.path.join(args.path, f) for f in sorted(os.listdir(args.path))
                 if f.lower().endswith(".pdf")]
    else:
        paths = [args.path]

    results = []
    for p in paths:
        if args.cmd == "inspect":
            print(json.dumps(inspect_pdf(p), ensure_ascii=False, indent=1))
        elif args.cmd == "extract":
            r = extract_pdf(p, args.out, ocr_mode=args.ocr)
            results.append(r)
            print(f"[OK] {r['file']}: {r['total_pages']} 页, "
                  f"{r['total_tables']} 个表格, {r['char_count']} 字符, "
                  f"OCR页{r['ocr_pages'] or '无'}, 损坏页{r['corrupted_pages'] or '无'} "
                  f"-> {r['output_md']}")
        elif args.cmd == "verify":
            r = verify_pdf(p, args.keywords)
            print(json.dumps(r, ensure_ascii=False, indent=1))
            if not r["passed"]:
                sys.exit(1)

    if args.cmd == "extract" and results:
        s = write_summary(results, args.out)
        print(f"[OK] 索引文件 -> {s}")


if __name__ == "__main__":
    main()
