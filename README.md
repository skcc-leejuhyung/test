# 간단한 게시판

Python 표준 라이브러리(`http.server`, `sqlite3`)만 사용해 구현한 간단한 게시판입니다. 웹 브라우저에서 글을 작성하고 목록 및 상세 화면을 확인할 수 있습니다.

## 실행 방법

1. 서버 실행

```bash
python app.py
```

웹 브라우저에서 <http://127.0.0.1:8000> 에 접속합니다.

## 테스트

단위 테스트와 간단한 HTTP 흐름 테스트는 `unittest` 기반으로 제공됩니다.

```bash
python -m unittest
```
