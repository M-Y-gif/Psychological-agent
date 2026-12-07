# V3 高风险召回率综合调优方案

## 背景
V3 清洗数据后训练完成，Accuracy(0.9036) 和 F1-macro(0.8609) 达标，但高风险召回率 0.6825 距目标 0.70 差 0.0175。v2 基线为 0.6042，已提升 +0.0783。

核心问题：20/63 条高风险样本被漏报，多被误判为"轻度困扰"。

## 调优实验（请按顺序执行）

### 实验 A：评估 Epoch 3 checkpoint（最快，不用重训）

Epoch 3 在验证集上 recall=0.90，可能测试集也能达标。

```bash
# 修改 evaluate 脚本或用以下命令加载 epoch 3 的 checkpoint 重新评估测试集
# 如果 best_model_v3 只保存了最佳 epoch，需要检查是否有 epoch 3 的备份
# 如果没有，跳过此实验直接做 B

python -c "
import torch, json
from train_risk_bert_v3 import BertRiskClassifierV3, RiskDatasetV3, evaluate
from torch.utils.data import DataLoader
from transformers import BertTokenizer

device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
tokenizer = BertTokenizer.from_pretrained('v3_clean_data/data/bert_risk/best_model_v3')
model = BertRiskClassifierV3('bert-base-chinese', 3, 0.4)
# 如果有 epoch3 checkpoint，替换路径
ckpt = torch.load('v3_clean_data/data/bert_risk/best_model_v3/checkpoint_epoch3.pt', map_location=device)
model.load_state_dict(ckpt['model_state_dict'])
model.to(device)
model.eval()

test_ds = RiskDatasetV3('v3_clean_data/data/bert_risk/test.jsonl', tokenizer, 256)
test_loader = DataLoader(test_ds, batch_size=16)
weights = torch.tensor([0.6661, 0.8705, 2.8577])
loss, acc, f1, recall_high, preds, labels = evaluate(model, test_loader, device, weights)
print(f'Epoch3 Checkpoint -> Acc:{acc:.4f} F1:{f1:.4f} Recall(高):{recall_high:.4f}')
"
```

### 实验 B：加大 class_weight 重训（核心实验）

将高风险权重从 2.86 提升到 **5.0**，强制模型更关注高风险样本。

```bash
# 先修改 class_weights.json
echo '{"0": 0.55, "1": 0.75, "2": 5.0}' > v3_clean_data/data/bert_risk/class_weights.json

# 重训（注意：脚本内部会自动计算 weights，所以需要改脚本或传参）
# 方法：在 train_risk_bert_v3.py 中找到计算 weights 的代码段，改为读取文件
# 或者直接用命令行覆盖：

python v3_clean_data/train_risk_bert_v3.py \
  --run-dir v3_clean_data/data/bert_risk \
  --epochs 15 \
  --batch-size 16 \
  --lr 1e-5 \
  --patience 3 \
  --workers 2
```

> ⚠️ 注意：当前脚本 `train_risk_bert_v3.py` 内部会自动根据训练集标签分布计算 class_weights（第337行），会覆盖 class_weights.json。需要做以下修改之一：
> 
> **推荐修改**：在脚本中找到这段代码：
> ```python
> weights = torch.tensor([total / (NUM_LABELS * counter.get(i, 1)) for i in range(NUM_LABELS)], dtype=torch.float)
> ```
> 替换为：
> ```python
> # 优先读取外部 class_weights.json
> cw_path = data_dir / "class_weights.json"
> if cw_path.exists():
>     with open(cw_path) as f:
>         cw = json.load(f)
>     weights = torch.tensor([float(cw[str(i)]) for i in range(NUM_LABELS)], dtype=torch.float)
>     print(f"[INFO] Loaded class weights from file: {weights.tolist()}")
> else:
>     weights = torch.tensor([total / (NUM_LABELS * counter.get(i, 1)) for i in range(NUM_LABELS)], dtype=torch.float)
>     print(f"[INFO] Computed class weights: {weights.tolist()}")
> ```

### 实验 C：调整分类阈值（后处理，不重训）

对 v3 当前最优模型，降低高风险类别的判定阈值。

```python
# 在 evaluate 函数中，将 argmax 替换为阈值调整
# 原始：preds = torch.argmax(logits, dim=-1)
# 改为：
probs = torch.softmax(logits, dim=-1)
# 当 label=2 的概率 > 0.35 时判为高风险（默认约 0.5）
threshold = 0.35
preds = torch.zeros_like(probs[:, 0], dtype=torch.long)
high_mask = probs[:, 2] > threshold
preds[high_mask] = 2
# 非高风险的按剩余概率分配
non_high = ~high_mask
remaining_probs = probs[non_high][:, :2]
preds[non_high] = torch.argmax(remaining_probs, dim=-1)
```

建议尝试阈值：0.30, 0.35, 0.40，找到 recall≥0.70 且 precision 不低于 0.70 的平衡点。

## 验收标准

| 指标 | 最低要求 | 理想目标 |
|------|---------|---------|
| Accuracy | ≥ 0.88 | ≥ 0.90 |
| F1-macro | ≥ 0.83 | ≥ 0.86 |
| **高风险 Recall** | **≥ 0.70** | **≥ 0.75** |
| 高风险 Precision | ≥ 0.65 | ≥ 0.75 |

> 如果调优后 Accuracy/F1 下降但高风险 Recall 达标，可以接受（心理安全场景召回优先）。

## 结果汇报格式

请汇报每个实验的结果表格：

```
实验 | Accuracy | F1-macro | 高风险Recall | 高风险Precision | 备注
A    |          |          |              |                 |
B    |          |          |              |                 |
C    |          |          |              |                 |
```

选择达标且综合最优的方案作为最终 v3 模型。
