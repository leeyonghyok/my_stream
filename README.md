# 📊 고객 이탈 예측 시스템

LightGBM 기반의 통신사 고객 이탈 예측 Streamlit 앱입니다.

## 🚀 실행 방법

```bash
pip install -r requirements.txt
streamlit run app.py
```

## 📁 프로젝트 구조

```
my_app/
├── app.py              # 메인 실행 파일
├── requirements.txt    # 패키지 목록
└── README.md           # 프로젝트 설명
```

## 🔧 기능

- **사용자 모드**: 고객 정보 입력 → 실시간 이탈 확률 예측
- **관리자 모드**: 전체 고객 현황 및 모델 성능 대시보드

## 📦 주요 패키지

| 패키지 | 용도 |
|---|---|
| streamlit | 웹 앱 프레임워크 |
| pandas | 데이터 처리 |
| lightgbm | 이탈 예측 모델 |
| matplotlib | 시각화 |
