# 旅游数据可视化分析系统技术设计

Feature Name: tourism-data-analysis
Updated: 2026-02-13

## 1. 描述

本系统是一个基于 Hadoop 集群的实时旅游数据可视化分析平台，采用分层架构设计。系统通过爬虫模块采集互联网旅游数据，使用 Hadoop 分布式存储和计算能力进行数据处理，将处理后的结果存储到关系型数据库，通过 Web 前端进行可视化展示，并集成机器学习模型为用户提供智能化的旅游建议。

系统主要用于个人学习目的，涵盖大数据处理、分布式计算、数据仓库、机器学习和可视化等多个技术领域。

## 2. 系统架构

### 2.1 整体架构

```mermaid
graph TB
    subgraph "数据采集层"
        A[数据爬虫] --> B[HDFS 原始数据层]
    end

    subgraph "数据存储与处理层"
        B --> C[Hadoop 集群]
        C --> D[Spark/MapReduce 处理]
        D --> E[ETL 作业]
    end

    subgraph "数据仓库层"
        E --> F[(MySQL/PostgreSQL)]
        F --> G[(Redis 缓存)]
    end

    subgraph "机器学习层"
        E --> H[机器学习引擎]
        H --> F
    end

    subgraph "应用层"
        I[任务调度器]
        J[Web API 服务]
        I --> D
        J --> F
        J --> G
    end

    subgraph "展示层"
        K[Vue.js/React 前端]
        L[可视化组件]
        K --> J
        L --> J
    end

    subgraph "监控层"
        M[监控系统]
        M --> A
        M --> C
        M --> F
        M --> I
    end
```

### 2.2 数据流

```mermaid
sequenceDiagram
    participant S as 定时调度器
    participant C as 数据爬虫
    participant H as Hadoop 集群
    participant P as Spark 处理
    participant D as 数据库
    participant M as ML 引擎
    participant W as Web 前端

    S->>C: 触发数据采集
    C->>C: 从网站采集数据
    C->>H: 写入 HDFS
    H->>P: 提交处理作业
    P->>P: 数据清洗与计算
    P->>D: 存储处理结果
    P->>M: 触发 ML 分析
    M->>M: 训练/推理模型
    M->>D: 存储建议结果
    W->>D: 查询数据
    D->>W: 返回数据
    W->>W: 渲染可视化
```

## 3. 组件与接口

### 3.1 数据爬虫模块

**功能**: 从指定的旅游网站自动采集数据

**技术选型**:
- Python + Scrapy 框架
- 支持多线程/异步爬取
- 遵守 robots.txt 协议
- 实现请求限流和重试机制

**接口定义**:
```python
class TourismScraper:
    def start_crawl(self) -> bool:
        """启动爬虫任务"""

    def crawl_hotels(self, location: str, date_range: DateRange) -> List[HotelData]:
        """采集酒店数据"""

    def crawl_attractions(self, location: str) -> List[AttractionData]:
        """采集景点数据"""

    def save_to_hdfs(self, data: List[Any], path: str) -> bool:
        """保存数据到 HDFS"""
```

**输入**:
- 目标网站 URL 列表
- 采集参数（地点、日期范围等）

**输出**:
- 结构化的旅游数据（JSON/Parquet 格式）
- 采集元数据（时间、来源、状态）

### 3.2 Hadoop 集群

**功能**: 分布式存储和计算

**技术选型**:
- Hadoop HDFS: 分布式文件系统
- YARN: 资源管理器
- Spark: 分布式计算引擎（替代 MapReduce）

**配置要求**:
- 至少 3 个节点（1 个 NameNode + 2-3 个 DataNode）
- 每个节点至少 8GB 内存和 100GB 存储空间
- 配置副本因子为 3

**目录结构**:
```
/tourism-data/
  /raw/              # 原始数据
    /2026/02/13/      # 按日期分层
      /hotels/
      /attractions/
  /processed/         # 处理后数据
    /daily/           # 每日汇总
    /weekly/          # 每周汇总
  /archive/           # 归档数据
```

### 3.3 ETL 作业模块

**功能**: 数据清洗、转换和加载

**技术选型**:
- Apache Spark (PySpark)
- Spark SQL 用于结构化数据处理
- 支持定时调度

