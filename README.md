# Embedding Service (google/embeddinggemma-300m)

google/embeddinggemma-300m 임베딩 모델을 **독립 서비스(FastAPI)**로 실행하는 프로젝트입니다.
	•	Docker 없이 로컬 실행 가능
	•	모델 파일을 ./models/에 미리 다운로드하여 오프라인(local only) 로딩 가능
	•	엔드포인트: POST /embed, GET /info, GET /health

⸻

## 1. 요구사항
	•	Python 3.12+ (권장)
	•	macOS / Linux 기준 안내
	•	(선택) GPU 사용 시 CUDA 환경

주의: 일부 Hugging Face 모델은 최초 다운로드/접근을 위해 HF 토큰이 필요할 수 있습니다.

⸻

## 2. 프로젝트 구조(예시)

```
embedding-service/
  app/
    main.py
    settings.py
    model.py
  requirements.txt
  run_local.sh
  download_model.sh
  .env        # optional
  models/     # 오프라인 모델 저장 위치
```

⸻

## 3. 환경 변수 (.env 예시)

프로젝트 루트에 .env를 만들면 run_local.sh가 자동으로 로드합니다.

```env
# Server
HOST=0.0.0.0
PORT=8100

# Model
MODEL_ID=google/embeddinggemma-300m
DEVICE=cpu              # cpu | cuda
NORMALIZE=true          # true | false

# Offline model storage
MODELS_DIR=./models
OFFLINE_ONLY=true       # true로 두면 온라인 접근 차단

# (필요한 경우만) Hugging Face Token
HF_TOKEN=hf_xxxxx
```

⸻

## 4. 모델을 로컬(models/)에 미리 다운로드

오프라인 로딩을 위해 먼저 모델을 저장합니다.
```bash
chmod +x download_model.sh
MODEL_ID=google/embeddinggemma-300m ./download_model.sh
```

다운로드 후 폴더 구조:
```
models/
  google__embeddinggemma-300m/
    (huggingface snapshot files...)
```
MODEL_ID의 /는 __로 치환되어 폴더명이 됩니다.

⸻

## 5. 로컬 실행 (Docker 없이)
```bash
chmod +x run_local.sh
./run_local.sh
```
	•	기본 포트: 8100
	•	개발 편의로 --reload 옵션이 활성화되어 있을 수 있습니다.

### 5.1 실행 확인
```bash
curl -s http://localhost:8100/health
```
정상 응답:
```json
{"ok": true}
```
### 5.2 임베딩 테스트

jq가 설치되어 있다면:
```bash
curl -s -X POST http://localhost:8100/embed \
  -H "Content-Type: application/json" \
  -d '{"texts":["안녕하세요","이것은 임베딩 테스트 문장입니다."]}' | jq '.dim, (.embeddings | length)'
```
벡터 일부만 확인:
```bash
curl -s -X POST http://localhost:8100/embed \
  -H "Content-Type: application/json" \
  -d '{"texts":["안녕하세요"]}' | jq '.embeddings[0][0:8]'
```

⸻

## 6. 오프라인(온라인 접속 차단) 로딩 보장

오프라인 전용으로 확실히 고정하려면 .env에 아래를 설정합니다.
```env 
OFFLINE_ONLY=true
MODELS_DIR=./models
```
이 모드에서는:
	•	모델 로딩이 로컬 폴더에서만 이뤄져야 하며
	•	./models/<MODEL_ID 변환 폴더>가 없으면 에러가 발생합니다.

오프라인 테스트는 네트워크를 끊고 재시작 후 /info, /embed가 동작하는지 확인하면 됩니다.

⸻

## 7. Docker 실행 (선택)
```bash
docker build -t embedding-service:local .
docker run --rm -p 8100:8100 \
  -e MODEL_ID=google/embeddinggemma-300m \
  -e DEVICE=cpu \
  -e OFFLINE_ONLY=true \
  -e MODELS_DIR=/app/models \
  -v "$(pwd)/models:/app/models" \
  embedding-service:local
```

⸻

## 8. 엔드포인트

### GET /health
	•	서버 상태 확인

### GET /info
	•	모델/차원/장치 정보 확인
```bash
curl -s http://localhost:8100/info | jq
```
### POST /embed
	•	임베딩 생성
```bash
curl -s -X POST http://localhost:8100/embed \
  -H "Content-Type: application/json" \
  -d '{"texts":["hello","world"]}'
```

⸻

## 9. 트러블슈팅

### 9.1 “model created with version X, your version is Y” 경고

Sentence-Transformers 버전 불일치로 뜨는 경고입니다.
	•	임베딩이 정상 생성되면 v1 테스트 단계에서는 보통 문제 없습니다.
	•	깔끔하게 맞추려면 sentence-transformers를 모델 제작 버전에 맞춰 올리는 것을 권장합니다.

### 9.2 모델 다운로드/접근 에러
	•	HF 토큰이 필요한 경우:
	•	.env에 HF_TOKEN=... 설정
	•	또는 export HF_TOKEN=...

### 9.3 포트 충돌
	•	.env 또는 실행 시 PORT 변경
```bash
export PORT=8101
./run_local.sh
```

⸻

## 10. 운영 팁 (권장)
	•	서버 시작 후 /info를 한 번 호출해 모델을 미리 로드(워밍업)하면 첫 요청 지연을 줄일 수 있습니다.
```bash
curl -s http://localhost:8100/info > /dev/null
```