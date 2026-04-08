"""
RAG 检索处理管线 - Python 参考实现

说明：
  - mock_embedding_api / mock_vector_search / mock_rerank_api
    均为伪代码实现，仅用于展示接口契约与数据流转，
    实际系统中应替换为真实的服务调用。
  - 当前实现刻意保留了若干 Python 惯用写法，
    转译为 Go 时需要结合 Go 的语言特性做相应改进。
"""

import time
import random
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Any, Optional


# ─── 数据容器 ──────────────────────────────────────────────────────────────────

class PipelineData:
    """
    管线中传递的核心数据容器。
    注意：当前实现是非线程安全的，直接用 dict 存储。
    """

    def __init__(self):
        self._store: dict[str, Any] = {}

    def set(self, key: str, value: Any):
        self._store[key] = value

    def get(self, key: str, default: Any = None) -> Any:
        return self._store.get(key, default)

    def get_str(self, key: str, default: str = "") -> str:
        v = self._store.get(key, default)
        return v if isinstance(v, str) else default

    def get_float_list(self, key: str, default: list[float] = None) -> list[float]:
        v = self._store.get(key, default)
        return v if isinstance(v, list) else (default or [])

    def get_docs(self, key: str, default: list = None) -> list:
        v = self._store.get(key, default)
        return v if isinstance(v, list) else (default or [])


# ─── 文档类型 ──────────────────────────────────────────────────────────────────

@dataclass
class Document:
    id: str
    content: str
    recall_score: float = 0.0
    rerank_score: float = 0.0


# ─── 模拟外部服务（伪代码，仅展示接口契约） ────────────────────────────────────

def mock_embedding_api(text: str) -> list[float]:
    """
    [伪代码] 调用 Embedding 服务，将文本转换为稠密向量。

    实际实现：向 embedding 服务发送 HTTP 请求，返回 float 列表。
    """
    time.sleep(0.01)  # 模拟网络延迟
    random.seed(hash(text) % (2 ** 32))
    return [round(random.random(), 4) for _ in range(8)]


def mock_vector_search(index: str, vector: list[float], top_k: int) -> list[Document]:
    """
    [伪代码] 在指定索引上做向量相似度检索，返回 top_k 个候选文档。

    实际实现：向 ElasticSearch / Milvus 等发送向量检索请求。
    """
    time.sleep(0.02)  # 模拟检索延迟
    return [
        Document(
            id=f"{index}_doc_{i}",
            content=f"[{index}] 相关内容片段 {i}",
            recall_score=round(1.0 - i * 0.1, 4),
        )
        for i in range(top_k)
    ]


def mock_rerank_api(query: str, docs: list[Document]) -> list[Document]:
    """
    [伪代码] 调用 Rerank 服务，对候选文档按与 query 的相关性重新打分。

    实际实现：向 rerank 服务发送 (query, docs) 请求，获取新的相关性分数。
    """
    time.sleep(0.02)  # 模拟重排延迟
    random.seed(hash(query) % (2 ** 32))
    reranked = []
    for doc in docs:
        reranked.append(Document(
            id=doc.id,
            content=doc.content,
            recall_score=doc.recall_score,
            rerank_score=round(random.uniform(0.3, 1.0), 4),
        ))
    reranked.sort(key=lambda d: d.rerank_score, reverse=True)
    return reranked


# ─── 处理器抽象基类 ────────────────────────────────────────────────────────────

class Processor(ABC):

    @abstractmethod
    def name(self) -> str:
        pass

    @abstractmethod
    def can_trigger(self, data: PipelineData) -> bool:
        """返回 True 时该处理器才会执行"""
        pass

    @abstractmethod
    def process(self, data: PipelineData) -> PipelineData:
        """核心处理逻辑，修改并返回 data"""
        pass

    def fallback(self, data: PipelineData) -> PipelineData:
        """process 抛出异常时的降级逻辑，默认直接透传"""
        return data


# ─── 具体处理器 ────────────────────────────────────────────────────────────────

