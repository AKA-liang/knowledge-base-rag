"""
inbox 处理脚本
读取 inbox/ 目录下的文件，自动分类到对应目录，然后重建索引
"""

import os
import sys
import shutil

# 添加项目路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import indexer
from store import get_embedding_client
from indexer import index_directory

INBOX_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "knowledge", "inbox")
KNOWLEDGE_BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "knowledge")

CATEGORIES = {
    "公司制度": ["制度", "规章", "考勤", "报销", "请假", "离职", "薪酬", "福利", "员工守则", "管理办法"],
    "业务知识": ["产品", "流程", "客户", "反馈", "运营", "推广", "市场", "销售", "业务", "项目"],
    "技术文档": ["API", "接口", "技术", "代码", "开发", "版本", "部署", "架构", "文档", "规范"],
}


def classify_content(file_path: str) -> str:
    """
    根据文件名和内容判断分类
    返回： 公司制度 / 业务知识 / 技术文档 / UNKNOWN
    """
    import extractor

    file_name = os.path.basename(file_path).lower()
    content = extractor.extract_text(file_path).lower()

    # 检查关键词
    combined = file_name + " " + content
    scores = {}
    for category, keywords in CATEGORIES.items():
        score = sum(1 for kw in keywords if kw in combined)
        scores[category] = score

    if max(scores.values()) > 0:
        return max(scores, key=scores.get)

    return "UNKNOWN"


def get_destination_path(file_path: str, category: str) -> str:
    """获取目标路径"""
    file_name = os.path.basename(file_path)
    dest_dir = os.path.join(KNOWLEDGE_BASE, category)
    dest_path = os.path.join(dest_dir, file_name)

    # 避免重名冲突
    if os.path.exists(dest_path):
        base, ext = os.path.splitext(file_name)
        counter = 1
        while os.path.exists(dest_path):
            dest_path = os.path.join(dest_dir, f"{base}_{counter}{ext}")
            counter += 1

    return dest_path


def process_inbox(verbose: bool = True) -> dict:
    """
    处理 inbox 目录
    返回处理结果统计
    """
    if not os.path.isdir(INBOX_DIR):
        if verbose:
            print(f"Inbox directory not found: {INBOX_DIR}")
        return {"moved": 0, "errors": 0, "categories": {}}

    files = []
    for f in os.listdir(INBOX_DIR):
        full_path = os.path.join(INBOX_DIR, f)
        if os.path.isfile(full_path):
            ext = os.path.splitext(f)[1].lower()
            if ext in indexer.SUPPORTED_EXTENSIONS:
                files.append(full_path)

    if not files:
        if verbose:
            print("Inbox is empty, nothing to process.")
        return {"moved": 0, "errors": 0, "categories": {}}

    if verbose:
        print(f"Found {len(files)} files in inbox\n")

    stats = {"moved": 0, "errors": 0, "categories": {}}
    results = []

    for file_path in files:
        file_name = os.path.basename(file_path)

        try:
            category = classify_content(file_path)

            if category == "UNKNOWN":
                # 无法分类，保持在 inbox，报告警告
                if verbose:
                    print(f"  ? {file_name} → 无法识别分类，保留在 inbox")
                results.append({"file": file_name, "status": "unknown", "category": None})
                continue

            dest_path = get_destination_path(file_path, category)

            # 移动文件
            shutil.move(file_path, dest_path)

            if verbose:
                print(f"  ✓ {file_name} → {category}/")

            results.append({"file": file_name, "status": "moved", "category": category})
            stats["moved"] += 1
            stats["categories"][category] = stats["categories"].get(category, 0) + 1

        except Exception as e:
            if verbose:
                print(f"  ✗ {file_name}: {e}")
            results.append({"file": file_name, "status": "error", "error": str(e)})
            stats["errors"] += 1

    # 重建索引
    if stats["moved"] > 0:
        if verbose:
            print(f"\nRebuilding index with {stats['moved']} new documents...")
        embedding_fn = get_embedding_client()
        index_directory(embedding_fn, verbose=False)
        if verbose:
            print("Index rebuilt successfully.")

    if verbose:
        print(f"\n=== Summary ===")
        print(f"Moved: {stats['moved']}")
        print(f"Errors: {stats['errors']}")
        for cat, count in stats["categories"].items():
            print(f"  {cat}: {count}")

    return stats


if __name__ == "__main__":
    print("=== Processing Inbox ===\n")
    process_inbox(verbose=True)