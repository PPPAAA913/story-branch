"""Offline integration checks. Run with the project venv: python verify_cases.py <project-root>.
Only a temporary database and an ephemeral test user are used. No network calls.
"""
import asyncio, os, secrets, json, sys, tempfile, subprocess, hashlib
from pathlib import Path
from unittest.mock import patch
if not __debug__: raise RuntimeError("Run without -O to enable the assertions.")
if hasattr(sys.stdout, 'reconfigure'): sys.stdout.reconfigure(encoding='utf-8')
root = Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve()
assert (root/'studio/main.py').exists(), 'Supply the Story Branch source folder.'
sys.path.insert(0,str(root))
sys.dont_write_bytecode=True
for name in list(os.environ):
    if name.startswith(('STUDIO_', 'DEEPSEEK_')): os.environ.pop(name)
async def request(app, path, data=None, cookie=b'', status=200):
    method = 'GET' if data is None else 'POST'
    headers = [(b'host', b'127.0.0.1:8766'), (b'content-type', b'application/json'), (b'cookie', cookie)]
    scope = dict(type='http', asgi={'version': '3.0'}, http_version='1.1', method=method,
                 scheme='http', path=path, raw_path=path.encode(), query_string=b'',
                 headers=headers, server=('127.0.0.1',8766), client=('127.0.0.1',12345), root_path='')
    sent = []
    received = False

    async def receive():
        nonlocal received
        if received:
            await asyncio.Event().wait()
        received = True
        return dict(type='http.request', body=json.dumps(data).encode() if data else b'', more_body=False)

    async def send(event):
        sent.append(event)

    await asyncio.wait_for(app(scope, receive, send), 8)

    assert sent[0]['status'] == status, (path, sent[0]['status'],sent[-1].get('body'))
    payload = b''.join(item.get('body', b'') for item in sent)
    return json.loads(payload), dict(sent[0]['headers']).get(b'set-cookie', b'').split(b';')[0], sent[0]['status']

def head(p):
    b=p['branches'][0]
    v=next(v for v in p['versions'] if v['id']==b['head'])
    return v, dict(branch_id=b['id'], parent_id=v['id'])
def proof(p):
    v=head(p)[0]
    return (len(p['versions']), v['id'], v['stage_status']['brief'], hashlib.sha256(v['route']['documents']['brief']['text'].encode()).hexdigest())
async def check(phase):
    from studio.main import app,auth,workspace_gateway
    user='offline'
    password=os.environ.pop('SB_TEMP_PASSWORD')
    if phase==1: auth.provision([(user,'Check','member')],{user:password})
    _,cookie,_=await request(app,'/api/auth/login',dict(username=user,password=password))
    assert cookie
    url='/api/workspace/projects'
    async def go(path,data=None,status=200):
        r,_,code=await request(app,path,data,cookie,status)
        return r,code
    if phase==1:
        print('Story Branch',app.version,'| FastAPI via in-process ASGI | temporary SQLite',flush=True)
        brief="""## 目标地区与语言
A UK town. British English. Reference R114.
## 受众与题材
An adult audience. Workplace drama.
## 时长与制作约束
Three actors. Two locations. 75 seconds.
## 内容边界与待确认事项
No romance. Audience response untested."""
        p,create=await go(url,dict(title='Receipt check',brief=brief))
        path=url+'/'+p['id']
        assert len(p['versions'])==1
        p,code=await go(path+'/versions',dict(head(p)[1],action='confirm',stage='brief'))
        record=proof(p)
        assert record[0]==2 and record[2]=='confirmed' and head(p)[0]['route']['documents']['brief']['text']==brief
        print('T1 PASS | POST project (R114) + confirm brief | HTTP',create,'+',code,'| V2 confirmed')
        print('  INPUT  POST /api/workspace/projects  | title = Receipt check')
        print('  BRIEF ',brief.splitlines()[1])
        print('  NEXT   POST /versions  | action = confirm, stage = brief')
        print('  OUTPUT version count =',record[0],'| brief =',record[2])
        print('  SHA256',record[3])
        base=head(p)[1]
        cases=[('T2','edit','brief',dict(document='   '),400),('T3','publish','brief',{},400),('T4','chat','concept',dict(instruction='Propose three concepts.'),502)]
        workspace_gateway.configure(dict(mode='deepseek',api_key='offline-placeholder'))
        for tag,act,stage,extras,target in cases:
            with patch('studio.workspace.urlopen',side_effect=TimeoutError('simulated')) as call:
                error,status=await go(path+'/versions',dict(base,action=act,stage=stage,**extras),target)
                assert call.call_count==int(tag=='T4')
            after,_=await go(path)
            assert proof(after)==record and after['versions']==p['versions']
            print(tag,'PASS |',act,stage,{'T2':'(blank document)','T3':'(no route)','T4':'(simulated timeout)'}[tag],'| HTTP',status,'| V2 unchanged')
            print('  INPUT  action =',act,'| stage =',stage,'|',json.dumps(extras))
            print('  OUTPUT',error['detail'])
            print('  CHECK  gateway HTTP attempts =',call.call_count,'| saved versions =',len(after['versions']))
            print('  CHECK  full version history identical =',after['versions']==p['versions'])
        Path(os.environ['STUDIO_DB_PATH']).with_suffix('.json').write_text(json.dumps([path,record]))
    else:
        path,record=json.loads(Path(os.environ['STUDIO_DB_PATH']).with_suffix('.json').read_text())
        p,status=await go(path)
        assert list(proof(p))==record
        saved=head(p)[0]['route']['documents']['brief']['text']
        assert 'R114' in saved
        # Observe the exact upstream input to a new generation. The built-in offline
        # mode supplies the response so the check does not require provider access.
        assert workspace_gateway.mode=='demo'
        with patch.object(workspace_gateway,'generate',wraps=workspace_gateway.generate) as gateway:
            updated,code=await go(path+'/versions',dict(head(p)[1],action='chat',stage='concept',instruction='Propose three concepts.'))
            incoming=gateway.call_args.args[0]['upstream']['brief']
            assert incoming==saved
        v=head(updated)[0]
        assert v['provider']=='demo' and len(updated['versions'])==3 and v['stage_status']['concept']=='draft'
        print('T5 PASS | new Python process | GET',status,'| same V2 + same brief hash')
        print('  POST concept',code,'| confirmed upstream contains R114 | V3 draft (fixed sample)')
        print('  READ   SHA256',proof(p)[3])
        print('  INPUT  action = chat | stage = concept | Propose three concepts.')
        print('  CHECK  upstream brief equals saved text =',incoming==saved)
        print('  OUTPUT provider =',v['provider'],'| concept =',v['stage_status']['concept'])
        print('5/5 checks passed. No live provider calls. No production data.')
if __name__=='__main__':
    if len(sys.argv)==5 and sys.argv[2]=='--isolated':
        os.environ['STUDIO_DB_PATH']=sys.argv[3]
        asyncio.run(check(int(sys.argv[4])))
    else:
        with tempfile.TemporaryDirectory(prefix='sb_check_') as temp:
            env=dict(os.environ,SB_TEMP_PASSWORD=secrets.token_urlsafe(24))
            for phase in (1,2):
                subprocess.run([sys.executable,str(Path(__file__).resolve()),str(root),'--isolated',str(Path(temp)/'test.db'),str(phase)],env=env,check=True)
