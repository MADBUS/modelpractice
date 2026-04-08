
# 벤치마크 결과

## 환경
- CPU: Intel Core i7-1165G7 @ 2.80GHz
- Python: 3.14.0
- PyTorch: 2.11.0+cpu
- ONNX Runtime: 1.24.4

## 테스트 조건
- 반복 횟수: 50
- 워밍업: 5
- 입력 크기: 640x640

## 결과

| 모델 | 평균 추론 시간 | FPS |
|------|----------------|-----|
| PyTorch (.pt) | 77.82 ms | 12.9 |
| ONNX Runtime | 59.22 ms | 16.9 |

## 결론
- ONNX는 PyTorch 대비 **1.31x** 빠름 (+23.9%)
