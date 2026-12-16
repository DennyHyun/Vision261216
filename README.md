# 🏭 제조 품질 현황 대시보드

AI 비전검사 PoC(개념 검증) 단계에서 검사 모델의 판정 결과(OK/NG), 불량 유형 분포, 일별 추이를 직관적으로 모니터링하기 위한 Streamlit 웹 대시보드입니다.

## 주요 기능
- **CSV 데이터 업로드 및 샘플 내장:** 별도 파일 없이 즉시 테스트 가능하며, 사용자 CSV 업로드 및 샘플 CSV 다운로드 지원
- **핵심 KPI 요약:** 전체 검사 건수, 정상(OK), 불량(NG), 불량률(%) 실시간 집계
- **시각화 차트:** 날짜별 정상/불량 추이 선그래프 및 불량 유형별 막대그래프
- **최근 이력 조회:** 최신 검사 10건의 판정 결과(OK/NG 색상 구분) 및 신뢰도(Confidence) 확인

## CSV 파일 형식 예시
업로드하는 CSV 파일은 아래 5개 컬럼을 포함해야 합니다.
```csv
inspection_date,product_id,result,defect_type,confidence
2026-10-01,P001,OK,None,0.98
2026-10-01,P002,NG,Scratch,0.91
```

---

## 🚀 GitHub 업로드 및 Streamlit Community Cloud 배포 방법

### 1단계: GitHub 저장소(Repository) 생성 및 코드 업로드
1. [GitHub](https://github.com)에 로그인한 뒤 우측 상단 **`+` 버튼 → `New repository`**를 클릭합니다.
2. Repository name에 `quality-dashboard`를 입력하고, **Public**을 선택한 뒤 **`Create repository`**를 누릅니다.
3. VS Code 터미널(프로젝트 폴더 경로)에서 아래 명령어를 차례로 입력해 코드를 올립니다.
   ```bash
   git init
   git add app.py requirements.txt README.md
   git commit -m "Initial commit: 제조 품질 현황 대시보드"
   git branch -M main
   git remote add origin https://github.com/본인아이디/quality-dashboard.git
   git push -u origin main
   ```
   *(터미널 명령어가 익숙하지 않다면, GitHub 웹페이지의 `uploading an existing file` 링크를 눌러 `app.py`, `requirements.txt`, `README.md` 파일 3개를 마우스로 드래그해 올려도 동일합니다.)*

### 2단계: Streamlit Community Cloud 배포
1. [Streamlit Community Cloud](https://share.streamlit.io)에 접속해 **GitHub 계정으로 로그인**합니다.
2. 우측 상단의 **`Create app`** 버튼을 클릭합니다.
3. **`Yep, I have an app`**을 선택하고 아래와 같이 설정합니다.
   - **Repository:** `본인아이디/quality-dashboard` 선택
   - **Branch:** `main`
   - **Main file path:** `app.py`
4. **`Deploy!`** 버튼을 클릭하면 약 1~2분 후 전 세계 어디서나 접속 가능한 고유 웹 URL(`https://....streamlit.app`)이 생성됩니다.
