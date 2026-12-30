"""Tests every route and stream of the API on the running canvas: python3 review.py (about 70 s)."""
import http.client, threading, time, json, os, glob, re, sys
H,PORT=os.environ.get('CANVAS_HOST'),int(os.environ.get('CANVAS_PORT',18453))  # an address with https; without it, this machine
def con(): return http.client.HTTPSConnection(H,PORT,timeout=40) if H else http.client.HTTPConnection('127.0.0.1',PORT,timeout=40)
def r(m,p,b=None,h={}):
    c=con(); c.request(m,p,b.encode() if isinstance(b,str) else b,{**({'X-Canvas':'1'} if m=='POST' else {}),**h}); q=c.getresponse(); return q.status,q.read()
def P(n,a,b=''): return r('POST',f'/frames/{n}/{a}',b)
bad=0
def ok(t,got,want):
    global bad; g=got[0] if isinstance(got,tuple) else got; good=g==want; bad+=not good; print('ok ' if good else 'BAD',t,'' if good else (got,want))
class L:
    def __init__(s,path,h={}):
        s.ev=[]; s.raw=[]; threading.Thread(target=s.go,args=(path,h),daemon=True).start(); time.sleep(.6)
    def go(s,path,h):
        c=con(); c.request('GET',path,headers=h); q=c.getresponse(); s.status=q.status; cur=[]
        try:
            while True:
                l=q.readline()
                if not l: s.ev.append(['CLOSED']); return
                l=l.decode().rstrip('\n'); s.raw.append(l)
                if l.startswith(':'): continue
                if l: cur.append(l)
                elif cur: s.ev.append(cur); cur=[]
        except Exception as e: s.ev.append(['ERR '+repr(e)])
