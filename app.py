from __future__ import annotations

import html
import os
import threading
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from board import BoardStorage

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE_PATH = os.path.join(BASE_DIR, "board.db")
storage = BoardStorage(DATABASE_PATH)


def render_layout(title: str, body: str) -> str:
    return f"""<!doctype html>
<html lang=\"ko\">
  <head>
    <meta charset=\"utf-8\" />
    <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\" />
    <title>{html.escape(title)}</title>
    <style>
      :root {{
        color-scheme: light dark;
        --primary: #3b82f6;
      }}
      body {{
        margin: 0;
        font-family: 'Noto Sans KR', system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
        background: #f4f4f5;
        color: #18181b;
      }}
      header {{
        background: var(--primary);
        color: #fff;
        padding: 1rem 1.5rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
      }}
      header a {{
        color: inherit;
        text-decoration: none;
        font-weight: 700;
        font-size: 1.25rem;
      }}
      main {{
        max-width: 800px;
        margin: 2rem auto;
        padding: 0 1rem 3rem;
      }}
      .card {{
        background: #fff;
        border-radius: 8px;
        padding: 1.5rem;
        box-shadow: 0 10px 30px rgba(15, 23, 42, 0.08);
        margin-bottom: 1.5rem;
      }}
      .button {{
        display: inline-block;
        padding: 0.5rem 1rem;
        border-radius: 6px;
        background: var(--primary);
        color: #fff;
        text-decoration: none;
        font-weight: 600;
      }}
      .button.secondary {{
        background: #a855f7;
      }}
      .flash {{
        background: #22c55e;
        color: #fff;
        padding: 0.75rem 1rem;
        border-radius: 6px;
        margin-bottom: 1rem;
      }}
      .error {{
        color: #dc2626;
        margin-top: 0.25rem;
        font-size: 0.9rem;
      }}
      input[type='text'], textarea {{
        width: 100%;
        padding: 0.75rem;
        border-radius: 6px;
        border: 1px solid #d4d4d8;
        font-size: 1rem;
        resize: vertical;
      }}
      textarea {{
        min-height: 180px;
      }}
      time {{
        color: #6b7280;
        font-size: 0.9rem;
      }}
      a {{
        color: var(--primary);
      }}
    </style>
  </head>
  <body>
    <header>
      <a href=\"/\">간단한 게시판</a>
      <a class=\"button\" href=\"/post/new\">글쓰기</a>
    </header>
    <main>
      {body}
    </main>
  </body>
</html>"""


def render_index(message: str | None = None) -> str:
    posts = storage.list_posts()
    cards = []
    cards.append(
        """<div class='card'>
        <h1>게시글 목록</h1>
        <p>간단한 게시판에 글을 남겨보세요.</p>
        <div class='actions'>
          <a class='button secondary' href='/post/new'>새 글 작성</a>
        </div>
      </div>"""
    )

    if message:
        cards.append(f"<div class='flash'>{html.escape(message)}</div>")

    if posts:
        for post in posts:
            content_preview = html.escape(post.content[:200])
            if len(post.content) > 200:
                content_preview += "..."
            cards.append(
                f"""<article class='card'>
                <header>
                  <h2><a href='/post/{post.id}'>{html.escape(post.title)}</a></h2>
                  <time datetime='{html.escape(post.created_at)}'>{html.escape(post.created_at)}</time>
                  <p>작성자: {html.escape(post.author)}</p>
                </header>
                <p>{content_preview}</p>
                <div class='actions'>
                  <a class='button' href='/post/{post.id}'>자세히 보기</a>
                </div>
              </article>"""
            )
    else:
        cards.append("<div class='card'><p>아직 게시글이 없습니다. 첫 글의 주인공이 되어보세요!</p></div>")

    return "\n".join(cards)


