# AI 모델 경량화 프로젝트 계획서

## 1. 용어 정의 및 개념 설명

### 1.1 기본 용어

#### 모델 경량화 (Model Optimization/Lightweight)
- **정의**: 딥러닝 모델의 크기를 줄이고 추론(inference) 속도를 높이는 기술
- **왜 필요한가?**:
  - GPU 메모리가 제한된 환경에서 실행하기 위해
  - 실시간 처리가 필요한 응용(자율주행, 로봇 등)에서 빠른 응답을 위해
  - 엣지 디바이스(Jetson, 라즈베리파이 등)에 배포하기 위해

#### 추론 (Inference)
- **정의**: 학습된 모델을 사용해 새로운 데이터에 대한 예측을 수행하는 과정
- **비유**: 수학 공식을 외운 후(학습), 새로운 문제를 푸는 것(추론)
- **학습 vs 추론**: 학습은 모델 파라미터를 조정하는 과정, 추론은 고정된 파라미터로 결과만 계산

#### 정밀도 (Precision)
- **FP32 (Full Precision, 32비트 부동소수점)**
  - 가장 정확한 표현 방식
  - 메모리 사용량: 32비트 = 4바이트/숫자
  - 학습 시 기본으로 사용

- **FP16 (Half Precision, 16비트 부동소수점)**
  - 정확도는 약간 낮지만 속도 2배 향상 가능
  - 메모리 사용량: 16비트 = 2바이트/숫자
  - 정확도 손실: 약 0.5~1% mAP 감소

- **INT8 (8비트 정수)**
  - 가장 빠르고 작은 모델
  - 메모리 사용량: 8비트 = 1바이트/숫자
  - 정확도 손실: 약 2~4% mAP 감소
  - 추론 시간 50% 이상 감소 가능

#### 양자화 (Quantization)
- **정의**: 모델의 가중치(weights)를 더 적은 비트로 표현하는 기술
- **비유**: 사진을 JPEG로 압축하는 것과 비슷 - 파일 크기는 줄지만 화질은 약간 저하
- **효과**: 모델 크기 50~75% 감소, 추론 속도 25~50% 향상

#### 프루닝 (Pruning)
- **정의**: 모델에서 중요하지 않은 연결(가중치)을 제거하는 기술
- **비유**: 나무의 불필요한 가지를 쳐내는 것
- **종류**:
  - 구조적 프루닝: 전체 채널/필터 단위로 제거
  - 비구조적 프루닝: 개별 가중치 단위로 제거
- **효과**: 파라미터 수 60~70% 감소 가능

#### 지식 증류 (Knowledge Distillation)
- **정의**: 큰 모델(Teacher)의 지식을 작은 모델(Student)에 전달하는 기술
- **비유**: 교수님이 복잡한 개념을 학생이 이해하기 쉽게 요약해주는 것
- **효과**: 프루닝으로 인한 정확도 손실 회복

### 1.2 모델 포맷 설명

#### .pt 파일 (PyTorch 모델)
- **정의**: PyTorch 프레임워크에서 사용하는 기본 모델 파일 형식
- **특징**:
  - 학습과 추론 모두 가능
  - Python 환경 필요
  - 유연하고 디버깅 쉬움
  - 상대적으로 느린 추론 속도

#### .onnx 파일 (ONNX 모델)
- **ONNX란?**: Open Neural Network Exchange - 딥러닝 모델의 표준 교환 형식
- **정의**: 다양한 프레임워크 간 모델을 교환할 수 있는 중간 형식
- **비유**: 다양한 언어를 번역할 수 있는 에스페란토어 같은 존재
- **특징**:
  - 프레임워크 독립적 (PyTorch, TensorFlow 등 어디서든 사용 가능)
  - 다양한 하드웨어에서 실행 가능
  - ONNX Runtime으로 추론 시 최적화 적용

#### .engine/.plan 파일 (TensorRT 모델)
- **TensorRT란?**: NVIDIA가 만든 GPU 추론 최적화 SDK
- **정의**: NVIDIA GPU에 최적화된 추론 엔진
- **특징**:
  - NVIDIA GPU에서 가장 빠른 추론 속도
  - 레이어 퓨전, 커널 자동 튜닝 등 하드웨어 최적화
  - 특정 GPU에 종속 (다른 GPU에서 재빌드 필요)

---

## 2. PT / ONNX / TensorRT 비교

### 2.1 상세 비교표

| 구분 | PyTorch (.pt) | ONNX (.onnx) | TensorRT (.engine) |
|------|---------------|--------------|---------------------|
| **용도** | 학습 + 추론 | 모델 교환 + 추론 | 추론 전용 |
| **속도** | 기준 (1x) | 1.5~2x 향상 | 2~5x 향상 |
| **모델 크기** | 기준 | 비슷 | FP16/INT8로 50~75% 감소 |
| **호환성** | Python 필수 | 다양한 플랫폼 | NVIDIA GPU 전용 |
| **최적화** | 수동 | ONNX Runtime | 자동 (레이어 퓨전 등) |
| **디버깅** | 매우 쉬움 | 중간 | 어려움 |
| **유연성** | 매우 높음 | 높음 | 낮음 (고정된 입력 크기) |

