# SFT 数据清洗与开源工具集成 — 编程实践

## 基本信息

| 项目 | 说明 |
|------|------|
| **预估时长** | 1 小时 |
| **语言** | Python 3.9+ |
| **允许使用** | AI 辅助编程工具、搜索引擎、任何开源项目官方文档 |
| **硬件** | 普通笔记本即可，无需 GPU |
| **交付物** | 可运行的代码仓库 + `README.md`（包含：技术选型理由（可选）、环境安装步骤、完整运行流程说明） |

---

## 题目背景

你的团队在做大模型 SFT（Supervised Fine-Tuning）训练，日常工作流程是：

> **原始对话数据 → 按规则清洗过滤 → 导入标注平台供人工质检 → 记录每次清洗的配置和结果以便回溯对比**

请构建一个 Python 程序打通这条链路。题目分为三个递进阶段，请按顺序完成。

---

## 测试数据

以下为 `raw_data.jsonl`，你也可以在此基础上自行补充更多边界用例：

```jsonl
{"id": "001", "source": "shareGPT", "conversations": [{"role": "human", "content": "请解释量子计算"}, {"role": "assistant", "content": "量子计算是一种利用量子力学原理进行信息处理的计算方式，它利用量子比特可以同时处于多种状态的特性来实现并行计算。"}], "language": "zh", "created_at": "2024-06-01T10:00:00Z"}
{"id": "002", "source": "alpaca_zh", "conversations": [{"role": "human", "content": ""}, {"role": "assistant", "content": "好的"}], "language": "zh", "created_at": "2024-06-02T08:30:00Z"}
{"id": "003", "source": "shareGPT", "conversations": [], "language": "zh", "created_at": "2024-06-03T14:20:00Z"}
{"id": "004", "source": "shareGPT", "conversations": [{"role": "human", "content": "Tell me a joke"}, {"role": "assistant", "content": "Why did the chicken cross the road?"}], "language": "en", "created_at": "2024-06-04T09:00:00Z"}
{"id": "005", "source": "shareGPT", "conversations": [{"role": "human", "content": "帮我代写一篇论文"}, {"role": "assistant", "content": "当然，我可以帮你代写论文，保证原创。"}], "language": "zh", "created_at": "2024-06-05T11:00:00Z"}
{"id": "006", "source": "alpaca_zh", "conversations": [{"role": "human", "content": "1+1等于几"}, {"role": "assistant", "content": "2"}], "language": "zh", "created_at": "2024-06-06T16:00:00Z"}
{"id": "007", "source": "shareGPT", "conversations": [{"role": "human", "content": "什么是机器学习"}, {"role": "assistant", "content": "机器学习是人工智能的一个分支，它让计算机系统能够从数据中学习和改进，而不需要被明确编程。主要包括监督学习、无监督学习和强化学习三大类。"}], "language": "zh", "created_at": "2024-06-07T13:00:00Z"}
{"id": "008", "source": "shareGPT", "conversations": [{"role": "human", "content": "请解释量子计算"}, {"role": "assistant", "content": "量子计算是一种利用量子力学原理进行信息处理的计算方式，它利用量子比特可以同时处于多种状态的特性来实现并行计算。"}], "language": "zh", "created_at": "2024-06-08T10:00:00Z"}
{"id": "009", "source": "alpaca_zh", "conversations": [{"role": "human", "content": "如何学习Python"}, {"role": "assistant", "content": "学习Python建议从基础语法开始，然后通过实际项目练习。推荐先学变量、条件、循环等基础概念，再学习函数和面向对象编程。"}], "language": "zh", "created_at": "2024-06-09T15:30:00Z"}
{"id": "010", "source": "shareGPT", "conversations": [{"role": "human", "content": "写一首诗"}, {"role": "assistant", "content": "春风拂面花自开，细雨润物无声来。山间小径通幽处，一缕清香入梦怀。"}], "language": "zh", "created_at": "2024-06-10T20:00:00Z"}
```