def render_form(form: dict[str, str], errors: dict[str, str]) -> str:
    error_html = lambda key: f"<p class='error'>{html.escape(errors[key])}</p>" if key in errors else ""
    return f"""<div class='card'>
      <h1>새 글 작성</h1>
      <form method='post'>
        <div>
          <label for='title'>제목</label>
          <input type='text' id='title' name='title' value='{html.escape(form.get('title', ''))}' required />
          {error_html('title')}
        </div>
        <div>
          <label for='author'>작성자 (선택)</label>
          <input type='text' id='author' name='author' value='{html.escape(form.get('author', ''))}' placeholder='익명' />
        </div>
        <div>
          <label for='content'>내용</label>
          <textarea id='content' name='content' required>{html.escape(form.get('content', ''))}</textarea>
          {error_html('content')}
        </div>
        <div class='actions'>
          <button class='button' type='submit'>등록하기</button>
          <a class='button secondary' href='/'>목록으로</a>
        </div>
      </form>
    </div>"""


def render_post(post_id: int) -> tuple[str, bool]:
    post = storage.get_post(post_id)
    if not post:
        return (
            "<div class='card'><p>게시글을 찾을 수 없습니다.</p>"
            "<div class='actions'><a class='button' href='/'>목록으로</a></div></div>",
            False,
        )

    content = "<br>".join(html.escape(line) for line in post.content.splitlines())
    return (
        f"""<article class='card'>
      <header>
        <h1>{html.escape(post.title)}</h1>
        <p>작성자: {html.escape(post.author)}</p>
        <time datetime='{html.escape(post.created_at)}'>작성일: {html.escape(post.created_at)}</time>
      </header>
      <div>
        <p>{content}</p>
      </div>
      <div class='actions'>
        <a class='button' href='/'>목록으로</a>
        <a class='button secondary' href='/post/new'>새 글 작성</a>
      </div>
    </article>""",
        True,
    )


class BoardRequestHandler(BaseHTTPRequestHandler):
    server_version = "SimpleBoard/1.0"

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path == "/":
            params = parse_qs(parsed.query)
            message = "" if not params.get("created") else "새 글이 등록되었습니다."
            body = render_index(message or None)
            self._respond_html(render_layout("간단한 게시판", body))
        elif parsed.path == "/post/new":
            form = {"title": "", "author": "", "content": ""}
            body = render_form(form, {})
            self._respond_html(render_layout("새 글 작성", body))
        elif parsed.path.startswith("/post/"):
            try:
                post_id = int(parsed.path.split("/")[2])
            except (ValueError, IndexError):
                self.send_error(HTTPStatus.NOT_FOUND, "잘못된 게시글입니다.")
                return
            body, found = render_post(post_id)
            status = HTTPStatus.OK if found else HTTPStatus.NOT_FOUND
            self._respond_html(render_layout("게시글 보기", body), status=status)
        else:
            self.send_error(HTTPStatus.NOT_FOUND, "페이지를 찾을 수 없습니다.")

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path != "/post/new":
            self.send_error(HTTPStatus.NOT_FOUND, "지원하지 않는 경로입니다.")
            return

        length = int(self.headers.get("Content-Length", "0"))
        data = self.rfile.read(length).decode("utf-8")
        form = {key: values[0] if values else "" for key, values in parse_qs(data).items()}
        title = form.get("title", "").strip()
        author = form.get("author", "").strip()
        content = form.get("content", "").strip()

        errors: dict[str, str] = {}
        if not title:
            errors["title"] = "제목을 입력해주세요."
        if not content:
            errors["content"] = "내용을 입력해주세요."

        if not errors:
            storage.create_post(title, content, author)
            self.send_response(HTTPStatus.SEE_OTHER)
            self.send_header("Location", "/?created=1")
            self.end_headers()
            return

        body = render_form({"title": title, "author": author, "content": content}, errors)
        self._respond_html(render_layout("새 글 작성", body), status=HTTPStatus.BAD_REQUEST)

    def log_message(self, format: str, *args: object) -> None:  # noqa: A003
        # 조용한 테스트 환경을 위해 기본 로그를 비활성화한다.
        return

    def _respond_html(self, html_body: str, status: HTTPStatus = HTTPStatus.OK) -> None:
        encoded = html_body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        self.wfile.write(encoded)


def run_server(host: str = "127.0.0.1", port: int = 8000) -> ThreadingHTTPServer:
    server = ThreadingHTTPServer((host, port), BoardRequestHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server


if __name__ == "__main__":
    print("서버를 http://127.0.0.1:8000 에서 시작합니다.")
    try:
        run_server()
        threading.Event().wait()
    except KeyboardInterrupt:
        print("\n서버를 종료합니다.")