### 2.2 각 포맷의 장단점

#### PyTorch (.pt)

**장점:**
- 동적 그래프로 유연한 모델 구조 변경 가능
- 풍부한 디버깅 도구와 문서
- 연구 및 프로토타이핑에 최적
- 코드 수정이 자유로움

**단점:**
- 프로덕션 배포 시 추가 설정 필요
- 추론 속도가 상대적으로 느림
- 모바일/엣지 배포 시 용량 큼

**언제 사용?**
- 모델을 학습할 때
- 빠른 실험과 프로토타이핑
- 디버깅이 필요할 때

#### ONNX (.onnx)

**장점:**
- 프레임워크 간 호환성 (PyTorch → TensorFlow 변환 가능)
- 다양한 하드웨어 지원 (CPU, GPU, NPU 등)
- ONNX Runtime의 자동 최적화
- TensorRT 변환의 중간 단계로 활용

**단점:**
- 특정 하드웨어에 완전히 최적화되지 않음
- 복잡한 연산자는 지원 안 될 수 있음
- 추가 최적화 작업이 필요할 수 있음

**언제 사용?**
- 다양한 플랫폼에 배포할 때
- TensorRT 변환 전 중간 단계
- 프레임워크를 바꿔야 할 때

#### TensorRT (.engine)

**장점:**
- NVIDIA GPU에서 최고의 추론 성능
- FP16/INT8 양자화 자동 지원
- 레이어 퓨전으로 연산 최적화
- 메모리 사용량 최적화

**단점:**
- NVIDIA GPU에서만 동작
- 특정 GPU 아키텍처에 종속 (A100용 엔진은 RTX 3090에서 안 됨)
- 입력 크기가 고정되거나 범위 지정 필요
- 빌드 시간이 오래 걸림 (수 분 ~ 수십 분)

**언제 사용?**
- 프로덕션 서버에서 최대 성능 필요 시
- 실시간 처리가 필수인 경우
- NVIDIA GPU가 확정된 환경

### 2.3 변환 워크플로우

```
[PyTorch 학습]
     ↓
  .pt 파일
     ↓
[ONNX 내보내기] ← model.export(format='onnx')
     ↓
 .onnx 파일
     ↓
[TensorRT 빌드] ← trtexec 또는 TensorRT API
     ↓
 .engine 파일
     ↓
[프로덕션 배포]
```

---

## 3. YOLOv8 경량화 구현 계획

### 3.1 환경 설정

```bash
# 필수 패키지 설치
pip install ultralytics
pip install onnx onnxruntime-gpu
pip install tensorrt  # NVIDIA GPU 필요
```

### 3.2 단계별 구현

#### [ ] 단계 1: PyTorch 모델 준비
```python
from ultralytics import YOLO

# 모델 로드
model = YOLO('yolov8n.pt')  # n=nano, s=small, m=medium, l=large, x=extra-large
```

#### [ ] 단계 2: ONNX 변환
```python
# ONNX로 내보내기
model.export(
    format='onnx',
    imgsz=640,           # 입력 이미지 크기
    half=False,          # FP16 사용 여부
    dynamic=True,        # 동적 배치 크기 허용
    simplify=True,       # ONNX 그래프 단순화
    opset=12             # ONNX 연산자 버전
)
```

#### [ ] 단계 3: TensorRT 변환 (FP16)
```python
# TensorRT FP16으로 내보내기
model.export(
    format='engine',
    imgsz=640,
    half=True,           # FP16 양자화
    device=0             # GPU 번호
)
```

#### [ ] 단계 4: TensorRT 변환 (INT8)
```python
# INT8 양자화 (캘리브레이션 데이터 필요)
model.export(
    format='engine',
    imgsz=640,
    int8=True,           # INT8 양자화
    data='coco.yaml',    # 캘리브레이션용 데이터셋
    device=0
)
```

### 3.3 프루닝 + 양자화 조합

```python
# torch_pruning 라이브러리 사용
import torch_pruning as tp

# 프루닝 설정
pruner = tp.pruner.MagnitudePruner(
    model,
    example_inputs=torch.randn(1, 3, 640, 640),
    importance=tp.importance.MagnitudeImportance(p=2),
    pruning_ratio=0.5,  # 50% 프루닝
)

# 프루닝 실행
pruner.step()

# 프루닝된 모델을 다시 학습 (성능 회복)
model.train(data='coco.yaml', epochs=50)

# TensorRT로 변환
model.export(format='engine', half=True)
```

