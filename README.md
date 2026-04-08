# 面试编程题总览

> **说明：所有题目均允许使用 AI 辅助编程工具（如 ChatGPT、Claude、Copilot 等）、搜索引擎及官方文档。**

---

## 题目一览

| 模块 | 题目                | 语言 | 预估时长      |
|------|-------------------|------|-----------|
| [Task 1](./task1/README.md) | 撒点函数              | Python | 30 min    |
| [Task 2](./task2/README.md) | SFT 数据清洗 Pipeline | Python | 1 h       |
| [Task 3](./task3/README.md) | Python → Go 转换    | Go | 1～1.5 h   |
| **合计** |                   | | **约 3 h** |

---

## ⚠️ 环境准备（请在面试前完成）

> 以下环境配置**不占用答题时间**，请在收到本文档后提前安装好。

### Task 1

```bash
pip install numpy shapely matplotlib
```

### Task 2

```bash
pip install label-studio label-studio-sdk mlflow pyyaml

# 另开终端启动 Label Studio，首次启动需注册账号并记录 API Key
label-studio start --port 8080
```

> **注意**：Label Studio 首次启动需在浏览器中注册账号，注册后在 `Account & Settings → Access Token` 页面获取 API Key，请提前记录备用。

### Task 3

```bash
# 确认 Go 版本 >= 1.21，无需安装任何外部依赖
go version
```

---

## 📋 答题规范

### 目录结构

每道题在对应的 `taskN/` 目录下作答，最终提交的目录结构示例如下：

```
interview_question/
├── task1/
│   ├── solution.py        # 核心实现
│   └── README.md          # 运行说明（可选）
├── task2/
│   ├── clean.py           # 清洗 Pipeline 主程序
│   ├── config.yaml        # 清洗配置
│   ├── raw_data.jsonl     # 测试数据
│   └── README.md          # 运行说明
└── task3/
    ├── main.go
    ├── pipeline.go        # 或按自己习惯拆分文件
    ├── go.mod
    └── README.md          # 运行说明
```

> 文件名不做强制要求，但结构需清晰，面试官能直接找到入口文件。

### 每道题须提供 README.md，包含

1. **环境依赖**：除题目中已列出的依赖外，若引入了额外库，请在此说明
2. **运行方式**：一条命令能跑起来的完整示例
3. **假设与说明**（可选）：对题目有歧义的地方做出说明，或记录关键设计决策

### 提交方式

- 将整个 `interview_question/` 目录打包为 `姓名_面试题.zip` 发送至面试官邮箱

### 其他

- 各题独立评分，**完成部分也可提交**，不必等全部做完
- 代码中可保留注释说明思路，尤其是有取舍的地方

---
