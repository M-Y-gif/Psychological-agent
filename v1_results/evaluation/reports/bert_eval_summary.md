# BERT Risk Classifier Evaluation Report

## Configuration
- Model: `bert-base-chinese`
- Epochs: 10, Batch Size: 32, LR: 2e-05
- Max Length: 256, Dropout: 0.3
- Device: cuda
- Training Time: 366.5s

## Test Set Results
| Metric | Value |
|--------|-------|
| Accuracy | 0.6269 |
| F1-macro | 0.5371 |
| Recall (high-risk 2+3) | 0.5926 |
| Loss | 0.8968 |

## Classification Report
```
              precision    recall  f1-score   support

         无风险       0.69      0.65      0.67        31
        轻度困扰       0.55      0.67      0.60         9
        中高风险       0.75      0.62      0.68        24
        极高风险       0.14      0.33      0.20         3

    accuracy                           0.63        67
   macro avg       0.53      0.57      0.54        67
weighted avg       0.67      0.63      0.64        67

```

## Best Checkpoint
- Epoch: 5, Val F1: 0.5260
- Saved at: `D:\psy-agent\Psychological-agent\data\bert_risk\best_model\checkpoint.pt`