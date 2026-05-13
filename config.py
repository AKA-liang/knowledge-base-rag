"""
知识库配置
"""

# Embedding 配置
EMBEDDING_API_URL = "https://ark.cn-beijing.volces.com/api/coding/v3/embeddings"
EMBEDDING_API_KEY = "ark-b4aa36fd-fbcf-463c-b1a8-8bfc622915bc-a798b"
EMBEDDING_MODEL = "doubao-embedding-vision"
EMBEDDING_DIM = 2048

# Milvus Lite 配置（本地向量数据库）
MILVUS_DB_PATH = "./milvus knowledge.db"
MILVUS_COLLECTION = "knowledge_base"

# 检索配置
DEFAULT_TOP_K = 5
SIMILARITY_THRESHOLD = 0.3  # 低于此分数的结果过滤掉

# 知识库文档目录
KNOWLEDGE_DIR = "./knowledge"

# 支持的文件格式
SUPPORTED_EXTENSIONS = [".md", ".txt", ".json", ".pdf"]