**处理流程**:
1. 从 HDFS 读取原始数据
2. 数据清洗：去重、处理缺失值、标准化格式
3. 数据转换：计算聚合指标、关联数据
4. 将结果写入数据库

**关键接口**:
```python
class DataProcessor:
    def process_daily_data(self, date: Date) -> ProcessingResult:
        """处理每日数据"""

    def clean_data(self, raw_df: DataFrame) -> DataFrame:
        """数据清洗"""

    def calculate_metrics(self, cleaned_df: DataFrame) -> DataFrame:
        """计算统计指标"""

    def save_to_database(self, result_df: DataFrame) -> bool:
        """保存到数据库"""
```

### 3.4 定时调度器

**功能**: 管理和执行定时任务

**技术选型**:
- Apache Airflow（推荐）或 Quartz
- 支持 DAG（有向无环图）任务编排
- 提供任务监控和重试机制

**任务定义**:
1. 每日数据采集任务（每天凌晨 2 点）
2. 每日数据处理任务（每天凌晨 4 点）
3. 每周汇总任务（每周日凌晨 6 点）
4. 模型训练任务（每周一凌晨 3 点）

### 3.5 关系型数据库

**功能**: 存储处理后的数据和用户信息

**技术选型**:
- PostgreSQL（推荐）或 MySQL
- 使用 Redis 作为缓存层

**数据表设计**:

```sql
-- 景点信息表
CREATE TABLE attractions (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    location VARCHAR(255),
    category VARCHAR(100),
    rating DECIMAL(3, 2),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 价格数据表
CREATE TABLE price_data (
    id SERIAL PRIMARY KEY,
    attraction_id INTEGER REFERENCES attractions(id),
    date DATE NOT NULL,
    price DECIMAL(10, 2),
    source VARCHAR(100),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 旅游建议表
CREATE TABLE recommendations (
    id SERIAL PRIMARY KEY,
    user_id VARCHAR(100),
    attraction_id INTEGER REFERENCES attractions(id),
    reason TEXT,
    confidence DECIMAL(3, 2),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 任务执行日志表
CREATE TABLE task_logs (
    id SERIAL PRIMARY KEY,
    task_name VARCHAR(255),
    status VARCHAR(50),
    start_time TIMESTAMP,
    end_time TIMESTAMP,
    error_message TEXT
);
```

### 3.6 Web API 服务

**功能**: 为前端提供数据查询接口

**技术选型**:
- Python + FastAPI 或 Flask
- RESTful API 设计
- JWT 身份认证（可选）

**主要接口**:

```
GET  /api/attractions        # 获取景点列表
GET  /api/attractions/:id     # 获取景点详情
GET  /api/prices              # 获取价格数据
GET  /api/trends              # 获取趋势分析
GET  /api/recommendations     # 获取旅游建议
GET  /api/health              # 健康检查
```

### 3.7 前端可视化

**功能**: 数据可视化展示和用户交互

**技术选型**:
- Vue.js 3 + Vite 或 React
- ECharts 或 D3.js 用于数据可视化
- Element Plus 或 Ant Design 作为 UI 组件库

**主要功能**:
1. 数据概览仪表盘
2. 趋势分析图表（折线图、柱状图）
3. 热门景点排行（饼图、条形图）
4. 价格趋势对比
5. 旅游建议展示卡片
6. 数据筛选和导出功能

### 3.8 机器学习引擎

**功能**: 分析数据并生成旅游建议

**技术选型**:
- Python + scikit-learn 或 PyTorch
- 支持模型训练和推理
- 模型持久化（保存为文件）

**推荐算法**:
1. 协同过滤（基于用户或物品）
2. 内容推荐（基于景点特征）
3. 混合推荐策略

**接口定义**:
```python
class RecommendationEngine:
    def train_model(self, historical_data: DataFrame) -> bool:
        """训练推荐模型"""

    def generate_recommendations(
        self,
        user_preferences: Dict,
        top_k: int = 5
    ) -> List[Recommendation]:
        """生成推荐"""

    def evaluate_model(self, test_data: DataFrame) -> Dict:
        """评估模型性能"""
```

### 3.9 监控系统

**功能**: 监控系统各组件的运行状态

**技术选型**:
- Prometheus + Grafana
- ELK Stack (Elasticsearch + Logstash + Kibana) 用于日志分析

