# Knowledge Base RAG - 混合RAG知识库系统

通过向量检索 + 文件系统文档管理，为 Agent 提供按需查阅内部知识的能力。

---

## 核心特性

- **多格式支持**：`.md` `.txt` `.json` `.pdf` `.docx`
- **向量检索**：ChromaDB 本地持久化 + 自定义 Embedding API
- **智能分类**：inbox 模式，自动分析内容并分类到对应目录
- **增量更新**：新增/删除文档后一键重建索引

---

## 系统架构

```
knowledge/
├── inbox/              ← 新文档入口（自动分类入库）
├── 公司制度/           ← 内部制度文档
├── 业务知识/           ← 业务流程文档
└── 技术文档/           ← 技术规格文档

核心模块：
├── SKILL.md           ← Agent 调用接口
├── config.py          ← 配置（Embedding API / 向量库）
├── store.py           ← ChromaDB CRUD
├── indexer.py         ← 索引管理（rebuild/add/remove）
├── search.py          ← 检索 + 重排 + 格式化
├── extractor.py       ← 文档内容提取（pdf/docx/md等）
└── process_inbox.py   ← inbox 自动分类入库
```

---

## 使用流程

### 1. 添加新知识

```
将文档放入 knowledge/inbox/
说"有新知识入库"
→ 自动完成：读取→分类→移动→重建索引
```

### 2. 检索知识

```
通过 query_knowledge_base() 接口检索
返回 documents / summary / sources
```

### 3. 更新索引

```bash
python indexer.py rebuild      # 重建全部索引
python indexer.py add <file> <category>   # 添加单个文件
python indexer.py remove <file> <category>  # 删除文件
python indexer.py list        # 列出已索引文档
```

---

## 输出格式

```json
{
  "documents": [
    {"content": "文档片段...", "category": "技术文档", "score": 0.46}
  ],
  "summary": "拼接好的上下文摘要",
  "sources": ["技术文档/大模型算法工程师.pdf"]
}
```

---

## 安装依赖

```bash
conda activate openclaw
pip install chromadb requests pdfplumber python-docx
```

---

## Agent 接入

在 Agent 系统提示词中定义触发规则：

> 当用户询问公司内部制度、业务流程、技术文档等需要精确信息时，调用 `query_knowledge_base` 获取知识库内容。

```
决策：【需要知识库】
检索结果：{...}
最终回答：...
```

---

> Made with ❤️ by 毛线（OpenClaw AI Assistant）