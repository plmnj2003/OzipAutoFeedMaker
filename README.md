# OzipAutoFeedMaker

오늘의집 게시물을 AI가 자동으로 생성해주는 웹 앱입니다.  
사진을 업로드하면 Claude Vision API가 분석해서 제목, 본문, 해시태그를 작성해줍니다.

---

## 주요 기능

- 사진 업로드 (클릭 또는 드래그 앤 드롭)
- Claude AI가 오늘의집 스타일 게시물 자동 생성
- 미션 필수 해시태그 동적 관리 (추가 / 삭제)
- 결과 복사 버튼

---

## 파일 구성

| 파일 | 설명 |
|---|---|
| `web_app.py` | Flask 웹 서버 (API 포함) |
| `ohouse_post_generator.py` | CLI 버전 (터미널에서 직접 실행) |
| `templates/index.html` | 웹 UI |

---

## 실행 방법

### 1. 패키지 설치

```bash
pip install flask anthropic
```

### 2. API 키 설정

```bash
export ANTHROPIC_API_KEY='your-api-key'
```

### 3. 웹 서버 실행

```bash
python3 web_app.py
```

브라우저에서 `http://localhost:5000` 접속

### 4. 서버 종료

```bash
lsof -ti :5000 | xargs kill -9
```

---

## CLI 버전

```bash
python3 ohouse_post_generator.py ./my_photo.jpg
```

---

## 출력 형식

```
📌 제목
파스텔 브런치의 감성 플레이팅

✏️ 본문
따뜻한 햇살 아래 준비한 브런치 플레이팅...

🏷️ 해시태그
#플레이팅장인 #오홈스토랑 #브런치 #홈카페 ...
```
