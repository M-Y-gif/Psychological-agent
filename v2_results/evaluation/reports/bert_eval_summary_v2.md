# BERT Risk Classifier V2 Evaluation Report

## Configuration
- Model: `bert-base-chinese`
- Classes: 3 (无风险, 轻度困扰, 高风险)
- Max Epochs: 15, Actual: 9, Patience: 2
- LR: 1e-05, Dropout: 0.4, Weight Decay: 0.02
- Batch Size: 16
- Device: cuda
- Training Time: 1072.2s

## Test Set Results
| Metric | Value |
|--------|-------|
| Accuracy | 0.9214 |
| F1-macro | 0.8500 |
| Recall (高风险) | 0.6042 |
| Loss | 0.8434 |

## Classification Report
```
              precision    recall  f1-score   support

         无风险       0.95      0.95      0.95       298
        轻度困扰       0.91      0.95      0.93       214
         高风险       0.74      0.60      0.67        48

    accuracy                           0.92       560
   macro avg       0.87      0.84      0.85       560
weighted avg       0.92      0.92      0.92       560

```

## Best Checkpoint
- Epoch: 7, Val F1: 0.8827
- Saved at: `D:\psy_dl\Psychological-agent\data\bert_risk\best_model_v2\checkpoint.pt`