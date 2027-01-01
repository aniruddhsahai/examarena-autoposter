import os, sys, json, time, datetime, hashlib, requests
from zoneinfo import ZoneInfo
G='https://graph.facebook.com/v25.0'
E=os.environ.get
DRY=E('DRY_RUN')=='true'

def call(method,url,**kw):
    r=requests.request(method,url,timeout=300,**kw)
    if r.status_code>=300: raise RuntimeError(f'{r.status_code} {r.text[:600]}')
    return r
def fb(path,method='POST',**data):
    data['access_token']=E('FB_PAGE_TOKEN')
    return call(method,f'{G}/{path}',**({'params':data} if method=='GET' else {'data':data})).json()
def url(name):
    return f"https://raw.githubusercontent.com/{E('GITHUB_REPOSITORY')}/{E('GITHUB_REF_NAME','main')}/media/{name}"
def send_file(u,path):
    size=os.path.getsize(path)
    with open(path,'rb') as f:
        call('POST',u,data=f.read(),headers={'Authorization':'OAuth '+E('FB_PAGE_TOKEN'),'offset':'0','file_size':str(size)})
def wait(cid):
    for _ in range(60):
        s=fb(cid,'GET',fields='status_code,status')
        if s['status_code']=='FINISHED': return
        if s['status_code'] in ('ERROR','EXPIRED'): raise RuntimeError(s)
        time.sleep(10)
    raise RuntimeError('Instagram processing timed out')

def instagram(p):
    ig=fb(E('FB_PAGE_ID'),'GET',fields='instagram_business_account')['instagram_business_account']['id']
    if p['type']=='carousel':
        kids=[fb(f'{ig}/media',image_url=url(n),is_carousel_item='true')['id'] for n in p['images']]
        for k in kids: wait(k)
        cid=fb(f'{ig}/media',media_type='CAROUSEL',children=','.join(kids),caption=p['caption'])['id']
    else:
        c=fb(f'{ig}/media',media_type='REELS',upload_type='resumable',caption=p['caption'])
        send_file(c['uri'],'media/'+p['video']); cid=c['id']
    wait(cid)
    return fb(f'{ig}/media_publish',creation_id=cid)['id']

def facebook(p):
    page=E('FB_PAGE_ID')
    if p['type']=='carousel':
        ids=[fb(f'{page}/photos',url=url(n),published='false')['id'] for n in p['images']]
        media={f'attached_media[{i}]':json.dumps({'media_fbid':x}) for i,x in enumerate(ids)}
        return fb(f'{page}/feed',message=p['caption'],**media)['id']
    s=fb(f'{page}/video_reels',upload_phase='start')
    send_file(s['upload_url'],'media/'+p['video'])
    fb(f'{page}/video_reels',upload_phase='finish',video_id=s['video_id'],video_state='PUBLISHED',description=p['caption'])
    return s['video_id']

def youtube(p):
    tok=call('POST','https://oauth2.googleapis.com/token',data={'client_id':E('YT_CLIENT_ID'),'client_secret':E('YT_CLIENT_SECRET'),'refresh_token':E('YT_REFRESH_TOKEN'),'grant_type':'refresh_token'}).json()['access_token']
    body={'snippet':{'title':p['title'],'description':p['caption'],'categoryId':'27'},
          'status':{'privacyStatus':'public','selfDeclaredMadeForKids':False,'containsSyntheticMedia':p['ai']}}
    start=call('POST','https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status',
               headers={'Authorization':'Bearer '+tok,'X-Upload-Content-Type':'video/mp4'},json=body)
    with open('media/'+p['video'],'rb') as f:
        return call('PUT',start.headers['Location'],data=f.read(),headers={'Authorization':'Bearer '+tok,'Content-Type':'video/mp4'}).json()['id']

# GitHub can start hours late, so a run before noon IST still counts as the previous day
today=E('POST_DATE') or (datetime.datetime.now(ZoneInfo('Asia/Kolkata'))-datetime.timedelta(hours=12)).date().isoformat()
done=json.load(open('posted.json'))
failed=False
for p in json.load(open('queue.json')):
    if p['date']!=today: continue
    bad=[n for n,h in p['sha256'].items() if not os.path.exists('media/'+n) or hashlib.sha256(open('media/'+n,'rb').read()).hexdigest()!=h]
    if bad: print('BLOCKED, wrong or missing files:',bad); failed=True; continue
    for name,fn,need in [('instagram',instagram,['FB_PAGE_ID','FB_PAGE_TOKEN']),('facebook',facebook,['FB_PAGE_ID','FB_PAGE_TOKEN']),('youtube',youtube,['YT_CLIENT_ID','YT_CLIENT_SECRET','YT_REFRESH_TOKEN'])]:
        key=f'{today}:{name}'
        if key in done: print(key,'already posted'); continue
        if DRY: print('DRY RUN would post',key,p['title']); continue
        if not all(E(n) for n in need): print(key,'skipped: secrets not set'); continue
        try:
            done[key]=fn(p); print(key,'posted',done[key]); json.dump(done,open('posted.json','w'),indent=1)
        except Exception as e:
            failed=True; print(key,'FAILED',e)
sys.exit(1 if failed else 0)
