# ai interior

## 실행 방법

```bash
pip install -r requirements.txt
python app.py
```

혹은
아나콘다 프롬프트 실행
```
pip install virtualenv
mkdir creative
cd creative
virtualenv venv
```
venv 활성화 확인
```
venv\Scripts\activate
pip install flask
```

파일 다운로드 후 VS CODE에서 다운로드 받음 파일 오픈
오픈 후 app.py에 들어가서 마우스 우클릭 후 run python(Terminal) 클릭

브라우저에서 http://127.0.0.1:5000 접속.

## 사용자 흐름

HOME → 사진 업로드 → (AI 분석 로딩) → 평면도 확인 → 프롬프트 입력 → (AI 생성) → 결과 → 가구 클릭 → 상품 추천 Drawer

## 진행 단계

- **Phase 1 (와이어프레임)** — 기능 없는 HTML 뼈대
- **Phase 2 (디자인)** — variables.css 기반 색상(Primary #8B5E3C 등) / Pretendard 폰트 / 카드·버튼 스타일 적용
- **Phase 3 (동작)** — upload.js(드래그앤드롭/미리보기), loading.js(진행률 애니메이션), prompt.js(태그 자동입력), result.js(저장/공유), recommend.js(가구 클릭 → Drawer)
- **Phase 4 (AI 연동)** — Flask 라우트가 실제로 파일을 받아 저장하고, `ai_backend.py`가 이미지를 처리해 `static/generated/`에 결과를 저장. `database.py`가 가구 상품 mock DB 역할.

## Mock으로 처리된 부분 (실제 서비스 전환 시 교체 필요)

| 파일 | 현재 상태 | 실제 서비스에서 할 일 |
|---|---|---|
| `ai_backend.py` → `generate_interior_image()` | 업로드 사진에 PIL로 색감/밝기 보정만 적용 | SDXL/ControlNet 등 실제 이미지 생성 모델 API 호출로 교체 |
| `database.py` | Python dict 기반 가구 3종 | 실제 DB(PostgreSQL 등) + 상품 크롤링/제휴 API로 교체 |
| `get_floorplan_mock()` | 고정된 평면도 수치 반환 | 실제 공간 분석(depth estimation 등) 모델 결과로 교체 |
| 세션 저장 | Flask `session` (서버 재시작 시 초기화) | 로그인 연동 + DB에 사용자별 프로젝트 저장 |

## 폴더 구조

```
AI_Interior/
├── app.py              # Flask 라우트
├── ai_backend.py        # AI 이미지 생성 (mock)
├── database.py          # 가구/평면도 mock DB
├── requirements.txt
├── templates/
│   ├── layout.html, navbar.html, footer.html
│   ├── index.html, upload.html, loading.html
│   ├── floorplan.html, prompt.html, result.html
├── static/
│   ├── css/  (variables, style, navbar, home, upload, loading, prompt, result, recommend, responsive)
│   ├── js/   (upload, loading, prompt, result, recommend)
│   ├── uploads/    # 사용자가 올린 원본 사진
│   └── generated/  # AI가 생성한 결과 이미지
```
