# 投资数据自动总结系统｜Production 系统需求文档（工程版）

> 本文档为 **纯系统 / 工程实现视角** 的需求说明，仅关注数据流、任务调度、LLM 调用与结果落库。
> 
> **不包含任何用户定位、产品形态或业务价值判断**。所有业务语义与输出含义，均由上游《AI 输出规范 / Schema》定义。

---

## 1. 系统目标（System Objectives）

### 1.1 核心目标

构建一个**稳定、可观测、可回溯、可扩展**的自动化系统，用于：

- 每日从 PostgreSQL 拉取 **T-1 投资相关原始数据**
    
- 对数据进行清洗、聚合、裁剪
    
- 调用大模型（LLM）生成 **结构化 JSON 输出**
    
- 将结果以 **幂等方式** 写入存储系统
    

### 1.2 系统边界（Out of Scope）

本系统 **不负责**：

- 定义输出内容“是否重要 / 是否对用户有价值”
    
- 决定字段含义、展示方式、文案风格
    
- 用户侧交互、前端页面、推送逻辑
    

> 系统唯一职责：**稳定地产生符合 Schema 的结构化结果**。

---

## 2. 总体技术方案

### 2.1 技术栈

- **语言**：Python 3.10+
    
- **调度**：Apache Airflow 2.x
    
- **数据源 / 存储**：PostgreSQL
    
- **数据处理**：pandas
    
- **LLM 适配层**：LiteLLM
    
- **重试与容错**：tenacity
    

---

## 3. 系统架构

### 3.1 架构概览

```
PostgreSQL (source)
        ↓
Airflow DAG (daily)
  ├─ extract_task     # SQL 拉取 T-1 数据
  ├─ transform_task   # 清洗 / 合并 / 裁剪
  ├─ llm_task         # LLM 生成结构化结果
  ├─ validate_task    # Schema 校验
  └─ load_task        # 幂等写入
        ↓
PostgreSQL / File Storage
```

### 3.2 调度策略

- 调度周期：每日一次（Cron 表达式配置）
    
- 数据窗口：前一自然日（T-1，按 UTC / 业务时区统一）
    
- 支持：
    
    - 自动重试
        
    - 手动重跑任意 execution_date
        
    - Backfill 历史日期
        

---

## 4. 功能模块需求

### 4.1 数据抽取（Extract）

**输入源**：PostgreSQL

**实现要求**：

- 使用 SQLAlchemy + psycopg2
    
- 所有 SQL 语句可配置（文件 / Airflow Variable）
    
- 严格按时间字段过滤 T-1 数据
    

**最小字段要求**：

- id（或唯一键）
    
- title
    
- content
    
- timestamp（created_at / published_at 等）
    

---

### 4.2 数据处理（Transform）

**实现要求**：

- 使用 pandas DataFrame
    
- 清理空值、异常值
    
- 文本字段统一 normalize（空格 / 换行 / 编码）
    
- 控制输入 LLM 的总文本长度（token 预估）
    

**推荐策略**：

- 去重（基于 hash / title 相似度）
    
- 分组聚合（按来源 / 主题）
    
- 超长数据分批（Map-Reduce 风格）
    

---

### 4.3 LLM 调用（Generate）

### 4.3.1 调用方式

- 使用 **LiteLLM** 作为唯一 LLM 调用入口
    
- Airflow / 业务代码 **不得直接依赖任何模型厂商 SDK**
    

### 4.3.2 支持模型

- OpenAI / Azure OpenAI
    
- Anthropic Claude
    
- Google Gemini
    
- 其他 OpenAI-compatible 模型
    

### 4.3.3 调用要求

- 明确 timeout（秒级）
    
- 支持失败自动重试
    
- 支持 fallback 至备用模型
    
- 记录：
    
    - model_name
        
    - token_usage
        
    - latency
        

### 4.3.4 输出约束（强制）

- LLM **必须输出 JSON**
    
- JSON **必须符合上游定义的 Schema**
    
- 不允许自由文本直接进入下游
    

---

### 4.4 结果校验（Validate）

**校验要求**：

- JSON 可解析
    
- 必填字段存在
    
- 字段类型正确
    
- 枚举值合法（如有）
    

**失败处理**：

- 校验失败 → Task Fail
    
- 触发重试或人工重跑
    

---

### 4.5 结果存储（Load）

**支持方式**：

- PostgreSQL（推荐）
    
- 文件系统（JSON / Markdown）
    

**数据库写入要求**：

- 主键：date
    
- Upsert 语义（ON CONFLICT DO UPDATE）
    
- 同一 date 多次运行结果可覆盖
    

---

## 5. 非功能性需求

### 5.1 稳定性

- Airflow Task retry ≥ 3
    
- LLM 调用超时保护
    
- 模型 fallback 机制
    

### 5.2 可观测性

- Airflow UI 可查看 DAG / Task 状态
    
- 关键步骤日志：
    
    - 数据量
        
    - Token 使用
        
    - 模型名称
        

> Prompt / Response 日志需脱敏

### 5.3 幂等性

- 任意 execution_date 可重复运行
    
- 不产生重复数据
    

### 5.4 成本控制

- 输入文本长度限制
    
- Token 使用统计
    
- 模型可配置切换
    

### 5.5 安全

- API Key / DB 凭证仅使用环境变量或 Airflow Variables
    
- 不得硬编码
    

---

## 6. 配置与部署

### 6.1 部署方式

- 单机 / Docker / 云 VM
    
- Airflow 2.x
    

### 6.2 配置管理

- 数据库连接
    
- 模型配置
    
- SQL 模板
    
- 均通过环境变量或 Airflow Variable 管理
    

---

## 7. 交付物

1. Airflow DAG（可运行）
    
2. Schema 校验代码
    
3. 数据库表结构说明
    
4. 部署与运行说明
    

---

## 8. 验收标准（Engineering Acceptance）

- DAG 可连续稳定运行 ≥30 天
    
- 任意日期可回溯重跑
    
- 所有输出均为合法 JSON
    
- 系统异常可通过日志快速定位
