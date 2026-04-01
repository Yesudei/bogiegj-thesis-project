# Statistics Calculation Module
from datetime import datetime, timedelta
from typing import Dict, List
import statistics

class StatisticsCalculator:
    def __init__(self, db_connection):
        self.db = db_connection
        
    def get_daily_stats(self, days: int = 30) -> Dict:
        """Get daily statistics for the past N days"""
        start_date = datetime.now() - timedelta(days=days)
        
        # Total questions
        total_questions = self.db.count(
            'questions', 
            {'created_at': {'$gte': start_date}}
        )
        
        # Total answers
        total_answers = self.db.count(
            'answers', 
            {'created_at': {'$gte': start_date}}
        )
        
        # Unique users
        unique_users = self.db.distinct(
            'questions', 
            'user_id',
            {'created_at': {'$gte': start_date}}
        )
        
        # Average response time
        response_times = self.db.find(
            'logs',
            {
                'event_type': 'answer_generated',
                'created_at': {'$gte': start_date}
            }
        )
        
        avg_response_time = statistics.mean(
            [log['response_time'] for log in response_times]
        )
        
        return {
            'period_days': days,
            'total_questions': total_questions,
            'total_answers': total_answers,
            'unique_users': len(unique_users),
            'avg_response_time_seconds': round(avg_response_time, 2)
        }
    
    def get_rating_stats(self, days: int = 30) -> Dict:
        """Get rating statistics"""
        start_date = datetime.now() - timedelta(days=days)
        
        ratings = self.db.find(
            'feedbacks',
            {'created_at': {'$gte': start_date}}
        )
        
        rating_values = [f['rating'] for f in ratings]
        
        return {
            'total_ratings': len(rating_values),
            'average_rating': round(statistics.mean(rating_values), 2) if rating_values else 0,
            'rating_distribution': self._get_distribution(rating_values),
            'std_deviation': round(statistics.stdev(rating_values), 2) if len(rating_values) > 1 else 0
        }
    
    def _get_distribution(self, values: List[int]) -> Dict:
        """Calculate distribution of values"""
        distribution = {}
        for val in values:
            distribution[val] = distribution.get(val, 0) + 1
        return distribution
    
    def get_top_queries(self, limit: int = 10) -> List[Dict]:
        """Get most common queries"""
        pipeline = [
            {'$group': {'_id': '$question_text', 'count': {'$sum': 1}}},
            {'$sort': {'count': -1}},
            {'$limit': limit}
        ]
        return list(self.db.aggregate('questions', pipeline))
    
    def get_retrieval_quality(self) -> Dict:
        """Calculate retrieval quality metrics"""
        # Hit rate calculation
        successful_retrievals = self.db.count(
            'retrieval_logs',
            {'hit': True}
        )
        total_retrievals = self.db.count('retrieval_logs')
        
        hit_rate = successful_retrievals / total_retrievals if total_retrievals > 0 else 0
        
        return {
            'hit_rate': round(hit_rate, 4),
            'total_retrievals': total_retrievals
        }

# Example usage:
# calc = StatisticsCalculator(db)
# stats = calc.get_daily_stats(days=30)
# print(f"Average rating: {stats['average_rating']}")
