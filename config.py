"""
知识库配置

使用方式：
1. 设置环境变量（推荐）
   export EMBEDDING_API_URL="你的API地址"
   export EMBEDDING_API_KEY="你的API密钥"
   export EMBEDDING_MODEL="你的模型名"

2. 或创建 .env 文件（从 .env.example 复制）
"""

import os

# ChromaDB 配置
CHROMA_DB_PATH = os.path.join(os.path.dirname(__file__), "chroma")

# 检索配置
DEFAULT_TOP_K = 5
SIMILARITY_THRESHOLD = 0.3  # 低于此分数的结果过滤掉

# 知识库文档目录
KNOWLEDGE_DIR = os.path.join(os.path.dirname(__file__), "knowledge")

# 支持的文件格式
SUPPORTED_EXTENSIONS = [".md", ".txt", ".json", ".pdf", ".docx"]

# ============ Embedding 配置（从环境变量读取）============

EMBEDDING_API_URL = os.environ.get(
    "EMBEDDING_API_URL",
    "https://ark.cn-beijing.volces.com/api/coding/v3/embeddings"
)

EMBEDDING_API_KEY = os.environ.get(
    "EMBEDDING_API_KEY",
    ""  # 请设置环境变量，或创建 .env 文件填入你的 API Key
)

EMBEDDING_MODEL = os.environ.get(
    "EMBEDDING_MODEL",
    "doubao-embedding-vision"
)

EMBEDDING_DIM = 2048  # doubao-embedding-vision 模型维度