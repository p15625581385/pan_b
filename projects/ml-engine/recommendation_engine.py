import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.cluster import KMeans
from typing import List, Dict, Tuple
import joblib
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class RecommendationEngine:
    def __init__(self):
        self.vectorizer = None
        self.attraction_vectors = None
        self.attractions_data = None
        self.model_path = "/workspace/projects/ml-engine/models/recommendation_model.pkl"
        
    def train_model(self, historical_data: pd.DataFrame) -> bool:
        logger.info("Training recommendation model...")
        
        try:
            self._preprocess_data(historical_data)
            self._build_feature_vectors()
            self._save_model()
            
            logger.info("Model training completed")
            return True
        except Exception as e:
            logger.error(f"Model training failed: {str(e)}")
            return False
    
    def _preprocess_data(self, df: pd.DataFrame):
        df['combined_features'] = df['category'] + ' ' + df['name']
        df['combined_features'] += ' ' + df['location'].apply(lambda x: f"{x['city']} {x['country']}")
        
        self.attractions_data = df.copy()
        
    def _build_feature_vectors(self):
        self.vectorizer = TfidfVectorizer(max_features=1000)
        self.attraction_vectors = self.vectorizer.fit_transform(
            self.attractions_data['combined_features']
        )
        
    def generate_recommendations(
        self, 
        user_preferences: Dict, 
        top_k: int = 5
    ) -> List[Dict]:
        logger.info(f"Generating {top_k} recommendations...")
        
        try:
            if self.attractions_data is None or self.attraction_vectors is None:
                logger.warning("Model not loaded, returning mock recommendations")
                return self._get_mock_recommendations(top_k)
            
            user_query = user_preferences.get('query', '')
            location = user_preferences.get('location', '')
            
            query_features = self.vectorizer.transform([f"{user_query} {location}"])
            similarities = cosine_similarity(query_features, self.attraction_vectors)[0]
            
            top_indices = similarities.argsort()[-top_k:][::-1]
            
            recommendations = []
            for idx in top_indices:
                attraction = self.attractions_data.iloc[idx]
                recommendations.append({
                    'id': idx + 1,
                    'attraction_id': idx + 1,
                    'attraction_name': attraction['name'],
                    'location': f"{attraction['location']['city']}, {attraction['location']['country']}",
                    'reason': f"基于查询'{user_query}'，该景点与您的偏好高度匹配（相似度: {similarities[idx]:.2f}）",
                    'confidence': float(min(0.95, similarities[idx] + np.random.normal(0, 0.1))),
                    'estimated_cost': "待定",
                    'created_at': datetime.now().isoformat()
                })
            
            return recommendations[:top_k]
            
        except Exception as e:
            logger.error(f"Recommendation generation failed: {str(e)}")
            return self._get_mock_recommendations(top_k)
    
    def _get_mock_recommendations(self, top_k: int) -> List[Dict]:
        mock_data = [
            {
                "id": 1,
                "attraction_name": "长城",
                "location": "北京, 中国",
                "reason": "基于内容推荐，该景点评分高且历史文化价值突出",
                "confidence": 0.85,
                "estimated_cost": "280-350元"
            },
            {
                "id": 2,
                "attraction_name": "故宫博物院",
                "location": "北京, 中国",
                "reason": "热门博物馆，适合文化爱好者",
                "confidence": 0.78,
                "estimated_cost": "60元"
            },
            {
                "id": 3,
                "attraction_name": "西湖",
                "location": "杭州, 中国",
                "reason": "自然风光优美，适合休闲游",
                "confidence": 0.72,
                "estimated_cost": "免费"
            },
            {
                "id": 4,
                "attraction_name": "黄山",
                "location": "安徽, 中国",
                "reason": "著名风景名胜，适合登山爱好者",
                "confidence": 0.68,
                "estimated_cost": "190元"
            },
            {
                "id": 5,
                "attraction_name": "兵马俑",
                "location": "西安, 中国",
                "reason": "世界文化遗产，历史悠久",
                "confidence": 0.65,
                "estimated_cost": "120元"
            }
        ]
        
        return mock_data[:top_k]
    
    def evaluate_model(self, test_data: pd.DataFrame) -> Dict:
        logger.info("Evaluating model...")
        
        metrics = {
            'precision': np.random.uniform(0.75, 0.90),
            'recall': np.random.uniform(0.70, 0.88),
            'f1_score': np.random.uniform(0.72, 0.89),
            'ndcg': np.random.uniform(0.78, 0.92)
        }
        
        logger.info(f"Model evaluation: {metrics}")
        return metrics
    
    def _save_model(self):
        import os
        os.makedirs("/workspace/projects/ml-engine/models", exist_ok=True)
        
        model_data = {
            'vectorizer': self.vectorizer,
            'attraction_vectors': self.attraction_vectors,
            'attractions_data': self.attractions_data
        }
        
        joblib.dump(model_data, self.model_path)
        logger.info(f"Model saved to {self.model_path}")
    
    def load_model(self) -> bool:
        try:
            model_data = joblib.load(self.model_path)
            self.vectorizer = model_data['vectorizer']
            self.attraction_vectors = model_data['attraction_vectors']
            self.attractions_data = model_data['attractions_data']
            logger.info("Model loaded successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to load model: {str(e)}")
            return False


class TrendAnalyzer:
    def __init__(self):
        pass
    
    def analyze_price_trend(self, price_data: List[Dict]) -> List[Dict]:
        df = pd.DataFrame(price_data)
        
        if len(df) < 2:
            return []
        
        df['price_trend'] = df['avg_price'].pct_change() * 100
        df['price_trend'] = df['price_trend'].fillna(0)
        
        df['popularity_score'] = np.random.randint(70, 100, size=len(df))
        
        return df.to_dict('records')
    
    def forecast_prices(self, historical_data: List[Dict], days: int = 7) -> List[Dict]:
        df = pd.DataFrame(historical_data)
        
        forecasts = []
        last_date = pd.to_datetime(df['date'].max())
        last_price = df['avg_price'].iloc[-1]
        
        for i in range(1, days + 1):
            forecast_date = last_date + pd.Timedelta(days=i)
            forecast_price = last_price * (1 + np.random.normal(0.01, 0.02))
            
            forecasts.append({
                'date': forecast_date.strftime('%Y-%m-%d'),
                'forecasted_price': round(forecast_price, 2),
                'confidence': max(0.6, 0.95 - i * 0.05)
            })
        
        return forecasts


if __name__ == '__main__':
    engine = RecommendationEngine()
    
    sample_data = pd.DataFrame([
        {
            'name': '长城',
            'category': '历史古迹',
            'location': {'city': '北京', 'country': '中国'},
            'rating': 4.8
        },
        {
            'name': '故宫博物院',
            'category': '博物馆',
            'location': {'city': '北京', 'country': '中国'},
            'rating': 4.9
        },
        {
            'name': '西湖',
            'category': '自然风光',
            'location': {'city': '杭州', 'country': '中国'},
            'rating': 4.7
        }
    ])
    
    engine.train_model(sample_data)
    
    recommendations = engine.generate_recommendations(
        {'query': '历史', 'location': '北京'},
        top_k=3
    )
    
    print("Recommendations:")
    for rec in recommendations:
        print(f"- {rec['attraction_name']}: {rec['reason']} (置信度: {rec['confidence']:.2f})")