**监控指标**:
1. Hadoop 集群健康状态
2. 数据库连接和查询性能
3. 爬虫采集成功率
4. 任务执行状态和耗时
5. 系统资源使用率（CPU、内存、磁盘）

## 4. 数据模型

### 4.1 原始数据格式

**景点数据（JSON）**:
```json
{
  "id": "string",
  "name": "string",
  "location": {
    "city": "string",
    "country": "string",
    "coordinates": {"lat": float, "lng": float}
  },
  "category": "string",
  "rating": float,
  "review_count": int,
  "description": "string",
  "price_range": "string",
  "opening_hours": "string",
  "tags": ["string"],
  "source": "string",
  "crawl_time": "ISO8601 timestamp"
}
```

**价格数据（JSON）**:
```json
{
  "attraction_id": "string",
  "date": "YYYY-MM-DD",
  "ticket_price": float,
  "currency": "string",
  "discount": float,
  "source": "string",
  "crawl_time": "ISO8601 timestamp"
}
```

### 4.2 处理后数据格式

**每日汇总（DataFrame）**:
- `date`: DATE
- `location`: STRING
- `avg_price`: DECIMAL
- `min_price`: DECIMAL
- `max_price`: DECIMAL
- `attraction_count`: INT
- `avg_rating`: DECIMAL

**趋势数据（DataFrame）**:
- `date`: DATE
- `price_trend`: DECIMAL（相对前一天的变化率）
- `popularity_score`: INT（热门度评分）
- `seasonal_factor`: DECIMAL（季节性因子）

## 5. 正确性属性

### 5.1 数据一致性

- **原子性**: 每个数据处理任务要么完全成功，要么完全失败，不存在部分成功的情况
- **一致性**: 数据库中的数据始终满足预定义的约束和规则
- **隔离性**: 并发处理任务之间互不干扰
- **持久性**: 处理完成的数据在系统故障后仍然可用

### 5.2 数据完整性

- **唯一性约束**: 每个景点在数据库中只有一条记录
- **引用完整性**: 价格数据必须引用有效的景点 ID
- **非空约束**: 关键字段（名称、地点、日期）不能为空

### 5.3 数据准确性

- **重复数据去除**: 同一景点同一日期的价格只保留最新的一条
- **异常值检测**: 自动识别并处理明显异常的价格数据（如负数、超出合理范围的值）
- **数据校验**: 对爬取的数据进行格式和范围校验

## 6. 错误处理

### 6.1 爬虫错误处理

| 错误类型 | 处理策略 |
|---------|---------|
| 网络超时 | 重试 3 次，每次间隔 10 秒 |
| 404 Not Found | 记录日志，跳过该 URL |
| 403 Forbidden | 检查 robots.txt，调整请求频率 |
| 数据解析失败 | 记录错误，跳过该条数据 |
| HDFS 写入失败 | 重试 3 次，失败后发送告警 |

### 6.2 数据处理错误处理

| 错误类型 | 处理策略 |
|---------|---------|
| Spark 任务失败 | 查看错误日志，修复后重新提交 |
| 数据格式错误 | 记录错误数据，跳过并继续处理 |
| 数据库连接失败 | 重试 3 次，失败后发送告警并暂停任务 |
| 内存不足 | 增加 Spark executor 内存或增加分区数 |

### 6.3 前端错误处理

| 错误类型 | 处理策略 |
|---------|---------|
| API 请求失败 | 显示友好错误提示，提供重试按钮 |
| 数据加载超时 | 显示加载超时提示，允许用户重新加载 |
| 图表渲染失败 | 降级显示表格数据，记录错误日志 |

## 7. 测试策略

### 7.1 单元测试

- **爬虫模块**: 测试数据解析、限流、重试逻辑
- **ETL 模块**: 测试数据清洗、转换、聚合逻辑
- **ML 引擎**: 测试模型训练、预测、评估功能
- **API 服务**: 测试接口请求响应、参数验证

**工具**: pytest, unittest

### 7.2 集成测试

- 测试爬虫到 HDFS 的数据写入流程
- 测试 ETL 作业的完整执行流程
- 测试从数据库到前端的数据展示流程
- 测试定时调度器的任务编排

