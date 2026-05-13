"""
ChromaDB 向量存储封装
支持 CRUD 操作
"""

import chromadb
from chromadb.config import Settings
import requests
import numpy as np
from config import KNOWLEDGE_DIR, EMBEDDING_API_URL, EMBEDDING_API_KEY, EMBEDDING_MODEL

CHROMA_DB_PATH = "./chroma knowledge"


def _embed_api(texts):
    """调用自定义 Embedding API，返回 numpy 数组列表"""
    headers = {
        "Authorization": f"Bearer {EMBEDDING_API_KEY}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": EMBEDDING_MODEL,
        "input": texts if isinstance(texts, list) else [texts]
    }
    resp = requests.post(EMBEDDING_API_URL, headers=headers, json=payload, timeout=30)
    resp.raise_for_status()
    result = resp.json()
    return [np.array(item["embedding"], dtype=np.float32) for item in result["data"]]


class EmbeddingFunc:
    """封装 embedding 调用，供 ChromaDB 使用"""

    def __init__(self):
        pass

    def __call__(self, input):
        """批量文档 embedding（ChromaDB embed_documents）"""
        if isinstance(input, str):
            input = [input]
        return _embed_api(input)

    def embed_query(self, input):
        """单条查询 embedding（ChromaDB embed_query）"""
        if isinstance(input, str):
            input = [input]
        return _embed_api(input)

    def name(self):
        return "custom_embedding"

    def embed_documents(self, texts):
        """批量文档 embedding"""
        return _embed_api(texts)


def get_embedding_client():
    return EmbeddingFunc()


def get_client():
    """获取 ChromaDB 客户端"""
    return chromadb.PersistentClient(path=CHROMA_DB_PATH)


def init_collection(embedding_fn):
    """初始化 ChromaDB collection（自动清空重建）"""
    client = get_client()

    # 删除旧 collection（如果存在）
    try:
        client.delete_collection("knowledge_base")
    except Exception:
        pass

    # 创建新 collection，使用 embedding 函数
    collection = client.create_collection(
        name="knowledge_base",
        embedding_function=embedding_fn,
        metadata={"description": "知识库向量集合"}
    )

    return collection


def upsert_document(collection, doc_id: str, text: str, category: str):
    """
    插入或更新单个文档
    doc_id 作为唯一标识，相同 doc_id 会更新
    """
    # 查询是否已存在
    try:
        existing = collection.get(ids=[doc_id])
        if existing and existing['ids']:
            # 已存在，删除旧记录
            collection.delete(ids=[doc_id])
    except Exception:
        pass

    # 插入新记录
    collection.add(
        ids=[doc_id],
        documents=[text],
        metadatas=[{"category": category, "source": doc_id}]
    )


def delete_document(collection, doc_id: str):
    """删除指定 doc_id 的所有片段"""
    collection.delete(ids=[doc_id])


def search(collection, query: str, top_k: int = 5):
    """
    向量检索
    返回相似文档片段（ChromaDB 自动处理 embedding）
    """
    results = collection.query(
        query_texts=[query],
        n_results=top_k,
        include=["documents", "metadatas", "distances"]
    )

    formatted = []
    if results['ids'] and results['ids'][0]:
        for i, doc_id in enumerate(results['ids'][0]):
            formatted.append({
                "id": doc_id,
                "text": results['documents'][0][i],
                "category": results['metadatas'][0][i].get("category", "未知"),
                "distance": results['distances'][0][i],
            })

    return formatted


def list_documents(collection):
    """列出所有已索引的文档 ID 和分类"""
    all_data = collection.get(include=["metadatas"])
    doc_map = {}
    for i, doc_id in enumerate(all_data['ids']):
        if doc_id not in doc_map:
            doc_map[doc_id] = all_data['metadatas'][i].get("category", "未知")
    return doc_map


if __name__ == "__main__":
    print("ChromaDB Store Module")
    print(f"DB path: {CHROMA_DB_PATH}")
    print(f"Collection: knowledge_base")