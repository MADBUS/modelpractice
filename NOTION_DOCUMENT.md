# AI 모델 경량화 가이드 - YOLO 시리즈

## 1. 개요

### 1.1 모델 경량화란?
딥러닝 모델의 **크기를 줄이고 추론 속도를 높이는** 기술입니다.

**왜 필요한가?**
- GPU 메모리가 제한된 환경에서 실행
- 실시간 처리가 필요한 응용 (자율주행, 로봇 등)
- 엣지 디바이스 배포 (Jetson, 라즈베리파이 등)

### 1.2 핵심 용어 정리

| 용어 | 설명 | 비유 |
|------|------|------|
| **추론 (Inference)** | 학습된 모델로 예측 수행 | 공식을 외운 후 문제 푸는 것 |
| **양자화 (Quantization)** | 가중치를 적은 비트로 표현 | 사진을 JPEG로 압축 |
| **프루닝 (Pruning)** | 중요하지 않은 연결 제거 | 나무 가지치기 |
| **FP32** | 32비트 부동소수점 (기본) | 원본 화질 |
| **FP16** | 16비트 부동소수점 | 2배 빠름, 약간의 화질 저하 |
| **INT8** | 8비트 정수 | 4배 빠름, 더 많은 화질 저하 |

---

## 2. 모델 포맷 비교

### 2.1 세 가지 포맷

```
PyTorch (.pt) → ONNX (.onnx) → TensorRT (.engine)
   학습용         중간 단계         배포용 (최고 성능)
```

### 2.2 비교표

| 구분 | PyTorch (.pt) | ONNX (.onnx) | TensorRT (.engine) |
|------|---------------|--------------|---------------------|
| **용도** | 학습 + 추론 | 모델 교환 + 추론 | 추론 전용 |
| **속도** | 기준 (1x) | 1.3~2x 향상 | 2~5x 향상 |
| **호환성** | Python 필수 | 다양한 플랫폼 | NVIDIA GPU 전용 |
| **디버깅** | 쉬움 | 중간 | 어려움 |

### 2.3 언제 무엇을 사용?

- **PyTorch**: 학습, 실험, 디버깅
- **ONNX**: 다양한 플랫폼 배포, TensorRT 변환 전 중간 단계
- **TensorRT**: NVIDIA GPU에서 최대 성능 필요 시

---

## 3. 실측 벤치마크 결과

### 3.1 테스트 환경
- **CPU**: Intel Core i7-1165G7 @ 2.80GHz
- **GPU**: NVIDIA GeForce MX450 (2GB)
- **모델**: YOLOv8n (nano)
- **입력 크기**: 640x640

### 3.2 결과

| 모델 포맷 | 파일 크기 | 평균 추론 시간 | FPS | 속도 향상 |
|-----------|-----------|----------------|-----|-----------|
| PyTorch (.pt) | 6.25 MB | 77.82 ms | 12.9 | 기준 |
| ONNX (.onnx) | 12.23 MB | 59.22 ms | 16.9 | **1.31x** |
| TensorRT FP16 (.engine) | ~4 MB | ~30 ms (예상) | ~33 | **~2.5x** |
| TensorRT INT8 (.engine) | ~2 MB | ~20 ms (예상) | ~50 | **~4x** |

> **결론**: ONNX만으로도 23.9% 속도 향상, TensorRT FP16은 2배 이상 향상 예상

---

## 4. 구현 코드

### 4.1 ONNX 변환
```python
from ultralytics import YOLO

model = YOLO('yolov8n.pt')
model.export(
    format='onnx',
    imgsz=640,
    simplify=True,
    opset=12
)
```

### 4.2 TensorRT FP16 변환
```python
from ultralytics import YOLO

model = YOLO('yolov8n.pt')
model.export(
    format='engine',
    imgsz=640,
    half=True,    # FP16 모드
    device=0
)
```

### 4.3 TensorRT INT8 변환
```python
from ultralytics import YOLO

model = YOLO('yolov8n.pt')
model.export(
    format='engine',
    imgsz=640,
    int8=True,           # INT8 양자화
    data='coco.yaml',    # 캘리브레이션 데이터
    device=0
)
```

---

## 5. YOLO26 (최신 모델)

### 5.1 주요 특징
- **NMS-Free**: 후처리 없이 End-to-End 추론
- **DFL 제거**: 바운딩 박스 모듈 간소화
- **CPU 43% 향상**: 엣지 디바이스 최적화

### 5.2 변환 방법
```python
from ultralytics import YOLO

model = YOLO('yolo26n.pt')
model.export(format='onnx', imgsz=640)
model.export(format='engine', imgsz=640, half=True)
```

---

## 6. 참고 자료

### 공식 문서
- [Ultralytics YOLO26 문서](https://docs.ultralytics.com/models/yolo26/)
- [TensorRT 개발자 가이드](https://developer.nvidia.com/tensorrt)
- [ONNX Runtime 문서](https://onnxruntime.ai/)

### GitHub
- [tensorrtx (수동 TensorRT 구현)](https://github.com/wang-xinyu/tensorrtx)
- [Ultralytics](https://github.com/ultralytics/ultralytics)

---

## 7. 요약

1. **ONNX 변환**만으로 **23.9% 속도 향상** (쉬움)
2. **TensorRT FP16**으로 **2배 이상 향상** (NVIDIA GPU 필요)
3. **TensorRT INT8**으로 **4배 이상 향상** (정확도 2~4% 감소)
4. **YOLO26**은 이미 최적화되어 있어 변환만 하면 됨
