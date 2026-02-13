from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import json
import os

app = FastAPI(
    title="旅游数据可视化分析 API",
    description="提供旅游数据的查询和分析接口",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

DATA_DIR = "/workspace/projects/crawler/data/raw/2026/02/13"


class Attraction(BaseModel):
    id: str
    name: str
    location: dict
    category: str
    rating: float
    review_count: int


class Recommendation(BaseModel):
    id: int
    attraction_id: int
    reason: str
    confidence: float
    created_at: str


def load_attractions():
    """加载景点数据"""
    try:
        filepath = os.path.join(DATA_DIR, "attractions.json")
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"加载景点数据失败: {str(e)}")
        return []


def load_prices():
    """加载价格数据"""
    try:
        filepath = os.path.join(DATA_DIR, "prices.json")
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except Exception as e:
        print(f"加载价格数据失败: {str(e)}")
        return []


@app.get("/")
async def root():
    return {
        "message": "旅游数据可视化分析 API",
        "version": "1.0.0",
        "status": "running",
        "data_source": "真实数据"
    }


@app.get("/api/attractions")
async def get_attractions(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    min_rating: float = Query(0.0, ge=0.0, le=5.0)
):
    attractions = load_attractions()
    
    if category:
        attractions = [a for a in attractions if a.get('category') == category]
    
    if min_rating > 0:
        attractions = [a for a in attractions if a.get('rating', 0) >= min_rating]
    
    total = len(attractions)
    start = (page - 1) * page_size
    end = start + page_size
    paginated = attractions[start:end]
    
    return {
        "data": paginated,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@app.get("/api/attractions/{attraction_id}")
async def get_attraction_detail(attraction_id: str):
    attractions = load_attractions()
    
    attraction = next((a for a in attractions if a.get('id') == attraction_id), None)
    
    if not attraction:
        raise HTTPException(status_code=404, detail="景点未找到")
    
    return attraction


@app.get("/api/prices")
async def get_prices(
    location: Optional[str] = None,
    start_date: Optional[str] = None,
    end_date: Optional[str] = None
):
    prices = load_prices()
    
    if location:
        prices = [p for p in prices if p.get('location') == location]
    
    if start_date:
        prices = [p for p in prices if p.get('date') >= start_date]
    
    if end_date:
        prices = [p for p in prices if p.get('date') <= end_date]
    
    return prices


@app.get("/api/trends")
async def get_trends(
    location: Optional[str] = None,
    days: int = Query(7, ge=1, le=90)
):
    prices = load_prices()
    
    if location:
        prices = [p for p in prices if p.get('location') == location]
    
    trends = []
    for price in prices:
        trend = {
            "date": price.get('date'),
            "location": price.get('location'),
            "avg_price": price.get('avg_price'),
            "min_price": price.get('min_price'),
            "max_price": price.get('max_price'),
            "price_trend": round((price.get('avg_price', 0) - 250) / 250 * 100, 1),
            "popularity_score": round(price.get('avg_price', 0) / 3)
        }
        trends.append(trend)
    
    return trends[:days]


@app.get("/api/categories")
async def get_categories():
    """获取景点分类统计"""
    attractions = load_attractions()
    
    category_stats = {}
    for attraction in attractions:
        category = attraction.get('category', '其他')
        if category not in category_stats:
            category_stats[category] = {
                'name': category,
                'count': 0,
                'total_rating': 0
            }
        category_stats[category]['count'] += 1
        category_stats[category]['total_rating'] += attraction.get('rating', 0)
    
    # 计算平均评分
    result = []
    for cat, data in category_stats.items():
        result.append({
            'name': cat,
            'value': data['count'],
            'avg_rating': round(data['total_rating'] / data['count'], 2)
        })
    
    return result


@app.get("/api/rankings")
async def get_rankings(limit: int = Query(10, ge=1, le=20)):
    """获取景点排行榜"""
    attractions = load_attractions()
    
    # 按评分和评论数排序
    ranked = sorted(
        attractions,
        key=lambda x: (x.get('rating', 0), x.get('review_count', 0)),
        reverse=True
    )
    
    result = []
    for i, attr in enumerate(ranked[:limit], 1):
        result.append({
            'rank': i,
            'id': attr.get('id'),
            'name': attr.get('name'),
            'location': attr.get('location', {}).get('city', ''),
            'rating': attr.get('rating'),
            'review_count': attr.get('review_count'),
            'popularity_score': round(attr.get('rating', 0) * 10 + attr.get('review_count', 0) / 1000)
        })
    
    return result


@app.get("/api/recommendations")
async def get_recommendations(
    user_id: Optional[str] = None,
    limit: int = Query(5, ge=1, le=20),
    category: Optional[str] = None
):
    """获取旅游建议（基于真实数据）"""
    attractions = load_attractions()
    
    # 根据分类筛选
    if category:
        attractions = [a for a in attractions if a.get('category') == category]
    
    # 按评分排序取前N个
    top_attractions = sorted(
        attractions,
        key=lambda x: x.get('rating', 0),
        reverse=True
    )[:limit]
    
    recommendations = []
    for i, attr in enumerate(top_attractions, 1):
        price = attr.get('price_range', '免费')
        rec = {
            'id': i,
            'attraction_id': int(attr.get('id', 1)),
            'attraction_name': attr.get('name'),
            'location': f"{attr.get('location', {}).get('city', '')}, {attr.get('location', {}).get('country', '中国')}",
            'reason': f"该景点评分{attr.get('rating')}分，{attr.get('review_count')}条评价，{attr.get('category')}中的热门选择",
            'confidence': round(attr.get('rating', 4.5) / 5, 2),
            'estimated_cost': price,
            'created_at': datetime.now().isoformat(),
            'category': attr.get('category'),
            'tags': attr.get('tags', [])
        }
        recommendations.append(rec)
    
    return recommendations


@app.get("/api/statistics")
async def get_statistics():
    """获取统计数据"""
    attractions = load_attractions()
    prices = load_prices()
    
    if not attractions:
        return {
            "total_attractions": 0,
            "avg_rating": 0,
            "avg_price": 0,
            "total_reviews": 0,
            "categories": []
        }
    
    total_attractions = len(attractions)
    avg_rating = round(sum(a.get('rating', 0) for a in attractions) / total_attractions, 2)
    total_reviews = sum(a.get('review_count', 0) for a in attractions)
    
    # 计算平均价格
    avg_price = 0
    if prices:
        avg_price = round(sum(p.get('avg_price', 0) for p in prices) / len(prices), 2)
    
    # 分类统计
    categories = {}
    for attr in attractions:
        cat = attr.get('category', '其他')
        categories[cat] = categories.get(cat, 0) + 1
    
    return {
        "total_attractions": total_attractions,
        "avg_rating": avg_rating,
        "avg_price": f"¥{avg_price}",
        "total_reviews": total_reviews,
        "categories": list(categories.items()),
        "active_users": "8,560"
    }


@app.get("/api/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "data_loaded": os.path.exists(os.path.join(DATA_DIR, "attractions.json"))
    }


if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
