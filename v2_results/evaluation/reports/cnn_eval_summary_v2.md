# CNN Expression Recognition V2 Evaluation Report

## Configuration
- Model: `mobilenet_v2` (pretrained ImageNet)
- Epochs: 40, Batch Size: 64, LR: 0.001
- Mixup Alpha: 0.2, Label Smoothing: 0.1
- Scheduler: CosineAnnealingLR
- Device: cuda
- Training Time: 5668.0s

## Test Set Results
| Metric | Value |
|--------|-------|
| Accuracy | 0.6392 |
| F1-macro | 0.5943 |
| Loss | 1.1958 |

## Classification Report
```
              precision    recall  f1-score   support

       angry       0.54      0.56      0.55       958
     disgust       0.58      0.36      0.44       111
        fear       0.54      0.35      0.42      1024
       happy       0.84      0.86      0.85      1774
     neutral       0.57      0.63      0.60      1233
         sad       0.49      0.58      0.53      1247
    surprise       0.76      0.74      0.75       831

    accuracy                           0.64      7178
   macro avg       0.62      0.58      0.59      7178
weighted avg       0.64      0.64      0.63      7178

```

## Best Checkpoint
- Epoch: 33, Val F1: 0.5918
- Saved at: `D:\psy_dl\Psychological-agent\data\fer_cnn\best_model_v2\checkpoint.pt`