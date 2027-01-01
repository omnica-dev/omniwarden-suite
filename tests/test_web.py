import unittest, sys, json, threading, urllib.request
sys.path.insert(0,"src")
from omniwarden.config import Config
from omniwarden.web import make_handler
from http.server import ThreadingHTTPServer
class Web(unittest.TestCase):
    def test_health_and_hub(self):
        srv=ThreadingHTTPServer(("127.0.0.1",0),make_handler(Config(db_path=":memory:")))
        threading.Thread(target=srv.serve_forever,daemon=True).start()
        port=srv.server_address[1]
        health=json.load(urllib.request.urlopen(f"http://127.0.0.1:{port}/health")); self.assertEqual(health["tools"],10)
        hub=urllib.request.urlopen(f"http://127.0.0.1:{port}/").read().decode(); self.assertIn("VerifyFirst",hub)
        srv.shutdown()
if __name__=="__main__": unittest.main()
