"""
模型评估脚本

评估当前 LSTM 语音情感识别模型在测试集上的准确率，
输出准确率、混淆矩阵、各类别 Precision / Recall / F1-score 等指标。

用法:
    cd app/services/speech_recognition
    python evaluate_model.py --config configs/lstm.yaml
"""

import os
import sys
import numpy as np
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
)

# 确保当前目录在 sys.path 中，以便导入 utils, models 等
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
if SCRIPT_DIR not in sys.path:
    sys.path.insert(0, SCRIPT_DIR)

import utils
import models
from extract_feats.librosa import load_feature


def print_divider(title: str = "", width: int = 60):
    if title:
        print(f"\n{'=' * width}")
        print(f"  {title}")
        print(f"{'=' * width}")
    else:
        print(f"{'=' * width}")


def evaluate(config):
    """
    加载模型和测试集，输出完整评估报告。
    """
    class_labels = config.class_labels

    # ------------------------------------------------------------------
    # 1. 加载预提取的特征并拆分为训练集 / 测试集
    # ------------------------------------------------------------------
    print_divider("加载特征数据")
    x_train, x_test, y_train, y_test = load_feature(config, train=True)
    print(f"训练集样本数: {len(x_train)}")
    print(f"测试集样本数: {len(x_test)}")
    print(f"特征维度:     {x_test.shape[1]}")
    print(f"类别数量:     {len(class_labels)}")
    print(f"类别标签:     {class_labels}")

    # ------------------------------------------------------------------
    # 2. 加载预训练模型
    # ------------------------------------------------------------------
    print_divider("加载模型")
    model = models.load(config)
    print(f"模型类型: {config.model.upper()}")
    print(f"Checkpoint: {config.checkpoint_name}")

    # ------------------------------------------------------------------
    # 3. 在测试集上进行预测
    # ------------------------------------------------------------------
    print_divider("开始预测")
    y_pred = model.predict(x_test)

    # y_test 可能是整数标签或 one-hot 编码，统一转为整数
    y_true = np.array(y_test)
    if y_true.ndim == 2:
        y_true = np.argmax(y_true, axis=1)
    y_pred = np.array(y_pred)
    if y_pred.ndim == 2:
        y_pred = np.argmax(y_pred, axis=1)

    # ------------------------------------------------------------------
    # 4. 计算评估指标
    # ------------------------------------------------------------------
    # 4.1 总体准确率
    accuracy = accuracy_score(y_true, y_pred)
    print_divider("评估结果")
    print(f"\n总体准确率 (Accuracy): {accuracy:.4f}  ({accuracy * 100:.2f}%)\n")

    # 4.2 各类别 Precision / Recall / F1-score
    target_names = [class_labels[i] for i in sorted(set(y_true) | set(y_pred))]
    report = classification_report(
        y_true, y_pred,
        target_names=target_names,
        digits=4,
        zero_division=0,
    )
    print("分类报告 (Classification Report):")
    print(report)

    # 4.3 混淆矩阵
    cm = confusion_matrix(y_true, y_pred)
    print("混淆矩阵 (Confusion Matrix):")
    # 打印表头
    header = "真实\\预测".ljust(12) + "".join([lbl.ljust(12) for lbl in target_names])
    print(header)
    print("-" * len(header))
    for i, row in enumerate(cm):
        row_str = target_names[i].ljust(12) + "".join([str(v).ljust(12) for v in row])
        print(row_str)
    print()

    # ------------------------------------------------------------------
    # 5. 各类别准确率（每个类别被正确识别的比率）
    # ------------------------------------------------------------------
    print("各类别准确率 (Per-class Accuracy):")
    for i, label in enumerate(target_names):
        mask = y_true == i
        if mask.sum() > 0:
            class_acc = (y_pred[mask] == i).sum() / mask.sum()
            print(f"  {label.ljust(12)}: {class_acc:.4f}  ({class_acc * 100:.2f}%)  "
                  f"[{(y_pred[mask] == i).sum()}/{mask.sum()}]")
        else:
            print(f"  {label.ljust(12)}: N/A (测试集中无此类样本)")
    print()

    # ------------------------------------------------------------------
    # 6. 保存评估结果到文件
    # ------------------------------------------------------------------
    output_path = os.path.join(SCRIPT_DIR, "evaluation_report.txt")
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("=" * 60 + "\n")
        f.write("  语音情感识别模型评估报告\n")
        f.write("=" * 60 + "\n\n")
        f.write(f"模型类型:     {config.model.upper()}\n")
        f.write(f"Checkpoint:   {config.checkpoint_name}\n")
        f.write(f"训练集样本数: {len(x_train)}\n")
        f.write(f"测试集样本数: {len(x_test)}\n")
        f.write(f"特征维度:     {x_test.shape[1]}\n")
        f.write(f"类别标签:     {class_labels}\n\n")
        f.write(f"总体准确率:   {accuracy:.4f} ({accuracy * 100:.2f}%)\n\n")
        f.write("分类报告:\n")
        f.write(report + "\n")
        f.write("混淆矩阵:\n")
        f.write(header + "\n")
        f.write("-" * len(header) + "\n")
        for i, row in enumerate(cm):
            row_str = target_names[i].ljust(12) + "".join([str(v).ljust(12) for v in row])
            f.write(row_str + "\n")
        f.write("\n")

    print(f"评估报告已保存至: {output_path}")
    print_divider()

    return accuracy


if __name__ == "__main__":
    config = utils.parse_opt()
    evaluate(config)