### 3.4 예상 성능 비교

| 모델 | mAP@0.5 | 추론 시간 (ms) | 모델 크기 |
|------|---------|----------------|-----------|
| YOLOv8n (PT) | 37.3% | 기준 | 6.3 MB |
| YOLOv8n (ONNX) | 37.3% | -10% | 6.3 MB |
| YOLOv8n (TRT FP16) | 37.0% | -50% | 4.0 MB |
| YOLOv8n (TRT INT8) | 36.0% | -65% | 2.0 MB |
| YOLOv8n (Pruned 50% + INT8) | 33.0% | -70% | 1.0 MB |

---

## 4. YOLO26 경량화 계획

### 4.1 YOLO26 특징 (2025년 9월 발표)

YOLO26는 Ultralytics의 최신 모델로 다음 특징이 있음:

1. **NMS-Free (비최대억제 제거)**
   - 기존: 모델 → NMS 후처리 → 결과
   - YOLO26: 모델 → 결과 (End-to-End)
   - 효과: 후처리 단계 제거로 추론 속도 향상

2. **DFL 제거 (Distribution Focal Loss 제거)**
   - 바운딩 박스 회귀 모듈 간소화
   - 추론 속도 향상

3. **CPU에서 43% 더 빠름**
   - 엣지 디바이스 배포에 최적화

### 4.2 YOLO26 경량화 구현

```python
from ultralytics import YOLO

# YOLO26 모델 로드
model = YOLO('yolo26n.pt')

# ONNX 변환
model.export(format='onnx', imgsz=640, simplify=True)

# TensorRT 변환
model.export(format='engine', imgsz=640, half=True)
```

### 4.3 tensorrtx를 활용한 수동 TensorRT 빌드

참고: https://github.com/wang-xinyu/tensorrtx

tensorrtx는 TensorRT Network Definition API를 직접 사용하여 모델을 구현하는 프로젝트입니다.

**장점:**
- 최대한의 최적화 가능
- 학습 목적으로 좋음
- 디버깅이 용이함

**빌드 과정:**
```bash
# 1. 가중치 파일 생성 (PyTorch → .wts)
python gen_wts.py -w yolo26n.pt -o yolo26n.wts

# 2. TensorRT 엔진 빌드
mkdir build && cd build
cmake ..
make
./yolo26 -s yolo26n.wts yolo26n.engine n

# 3. 추론 실행
./yolo26 -d yolo26n.engine ../samples
```

---

## 5. 구현 체크리스트

### Phase 1: 환경 설정
- [x] Python 환경 구성 (Python 3.14.0)
- [x] ultralytics 패키지 설치
- [x] ONNX Runtime 설치
- [ ] TensorRT 설치 (CUDA 환경 필요)

### Phase 2: YOLOv8 경량화
- [x] YOLOv8n 모델 다운로드 (6.25 MB)
- [x] ONNX 변환 및 테스트 (12.23 MB, 추론시간 68.71ms)
- [x] 성능 벤치마크 완료 (PyTorch: 77.82ms vs ONNX: 59.22ms, **1.31x 향상**)
- [ ] TensorRT FP16 변환 및 테스트
- [ ] TensorRT INT8 변환 및 테스트

### Phase 3: YOLOv8 프루닝
- [ ] torch_pruning 설치
- [ ] 50% 프루닝 적용
- [ ] 프루닝 후 재학습
- [ ] 프루닝 + TensorRT 조합

### Phase 4: YOLO26 경량화
- [ ] YOLO26 모델 다운로드
- [ ] ONNX 변환 및 테스트
- [ ] TensorRT 변환 및 테스트
- [ ] tensorrtx를 활용한 수동 빌드 시도

### Phase 5: 문서화
- [ ] 각 단계별 결과 정리
- [ ] 성능 비교표 작성
- [ ] 노션 문서 작성

---

## 6. 참고 자료

### 공식 문서
- [Ultralytics YOLO26 문서](https://docs.ultralytics.com/models/yolo26/)
- [TensorRT 개발자 가이드](https://developer.nvidia.com/tensorrt)
- [ONNX Runtime 문서](https://onnxruntime.ai/)

### 관련 논문/블로그
- [YOLO26: Key Architectural Enhancements](https://arxiv.org/abs/2509.25164)
- [YOLO V8 Network Lightweight Method Based on Pruning and Quantization](https://drpress.org/ojs/index.php/mmaa/article/view/27891)
- [TensorRT, PyTorch, ONNX Runtime 비교](https://medium.com/@sundarbalamurugan/comparision-between-tensorrt-pytorch-onnx-runtime-2842bd208d73)

### GitHub 저장소
- [tensorrtx (수동 TensorRT 구현)](https://github.com/wang-xinyu/tensorrtx)
- [Ultralytics](https://github.com/ultralytics/ultralytics)
