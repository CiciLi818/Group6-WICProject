import http.client, importlib.util, json, tempfile, threading, unittest
from pathlib import Path
spec=importlib.util.spec_from_file_location('tracker',Path(__file__).resolve().parents[1]/'server.py');app=importlib.util.module_from_spec(spec);spec.loader.exec_module(app)
class Tests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.temp=tempfile.TemporaryDirectory();app.DB=Path(cls.temp.name)/'test.sqlite3';app.init();cls.server=app.ThreadingHTTPServer(('127.0.0.1',0),app.Handler);cls.port=cls.server.server_address[1];threading.Thread(target=cls.server.serve_forever,daemon=True).start()
 @classmethod
 def tearDownClass(cls):cls.server.shutdown();cls.server.server_close();cls.temp.cleanup()
 def request(self,path,method='GET',data=None,cookie='',origin=None):
  c=http.client.HTTPConnection('127.0.0.1',self.port);headers={'Content-Type':'application/json','Cookie':cookie}
  if origin:headers['Origin']=origin
  c.request(method,path,json.dumps(data) if data is not None else None,headers);r=c.getresponse();body=r.read();result=(r.status,json.loads(body) if 'application/json' in r.getheader('Content-Type','') else body,r.getheader('Set-Cookie','').split(';')[0]);c.close();return result
 def account(self,name):
  status,_,cookie=self.request('/api/register','POST',{'email':name+'@example.com','name':name,'password':'sample-password-123'});self.assertEqual(status,200);return cookie
 def test_01_unauthenticated(self):self.assertEqual(self.request('/api/entries')[0],401)
 def test_02_account_isolation_and_edit(self):
  a=self.account('alice');b=self.account('bob');payload={'entryDate':'2026-01-01','pain':4,'flow':'light','symptoms':['headache']}
  self.assertEqual(self.request('/api/entries','POST',payload,a)[0],200);rows=self.request('/api/entries',cookie=a)[1];self.assertEqual(len(rows),1);self.assertEqual(self.request('/api/entries',cookie=b)[1],[])
  self.assertEqual(self.request('/api/entries/'+str(rows[0]['id']),'DELETE',{},b)[0],404)
  payload['pain']=2;self.request('/api/entries','POST',payload,a);rows=self.request('/api/entries',cookie=a)[1];self.assertEqual(len(rows),1);self.assertEqual(rows[0]['pain'],2)
  self.assertEqual(self.request('/api/entries/'+str(rows[0]['id']),'DELETE',{},a)[0],200);self.assertEqual(self.request('/api/entries',cookie=a)[1],[])
 def test_03_login_logout(self):
  cookie=self.account('charlie');self.assertEqual(self.request('/api/logout','POST',{},cookie)[0],200);self.assertEqual(self.request('/api/me',cookie=cookie)[0],401)
  self.assertEqual(self.request('/api/login','POST',{'email':'charlie@example.com','password':'wrong-password'})[0],401)
  self.assertEqual(self.request('/api/login','POST',{'email':'charlie@example.com','password':'sample-password-123'})[0],200)
 def test_04_validation_and_optional_scores(self):
  cookie=self.account('dana')
  for payload in [{'entryDate':'2026-02-30','pain':2},{'entryDate':'2999-01-01','pain':2},{'entryDate':'2026-01-01','pain':11},{'entryDate':'2026-01-01'},{'entryDate':'2026-01-01','symptoms':['fake'] }]:self.assertEqual(self.request('/api/entries','POST',payload,cookie)[0],400)
  self.assertEqual(self.request('/api/entries','POST',{'entryDate':'2026-01-01','flow':'spotting'},cookie)[0],200);self.assertIsNone(self.request('/api/entries',cookie=cookie)[1][0]['pain'])
 def test_05_delete_data_and_account(self):
  cookie=self.account('erin');self.request('/api/entries','POST',{'entryDate':'2026-01-01','pain':0},cookie);self.assertEqual(self.request('/api/data','DELETE',{},cookie)[0],400);self.request('/api/data','DELETE',{'confirm':True},cookie);self.assertEqual(self.request('/api/entries',cookie=cookie)[1],[]);self.request('/api/account','DELETE',{'confirm':True},cookie);self.assertEqual(self.request('/api/me',cookie=cookie)[0],401)
 def test_06_private_files_blocked(self):
  for path in ['/server.py','/data/tracker.sqlite3','/.git/config','/docs/CHARTS.md']:self.assertEqual(self.request(path)[0],404)
 def test_07_cross_origin_rejected(self):self.assertEqual(self.request('/api/logout','POST',{},origin='https://other.example')[0],403)
 def test_08_password_not_plaintext(self):
  self.account('frank')
  with app.connect() as db:
   row=db.execute('SELECT password,salt FROM users WHERE email=?',('frank@example.com',)).fetchone();self.assertNotEqual(row['password'],'sample-password-123');self.assertEqual(len(row['salt']),32)
if __name__=='__main__':unittest.main()
