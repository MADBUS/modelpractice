"""
YOLOv8 TensorRT 변환 스크립트

TensorRT는 NVIDIA GPU에 최적화된 추론 엔진입니다.

용어 설명:
- TensorRT: NVIDIA가 만든 딥러닝 추론 최적화 SDK
- FP16 (Half Precision): 16비트 부동소수점, FP32보다 2배 빠르고 메모리 절반 사용
- INT8: 8비트 정수, 가장 빠르지만 정확도 약간 손실
- Engine: TensorRT가 생성하는 최적화된 실행 파일
- Layer Fusion: 여러 레이어를 하나로 합쳐 연산 최적화
- Calibration: INT8 변환 시 정확도 유지를 위한 보정 과정
"""

from ultralytics import YOLO
import os
import time

def export_to_tensorrt():
    print("=" * 60)
    print("YOLOv8 → TensorRT 변환")
    print("=" * 60)

    # 모델 로드
    print("\n[1] 모델 로드 중...")
    model = YOLO('yolov8n.pt')

    # TensorRT FP16으로 변환
    # half=True: FP16 모드 사용 (속도 2배, 정확도 거의 유지)
    print("\n[2] TensorRT FP16 엔진 생성 중...")
    print("  이 과정은 몇 분 정도 걸릴 수 있습니다...")
    print("  (첫 실행 시 TensorRT가 GPU에 맞게 최적화를 수행합니다)")

    start = time.time()
    try:
        engine_path = model.export(
            format='engine',      # TensorRT 엔진 형식
            imgsz=640,            # 입력 이미지 크기
            half=True,            # FP16 사용 (FP32의 절반 정밀도, 2배 빠름)
            device=0,             # GPU 0번 사용
            simplify=True,        # 그래프 단순화
            workspace=4,          # GPU 메모리 워크스페이스 (GB)
        )
        elapsed = time.time() - start

        print(f"\n변환 완료! ({elapsed:.1f}초)")
        print(f"���진 파일: {engine_path}")

        # 파일 크기 비교
        pt_size = os.path.getsize('yolov8n.pt') / (1024 * 1024)
        engine_size = os.path.getsize(engine_path) / (1024 * 1024)

        print(f"\n[3] 파일 크기 비교")
        print(f"  PyTorch (.pt):    {pt_size:.2f} MB")
        print(f"  TensorRT (.engine): {engine_size:.2f} MB")

        return engine_path

    except Exception as e:
        print(f"\n오류 발생: {e}")
        print("\n가능한 원인:")
        print("  1. TensorRT가 설치되지 않음")
        print("  2. CUDA 버전이 맞지 않음")
        print("  3. GPU 메모리 부족")
        return None

def benchmark_tensorrt(engine_path):
    """TensorRT 엔진 벤치마크"""
    if not engine_path or not os.path.exists(engine_path):
        print("엔진 파일이 없습니다.")
        return

    print("\n" + "=" * 60)
    print("TensorRT 엔진 벤치마크")
    print("=" * 60)

    # TensorRT 모델 로드
    model = YOLO(engine_path)

    # 더미 이미지로 테스트
    import numpy as np
    dummy_image = np.random.randint(0, 255, (640, 640, 3), dtype=np.uint8)

    # 워밍업
    print("\n워밍업 중... (10회)")
    for _ in range(10):
        model.predict(dummy_image, verbose=False)

    # 벤치마크
    print("측정 중... (50회)")
    times = []
    for _ in range(50):
        start = time.perf_counter()
        model.predict(dummy_image, verbose=False)
        end = time.perf_counter()
        times.append((end - start) * 1000)

    avg = np.mean(times)
    print(f"\n결과:")
    print(f"  평균 추론 시간: {avg:.2f} ms")
    print(f"  FPS: {1000/avg:.1f}")

    return avg

if __name__ == "__main__":
    engine_path = export_to_tensorrt()
    if engine_path:
        benchmark_tensorrt(engine_path)