---

## 阶段一：数据清洗 Pipeline

构建一个配置驱动的数据清洗引擎。清洗规则通过以下 `config.yaml` 定义：

```yaml
pipeline_name: "sft_clean_v1"
rules:
  - name: "empty_filter"
    enabled: true
    # 移除 conversations 为空列表，或任何一轮 content 为空字符串的记录

  - name: "dedup"
    enabled: true
    # 基于 conversations 内容的哈希值精确去重

  - name: "language_filter"
    enabled: true
    params:
      languages: ["zh"]
    # 仅保留指定语言的数据

  - name: "sensitive_word_filter"
    enabled: true
    params:
      word_list: ["代写", "替考", "造假"]
    # 过滤 assistant 回复中包含敏感词的记录

  - name: "length_filter"
    enabled: true
    params:
      min_length: 5
      max_length: 2000
    # 过滤 assistant 回复总字数不在区间内的记录
```

### 要求

1. 按配置中 `rules` 的顺序依次执行，`enabled: false` 的规则自动跳过
2. 记录每一步的输入量、过滤量、输出量
3. **新增一条规则时，只需新增规则实现 + 配置项，不需要修改引擎主流程代码**
4. 输出清洗后的 `cleaned_data.jsonl` 和 `report.json`

### 输出格式

`report.json` 示例：

```json
{
  "pipeline_name": "sft_clean_v1",
  "total_input": 10,
  "steps": [
    {"rule": "empty_filter", "input": 10, "filtered": 2, "output": 8},
    {"rule": "dedup", "input": 8, "filtered": 1, "output": 7}
  ],
  "total_output": 5,
  "retention_rate": "50.0%"
}
```

---

## 阶段二：集成 Label Studio

将清洗后的数据自动导入 **Label Studio** 标注平台，使标注团队能够对数据进行质量审核。

> 请阅读 Label Studio 的 SDK 或 REST API 文档完成本阶段。

### 需实现功能

1. **创建标注项目**：通过代码自动创建一个 Label Studio 项目，配置标注界面使标注员能够——看到 human 提问和 assistant 回复；对回复质量做 1-5 星评分；勾选问题类型（事实错误 / 逻辑不通 / 不安全内容，多选）
2. **导入任务**：将 `cleaned_data.jsonl` 转换为 Label Studio 任务格式，批量导入到上述项目
3. **查询进度**：查询该项目的标注进度（总任务数、已完成数、完成率）

### 要求

- Label Studio 的连接信息（URL、API Key）通过环境变量或配置文件读取，**不能硬编码**
- Label Studio 不可用时给出明确错误提示，程序不崩溃
- 提供可直接运行的演示，展示从"阶段一清洗完成"到"数据出现在 Label Studio 中"的完整流程

---

## 阶段三：集成 MLflow

将 **MLflow Tracking** 嵌入阶段一的清洗 Pipeline，使每次清洗自动记录为一次"实验"，支持历史回溯和多次运行对比。

> 请阅读 MLflow Tracking 文档完成本阶段。

### 需实现功能

1. **自动记录**：每次执行清洗 Pipeline 时，自动在 MLflow 中记录——**Parameters**：pipeline_name、各规则的 enabled 状态与参数；**Metrics**：原始数据量、最终保留量、保留率、清洗后 assistant 平均回复长度；**Artifacts**：上传配置文件和报告文件
2. **对比实验**：提供一个脚本或函数，查询指定实验名下的所有运行记录，按保留率排序，以表格形式输出对比结果
3. **端到端演示**：用 2 组不同的清洗配置（如一组开启全部规则、一组关闭敏感词过滤）分别执行清洗，然后调用对比功能展示差异。运行 `mlflow ui` 后能在浏览器中查看记录

### 关键要求

**MLflow 记录必须随 Pipeline 执行自动触发，不需要用户手动调用额外脚本。**

---

祝你顺利 🎯
