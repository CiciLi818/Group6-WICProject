"""Local development server. Python 3.9+, no external packages."""
import hashlib, hmac, json, os, re, secrets, sqlite3, time
from datetime import date
from http.cookies import SimpleCookie
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from pathlib import Path
from urllib.parse import urlparse
ROOT=Path(__file__).resolve().parent
DB=Path(os.environ.get('TRACKER_DB', str(ROOT/'data'/'tracker.sqlite3')))
SYMPTOMS=['cramps','headache','fatigue','bloating','nausea','acne','breast tenderness','back pain','trouble sleeping','anxiety','other']
def connect():
    db=sqlite3.connect(DB); db.row_factory=sqlite3.Row; db.execute('PRAGMA foreign_keys=ON'); return db
def init():
    DB.parent.mkdir(parents=True,exist_ok=True)
    with connect() as db: db.executescript('''CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY,email TEXT UNIQUE NOT NULL,name TEXT NOT NULL,salt TEXT NOT NULL,password TEXT NOT NULL); CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY,user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,expires REAL); CREATE TABLE IF NOT EXISTS entries(id INTEGER PRIMARY KEY,user_id INTEGER REFERENCES users(id) ON DELETE CASCADE,entry_date TEXT NOT NULL,payload TEXT NOT NULL,UNIQUE(user_id,entry_date));''')
    os.chmod(DB,0o600)
def digest(password,salt):return hashlib.pbkdf2_hmac('sha256',password.encode(),bytes.fromhex(salt),300000).hex()
def validate(data):
    d=data.get('entryDate','')
    try:
        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}',d): raise ValueError()
        date.fromisoformat(d)
    except (ValueError,TypeError):raise ValueError('Choose a valid date.')
    # The client supplies its local day to the date picker; server checks its local day too.
    if d>date.today().isoformat():raise ValueError('Future dates cannot be logged.')
    out={'entryDate':d}
    for key,maximum in [('pain',10),('mood',5),('energy',5)]:
        v=data.get(key)
        if v in ('',None):out[key]=None;continue
        if type(v) is not int or not (0 if key=='pain' else 1)<=v<=maximum:raise ValueError('Invalid '+key+' score.')
        out[key]=v
    flow=data.get('flow','');
    if flow not in ['', 'none','spotting','light','medium','heavy']:raise ValueError('Choose a valid flow.')
    out['flow']=flow
    symptoms=data.get('symptoms',[])
    if not isinstance(symptoms,list) or any(s not in SYMPTOMS for s in symptoms):raise ValueError('Invalid symptom choice.')
    out['symptoms']=sorted(set(symptoms))
    notes=data.get('notes','')
    if not isinstance(notes,str) or len(notes)>1000:raise ValueError('Notes must be at most 1,000 characters.')
    out['notes']=notes.strip()
    if all(out[k] in ('',None,[]) for k in ['pain','mood','energy','flow','symptoms','notes']):raise ValueError('Add at least one observation before saving.')
    return out
