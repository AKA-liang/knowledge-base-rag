import sys, os
sys.path.insert(0, 'C:/Users/13265/.openclaw/workspace/projects/knowledge-base-rag')
import io
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

from search import query_knowledge_base

# 扩大搜索范围
queries = ["工作经历", "实习经历", "项目经历", "工作经验"]

for q in queries:
    result = query_knowledge_base(q, top_k=5)
    print(f"=== Query: {q} ===")
    print(f"找到 {len(result['documents'])} 条\n")
    for i, doc in enumerate(result["documents"], 1):
        content = doc["content"]
        print(f"【{i}】[{doc['category']}] (score:{doc['score']})")
        print(content[:800])
        print("---")
    print()