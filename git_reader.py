"""Git 읽기만 수행. commit/add/reset/push/PR 생성 기능 없음."""
import os
from pathlib import Path
import subprocess
from safety import redact,sensitive_path

def git(repo:Path,*args:str)->str:
    env={**os.environ,'GIT_OPTIONAL_LOCKS':'0','GIT_TERMINAL_PROMPT':'0','GIT_PAGER':'cat'}
    env.pop('GIT_EXTERNAL_DIFF',None)
    result=subprocess.run(['git','--no-pager','-c','core.fsmonitor=false',*args],cwd=repo,env=env,capture_output=True,timeout=20)
    if result.returncode:raise ValueError('Git 명령을 읽지 못했습니다. 저장소 위치·접근 권한·Git 설치를 확인해주세요.')
    return result.stdout.decode('utf-8',errors='replace')

def collect(repo:Path,max_files:int=10,max_lines:int=200)->dict:
    git(repo,'rev-parse','--show-toplevel')
    status=git(repo,'status','--porcelain=v1','--untracked-files=normal')
    staged=git(repo,'diff','--cached','--name-only','-z','--no-ext-diff','--no-textconv')
    unstaged=git(repo,'diff','--name-only','-z','--no-ext-diff','--no-textconv')
    names=list(dict.fromkeys(n for n in (staged+unstaged).split('\0') if n))
    allowed=[n for n in names if not sensitive_path(n)][:max_files]
    chunks=[];count=0
    for name in allowed:
        for selector in [('--cached',),()]:
            diff=git(repo,'diff',*selector,'--no-ext-diff','--no-textconv','--unified=3','--',name)
            for line in redact(diff).splitlines():
                if count>=max_lines:break
                chunks.append(line[:1000]);count+=1
            if count>=max_lines:break
        if count>=max_lines:break
    return {'changed':bool(status),'files':redact('\n'.join(allowed)),'diff':'\n'.join(chunks),'limited':len(names)>len(allowed) or count>=max_lines,'file_count':len(allowed),'line_count':count}