class Handler(BaseHTTPRequestHandler):
    def log_message(self,*args):pass
    def send(self,status,data,cookie=None):
        raw=json.dumps(data).encode();self.send_response(status);self.send_header('Content-Type','application/json');self.send_header('Content-Length',str(len(raw)));self.send_header('Cache-Control','no-store');self.send_header('X-Content-Type-Options','nosniff')
        if cookie:self.send_header('Set-Cookie',cookie)
        self.end_headers();self.wfile.write(raw)
    def do_GET(self):self.handle_request()
    def do_POST(self):self.handle_request()
    def do_DELETE(self):self.handle_request()
    def handle_request(self):
        path=urlparse(self.path).path
        if path.startswith('/api/'):
            try:self.api(path)
            except ValueError as e:self.send(400,{'error':str(e)})
            except Exception:self.send(500,{'error':'Something went wrong. Please try again.'})
            return
        if self.command!='GET':return self.send(405,{'error':'Method not allowed.'})
        allowed={'/','/index.html','/css/styles.css','/js/app.js','/js/charts.js','/charts-tests.html','/js/charts.test.js','/js/chart-test-runner.js','/login.html','/register.html','/check-in.html','/calendar.html','/trends.html'}
        if path not in allowed:return self.send(404,{'error':'Not found.'})
        file=ROOT/('index.html' if path=='/' else path.lstrip('/'))
        self.send_response(200);self.send_header('Content-Type',{'html':'text/html; charset=utf-8','css':'text/css','js':'text/javascript'}[file.suffix[1:]]);self.send_header('X-Content-Type-Options','nosniff');self.send_header('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data:; frame-ancestors 'none'; base-uri 'self'; form-action 'self'");self.end_headers();self.wfile.write(file.read_bytes())
    def api(self,path):
        data={}
        if self.command in ['POST','DELETE']:
            if self.headers.get('Content-Type','').split(';')[0]!='application/json':return self.send(415,{'error':'JSON required.'})
            origin=self.headers.get('Origin')
            if origin and origin!='http://'+self.headers.get('Host',''):return self.send(403,{'error':'Request origin rejected.'})
            length=int(self.headers.get('Content-Length','0'))
            if length>16384:return self.send(413,{'error':'Request too large.'})
            try:data=json.loads(self.rfile.read(length) or b'{}')
            except Exception:raise ValueError('Invalid request.')
            if not isinstance(data,dict):raise ValueError('Invalid request.')
        cookie=SimpleCookie();cookie.load(self.headers.get('Cookie',''));token=cookie['session'].value if 'session' in cookie else '';token_hash=hashlib.sha256(token.encode()).hexdigest()
        with connect() as db:
            user=db.execute('SELECT users.id,users.name,users.email FROM users JOIN sessions ON users.id=sessions.user_id WHERE token=? AND expires>?',(token_hash,time.time())).fetchone()
            if path in ['/api/register','/api/login'] and self.command=='POST':
                email=str(data.get('email','')).strip().lower();password=str(data.get('password',''));name=str(data.get('name','')).strip()
                if not re.fullmatch(r'[^\s@]+@[^\s@]+\.[^\s@]+',email) or len(email)>254:raise ValueError('Enter a valid email address.')
                if not 10<=len(password)<=128:raise ValueError('Use a password between 10 and 128 characters.')
                if path.endswith('register'):
                    if not name or len(name)>60:raise ValueError('Enter a name up to 60 characters.')
                    salt=secrets.token_hex(16)
                    try:db.execute('INSERT INTO users(email,name,salt,password) VALUES(?,?,?,?)',(email,name,salt,digest(password,salt)))
                    except sqlite3.IntegrityError:raise ValueError('Unable to register this email. Try logging in.')
                record=db.execute('SELECT * FROM users WHERE email=?',(email,)).fetchone()
                if not record or not hmac.compare_digest(record['password'],digest(password,record['salt'])):return self.send(401,{'error':'Email or password is incorrect.'})
                token=secrets.token_urlsafe(32);db.execute('DELETE FROM sessions WHERE expires<?',(time.time(),));db.execute('INSERT INTO sessions VALUES(?,?,?)',(hashlib.sha256(token.encode()).hexdigest(),record['id'],time.time()+86400))
                return self.send(200,{'name':record['name'],'email':record['email']},'session='+token+'; HttpOnly; SameSite=Strict; Path=/; Max-Age=86400')
            if path=='/api/logout' and self.command=='POST':
                db.execute('DELETE FROM sessions WHERE token=?',(token_hash,));return self.send(200,{},'session=; HttpOnly; SameSite=Strict; Path=/; Max-Age=0')
            if not user:return self.send(401,{'error':'Please log in to continue.'})
            uid=user['id']
            if path=='/api/me' and self.command=='GET':return self.send(200,{'name':user['name'],'email':user['email']})
            if path=='/api/entries' and self.command=='GET':
                rows=db.execute('SELECT id,payload FROM entries WHERE user_id=? ORDER BY entry_date',(uid,)).fetchall();return self.send(200,[dict(json.loads(r['payload']),id=r['id']) for r in rows])
            if path=='/api/entries' and self.command=='POST':
                entry=validate(data);db.execute('INSERT INTO entries(user_id,entry_date,payload) VALUES(?,?,?) ON CONFLICT(user_id,entry_date) DO UPDATE SET payload=excluded.payload',(uid,entry['entryDate'],json.dumps(entry)));return self.send(200,{'saved':True})
            if path.startswith('/api/entries/') and self.command=='DELETE':
                cur=db.execute('DELETE FROM entries WHERE id=? AND user_id=?',(path.rsplit('/',1)[1],uid));return self.send(200 if cur.rowcount else 404,{'deleted':bool(cur.rowcount)})
            if path in ['/api/data','/api/account'] and self.command=='DELETE':
                if data.get('confirm') is not True:raise ValueError('Confirmation required.')
                if path=='/api/data':db.execute('DELETE FROM entries WHERE user_id=?',(uid,))
                else:db.execute('DELETE FROM users WHERE id=?',(uid,))
                return self.send(200,{'deleted':True})
            self.send(404,{'error':'Not found.'})
if __name__=='__main__':
    init();port=int(os.environ.get('PORT','8000'));print('Open http://127.0.0.1:'+str(port),flush=True);ThreadingHTTPServer(('127.0.0.1',port),Handler).serve_forever()
