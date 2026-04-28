# BigQuery 동적 가격 조회 API

Google BigQuery에 저장된 렌터카 동적 가격 예측 결과를 실시간으로 서빙하는 FastAPI 서버입니다.  
두 가지 가격 모델(v3, v4)에 대한 엔드포인트를 각각 제공합니다.

## 구성

| 폴더 | 엔드포인트 | 설명 |
|------|-----------|------|
| `api/` | `GET /query_bigquery` | 5구간 가격 모델 v3 조회 |
| `api_mmq4_5p/` | `GET /dp_mmq4_5p_query` | 5구간 가격 모델 v4 조회 (cho/hal/jeong 구분) |

## 기술 스택

- FastAPI, Uvicorn
- Google Cloud BigQuery
- Pydantic
- Docker

## 설치

```bash
pip install -r api/requirements.txt
```

## 환경 변수 설정

```bash
cp .env.example .env
```

```env
GCP_PROJECT_ID=your-gcp-project-id
GCP_CREDENTIALS_PATH=/path/to/your/credentials.json
```

BigQuery 쿼리 내 `YOUR_GCP_PROJECT`를 실제 GCP 프로젝트 ID로 교체하세요.

## 실행

```bash
# v3 API
uvicorn api.api:app --reload --port 8000

# v4 API
uvicorn api_mmq4_5p.api_mmq4_5p:app --reload --port 8001
```

## Docker 배포

```bash
# credentials.json을 api/ 디렉토리에 넣은 후
docker build -t pricing-api ./api
docker run -d -p 8000:80 \
  -v $(pwd)/api/logs:/app/api/logs \
  -e GOOGLE_APPLICATION_CREDENTIALS=/app/credentials.json \
  pricing-api
```

## API 응답 예시

```json
{
  "data": [
    {
      "searchDate": "2024-01-15",
      "searchTime": "12",
      "startDate": "2024-01-20",
      "endDate": "2024-01-22",
      "entrpsNm": "업체명",
      "compCode": "C001",
      "vhcleNm": "아반떼",
      "revisedFlexibleAmount": 85000
    }
  ]
}
```

## 로그

일별 로테이션 로그가 `logs/` 폴더에 저장됩니다 (보관 기간 7~20일).
