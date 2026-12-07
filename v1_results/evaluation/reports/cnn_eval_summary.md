# CNN Expression Recognition Evaluation Report

## Configuration
- Model: `mobilenet_v2` (pretrained ImageNet)
- Epochs: 20, Batch Size: 64, LR: 0.001
- Freeze Layers: 10
- Device: cuda
- Training Time: 2490.3s

## Test Set Results
| Metric | Value |
|--------|-------|
| Accuracy | 0.5995 |
| F1-macro | 0.5234 |
| Loss | 1.2719 |

## Classification Report
```
              precision    recall  f1-score   support

       angry       0.47      0.54      0.50       958
     disgust       0.41      0.13      0.19       111
        fear       0.48      0.32      0.38      1024
       happy       0.80      0.85      0.82      1774
     neutral       0.52      0.61      0.56      1233
         sad       0.49      0.49      0.49      1247
    surprise       0.73      0.69      0.71       831

    accuracy                           0.60      7178
   macro avg       0.56      0.52      0.52      7178
weighted avg       0.59      0.60      0.59      7178

```

## Best Checkpoint
- Epoch: 20, Val F1: 0.5152
- Saved at: `D:\psy-agent\Psychological-agent\data\fer_cnn\best_model\checkpoint.pt`