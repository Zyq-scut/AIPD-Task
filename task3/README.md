# AIGC 后端工程师面试题

## 题目：Python → Go —— 实现轻量级文档召回与重排序管线

**预估完成时间：** 1～1.5 小时
**参考文件：** `pipeline.py`

---

## 背景

在 AIGC 应用中，RAG（Retrieval-Augmented Generation）是核心技术之一。其中，**文档召回 → 重排序管线**是关键组件：用户的问题经过向量化（Embedding）后，在知识库中检索相关文档，再经过重排序（Rerank）提升精度，最终将最相关的文档提供给大模型生成回答。

本仓库的 `pipeline.py` 给出了一段 Python 实现，请你用 **Go 语言**完整复现其功能并做改进。

---

## 基础要求（必须完成）

### 1. 数据结构

- 实现 `PipelineData`，要求**线程安全**（Python 版本不是线程安全的，Go 版本必须修复这一问题）
- 实现 `Document` 结构体，字段与 Python 版本保持一致

### 2. 接口与处理器

- 定义 `Processor` 接口，包含以下方法：
  - `Name() string`
  - `CanTrigger(data *PipelineData) bool`
  - `Process(ctx context.Context, data *PipelineData) error`
  - `Fallback(ctx context.Context, data *PipelineData) error`
- 分别实现 `EmbeddingProcessor`、`RecallProcessor`、`RerankProcessor`
- 模拟外部 API 时，用 `time.Sleep` 模拟延迟，返回值可随机生成或 hardcode

### 3. 管线执行

- 实现 `Pipeline` 结构体及其 `Run` 方法
- 正确使用 `context.Context` 传递上下文（Python 版本缺失，Go 版本需要补充）
- 合理处理错误，**不要用 panic 代替错误返回**

### 4. main 函数

- 组装管线并运行
- 打印与 Python 版本等价的输出结果

---

## 进阶要求（加分项）

### 5. 并发多路召回

`RecallProcessor` 需要同时查询多个索引（如 `"faq"`、`"guide"`、`"forum"`），请用 goroutine 实现**并发查询**：

- 各索引并发发起请求，不要串行等待
- 任意一个索引查询失败或超时，**不影响其他索引的结果**（容错）
- 合并所有结果后按 `RecallScore` 降序，取全局 top_k

---

## 评分标准

| 维度 | 考察点 |
|------|--------|
| **正确性** | Go 实现与 Python 语义等价，边界情况处理正确 |
| **并发安全** | PipelineData 的读写锁是否正确 |
| **接口设计** | Processor 接口是否简洁合理；有无不必要的过度设计 |
| **错误处理** | 是否规范使用 `error` 返回；fallback 逻辑是否正确 |
| **代码规范** | 命名、注释、包结构是否符合 Go 惯例 |
| **进阶题** | 并发召回是否正确实现 |

---

## 提交要求

- 提供可运行的 Go 代码，能通过 `go run .` 执行
- 关键设计决策附简要注释说明
- 若对题目有任何假设，请在代码注释或 README 中注明
