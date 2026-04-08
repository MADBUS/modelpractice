"""
PyTorch vs ONNX 성능 비교 벤치마크

이 스크립트는 동일한 모델의 PyTorch 버전과 ONNX 버전의 성능을 비교합니다.

용어 설명:
- 벤치마크(Benchmark): 성능을 측정하고 비교하는 테스트
- 추론 시간(Inference Time): 모델이 하나의 입력을 처리하는 데 걸리는 시간
- 워밍업(Warm-up): 첫 몇 번의 실행은 캐시 등이 준비되지 않아 느릴 수 있어 제외
- FPS (Frames Per Second): 초당 처리할 수 있는 프레임(이미지) 수
"""

import time
import numpy as np
from ultralytics import YOLO
import onnxruntime as ort

def benchmark_pytorch(model, num_iterations=100, warmup=10):
    """
    PyTorch 모델의 추론 속도를 측정합니다.

    Args:
        model: YOLO 모델 객체
        num_iterations: 측정할 반복 횟수
        warmup: 워밍업 횟수 (측정에서 제외)
    """
    # 더미 이미지 생성 (640x640 RGB 이미지)
    dummy_image = np.random.randint(0, 255, (640, 640, 3), dtype=np.uint8)

    # 워밍업: 처음 몇 번은 캐시가 없어서 느림
    print(f"  워밍업 중... ({warmup}회)")
    for _ in range(warmup):
        model.predict(dummy_image, verbose=False)

    # 실제 측정
    print(f"  측정 중... ({num_iterations}회)")
    times = []
    for _ in range(num_iterations):
        start = time.perf_counter()
        model.predict(dummy_image, verbose=False)
        end = time.perf_counter()
        times.append((end - start) * 1000)  # ms로 변환

    return times

def benchmark_onnx(onnx_path, num_iterations=100, warmup=10):
    """
    ONNX 모델의 추론 속도를 측정합니다.

    ONNX Runtime은 모델을 실행하는 런타임 엔진입니다.
    CPUExecutionProvider: CPU에서 실행
    CUDAExecutionProvider: NVIDIA GPU에서 실행 (설치 필요)
    """
    # ONNX Runtime 세션 생성
    session = ort.InferenceSession(onnx_path, providers=['CPUExecutionProvider'])
    input_name = session.get_inputs()[0].name

    # 더미 입력 생성 (BCHW 형식: Batch, Channel, Height, Width)
    # 신경망은 보통 이 형식으로 입력을 받습니다
    dummy_input = np.random.randn(1, 3, 640, 640).astype(np.float32)

    # 워밍업
    print(f"  워밍업 중... ({warmup}회)")
    for _ in range(warmup):
        session.run(None, {input_name: dummy_input})

    # 실제 측정
    print(f"  측정 중... ({num_iterations}회)")
    times = []
    for _ in range(num_iterations):
        start = time.perf_counter()
        session.run(None, {input_name: dummy_input})
        end = time.perf_counter()
        times.append((end - start) * 1000)  # ms로 변환

    return times

def print_stats(name, times):
    """통계 출력"""
    avg = np.mean(times)
    std = np.std(times)
    min_t = np.min(times)
    max_t = np.max(times)
    fps = 1000 / avg  # ms를 FPS로 변환

    print(f"\n  [{name}]")
    print(f"  평균: {avg:.2f} ms (±{std:.2f})")
    print(f"  최소: {min_t:.2f} ms")
    print(f"  최대: {max_t:.2f} ms")
    print(f"  FPS:  {fps:.1f}")

    return avg

def main():
    print("=" * 60)
    print("PyTorch vs ONNX 성능 비교 벤치마크")
    print("=" * 60)

    NUM_ITERATIONS = 50  # 테스트 반복 횟수
    WARMUP = 5           # 워밍업 횟수

    # 1. PyTorch 모델 벤치마크
    print("\n[1] PyTorch 모델 (.pt) 벤치마크")
    pt_model = YOLO('yolov8n.pt')
    pt_times = benchmark_pytorch(pt_model, NUM_ITERATIONS, WARMUP)
    pt_avg = print_stats("PyTorch", pt_times)

    # 2. ONNX 모델 벤치마크
    print("\n[2] ONNX 모델 (.onnx) 벤치마크")
    onnx_times = benchmark_onnx('yolov8n.onnx', NUM_ITERATIONS, WARMUP)
    onnx_avg = print_stats("ONNX Runtime", onnx_times)

    # 3. 비교 결과
    print("\n" + "=" * 60)
    print("비교 결과")
    print("=" * 60)

    speedup = pt_avg / onnx_avg
    improvement = ((pt_avg - onnx_avg) / pt_avg) * 100

    print(f"\n  PyTorch 평균:     {pt_avg:.2f} ms")
    print(f"  ONNX Runtime 평균: {onnx_avg:.2f} ms")
    print(f"\n  속도 향상: {speedup:.2f}x ({improvement:+.1f}%)")

    if speedup > 1:
        print(f"\n  결론: ONNX가 PyTorch보다 {speedup:.2f}배 빠릅니다!")
    else:
        print(f"\n  결론: PyTorch가 ONNX보다 {1/speedup:.2f}배 빠릅니다!")

    print("\n" + "=" * 60)

    # 결과를 파일로 저장
    import os
    result = f"""
# 벤치마크 결과

## 환경
- CPU: Intel Core i7-1165G7 @ 2.80GHz
- Python: 3.14.0
- PyTorch: 2.11.0+cpu
- ONNX Runtime: 1.24.4

## 테스트 조건
- 반복 횟수: {NUM_ITERATIONS}
- 워밍업: {WARMUP}
- 입력 크기: 640x640

## 결과

| 모델 | 평균 추론 시간 | FPS |
|------|----------------|-----|
| PyTorch (.pt) | {pt_avg:.2f} ms | {1000/pt_avg:.1f} |
| ONNX Runtime | {onnx_avg:.2f} ms | {1000/onnx_avg:.1f} |

## 결론
- ONNX는 PyTorch 대비 **{speedup:.2f}x** 빠름 ({improvement:+.1f}%)
"""

    with open('benchmark_results.md', 'w', encoding='utf-8') as f:
        f.write(result)

    print("결과가 benchmark_results.md에 저장되었습니다.")

if __name__ == "__main__":
    main()
