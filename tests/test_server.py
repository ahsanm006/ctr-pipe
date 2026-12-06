import json
import os
import sys
import threading
import unittest
import urllib.error
import urllib.request
from http.server import HTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "app"))

from server import Handler

class TestHealth(unittest.TestCase):
	@classmethod
	def setUpClass(cls):
		cls.httpd = HTTPServer(("127.0.0.1", 0), Handler)
		cls.port = cls.httpd.server_address[1]
		cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
		cls.thread.start()

	@classmethod
	def tearDownClass(cls):
		cls.httpd.shutdown()
		cls.httpd.server_close()

	def get(self, path):
		url = "http://127.0.0.1:%d%s" % (self.port, path)
		return urllib.request.urlopen(url, timeout=5)

	def test_hlth_200_ok(self):
		with self.get("/health") as r:
			self.assertEqual(r.status, 200)
			body = json.loads(r.read())
		self.assertEqual(body["status"], "ok")

	def test_hlth_version(self):
		with self.get("/health") as r:
			body = json.loads(r.read())
		self.assertIn("version", body)

	def test_unknwnpath_404(self):
		with self.assertRaises(urllib.error.HTTPError) as ctx:
			self.get("/nope")
		self.assertEqual(ctx.exception.code, 404)
	def test_hlth_nameservice(self):
		with self.get("/health") as r:
			body = json.loads(r.read())
		self.assertEqual(body["service"], "health-svc")
