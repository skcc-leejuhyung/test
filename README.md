# 간단한 회원 관리 도구

이 저장소는 파일 기반 SQLite 데이터베이스를 활용해 간단한 회원 관리 기능을 제공합니다. 
`MemberService`를 통해 회원 등록, 조회, 수정, 삭제 기능을 사용할 수 있으며 간단한 
커맨드라인 도구(`cli.py`)도 포함되어 있습니다.

## 요구 사항

* Python 3.11 이상
* 추가 외부 라이브러리는 필요하지 않습니다.

## 가상 환경 설정 (선택 사항)

```bash
python -m venv .venv
source .venv/bin/activate
```

## 테스트 실행

```bash
pip install -r requirements-dev.txt  # pytest 설치 (필요 시)
pytest
```

> 이 저장소에는 기본적으로 `pytest`가 포함된 개발용 요구 사항 파일이 없습니다. 
> 이미 pytest가 설치되어 있다면 위 명령은 생략할 수 있습니다.

## 사용 방법

### 회원 등록

```bash
python cli.py add "홍길동" hong@example.com
```

### 회원 목록 보기

```bash
python cli.py list
```

### 특정 회원 조회

```bash
python cli.py get 1
```

### 회원 정보 수정

```bash
python cli.py update 1 --name "임꺽정" --email lim@example.com
```

### 회원 삭제

```bash
python cli.py delete 1
```

## 모듈 사용 예시

```python
from members.service import MemberService

service = MemberService()
member = service.register_member("홍길동", "hong@example.com")
print(member.id, member.email)
```
