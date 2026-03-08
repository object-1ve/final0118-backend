import sys
import os

speech_recognition_path = os.path.join(os.path.dirname(__file__), 'app', 'services', 'speech_recognition')
if speech_recognition_path not in sys.path:
    sys.path.insert(0, speech_recognition_path)

try:
    import extract_feats.librosa as lf
    print("成功导入 extract_feats.librosa")
    
    import models
    print("成功导入 models")
    
    import utils
    print("成功导入 utils")
    
    from customer_service_quality_scorer import CustomerServiceQualityScorer
    print("成功导入 CustomerServiceQualityScorer")
    
    original_dir = os.getcwd()
    os.chdir(speech_recognition_path)
    try:
        config = utils.parse_opt()
        print(f"配置加载成功: feature_method={config.feature_method}")
        
        model = models.load(config)
        print("成功加载模型")
    finally:
        os.chdir(original_dir)
    
    print("\n所有导入测试通过！")
    
except Exception as e:
    print(f"导入失败: {str(e)}")
    import traceback
    traceback.print_exc()
