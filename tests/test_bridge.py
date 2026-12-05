import json
import threading
import unittest
from http.client import HTTPConnection

from bridge import Bridge, Handler


class BridgeTest(unittest.TestCase):
    def test_capture_is_scoped_and_queryable(self):
        with Bridge(("127.0.0.1", 0), Handler) as server:
            worker = threading.Thread(target=server.serve_forever)
            worker.start()
            client = HTTPConnection("127.0.0.1", server.server_port, timeout=5)
            checks = {"main_heading": True, "submit_button": True, "labelled_input": False}
            alternate_page = {"url": "https://example.com", **checks}
            headers = {"Content-Type": "application/json", "Origin": "chrome-extension://" + "a" * 32}

            def request(method, path, body=None, headers=None):
                client.request(method, path, None if body is None else json.dumps(body), headers or {})
                response = client.getresponse()
                return response.status, json.loads(response.read())

            try:
                self.assertEqual(request("GET", "/snapshot"), (200, {"snapshot": None}))
                self.assertEqual(request("POST", "/snapshot", checks)[0], 403)
                self.assertEqual(request("POST", "/snapshot", alternate_page, headers)[0], 400)
                self.assertEqual(request("POST", "/snapshot", checks, headers)[0], 200)
                self.assertEqual(request("GET", "/snapshot"), (200, {"snapshot": checks}))
                self.assertEqual(request("GET", "/health"), (200, {"ready": True, "captured": True}))
            finally:
                client.close()
                server.shutdown()
                worker.join()
