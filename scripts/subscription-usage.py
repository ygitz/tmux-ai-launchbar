#!/usr/bin/env python3
import re, shutil, concurrent.futures, fcntl, json, os, time, urllib.request, urllib.error, subprocess, sys
from pathlib import Path
HOME=Path.home()
CACHE=HOME/'.cache/tmux-subscription-usage.json'
CACHE.parent.mkdir(parents=True, exist_ok=True)
VERSION=6
PROVIDERS=('Claude','Codex','agy','Muse')
def cli_usage(name):
    executable=shutil.which('agy')
    if not executable:
        candidate=HOME/'.local/bin/agy'
        if not candidate.exists():
            return {'error':'未インストール'}
        executable=str(candidate)
    result=subprocess.run([executable,'usage','--json'],capture_output=True,text=True,timeout=25)
    if result.returncode:
        return {'error':'取得失敗'}
    data=json.loads(result.stdout)
    if name=='agy':
        groups=(data.get('command') or {}).get('data',{}).get('groups',[])
        buckets=[b for g in groups for b in g.get('buckets',[]) if b.get('remaining_fraction') is not None]
        vals=[(1-b['remaining_fraction'])*100 for b in buckets]
        labels=[{'weekly':'週','daily':'日'}.get(b.get('window'),'') for b in buckets]
        return {'values':vals,'labels':labels} if vals else {'error':'取得不可'}
def muse_usage():
    executable=shutil.which('muse')
    if not executable:
        candidate=HOME/'.local/bin/muse'
        if not candidate.exists(): return {'error':'未インストール'}
        executable=str(candidate)
    result=subprocess.run([executable,'usage'],capture_output=True,text=True,timeout=25)
    if result.returncode: return {'error':'取得失敗'}
    percentages=re.findall(r'[0-9]+(?:[.][0-9]+)?%',result.stdout)
    if not percentages: return {'error':'データなし'}
    return {'text':' / '.join(percentages[:2])}

def claude_auth():
    if sys.platform == 'darwin':
        try:
            result=subprocess.run(['/usr/bin/security','find-generic-password',
                '-s','Claude Code-credentials','-w'], capture_output=True, text=True, timeout=20)
            if result.returncode == 0:
                return json.loads(result.stdout)['claudeAiOauth']
        except (subprocess.TimeoutExpired, ValueError, KeyError):
            pass
    path=Path(os.environ.get('CLAUDE_CONFIG_DIR',str(HOME/'.claude')))/'.credentials.json'
    if not path.exists():
        raise FileNotFoundError('Claude credentials unavailable')
    return json.loads(path.read_text())['claudeAiOauth']
def fetch(name):
    try:
        if name=='Muse':
            return muse_usage()
        if name=='agy':
            return cli_usage(name)
        if name=='Claude':
            auth=claude_auth()
            url='https://api.anthropic.com/api/oauth/usage'
            headers={'Authorization':'Bearer '+auth['accessToken'],'anthropic-beta':'oauth-2025-04-20','User-Agent':'claude-code/2.1'}
        else:
            auth=json.loads((HOME/'.codex/auth.json').read_text())['tokens']
            url='https://chatgpt.com/backend-api/wham/usage'
            headers={'Authorization':'Bearer '+auth['access_token'],'ChatGPT-Account-Id':auth['account_id'],'User-Agent':'codex-cli'}
        with urllib.request.urlopen(urllib.request.Request(url,headers=headers),timeout=12) as res:
            data=json.load(res)
        if name=='Claude':
            vals=[(data.get(k) or {}).get('utilization') for k in ('five_hour','seven_day')]
        else:
            limits=data.get('rate_limit') or {}
            vals=[(limits.get(k) or {}).get('used_percent') for k in ('primary_window','secondary_window')]
        return {'values':vals}
    except urllib.error.HTTPError as e:
        return {'error':'再ログイン' if e.code==401 else 'HTTP'+str(e.code)}
    except FileNotFoundError:
        return {'error':'認証なし'}
    except Exception as e:
        return {'error':type(e).__name__}
def read_cache():
    try: return json.loads(CACHE.read_text())
    except (OSError, ValueError): return {}

def render(cached):
    parts=[]
    for name in PROVIDERS:
        result=cached.get('results',{}).get(name,{'error':'取得中'})
        if 'text' in result:
            parts.append(name+' '+result['text']); continue
        if 'error' in result:
            parts.append(name+':'+result['error']); continue
        vals=['対象外' if v is None else str(round(v))+'%' for v in result['values']]
        labels=[{'週':'wk ', '日':'day '}.get(label,label) for label in result.get('labels',[])]
        vals=[(labels[i] if i<len(labels) else '')+v for i,v in enumerate(vals)]
        parts.append(name+' '+ '/'.join(vals))
    return ' | '.join(parts)

def render_compact(cached):
    parts=[]
    for name in PROVIDERS:
        result=cached.get('results',{}).get(name,{})
        if 'text' in result:
            text=result['text'].replace(' / ','/').replace('%/','/')
        elif 'values' in result:
            text='/'.join('—' if v is None else str(round(v)) for v in result['values'])+'%'
            if name=='agy' and result.get('labels')==['週']: text=' wk'+text
        else:
            text='—'
        parts.append(name+text)
    return ' '.join(parts)

def main():
    display=render_compact if '--compact' in sys.argv else render
    cached=read_cache()
    stale=cached.get('version') != VERSION or time.time()-cached.get('time',0)>300
    if '--cached' in sys.argv:
        if stale:
            subprocess.Popen([sys.executable,str(Path(__file__).resolve()),'--refresh'],
                stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                start_new_session=True)
        print(display(cached))
        return
    with open(str(CACHE)+'.lock','w') as lock:
        try: fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        except BlockingIOError:
            if '--refresh' not in sys.argv: print(display(read_cache()))
            return
        cached=read_cache()
        if cached.get('version') != VERSION or time.time()-cached.get('time',0)>300:
            with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
                results=dict(zip(PROVIDERS,pool.map(fetch,PROVIDERS)))
            cached={'version':VERSION,'time':time.time(),'results':results}
            temporary=CACHE.with_suffix('.tmp')
            fd=os.open(str(temporary),os.O_WRONLY|os.O_CREAT|os.O_TRUNC,0o600)
            with os.fdopen(fd,'w') as output: json.dump(cached,output)
            os.replace(temporary,CACHE)
        if '--refresh' not in sys.argv: print(display(cached))
if __name__=='__main__': main()
