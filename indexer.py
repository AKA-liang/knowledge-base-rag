"""
知识索引器
负责知识库的写入、更新、删除
"""

import os
import hashlib
import store
import config

SUPPORTED_EXTENSIONS = [".md", ".txt", ".json", ".pdf", ".docx"]

# 知识库文档目录（项目内相对路径）
KNOWLEDGE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "knowledge")


def get_file_doc_id(file_path: str, category: str) -> str:
    """根据文件路径和分类生成唯一 doc_id"""
    raw = f"{category}:{file_path}"
    return hashlib.md5(raw.encode()).hexdigest()[:16]


def read_file_content(file_path: str) -> str:
    """读取文件内容（支持 md/txt/json/pdf/docx）"""
    import extractor
    return extractor.extract_text(file_path)


def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list[str]:
    """
    将长文本分块，避免embedding时截断
    每块 chunk_size 字，块间 overlap 字重叠
    """
    if len(text) <= chunk_size:
        return [text]

    chunks = []
    start = 0
    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start = end - overlap

    return chunks


def index_directory(embedding_fn, verbose: bool = True):
    """
    扫描 knowledge/ 目录，将所有文档入库
    """
    client = store.get_client()
    collection = store.init_collection(embedding_fn)

    if not os.path.isdir(KNOWLEDGE_DIR):
        if verbose:
            print(f"Knowledge directory not found: {KNOWLEDGE_DIR}")
        return collection

    total_files = 0
    total_chunks = 0

    for category in os.listdir(KNOWLEDGE_DIR):
        category_path = os.path.join(KNOWLEDGE_DIR, category)
        if not os.path.isdir(category_path):
            continue

        if verbose:
            print(f"\nProcessing category: {category}")

        for root, dirs, files in os.walk(category_path):
            for filename in files:
                ext = os.path.splitext(filename)[1]
                if ext not in SUPPORTED_EXTENSIONS:
                    continue

                file_path = os.path.join(root, filename)
                relative_path = os.path.relpath(file_path, KNOWLEDGE_DIR)

                try:
                    content = read_file_content(file_path)
                    chunks = chunk_text(content)

                    doc_id = get_file_doc_id(relative_path, category)

                    for i, chunk in enumerate(chunks):
                        chunk_doc_id = f"{doc_id}_chunk{i}"
                        store.upsert_document(
                            collection, chunk_doc_id, chunk, category
                        )
                        total_chunks += 1

                    total_files += 1
                    if verbose:
                        print(f"  ✓ {relative_path} ({len(chunks)} chunks)")

                except Exception as e:
                    if verbose:
                        print(f"  ✗ {relative_path}: {e}")

    if verbose:
        print(f"\nIndexing complete: {total_files} files, {total_chunks} chunks")

    return collection


def add_or_update_file(embedding_fn, file_path: str, category: str, verbose: bool = True):
    """
    添加或更新单个文件到索引
    """
    client = store.get_client()
    collection = client.get_collection("knowledge_base", embedding_function=embedding_fn)

    if not os.path.exists(file_path):
        if verbose:
            print(f"File not found: {file_path}")
        return False

    try:
        content = read_file_content(file_path)
        chunks = chunk_text(content)
        relative_path = os.path.relpath(file_path, KNOWLEDGE_DIR)
        doc_id = get_file_doc_id(relative_path, category)

        for i, chunk in enumerate(chunks):
            chunk_doc_id = f"{doc_id}_chunk{i}"
            store.upsert_document(collection, chunk_doc_id, chunk, category)

        if verbose:
            print(f"✓ Indexed: {relative_path} ({len(chunks)} chunks)")
        return True

    except Exception as e:
        if verbose:
            print(f"✗ Failed to index {file_path}: {e}")
        return False


def remove_file(embedding_fn, file_path: str, category: str, verbose: bool = True):
    """
    从索引中删除指定文件
    """
    client = store.get_client()
    collection = client.get_collection("knowledge_base", embedding_function=embedding_fn)

    relative_path = os.path.relpath(file_path, KNOWLEDGE_DIR)
    doc_id = get_file_doc_id(relative_path, category)

    # 删除所有 chunks
    existing = collection.get(include=["ids"])
    to_delete = [id for id in existing['ids'] if id.startswith(doc_id)]

    if to_delete:
        collection.delete(ids=to_delete)
        if verbose:
            print(f"✓ Deleted {len(to_delete)} chunks for: {relative_path}")
    else:
        if verbose:
            print(f"  (no chunks found for: {relative_path})")


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python indexer.py <action> [file_path] [category]")
        print("  action: rebuild | add | remove | list")
        sys.exit(1)

    action = sys.argv[1]
    embedding_fn = store.get_embedding_client()

    if action == "rebuild":
        index_directory(embedding_fn)

    elif action == "add":
        if len(sys.argv) < 4:
            print("Usage: indexer.py add <file_path> <category>")
            sys.exit(1)
        add_or_update_file(embedding_fn, sys.argv[2], sys.argv[3])

    elif action == "remove":
        if len(sys.argv) < 4:
            print("Usage: indexer.py remove <file_path> <category>")
            sys.exit(1)
        remove_file(embedding_fn, sys.argv[2], sys.argv[3])

    elif action == "list":
        client = store.get_client()
        collection = client.get_collection("knowledge_base", embedding_function=embedding_fn)
        docs = store.list_documents(collection)
        print(f"Indexed {len(docs)} documents:")
        for doc_id, category in docs.items():
            print(f"  [{category}] {doc_id}")

    else:
        print(f"Unknown action: {action}")