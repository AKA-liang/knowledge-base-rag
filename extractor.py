"""
文档内容提取器
支持：.md .txt .json .pdf .docx
"""

import os

# PDF 支持
try:
    import pdfplumber
    HAS_PDFPLUMBER = True
except ImportError:
    HAS_PDFPLUMBER = False

# DOCX 支持
try:
    from docx import Document as DocxDocument
    HAS_DOCX = True
except ImportError:
    HAS_DOCX = False

# JSON 支持（内置）


SUPPORTED_EXTENSIONS = [".md", ".txt", ".json", ".pdf", ".docx"]


def extract_text(file_path: str) -> str:
    """
    根据文件类型提取纯文本内容
    返回空字符串表示不支持或失败
    """
    ext = os.path.splitext(file_path)[1].lower()

    if ext == ".md":
        return _extract_markdown(file_path)
    elif ext == ".txt":
        return _extract_txt(file_path)
    elif ext == ".json":
        return _extract_json(file_path)
    elif ext == ".pdf":
        return _extract_pdf(file_path)
    elif ext == ".docx":
        return _extract_docx(file_path)
    else:
        return ""


def _extract_markdown(file_path: str) -> str:
    """读取 Markdown 文件"""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception:
        return ""


def _extract_txt(file_path: str) -> str:
    """读取纯文本文件"""
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception:
        try:
            with open(file_path, "r", encoding="gbk") as f:
                return f.read()
        except Exception:
            return ""


def _extract_json(file_path: str) -> str:
    """读取 JSON 文件，转为可读文本"""
    try:
        import json
        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        # 递归展开 JSON 为文本
        return _flatten_json(data)
    except Exception:
        return ""


def _flatten_json(obj, indent: str = "\n") -> str:
    """递归将 JSON 展平为可读文本"""
    if isinstance(obj, str):
        return obj
    elif isinstance(obj, dict):
        parts = []
        for k, v in obj.items():
            flat_v = _flatten_json(v, indent)
            if flat_v:
                parts.append(f"{k}: {flat_v}")
        return indent.join(parts)
    elif isinstance(obj, list):
        parts = [_flatten_json(item, indent) for item in obj]
        return indent.join(p for p in parts if p)
    else:
        return str(obj)


def _extract_pdf(file_path: str) -> str:
    """从 PDF 提取文本（pdfplumber）"""
    if not HAS_PDFPLUMBER:
        return ""

    try:
        text_parts = []
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                text = page.extract_text()
                if text:
                    text_parts.append(text)
        return "\n\n".join(text_parts)
    except Exception:
        return ""


def _extract_docx(file_path: str) -> str:
    """从 DOCX 提取文本（python-docx）"""
    if not HAS_DOCX:
        return ""

    try:
        doc = DocxDocument(file_path)
        paragraphs = []
        for para in doc.paragraphs:
            text = para.text.strip()
            if text:
                paragraphs.append(text)

        # 额外提取表格
        tables_text = []
        for table in doc.tables:
            for row in table.rows:
                cells = [cell.text.strip() for cell in row.cells]
                if any(cells):
                    tables_text.append(" | ".join(cells))
            tables_text.append("---TABLE END---")

        all_text = paragraphs + tables_text
        return "\n".join(all_text)
    except Exception:
        return ""


def is_supported(file_path: str) -> bool:
    """检查文件是否支持提取"""
    ext = os.path.splitext(file_path)[1].lower()
    return ext in SUPPORTED_EXTENSIONS


if __name__ == "__main__":
    print("=== Document Extractor ===")
    print(f"Supported extensions: {', '.join(SUPPORTED_EXTENSIONS)}")
    print(f"PDF support: {'Yes' if HAS_PDFPLUMBER else 'No (pip install pdfplumber)'}")
    print(f"DOCX support: {'Yes' if HAS_DOCX else 'No (pip install python-docx)'}")
    print()
    print("Usage: from extractor import extract_text; text = extract_text('path/to/file.pdf')")