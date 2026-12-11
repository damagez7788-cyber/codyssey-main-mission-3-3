import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from contextlib import redirect_stdout,redirect_stderr
import io
from safety import redact,sensitive_path
from git_reader import collect
from ai_client import request_draft, validate_draft, render
from main import main

GOOD={'commit':{'title':'feat: 학습 안내 추가','body':'- 설명 문서 갱신'},'pr':{'title':'학습 안내 추가','why':['실행 절차 안내'],'what':['README 수정'],'how_to_test':['실행 명령 확인']}}
class HelperTests(unittest.TestCase):
    def test_redact(self):
        text='mail jun@example.com\nAPI_KEY = abcdef\npassword: secret-value\n'+('sk-'+'x'*30)+'\nAuthorization: Bearer abc.def.ghi'
        output=redact(text)
        for value in ['jun@example.com','abcdef','secret-value','x'*30,'abc.def.ghi']:self.assertNotIn(value,output)
        self.assertTrue(sensitive_path('settings/.env.production'));self.assertTrue(sensitive_path('private.pem'));self.assertFalse(sensitive_path('main.py'))
    def test_validate_and_render(self):
        result=validate_draft(json.dumps(GOOD));text=render(result)
        for h in ['## Why','## What','## How to Test']:self.assertIn(h,text)
        bad=json.loads(json.dumps(GOOD));bad['commit']['title']='a'*73
        with self.assertRaises(ValueError):validate_draft(json.dumps(bad))
        bad=json.loads(json.dumps(GOOD));bad['pr']['why']=[]
        with self.assertRaises(ValueError):validate_draft(json.dumps(bad))
    def test_git_is_read_only_and_masks(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)
            def g(*args):return subprocess.run(['git',*args],cwd=p,capture_output=True,check=True)
            g('init');(p/'note.txt').write_text('before\n');(p/'.env').write_text('API_KEY=old\n');g('add','.')
            g('-c','user.name=Test','-c','user.email=test@example.com','commit','-m','initial')
            (p/'note.txt').write_text('after test@example.com\n');(p/'.env').write_text('API_KEY=top-secret\n')
            before=g('status','--porcelain').stdout;head=g('rev-parse','HEAD').stdout;data=collect(p)
            self.assertNotIn('top-secret',json.dumps(data));self.assertNotIn('test@example.com',json.dumps(data));self.assertIn('after',data['diff'])
            self.assertEqual(g('status','--porcelain').stdout,before);self.assertEqual(g('rev-parse','HEAD').stdout,head)
            g('checkout','--','.');self.assertFalse(collect(p)['changed'])
    def test_no_change_never_calls_api(self):
        with patch('main.collect',return_value={'changed':False}),patch('main.request_draft') as call,redirect_stdout(io.StringIO()),redirect_stderr(io.StringIO()):
            self.assertEqual(main(['.','--send']),0);call.assert_not_called()
    def test_separate_commands_request_and_render_one_draft(self):
        data = {'changed': True, 'diff': '+sample', 'files': 'README.md'}
        for command, title, unwanted in [('commit', 'COMMIT', 'PR'), ('pr', 'PR', 'COMMIT')]:
            with self.subTest(command=command):
                output = io.StringIO()
                with patch('main.collect', return_value=data), patch('main.request_draft', return_value=json.dumps({command: GOOD[command]})) as call, patch.dict(os.environ, {'AI_API_KEY': 'test-only', 'AI_MODEL': ''}), redirect_stdout(output), redirect_stderr(io.StringIO()):
                    self.assertEqual(main([command, '--send']), 0)
                    self.assertEqual(call.call_count, 1)
                    self.assertEqual(call.call_args.kwargs['command'], command)
                    self.assertEqual(call.call_args.kwargs['model'], 'gpt-5.4-mini')
                self.assertIn(f'=== {title} DRAFT ===', output.getvalue())
                self.assertNotIn(f'=== {unwanted} DRAFT ===', output.getvalue())

    def test_gemini_rest_sends_schema_and_ignores_thought_parts(self):
        expected = {'commit': {'title': 'docs: 실습 안내 추가'}}
        response = {
            'candidates': [{'finishReason': 'STOP', 'content': {'parts': [
                {'thought': True, 'text': 'internal text'},
                {'text': json.dumps(expected)},
            ]}}],
        }
        kwargs = dict(key='test-only', model='gemini-3.1-flash-lite', temperature=0.2,
                      max_tokens=1600, endpoint='https://generativelanguage.googleapis.com/v1beta/models', command='commit')
        with patch('ai_client.urllib.request.build_opener') as build:
            open_request = build.return_value.open
            read = open_request.return_value.__enter__.return_value.read
            read.return_value = json.dumps(response).encode()
            self.assertEqual(validate_draft(request_draft({'diff': '+sample'}, **kwargs), 'commit'), expected)
            sent = open_request.call_args.args[0]
            self.assertTrue(sent.full_url.endswith('/gemini-3.1-flash-lite:generateContent'))
            self.assertEqual(sent.get_header('X-goog-api-key'), 'test-only')
            config = json.loads(sent.data)['generationConfig']
            self.assertEqual(config['responseJsonSchema']['required'], ['commit'])
            self.assertEqual(config['maxOutputTokens'], 1600)
            response['candidates'][0]['finishReason'] = 'MAX_TOKENS'
            read.return_value = json.dumps(response).encode()
            with self.assertRaisesRegex(ValueError, '길이 제한'):
                request_draft({'diff': '+sample'}, **kwargs)

    def test_max_two_calls_and_invalid_retry(self):
        data={'changed':True,'diff':'+safe','files':'x'}
        with patch('main.collect',return_value=data),patch('main.request_draft',side_effect=['bad',json.dumps(GOOD)]) as call,patch.dict(os.environ,{'AI_API_KEY':'test-only'}),redirect_stdout(io.StringIO()),redirect_stderr(io.StringIO()):
            self.assertEqual(main(['.','--send','--model','test-model']),0);self.assertEqual(call.call_count,2)
        with patch('main.collect',return_value=data),patch('main.request_draft',return_value='bad') as call,patch.dict(os.environ,{'AI_API_KEY':'test-only'}),redirect_stdout(io.StringIO()),redirect_stderr(io.StringIO()):
            self.assertEqual(main(['.','--send','--model','test-model']),1);self.assertEqual(call.call_count,2)
if __name__=='__main__':unittest.main()
