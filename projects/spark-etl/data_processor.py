from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, avg, min, max, count, date_format,
    when, lit, row_number
)
from pyspark.sql.window import Window
from typing import Dict
import logging

logger = logging.getLogger(__name__)


class DataProcessor:
    def __init__(self, app_name: str = "TourismDataProcessor"):
        self.spark = SparkSession.builder \
            .appName(app_name) \
            .config("spark.sql.warehouse.dir", "/workspace/projects/spark-etl/warehouse") \
            .config("spark.driver.memory", "2g") \
            .config("spark.executor.memory", "2g") \
            .getOrCreate()
        
        self.spark.sparkContext.setLogLevel("WARN")
        logger.info("Spark session initialized")

    def process_daily_data(self, date_str: str):
        logger.info(f"Processing daily data for {date_str}")
        
        raw_data_path = f"/workspace/projects/crawler/data/raw/{date_str}"
        processed_path = f"/workspace/projects/spark-etl/processed/daily/{date_str}"
        
        try:
            attractions_df = self.spark.read.json(f"{raw_data_path}/attractions.json")
            hotels_df = self.spark.read.json(f"{raw_data_path}/hotels.json")
            
            cleaned_attractions = self.clean_data(attractions_df)
            cleaned_hotels = self.clean_data(hotels_df)
            
            metrics_df = self.calculate_metrics(cleaned_attractions, cleaned_hotels)
            
            metrics_df.write.mode("overwrite").parquet(processed_path)
            logger.info(f"Data processed and saved to {processed_path}")
            
            return True
        except Exception as e:
            logger.error(f"Failed to process daily data: {str(e)}")
            return False

    def clean_data(self, raw_df):
        logger.info("Cleaning data...")
        
        cleaned = raw_df.dropDuplicates() \
            .fillna({
                'rating': 0.0,
                'review_count': 0,
                'star_rating': 0,
                'guest_rating': 0.0,
            })
        
        cleaned = cleaned.filter(
            (col('rating') >= 0) & (col('rating') <= 5)
        )
        
        return cleaned

    def calculate_metrics(self, attractions_df, hotels_df):
        logger.info("Calculating metrics...")
        
        attraction_metrics = attractions_df.groupBy(
            date_format('crawl_time', 'yyyy-MM-dd').alias('date'),
            col('location.city').alias('location')
        ).agg(
            avg('rating').alias('avg_rating'),
            min('rating').alias('min_rating'),
            max('rating').alias('max_rating'),
            count('*').alias('attraction_count')
        )
        
        hotel_metrics = hotels_df.groupBy(
            date_format('crawl_time', 'yyyy-MM-dd').alias('date'),
            col('location.city').alias('location')
        ).agg(
            avg('rating').alias('avg_hotel_rating'),
            min(col('price_per_night.amount')).alias('min_price'),
            max(col('price_per_night.amount')).alias('max_price'),
            avg(col('price_per_night.amount')).alias('avg_price'),
            count('*').alias('hotel_count')
        )
        
        combined_metrics = attraction_metrics.join(
            hotel_metrics,
            on=['date', 'location'],
            how='full'
        ).fillna(0)
        
        window_spec = Window.partitionBy('date').orderBy(col('attraction_count').desc())
        combined_metrics = combined_metrics.withColumn(
            'popularity_score',
            row_number().over(window_spec)
        )
        
        return combined_metrics

    def save_to_database(self, df, table_name: str):
        logger.info(f"Saving data to {table_name}")
        pass

    def stop(self):
        self.spark.stop()
        logger.info("Spark session stopped")


if __name__ == '__main__':
    processor = DataProcessor()
    
    today = "2026/02/13"
    processor.process_daily_data(today)
    
    processor.stop()
