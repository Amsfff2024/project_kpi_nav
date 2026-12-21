import asyncio,datetime,os,re,secrets,sys,tempfile,shutil,time
from pathlib import Path
from fastapi import FastAPI,Depends,HTTPException,Request
from fastapi.responses import FileResponse
from fastapi.security import HTTPBasic,HTTPBasicCredentials
from pydantic import BaseModel
from typing import Literal

BASE=Path(__file__).resolve().parent
password=os.environ.pop('RAN_PASSWORD','')
if len(password)<24 or not password.isascii() or not password.isprintable():
    raise RuntimeError('Set RAN_PASSWORD to a random ASCII secret of 24+ characters')
app=FastAPI(docs_url=None,redoc_url=None,openapi_url=None)
root=Path(tempfile.mkdtemp(prefix='ran-'))
jobs={}
running=set()
def auth(c:HTTPBasicCredentials=Depends(HTTPBasic())):
    if not secrets.compare_digest(c.password,password) or c.username!='ran':
        raise HTTPException(401,headers={'WWW-Authenticate':'Basic realm="RAN"'})
@app.middleware('http')
async def protect(request:Request,call_next):
    r=await call_next(request)
    r.headers.update({'Cache-Control':'private, no-store','X-Content-Type-Options':'nosniff','Referrer-Policy':'no-referrer','X-Frame-Options':'DENY'})
    if request.url.path.startswith('/file/'):
        r.headers['Content-Security-Policy']="sandbox allow-scripts allow-downloads; default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data: blob:; font-src data:; frame-ancestors 'none'"
    return r
@app.get('/health')
async def health():return {'ok':True}
@app.get('/')
async def home(_=Depends(auth)):return FileResponse(BASE/'index.html')

class Query(BaseModel):
    site:str
    mode:Literal['both','nav','flash']
def prune():
    for i,j in list(jobs.items()):
        if j['done'] and time.time()-j['created']>86400:
            shutil.rmtree(root/i,ignore_errors=True)
            del jobs[i]
async def work(i):
    j=jobs[i]
    try:
        for kind,script in [('nav','nav_alarm.py'),('flash','ran_flash.py')]:
            if j['mode'] not in ('both',kind):continue
            out=root/i/kind
            j['stage']='NAV + Alarm' if kind=='nav' else 'RAN Flash'
            cmd=[sys.executable,'-u',str(BASE/kind/script),j['site'],'--output-dir',str(out),'--no-open']
            if kind=='flash':cmd.append('--headless')
            try:
                p=await asyncio.create_subprocess_exec(*cmd,stdout=asyncio.subprocess.DEVNULL,stderr=asyncio.subprocess.DEVNULL)
                try:
                    code=await asyncio.wait_for(p.wait(),1800)
                finally:
                    if p.returncode is None:
                        p.kill()
                        await p.wait()
                if code or not list(out.glob('*.html')):raise ValueError()
                j['files'] += [kind+'/'+f.name for f in sorted(out.iterdir()) if f.suffix in ('.xlsx','.csv','.html') and not f.is_symlink()]
            except Exception:
                j['errors'].append(j['stage'])
    finally:
        j['done']=True
        j['stage']='Selesai' if not j['errors'] else 'Gagal pada '+', '.join(j['errors'])
@app.post('/jobs')
async def start(q:Query,request:Request,_=Depends(auth)):
    if request.headers.get('x-ran')!='1':raise HTTPException(403)
    prune()
    if running:raise HTTPException(409)
    if len(jobs)>=100:raise HTTPException(429)
    site=q.site.strip().upper()
    if not re.fullmatch('[A-Z0-9][A-Z0-9_-]{2,39}',site):raise HTTPException(422)
    i=secrets.token_hex(16)
    jobs[i]=dict(id=i,site=site,created=time.time(),mode=q.mode,stage='Mulai',done=False,files=[],errors=[])
    t=asyncio.create_task(work(i))
    running.add(t)
    t.add_done_callback(running.discard)
    return {'id':i}
@app.get('/jobs')
async def status(_=Depends(auth)):
    prune()
    return list(jobs.values())[::-1]
@app.get('/file/{i}/{kind}/{name}')
async def download(i:str,kind:str,name:str,_=Depends(auth)):
    prune()
    if i not in jobs or kind+'/'+name not in jobs[i]['files']:raise HTTPException(404)
    return FileResponse(root/i/kind/name,filename=name,content_disposition_type='inline' if name.endswith('.html') else 'attachment')
