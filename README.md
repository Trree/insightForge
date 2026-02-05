# InsightForge - 投资数据日报系统

极简实现的投资数据自动化总结系统，使用成熟库构建。

## 架构

- **Extract**: 从informer_db的message表提取每日消息数据
- **Transform**: 构建LLM提示词
- **LLM**: 使用LiteLLM调用大模型生成总结
- **Validate**: 验证输出格式
- **Load**: 存储到daily_summaries表
- **Orchestration**: Airflow调度

## 技术栈

- **Apache Airflow 3.1.7**: 工作流调度和监控
- **LiteLLM 1.55.11**: 统一的LLM接口
- **SQLAlchemy 2.0.36**: 数据库ORM
- **Pandas 2.2.3**: 数据处理
- **PostgreSQL**: 数据存储

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

依赖包括：
- `apache-airflow==3.1.7` - 工作流编排引擎
- `litellm==1.55.11` - LLM统一接口
- `sqlalchemy==2.0.36` - 数据库操作
- `pandas==2.2.3` - 数据处理
- `psycopg2-binary==2.9.10` - PostgreSQL驱动
- `tenacity==9.0.0` - 重试机制
- `pydantic>=2.11.0` - 数据验证
- `tiktoken==0.8.0` - Token计数
- `python-dotenv==1.0.1` - 环境变量管理

### 2. 配置环境变量

复制 `.env.example` 文件为 `.env` 并配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件，配置以下变量：

```bash
# 数据库配置
DB_HOST=localhost
DB_PORT=5432
DB_NAME=informer_db
DB_USER=postgres
DB_PASSWORD=your_password

# LLM API配置
DEEPSEEK_API_KEY=your_api_key

# Airflow配置
AIRFLOW_HOME=/root/workspace/insightForge
AIRFLOW__CORE__DAGS_FOLDER=/root/workspace/insightForge/dags
AIRFLOW__CORE__LOAD_EXAMPLES=False
AIRFLOW__CORE__EXECUTOR=LocalExecutor
AIRFLOW__DATABASE__SQL_ALCHEMY_CONN=sqlite:////root/workspace/insightForge/airflow.db
AIRFLOW__WEBSERVER__SECRET_KEY=your_secret_key_here_change_in_production
```

加载环境变量：

```bash
source .env
# 或者
export $(cat .env | xargs)
```

### 3. 初始化数据库

在informer_db数据库中创建结果表：

```bash
psql -U postgres -d informer_db -f schema.sql
```

### 3. 初始化数据库

在informer_db数据库中创建结果表：

```bash
psql -U postgres -d informer_db -f schema.sql
```

### 4. 部署Airflow 3.1.7

Airflow 3.1.7推荐使用 `standalone` 命令快速启动（开发环境）：

```bash
# 确保环境变量已加载
source .env

# 使用standalone模式启动（自动初始化数据库、创建用户、启动服务）
airflow standalone
```

`airflow standalone` 会自动完成：
- 初始化元数据库
- 创建管理员用户（用户名和密码会显示在终端）
- 启动webserver和scheduler

**生产环境部署**（分离组件）：

```bash
# 1. 初始化数据库
airflow db init

# 2. 启动webserver
airflow webserver -p 8080 -D

# 3. 启动scheduler
airflow scheduler -D
```

**注意**: Airflow 3.1.7不再使用 `airflow users create` 命令。使用standalone模式会自动创建管理员用户，或者通过Web UI的SimpleAuthManager进行认证（配置在airflow.cfg中）。

### 5. 访问Airflow UI

打开浏览器访问 `http://localhost:8080`：
- 如果使用standalone模式，使用终端显示的用户名和密码登录
- 如果使用SimpleAuthManager，使用配置的用户名密码（默认: admin/admin）

登录后，启用 `investment_daily_summary` DAG。

## Airflow配置说明

项目使用 `airflow.cfg` 进行配置，关键配置项：

### 核心配置 [core]
- `dags_folder`: DAG文件目录 (`/root/workspace/insightForge/dags`)
- `executor`: 执行器类型 (`LocalExecutor`)
- `parallelism`: 最大并发任务数 (32)
- `max_active_tasks_per_dag`: 每个DAG最大活跃任务数 (16)
- `max_active_runs_per_dag`: 每个DAG最大活跃运行数 (16)
- `dags_are_paused_at_creation`: 新DAG默认暂停 (True)
- `load_examples`: 是否加载示例DAG (True，生产环境建议设为False)
- `default_timezone`: 默认时区 (UTC)

### 认证管理 [core]
- `auth_manager`: 使用SimpleAuthManager进行简单认证
- `simple_auth_manager_users`: 用户角色配置 (`admin:admin`)
- `simple_auth_manager_all_admins`: 是否允许所有人为管理员 (False)

### 数据库配置 [database]
- 使用SQLite作为元数据库 (`airflow.db`)
- 生产环境建议使用PostgreSQL或MySQL

### 调度器配置 [scheduler]
- DAG文件扫描间隔和任务调度参数
- 详见 `airflow.cfg` 文件

### Web服务器配置 [webserver]
- 默认端口: 8080
- 认证后端: SimpleAuthManager

更多配置详情请参考 `airflow.cfg` 文件或 [Apache Airflow 3.1.7 官方文档](https://airflow.apache.org/docs/apache-airflow/3.1.7/)。

## 项目结构

```
insightForge/
├── requirements.txt       # 依赖
├── schema.sql            # 数据库schema
├── src/
│   ├── config.py         # 配置管理
│   ├── extract.py        # 数据提取
│   ├── transform.py      # 数据转换
│   ├── llm.py           # LLM调用
│   ├── validate.py      # 数据验证
│   └── load.py          # 数据加载
└── dags/
    └── investment_summary_dag.py  # Airflow DAG
```

## 核心特性

- **极简代码**: 每个模块不超过50行
- **成熟库**: LiteLLM、Airflow、SQLAlchemy、Pandas
- **容错机制**: Tenacity重试、Airflow调度重试
- **灵活配置**: 环境变量配置，支持多种LLM
- **结构化输出**: JSON格式，易于扩展

## 输出格式

```json
{
  "market_overview": "市场整体情况概述",
  "key_events": ["重要事件1", "重要事件2"],
  "sector_analysis": {
    "行业名称": "该行业的分析"
  },
  "investment_opportunities": ["机会1", "机会2"],
  "risks": ["风险1", "风险2"]
}
```

## 监控

- Airflow UI查看任务状态
- 数据库 `daily_summaries` 表查看历史记录
- Token使用量记录在 `token_usage` 字段

## 扩展

- 修改 `src/transform.py` 调整提示词
- 修改 `src/validate.py` 调整输出格式
- 修改 DAG `schedule_interval` 调整执行频率
