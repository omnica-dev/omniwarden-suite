import unittest, sys
sys.path.insert(0,"src")
from omniwarden.db import connect
from omniwarden import auth
from omniwarden.approvals import request_approval, decide, pending
class Core(unittest.TestCase):
    def setUp(self): self.c=connect(":memory:")
    def test_bootstrap_once_and_login(self):
        auth.bootstrap_admin(self.c,"alonza","correct horse battery")
        with self.assertRaises(ValueError): auth.bootstrap_admin(self.c,"x","correct horse battery")
        tok=auth.login(self.c,"alonza","correct horse battery"); self.assertEqual(auth.authenticate(self.c,tok),"alonza")
        with self.assertRaises(ValueError): auth.login(self.c,"alonza","wrong password here")
    def test_separation_of_duties(self):
        aid=request_approval(self.c,"verifyfirst","case#1","bookkeeper")
        with self.assertRaises(ValueError): decide(self.c,aid,"bookkeeper",True)
        self.assertEqual(decide(self.c,aid,"owner",True),"approved"); self.assertEqual(pending(self.c),[])
if __name__=="__main__": unittest.main()