live=L('/live'); up=L('/updates/live')
last=json.loads(r('GET','/updates')[1])[-1]['id']
A='teste-api'
ok('html before begin',P(A,'html','x'),404); ok('end before begin',P(A,'end'),404); ok('place unknown',P(A,'place','3 3'),404); ok('take unknown',P(A,'take','B'),404); ok('no ghost',A.encode() in r('GET','/frames')[1],False)
ok('begin',P(A,'begin','t'),200); ok('second begin',P(A,'begin','u'),409); ok('restore while drawing',P(A,'restore'),409)
ok('1 MB',P(A,'html','x'*1048576),200); time.sleep(1); ok('live survives 1 MB',live.ev[-1][0],'event: html')
ok('bad utf8',P(A,'html',b'\xff'),400); ok('fail unsaved',P(A,'fail','why'),200); ok('gone',r('GET','/frames/'+A),404)
P(A,'begin'); ok('remove unsaved',P(A,'remove'),200)
P(A,'begin','t'); P(A,'place','400 300'); P(A,'html','<h1>um</h1>'); P(A,'end'); ok('html after end',P(A,'html','x'),409); ok('empty note',P(A,'note','a\n '),400)
time.sleep(2.5); ok('shot',r('GET',f'/frames/{A}/shot.png'),200); P(A,'place','500 700'); ok('old shot gone',r('GET',f'/frames/{A}/shot.png'),404); time.sleep(3); d=r('GET',f'/frames/{A}/shot.png')[1]; ok('new shot size',(int.from_bytes(d[16:20],'big'),int.from_bytes(d[20:24],'big'))==(500,700),True)
P(A,'note','<h1> um\nmude\nisto'); ok('reply before take',P(A,'reply','oi'),409); t=P(A,'take','Ana')[1].decode(); print('   ',t.strip()); l=r('GET','/comments')[1].decode(); print('   ',l.strip()); ok('who and id',bool(re.search(r'\ttaken\t<h1> um\tmude isto\tAna\t\d+\n',l)),True)
F=os.environ.get('CANVAS_STATE','canvas/.state').rstrip('/')+'/'
f=glob.glob(F+A+'.*.taken')[0]; s=open(f).read(); open(f,'w').write(re.sub(r'^\d+',str(time.time_ns()-601*10**9),s)); time.sleep(11.5)
# An agent that listens may take it again at once, so look at the event, not at the state.
ok('release event',any(e[0]=='event: release' for e in live.ev),True)
P(A,'take','Ana'); time.sleep(10.5); ok('not released early',b'\ttaken\t' in r('GET','/comments')[1],True); ok('reply',P(A,'reply','Feito.'),200); ok('closed',r('GET','/comments')[1]==b'',True)
B='teste-api-b'; P(B,'begin'); P(B,'html','x'); P(B,'end'); P(A,'note','<h1>\num'); P(A,'note','<h1>\ndois'); P(B,'note','<p>\ntrês')
ok('ack without name',r('POST','/comments/ack',''),400); g=r('POST','/comments/ack','Ana')[1].decode().splitlines(); ok('ack takes the whole batch',len(g),3); ok('second ack gets nothing',r('POST','/comments/ack','Outro')[1],b'')
P(B,'remove'); P(A,'remove'); time.sleep(.5)
u=json.loads(r('GET','/updates')[1]); ok('no picture of a frame that left',[x for x in u if x['frame']==A and x['shot']],[])
got=[json.loads(e[2][6:])['id'] for e in up.ev]; ok('updates live complete',got==list(range(last+1,u[-1]['id']+1)),True); print('   ',up.ev[-1])
a=L(f'/updates/{last}/live'); b=L('/updates/live',{'Last-Event-ID':str(last)}); time.sleep(1)
for n,x in (('since',a),('Last-Event-ID',b)): ok('replay '+n,[json.loads(e[2][6:])['id'] for e in x.ev]==list(range(last+1,u[-1]['id']+1)),True)
g=lambda u: r('GET',u)[1].decode()
ok('components',len(json.loads(g('/components')))>=22,True); ok('no component',r('GET','/components/nao-ha'),404); ok('bad component name',r('GET','/components/..%2Fmain'),400)
ok('default',"Pronto" in g('/components/badge'),True); ok('text is escaped','&lt;b&gt;ol\u00e1 &amp; 1' in g('/components/badge?text=%3Cb%3Eol%C3%A1+%26+1'),True)
ok('tone and theme','#991b1b' in g('/components/badge?tone=danger&theme=light'),True); ok('items',g('/components/menu?items=a,b').count('padding:8px'),2); ok('scale','zoom:2' in g('/components/badge?scale=2'),True)
ok('nothing left to fill',[x['name'] for x in json.loads(g('/components')) if '{{' in g(x['url'])],[])
ok('add without header',con().request('POST','/components/teste-api',b'x'),None); ok('add',r('POST','/components/teste-api','<b>{{text|oi}}</b>'),200); ok('added',g('/components/teste-api?text=eu'),'<b>eu</b>\n'); ok('take away',r('POST','/components/teste-api',''),200); ok('gone',r('GET','/components/teste-api'),404)
ok('mermaid','<svg' in g('/mermaid?code=flowchart%20LR%0A%20A--%3EB'),True); ok('bad mermaid',r('GET','/mermaid?code=nada'),400); ok('mermaid body',r('POST','/mermaid','pie\n "a" : 1\n'),200)
P(A,'begin'); c=con(); n=len(live.ev)
for i in range(300): c.request('POST',f'/frames/{A}/html',b'<i>1</i>',{'X-Canvas':'1'}); c.getresponse().read()
time.sleep(1); ok('300 pieces in order',[e[1].split()[-1] for e in live.ev[n:] if e[0]=='event: html']==[str(i+1) for i in range(300)],True); P(A,'end'); P(A,'remove')
time.sleep(17); ok('heartbeat',any(l.startswith(':') for l in live.raw[-3:]),True); ok('still open',live.ev[-1][0]!='CLOSED',True); print('BAD:',bad); sys.exit(bad>0)
