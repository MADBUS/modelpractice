"""
YOLOv8 모델 경량화 테스트 스크립트

이 스크립트는 다음을 수행합니다:
1. YOLOv8n 모델 다운로드
2. ONNX 포맷으로 변환
3. 변환된 모델 검증

용어 설명:
- YOLOv8n: YOLOv8의 'nano' 버전 (가장 가벼운 모델)
- export(): 모델을 다른 포맷으로 내보내는 함수
- imgsz: 입력 이미지 크기 (640x640 픽셀)
- simplify: ONNX 그래프를 단순화하여 불필요한 연산 제거
"""

from ultralytics import YOLO
import os

def main():
    print("=" * 60)
    print("YOLOv8 모델 경량화 테스트")
    print("=" * 60)

    # 1단계: 모델 다운로드
    # YOLOv8n.pt를 다운로드합니다.
    # 'n'은 nano를 의미하며 가장 작고 빠른 모델입니다.
    print("\n[1단계] YOLOv8n 모델 다운로드 중...")
    model = YOLO('yolov8n.pt')
    print(f"모델 로드 완료!")

    # 모델 정보 출력
    print(f"\n모델 정보:")
    print(f"  - 클래스 수: {len(model.names)} (COCO 데이터셋 기준)")
    print(f"  - 일부 클래스: {list(model.names.values())[:5]}...")

    # 2단계: ONNX 변환
    # ONNX는 Open Neural Network Exchange의 약자로,
    # 다양한 프레임워크 간 모델을 교환할 수 있는 표준 형식입니다.
    print("\n[2단계] ONNX 포맷으로 변환 중...")
    print("  - imgsz=640: 입력 이미지 크기 640x640")
    print("  - simplify=True: 불필요한 연산 제거로 모델 최적화")
    print("  - opset=12: ONNX 연산자 버전 (호환성을 위해 12 사용)")

    onnx_path = model.export(
        format='onnx',
        imgsz=640,
        simplify=True,
        opset=12
    )

    print(f"\nONNX 변환 완료: {onnx_path}")

    # 3단계: 파일 크기 비교
    pt_path = 'yolov8n.pt'
    pt_size = os.path.getsize(pt_path) / (1024 * 1024)  # MB
    onnx_size = os.path.getsize(onnx_path) / (1024 * 1024)  # MB

    print("\n[3단계] 파일 크기 비교")
    print(f"  - PyTorch (.pt):  {pt_size:.2f} MB")
    print(f"  - ONNX (.onnx):   {onnx_size:.2f} MB")
    print(f"  - 크기 변화: {((onnx_size/pt_size)-1)*100:+.1f}%")

    # 4단계: ONNX 모델 검증
    print("\n[4단계] ONNX 모델 검증")
    import onnx
    onnx_model = onnx.load(onnx_path)
    onnx.checker.check_model(onnx_model)
    print("  - ONNX 모델 검증 통과!")

    # 5단계: ONNX Runtime으로 추론 테스트
    print("\n[5단계] ONNX Runtime 추론 테스트")
    import onnxruntime as ort
    import numpy as np

    # 세션 생성 (모델을 메모리에 로드)
    session = ort.InferenceSession(onnx_path, providers=['CPUExecutionProvider'])

    # 입력 정보 확인
    input_info = session.get_inputs()[0]
    print(f"  - 입력 이름: {input_info.name}")
    print(f"  - 입력 형태: {input_info.shape}")
    print(f"  - 입력 타입: {input_info.type}")

    # 더미 데이터로 추론 테스트
    # 실제로는 이미지 데이터가 들어갑니다
    dummy_input = np.random.randn(1, 3, 640, 640).astype(np.float32)

    import time
    start = time.time()
    outputs = session.run(None, {input_info.name: dummy_input})
    inference_time = (time.time() - start) * 1000

    print(f"  - 추론 시간: {inference_time:.2f} ms")
    print(f"  - 출력 형태: {outputs[0].shape}")

    print("\n" + "=" * 60)
    print("테스트 완료!")
    print("=" * 60)

    return onnx_path

if __name__ == "__main__":
    main()
