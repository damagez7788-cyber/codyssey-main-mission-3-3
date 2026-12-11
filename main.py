"""API 전송은 --send를 명시한 경우만 수행하며 기본 동작은 마스킹된 자료 확인."""
import argparse
import json
import os
from pathlib import Path
import sys
from git_reader import collect
from ai_client import request_draft, validate_draft, render

DEFAULT_MODEL = 'gpt-5.4-mini'

def main(argv=None)->int:
    parser=argparse.ArgumentParser(description='Git 변경으로 커밋·PR 초안을 만드는 읽기 전용 AI 도우미')
    parser.add_argument('command_or_repo', nargs='?', default='.', metavar='commit|pr|저장소')
    parser.add_argument('repo', nargs='?', type=Path, help='저장소 경로. 생략하면 현재 폴더')
    parser.add_argument('--send', action='store_true', help='확인한 마스킹 자료를 설정한 AI API로 전송')
    parser.add_argument('--model', default=os.getenv('AI_MODEL') or DEFAULT_MODEL)
    parser.add_argument('--temperature', type=float, default=.2)
    parser.add_argument('--max-tokens',type=int,default=800);parser.add_argument('--endpoint',default='https://api.openai.com/v1/chat/completions')
    args = parser.parse_args(argv)
    command = args.command_or_repo if args.command_or_repo in ('commit', 'pr') else 'both'
    if command == 'both' and args.repo is not None:
        parser.error('저장소 경로는 하나만 지정하세요.')
    repo = Path(args.command_or_repo) if command == 'both' else args.repo or Path('.')
    calls = 0
    try:
        if not 0<=args.temperature<=2 or not 1<=args.max_tokens<=4000:raise ValueError('temperature는 0~2, max-tokens는 1~4000이어야 합니다.')
        data=collect(repo)
        if not data['changed']:print('변경 없음. AI API 호출 0회. git status --short로 스테이징·작업트리 변경을 확인하세요.');return 0
        if not data['diff'].strip():print('전송 가능한 추적 파일 diff가 없습니다. 제외된 비밀 파일 또는 신규 파일 상태를 확인해주세요. AI API 호출 0회.');return 0
        if not args.send:
            print('전송 전 확인용 자료 (API 호출 0회):');print(json.dumps(data,ensure_ascii=False,indent=2));print('외부 공유가 허용된 내용인지 확인한 뒤 --send로 실행하세요.');return 0
        key=os.getenv('AI_API_KEY','')
        if not key:raise ValueError('AI_API_KEY 환경변수를 설정해주세요. README의 키 설정 및 드라이런 안내를 확인하세요.')
        for attempt in range(2):
            calls+=1
            text=request_draft(data,key=key,model=args.model,temperature=args.temperature,max_tokens=args.max_tokens,endpoint=args.endpoint,command=command)
            try:draft=validate_draft(text, command);print(render(draft, command));return 0
            except ValueError:
                if attempt:raise
                data={**data,'format_reminder':'Previous result invalid. Return the exact required JSON schema and title limits.'}
        return 1
    except (ValueError,OSError,TimeoutError) as error:print('오류: '+str(error),file=sys.stderr);return 1
    finally:print(f'AI API 호출 시도: {calls}회',file=sys.stderr)
if __name__=='__main__':sys.exit(main())