class EmbeddingProcessor(Processor):
    """将查询文本向量化，结果写入 query_vector"""

    def name(self) -> str:
        return "EmbeddingProcessor"

    def can_trigger(self, data: PipelineData) -> bool:
        return bool(data.get_str("query"))

    def process(self, data: PipelineData) -> PipelineData:
        query = data.get_str("query")
        vector = mock_embedding_api(query)
        data.set("query_vector", vector)
        return data

    def fallback(self, data: PipelineData) -> PipelineData:
        print(f"[{self.name()}] fallback: using zero vector")
        data.set("query_vector", [0.0] * 8)
        return data


class RecallProcessor(Processor):
    """
    向量召回：并发查询多个索引，合并后取全局 top_k。

    indices 示例：["faq", "guide", "forum"]
    """

    def __init__(self, indices: list[str], top_k: int = 5):
        self.indices = indices
        self.top_k = top_k

    def name(self) -> str:
        return "RecallProcessor"

    def can_trigger(self, data: PipelineData) -> bool:
        return len(data.get_float_list("query_vector")) > 0

    def process(self, data: PipelineData) -> PipelineData:
        vector = data.get_float_list("query_vector")

        # [伪代码] 实际应并发查询各索引；此处顺序模拟
        all_docs: list[Document] = []
        for index in self.indices:
            docs = mock_vector_search(index, vector, self.top_k)
            all_docs.extend(docs)

        # 合并后按 recall_score 降序，取全局 top_k
        all_docs.sort(key=lambda d: d.recall_score, reverse=True)
        data.set("documents", all_docs[:self.top_k])
        return data

    def fallback(self, data: PipelineData) -> PipelineData:
        print(f"[{self.name()}] fallback: empty documents")
        data.set("documents", [])
        return data


class RerankProcessor(Processor):
    """重排序：对召回结果重新打分，过滤低于阈值的文档"""

    def __init__(self, score_threshold: float = 0.5):
        self.score_threshold = score_threshold

    def name(self) -> str:
        return "RerankProcessor"

    def can_trigger(self, data: PipelineData) -> bool:
        return len(data.get_docs("documents")) > 0

    def process(self, data: PipelineData) -> PipelineData:
        query = data.get_str("query")
        docs = data.get_docs("documents")
        reranked = mock_rerank_api(query, docs)
        filtered = [d for d in reranked if d.rerank_score >= self.score_threshold]
        data.set("documents", filtered)
        return data


# ─── 管线执行器 ────────────────────────────────────────────────────────────────

class Pipeline:

    def __init__(self, processors: list[Processor]):
        self.processors = processors

    def run(self, data: PipelineData) -> tuple[PipelineData, Optional[Exception]]:
        for processor in self.processors:
            if not processor.can_trigger(data):
                print(f"[Pipeline] skip {processor.name()}: trigger condition not met")
                continue
            try:
                data = processor.process(data)
                print(f"[Pipeline] {processor.name()} done")
            except Exception as e:
                print(f"[Pipeline] {processor.name()} error: {e}, falling back")
                data = processor.fallback(data)
        return data, None


# ─── 入口 ──────────────────────────────────────────────────────────────────────

def main():
    pipeline = Pipeline(processors=[
        EmbeddingProcessor(),
        RecallProcessor(indices=["faq", "guide", "forum"], top_k=5),
        RerankProcessor(score_threshold=0.5),
    ])

    data = PipelineData()
    data.set("query", "如何提升赵云的团战能力？")
    data.set("request_id", "req-001")

    start = time.time()
    result, err = pipeline.run(data)
    elapsed = time.time() - start

    if err:
        print(f"Pipeline error: {err}")
        return

    docs = result.get_docs("documents")
    print(f"\n共召回 {len(docs)} 篇文档（耗时 {elapsed:.3f}s）：")
    for doc in docs:
        print(
            f"  [{doc.id}] "
            f"recall={doc.recall_score:.4f}  rerank={doc.rerank_score:.4f} | "
            f"{doc.content}"
        )


if __name__ == "__main__":
    main()
