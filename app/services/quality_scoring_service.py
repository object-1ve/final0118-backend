import os
import sys
import logging
from typing import Dict, Optional
from decimal import Decimal

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class QualityScoringService:
    """质量评分服务封装类"""
    
    def __init__(self):
        self.scorer = None
        self.model = None
        self._initialized = False
        
    def initialize(self):
        """初始化评分器和模型"""
        if self._initialized:
            return
            
        try:
            speech_recognition_path = os.path.join(os.path.dirname(__file__), 'speech_recognition')
            if speech_recognition_path not in sys.path:
                sys.path.insert(0, speech_recognition_path)
            
            from customer_service_quality_scorer import CustomerServiceQualityScorer
            import models
            import utils
            
            original_dir = os.getcwd()
            os.chdir(speech_recognition_path)
            try:
                config = utils.parse_opt()
                self.model = models.load(config)
            finally:
                os.chdir(original_dir)
            
            self.scorer = CustomerServiceQualityScorer(config)
            self._initialized = True
            logger.info("质量评分服务初始化成功")
        except Exception as e:
            logger.error(f"质量评分服务初始化失败: {str(e)}")
            raise
    
    def score_audio_file(self, audio_path: str) -> Optional[Dict]:
        """
        对音频文件进行质量评分
        
        Args:
            audio_path: 音频文件路径
            
        Returns:
            包含评分结果的字典，如果失败返回 None
        """
        if not self._initialized:
            self.initialize()
        
        try:
            speech_recognition_path = os.path.join(os.path.dirname(__file__), 'speech_recognition')
            original_dir = os.getcwd()
            os.chdir(speech_recognition_path)
            try:
                predicted_label, emotion_probabilities = self.scorer.predict_emotion(audio_path, self.model)
                emotion_scores = self.scorer.calculate_emotion_scores(emotion_probabilities)
                quality_score = self.scorer.calculate_quality_score(emotion_scores)
            finally:
                os.chdir(original_dir)
            
            result = {
                'dominant_emotion': self.scorer.config.class_labels[predicted_label].upper(),
                'final_score': float(quality_score.overall_score),
                'score_level': self.scorer._get_grade(quality_score.overall_score),
                'base_score': float(self.scorer.baseline),
                'adjustment_score': float(quality_score.overall_score - self.scorer.baseline),
                'prob_angry': float(emotion_scores.get('angry', 0).probability if 'angry' in emotion_scores else 0),
                'prob_happy': float(emotion_scores.get('happy', 0).probability if 'happy' in emotion_scores else 0),
                'prob_neutral': float(emotion_scores.get('neutral', 0).probability if 'neutral' in emotion_scores else 0),
                'prob_sad': float(emotion_scores.get('sad', 0).probability if 'sad' in emotion_scores else 0),
                'prob_surprised': float(emotion_scores.get('surprised', 0).probability if 'surprised' in emotion_scores else 0),
                'impact_angry': float(self.scorer.emotion_impact.get('angry', 0)),
                'impact_happy': float(self.scorer.emotion_impact.get('happy', 0)),
                'impact_neutral': float(self.scorer.emotion_impact.get('neutral', 0)),
                'impact_sad': float(self.scorer.emotion_impact.get('sad', 0)),
                'impact_surprised': float(self.scorer.emotion_impact.get('surprised', 0)),
                'dist_positive': float(quality_score.positive_ratio),
                'dist_neutral': float(quality_score.neutral_ratio),
                'dist_negative': float(quality_score.negative_ratio)
            }
            
            logger.info(f"音频 {audio_path} 评分完成: {result['final_score']:.2f}")
            return result
            
        except Exception as e:
            logger.error(f"音频评分失败: {str(e)}")
            return None


quality_scoring_service = QualityScoringService()
