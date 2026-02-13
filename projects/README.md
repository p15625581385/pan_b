# 旅游数据可视化分析系统

一个基于 Hadoop 集群的实时旅游数据可视化分析平台，集成数据爬取、处理、可视化和机器学习推荐功能。

## 项目结构

```
/workspace/projects/
├── crawler/          # 数据爬虫模块
├── spark-etl/        # Spark ETL 数据处理
├── api/              # FastAPI 后端服务
├── frontend/         # Vue.js 前端界面
├── ml-engine/        # 机器学习引擎
└── monitoring/       # 监控系统
```

## 技术栈

- **数据采集**: Python + Scrapy
- **数据处理**: PySpark
- **后端 API**: FastAPI
- **前端框架**: Vue 3 + Vite
- **可视化**: ECharts
- **机器学习**: scikit-learn
- **缓存**: Redis

## 快速开始

### 1. 安装依赖

#### 后端依赖

```bash
pip3 install --break-system-packages scrapy pyspark fastapi uvicorn psycopg2-binary redis scikit-learn pandas numpy
```

#### 前端依赖

```bash
cd /workspace/projects/frontend/frontend
npm install
```

### 2. 启动服务

#### 启动 FastAPI 后端

```bash
cd /workspace/projects/api
python3 main.py
```

后端服务将运行在 `http://localhost:8000`

#### 启动前端开发服务器

```bash
cd /workspace/projects/frontend/frontend
npm run dev
```

前端服务将运行在 `http://localhost:5173`

### 3. 运行数据爬虫

```bash
cd /workspace/projects/crawler
python3 scraper.py
```

### 4. 运行 Spark ETL

```bash
cd /workspace/projects/spark-etl
python3 data_processor.py
```

### 5. 运行机器学习模型

```bash
cd /workspace/projects/ml-engine
python3 recommendation_engine.py
```

## API 接口

### 获取景点列表

```
GET /api/attractions?page=1&page_size=20&category=历史古迹&min_rating=4.0
```

### 获取景点详情

```
GET /api/attractions/{attraction_id}
```

### 获取价格数据

```
GET /api/prices?location=北京&start_date=2026-02-01&end_date=2026-02-13
```

### 获取趋势分析

```
GET /api/trends?location=北京&days=7
```

### 获取旅游建议

```
GET /api/recommendations?user_id=123&limit=5
```

### 健康检查

```
GET /api/health
```

## 功能特性

### 数据采集
- 自动从旅游网站采集景点和酒店数据
- 遵守 robots.txt 协议
- 支持限流和重试机制

### 数据处理
- 使用 Spark 进行分布式数据处理
- 数据清洗、去重、聚合
- 计算价格趋势和热门度指标

### 数据可视化
- 价格趋势图表
- 热门景点排行
- 景点分布饼图
- 实时数据更新

### 机器学习推荐
- 基于内容的推荐算法
- 协同过滤推荐
- 旅游趋势预测

## 项目说明

本项目仅用于个人学习目的，包含以下学习内容：

1. 大数据处理技术（Hadoop/Spark）
2. 分布式数据采集
3. 实时数据可视化
4. 机器学习推荐系统
5. 前后端分离架构
6. RESTful API 设计

## 注意事项

- 爬虫数据仅用于学习，不会用于商业用途
- 请遵守目标网站的使用条款和 robots.txt 规则
- 系统为学习演示项目，未经过生产环境优化

## 许可证

MIT License
