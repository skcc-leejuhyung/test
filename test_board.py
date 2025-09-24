import http.client
import os
import tempfile
import unittest
from urllib.parse import urlencode

import app
from board import BoardStorage


class TestBoardStorage(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tempdir.name, "board.sqlite3")
        self.storage = BoardStorage(self.db_path)
        app.storage = self.storage

    def tearDown(self) -> None:
        self.tempdir.cleanup()

    def test_create_and_list_posts(self) -> None:
        first_id = self.storage.create_post("첫 글", "내용", "작성자")
        second_id = self.storage.create_post("두 번째", "또 다른 내용", "")

        posts = self.storage.list_posts()
        self.assertEqual(len(posts), 2)
        self.assertEqual({post.id for post in posts}, {first_id, second_id})
        self.assertEqual(posts[0].title, "두 번째")  # 최신 글이 먼저
        self.assertEqual(posts[1].author, "작성자")

    def test_get_post_returns_none_for_missing(self) -> None:
        self.assertIsNone(self.storage.get_post(999))

    def test_create_post_validates_fields(self) -> None:
        with self.assertRaises(ValueError):
            self.storage.create_post(" ", "내용")
        with self.assertRaises(ValueError):
            self.storage.create_post("제목", " ")


class TestBoardServer(unittest.TestCase):
    def setUp(self) -> None:
        self.tempdir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tempdir.name, "server.sqlite3")
        app.storage = BoardStorage(self.db_path)
        self.server = app.run_server(port=0)
        self.addCleanup(self.cleanup_server)

    def cleanup_server(self) -> None:
        if getattr(self, "server", None):
            self.server.shutdown()
            self.server.server_close()
        self.tempdir.cleanup()

    def make_request(self, method: str, path: str, body: str | None = None) -> http.client.HTTPResponse:
        connection = http.client.HTTPConnection(*self.server.server_address)
        headers = {}
        if body is not None:
            headers["Content-Type"] = "application/x-www-form-urlencoded"
        connection.request(method, path, body=body, headers=headers)
        response = connection.getresponse()
        response._body = response.read()
        connection.close()
        return response

    def read_body(self, response: http.client.HTTPResponse) -> str:
        return response._body.decode("utf-8")

    def test_http_flow_creates_and_lists_post(self) -> None:
        response = self.make_request("GET", "/")
        self.assertEqual(response.status, 200)
        self.assertIn("아직 게시글이 없습니다.", self.read_body(response))

        form_body = urlencode({"title": "테스트", "author": "작성자", "content": "본문"})
        response = self.make_request("POST", "/post/new", form_body)
        self.assertEqual(response.status, 303)
        self.assertEqual(response.getheader("Location"), "/?created=1")

        response = self.make_request("GET", "/")
        body = self.read_body(response)
        self.assertIn("테스트", body)
        self.assertIn("작성자", body)

        response = self.make_request("GET", "/post/1")
        self.assertEqual(response.status, 200)
        self.assertIn("본문", self.read_body(response))

    def test_http_form_validation(self) -> None:
        form_body = urlencode({"title": " ", "content": " "})
        response = self.make_request("POST", "/post/new", form_body)
        self.assertEqual(response.status, 400)
        body = self.read_body(response)
        self.assertIn("제목을 입력해주세요.", body)
        self.assertIn("내용을 입력해주세요.", body)


if __name__ == "__main__":
    unittest.main()
