"""
知识检索模块
接收自然语言 query，返回结构化知识
"""

import store
from config import DEFAULT_TOP_K, SIMILARITY_THRESHOLD


def rerank_results(results, query):
    """
    简单重排序
    将包含 query 关键词的文档片段提升排名
    """
    query_keywords = set(query)

    def score(item):
        base_score = 1.0 - (item.get("distance", 1.0) / 2.0)
        text = item.get("text", "")
        keyword_bonus = sum(0.1 for kw in query_keywords if kw in text)
        return base_score + keyword_bonus

    return sorted(results, key=score, reverse=True)


def format_results(search_results):
    """
    将检索结果格式化为统一输出结构
    """
    documents = []
    sources = set()

    for item in search_results:
        text = item.get("text", "")
        category = item.get("category", "未知")
        doc_id = item.get("id", "")
        distance = item.get("distance", 1.0)

        score = 1.0 - (distance / 2.0)
        if score < SIMILARITY_THRESHOLD:
            continue

        documents.append({
            "content": text,
            "category": category,
            "score": round(score, 4),
        })
        sources.add(f"{category}/{doc_id}")

    return {
        "documents": documents,
        "summary": "\n\n".join(d["content"] for d in documents[:3]),
        "sources": sorted(list(sources)),
    }


def query_knowledge_base(query: str, top_k: int = DEFAULT_TOP_K) -> dict:
    """
    主检索函数
    被 SKILL.md 定义为 tool interface
    """
    embedding_fn = store.get_embedding_client()
    client = store.get_client()
    collection = client.get_collection("knowledge_base", embedding_function=embedding_fn)

    results = store.search(collection, query, top_k)
    formatted = format_results(results)

    return formatted


if __name__ == "__main__":
    import sys

    if len(sys.argv) < 2:
        print("Usage: python search.py <query>")
        sys.exit(1)

    query = " ".join(sys.argv[1:])
    print(f"Query: {query}\n")

    result = query_knowledge_base(query)

    print("=== 检索结果 ===")
    print(f"找到 {len(result['documents'])} 条相关文档\n")

    for i, doc in enumerate(result["documents"], 1):
        print(f"【文档 {i}】[{doc['category']}] (相似度: {doc['score']})")
        print(doc["content"][:300])
        print()

    if result["sources"]:
        print(f"来源: {', '.join(result['sources'])}")