**工具**: TestContainers, Airflow 测试框架

### 7.3 性能测试

- 测试爬虫的并发性能和数据采集速率
- 测试 Spark 作业的执行时间和资源使用
- 测试 API 接口的响应时间和并发处理能力
- 测试数据库查询性能和索引优化效果

**工具**: JMeter, Locust, Apache Benchmark

### 7.4 端到端测试

- 模拟完整的数据流：从采集到可视化展示
- 测试机器学习模型的推荐质量
- 验证定时任务的自动化执行

**工具**: Selenium, Cypress

### 7.5 数据质量测试

- 验证采集数据的完整性和准确性
- 检查处理后的数据是否满足业务规则
- 验证推荐结果的合理性和多样性

## 8. 部署架构

### 8.1 开发环境

- Hadoop 单节点模式（伪分布式）
- 使用轻量级数据库（SQLite 或 PostgreSQL）
- 前端开发服务器（Vite dev server）

### 8.2 生产环境

```mermaid
graph TB
    subgraph "负载均衡层"
        LB[Nginx]
    end

    subgraph "应用层"
        A1[Web API 1]
        A2[Web API 2]
    end

    subgraph "数据层"
        D1[Hadoop 集群<br/>3 节点]
        D2[(PostgreSQL<br/>主从复制)]
        D3[(Redis 集群)]
    end

    subgraph "处理层"
        S[Spark 集群]
        AF[Airflow]
    end

    subgraph "监控层"
        PM[Prometheus]
        GF[Grafana]
        ELK[ELK Stack]
    end

    LB --> A1
    LB --> A2
    A1 --> D2
    A1 --> D3
    A2 --> D2
    A2 --> D3
    AF --> S
    S --> D1
    S --> D2
    PM --> A1
    PM --> A2
    PM --> D1
    PM --> S
    GF --> PM
    ELK --> A1
    ELK --> AF
```

### 8.3 技术栈总结

| 组件 | 技术选型 |
|------|---------|
| 数据采集 | Python + Scrapy |
| 分布式存储 | Hadoop HDFS |
| 分布式计算 | Apache Spark |
| 任务调度 | Apache Airflow |
| 关系型数据库 | PostgreSQL |
| 缓存 | Redis |
| Web 框架 | FastAPI / Flask |
| 前端框架 | Vue.js 3 / React |
| 可视化库 | ECharts / D3.js |
| 机器学习 | scikit-learn / PyTorch |
| 监控 | Prometheus + Grafana |
| 日志 | ELK Stack |
| 容器化 | Docker + Docker Compose |

## 9. 实施计划

### 阶段 1: 基础设施搭建（1-2 周）
1. 搭建 Hadoop 集群环境
2. 配置 PostgreSQL 数据库
3. 搭建 Airflow 调度器
4. 配置监控系统

### 阶段 2: 数据采集模块（1-2 周）
1. 开发爬虫框架
2. 实现景点和价格数据采集
3. 实现数据写入 HDFS
4. 单元测试和集成测试

### 阶段 3: 数据处理模块（2-3 周）
1. 开发 Spark ETL 作业
2. 实现数据清洗和聚合逻辑
3. 配置 Airflow DAG 任务
4. 性能测试和优化

### 阶段 4: Web API 和前端（2-3 周）
1. 开发 FastAPI 后端接口
2. 开发 Vue.js/React 前端
3. 实现数据可视化组件
4. 前后端联调

### 阶段 5: 机器学习模块（1-2 周）
1. 数据特征工程
2. 实现推荐算法
3. 模型训练和评估
4. 集成到数据处理流程

### 阶段 6: 测试和优化（1 周）
1. 端到端测试
2. 性能优化
3. Bug 修复

## 10. 参考文献

[^1]: (Website) - Apache Hadoop Official Documentation (https://hadoop.apache.org/docs/)
[^2]: (Website) - Apache Spark Documentation (https://spark.apache.org/docs/)
[^3]: (Website) - Scrapy Documentation (https://scrapy.org/)
[^4]: (Website) - Apache Airflow Documentation (https://airflow.apache.org/docs/)
[^5]: (Website) - ECharts Documentation (https://echarts.apache.org/)
[^6]: (Website) - scikit-learn Documentation (https://scikit-learn.org/)
