import os
import json
import numpy as np
import extract_feats.librosa as lf
import models
import utils
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, asdict
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@dataclass
class EmotionScore:
    """情感评分数据类"""
    emotion: str
    probability: float

@dataclass
class QualityScore:
    """客服质量评分结果"""
    overall_score: float
    emotion_scores: Dict[str, EmotionScore]
    weighted_score: float
    positive_ratio: float
    negative_ratio: float
    neutral_ratio: float

class CustomerServiceQualityScorer:
    """基于语音情感识别的智能客服质量监测系统 (基准评分版)"""

    def __init__(self, config):
        self.config = config

        # 评分核心逻辑：以60分为中立基准
        # 数值代表该情感 100% 出现时，相对于 60 分基准的偏移量
        self.emotion_impact = {
            'happy': 40,        # 积极情绪：最高 +40 (即 60+40=100)
            'surprised': 20,    # 偏积极：最高 +20 (即 60+20=80)
            'neutral': 0,       # 中立：不加不减 (即 60)
            'sad': 0,           # 中立/低沉：不加不减 (即 60)
            'angry': -60        # 消极情绪：最高 -60 (即 60-60=0)
        }
        self.baseline = 60.0

        logger.info(f"系统初始化完成。基准分: {self.baseline}, 调节配置: {self.emotion_impact}")

    def predict_emotion(self, audio_path: str, model) -> Tuple[int, np.ndarray]:
        """预测音频情感"""
        valid_extensions = ['.wav', '.mp3', '.flac', '.ogg', '.m4a']
        file_extension = os.path.splitext(audio_path)[1].lower()
        if file_extension not in valid_extensions:
            raise ValueError(f"不支持的文件格式: {file_extension}")

        if self.config.feature_method == 'o':
            of.get_data(self.config, audio_path, train=False)
            test_feature = of.load_feature(self.config, train=False)
        elif self.config.feature_method == 'l':
            test_feature = lf.get_data(self.config, audio_path, train=False)

        result = model.predict(test_feature)
        result_prob = model.predict_proba(test_feature)

        # 兼容处理：确保 result_prob 是一维数组
        if len(result_prob.shape) > 1:
            result_prob = result_prob[0]

        return int(result), result_prob

    def calculate_emotion_scores(self, emotion_probabilities: np.ndarray) -> Dict[str, EmotionScore]:
        """封装情感概率"""
        emotion_scores = {}
        for i, emotion in enumerate(self.config.class_labels):
            emotion_scores[emotion] = EmotionScore(
                emotion=emotion,
                probability=float(emotion_probabilities[i])
            )
        return emotion_scores

    def calculate_quality_score(self, emotion_scores: Dict[str, EmotionScore]) -> QualityScore:
        """
        核心算法：基准分 + 情感调节分
        """
        adjustment = 0.0
        for emotion, score in emotion_scores.items():
            impact = self.emotion_impact.get(emotion.lower(), 0)
            adjustment += score.probability * impact

        # 计算最终得分并锁定在 [0, 100]
        overall_score = max(0.0, min(100.0, self.baseline + adjustment))

        # 统计比例
        positive_emotions = ['happy', 'surprised']
        negative_emotions = ['angry']
        neutral_emotions = ['neutral', 'sad']

        positive_ratio = sum(s.probability for e, s in emotion_scores.items() if e.lower() in positive_emotions)
        negative_ratio = sum(s.probability for e, s in emotion_scores.items() if e.lower() in negative_emotions)
        neutral_ratio = sum(s.probability for e, s in emotion_scores.items() if e.lower() in neutral_emotions)

        return QualityScore(
            overall_score=overall_score,
            emotion_scores=emotion_scores,
            weighted_score=overall_score / 100.0,
            positive_ratio=positive_ratio,
            negative_ratio=negative_ratio,
            neutral_ratio=neutral_ratio
        )

    def generate_score_report(self, quality_score: QualityScore, audio_path: str, predicted_label: int) -> str:
        """生成文本报告"""
        report = [
            "=" * 80,
            "基于语音情感识别的智能客服质量监测系统",
            "=" * 80,
            f"音频文件: {audio_path}",
            f"主导情感: {self.config.class_labels[predicted_label].upper()}",
            "-" * 80,
            "一、总体质量评分",
            "-" * 80,
            f"最终得分: {quality_score.overall_score:.2f} / 100",
            f"评分等级: {self._get_grade(quality_score.overall_score)}",
            f"计算逻辑: 基准分({self.baseline}) + 情感调节分({(quality_score.overall_score - self.baseline):+.2f})",
            "\n" + "-" * 80,
            "二、情感维度明细 (对基准分的贡献)",
            "-" * 80
        ]

        for emotion, score in quality_score.emotion_scores.items():
            impact = self.emotion_impact.get(emotion.lower(), 0)
            contribution = score.probability * impact
            mark = "向上调节" if impact > 0 else ("向下扣分" if impact < 0 else "中立不计")
            report.append(f"{emotion.upper():<10}: 概率 {score.probability*100:>6.2f}% | 调节系数 {impact:>4} | 影响得分 {contribution:>+6.2f} ({mark})")

        report.extend([
            "\n" + "-" * 80,
            "三、情绪分类分布",
            "-" * 80,
            f"积极情绪 (Happy/Surprised): {quality_score.positive_ratio*100:.2f}%",
            f"中立情绪 (Neutral/Sad):     {quality_score.neutral_ratio*100:.2f}%",
            f"消极情绪 (Angry):           {quality_score.negative_ratio*100:.2f}%",
            "=" * 80
        ])
        return "\n".join(report)

    def _get_grade(self, score: float) -> str:
        if score >= 90: return "A"
        if score >= 80: return "B"
        if score >= 50: return "C"
        return "D"

    def generate_json_output(self, quality_score: QualityScore, audio_path: str, predicted_label: int) -> Dict:
        """生成JSON报告"""
        emotion_details = {}
        for emotion, score in quality_score.emotion_scores.items():
            impact = self.emotion_impact.get(emotion.lower(), 0)
            emotion_details[emotion] = {
                "probability": score.probability,
                "adjustment_factor": impact,
                "contribution": score.probability * impact
            }

        return {
            "audio_file": audio_path,
            "predicted_emotion": self.config.class_labels[predicted_label],
            "overall_score": {
                "score": round(quality_score.overall_score, 2),
                "grade": self._get_grade(quality_score.overall_score),
                "baseline": self.baseline
            },
            "emotion_details": emotion_details,
            "distribution": {
                "positive": quality_score.positive_ratio,
                "negative": quality_score.negative_ratio,
                "neutral": quality_score.neutral_ratio
            }
        }

    def score_audio(self, audio_path: str, model, save_report: bool = True) -> QualityScore:
        """执行评分流程"""
        predicted_label, emotion_probabilities = self.predict_emotion(audio_path, model)
        emotion_scores = self.calculate_emotion_scores(emotion_probabilities)
        quality_score = self.calculate_quality_score(emotion_scores)

        # 打印并保存
        report = self.generate_score_report(quality_score, audio_path, predicted_label)
        print(report)

        if save_report:
            base_path = os.path.splitext(audio_path)[0]
            with open(f"{base_path}_quality_report.txt", 'w', encoding='utf-8') as f:
                f.write(report)
            with open(f"{base_path}_quality_report.json", 'w', encoding='utf-8') as f:
                json.dump(self.generate_json_output(quality_score, audio_path, predicted_label), f, indent=2, ensure_ascii=False)

        return quality_score

def main():
    config = utils.parse_opt()
    model = models.load(config)
    scorer = CustomerServiceQualityScorer(config)

    # 请确保路径正确
    audio_path = rf"F:\000_download\all_in\GraduationThesis\0115\Speech-Emotion-Recognition\datasets\Emotional Speech Dataset (ESD)\0003\Angry\test\0003_000376.wav"
    if os.path.exists(audio_path):
        scorer.score_audio(audio_path, model)
    else:
        print(f"文件不存在: {audio_path}")

if __name__ == '__main__':
    main()
