# Git 변경 설명 AI 도우미

강준권 · 본과정 3-3 · 작성·실행 지원: 루미짱(Codex).
Python 3.10 이상 표준 라이브러리와 설치된 Git을 사용합니다. Git 상태와 diff를 읽어 커밋 메시지·PR 초안을 출력합니다. add/commit/push와 원격 PR 생성 기능은 없습니다.

## 안전한 사용 순서

```sh
python3 main.py commit /path/to/repo
python3 main.py commit /path/to/repo --send
python3 main.py pr /path/to/repo --send --model gpt-5.4-mini --temperature 0.2 --max-tokens 800
python3 -m unittest discover -s tests -v
```

첫 명령은 API 호출 없이 전송 예정 마스킹 자료를 보여줍니다. 공유가 허용된 자료인지 확인하고 AI_API_KEY 환경변수를 설정한 다음 `commit`으로 커밋 메시지 초안, `pr`로 변경 검토 요청의 제목과 본문 초안을 생성합니다. 저장소 경로를 생략하면 현재 폴더를 검사합니다. 기존의 저장소 경로만 주는 방식으로는 두 초안을 출력할 수 있습니다. `--send`는 실제 전송 허용, `--model`은 계정에서 지원하는 모델, `--temperature`는 생성 변화 정도, `--max-tokens`는 응답 길이 상한입니다. 모델에 따라 온도 옵션 지원 여부가 다르므로 사용 API 모델을 확인합니다. 기본 온도 0.2·응답 상한 800, 기본 모델은 OpenAI Chat Completions의 `gpt-5.4-mini`입니다. `AI_MODEL`이나 `--model`로 바꿀 수 있습니다.

키는 운영체제 환경변수에만 설정합니다. .env.example은 이름 안내이며 프로그램이 .env를 자동으로 읽지는 않습니다. 실제 키를 Git·README·스크린샷·실행 로그에 남기지 않습니다. 기본 API 주소는 OpenAI HTTPS Chat Completions이고 `--endpoint`로 호환 API의 정확한 주소를 지정할 수 있습니다. 인증정보·쿼리가 들어간 URL 및 HTTP는 차단합니다. 리다이렉트에도 키를 전달하지 않습니다. 실제 API 사용료는 해당 계정에 청구될 수 있습니다.

변경 없음은 API 0회로 끝납니다. 추적되지 않은 새 파일은 `git diff`에 포함되지 않으므로 사용자가 검토 후 별도로 Git add를 해야 합니다. 프로그램은 자동으로 추가하지 않습니다. staged와 unstaged diff를 각각 수집하고 최대 10개 파일·200줄·줄당 1,000자로 제한합니다. .env·비밀키 파일을 제외하고 이메일·주요 토큰·비밀번호 대입·PEM 개인키를 마스킹합니다. **완전한 개인정보 제거 도구가 아니므로 출력 확인이 필수**입니다.

제목 한 줄·커밋 72자 이내·PR 80자 이내를 검사합니다. 커밋 본문을 포함하면 변경 사항 불릿을 1~2개 쓰고, PR에는 Why/What/How to Test마다 불릿을 하나 이상 씁니다. 형식 오류 때만 한 번 더 요청하여 최대 2회입니다. 네트워크·인증·한도 오류는 사용자 안내 후 끝나며 원문 오류 응답·키를 로그에 출력하지 않습니다. 응답 제한·30초 timeout이 있습니다. diff는 신뢰할 수 없는 자료로 취급하고 내부 지시를 따르지 않도록 프롬프트에서 분리합니다. AI가 제안한 테스트 방법은 실제 테스트 통과 증거가 아닙니다.

## Windows에서 실습 키 설정

Python 3.10 이상과 Git을 설치한 뒤 VS Code의 PowerShell 터미널에서 실행합니다. 별도 Python 패키지 설치는 필요 없습니다. `python --version`과 `git --version`으로 설치된 버전을 확인할 수 있습니다.

```powershell
$env:AI_API_KEY = Read-Host '실습용 AI API 키' -MaskInput
```

PowerShell 7의 `Read-Host -MaskInput`은 화면에 키를 가려서 입력받습니다. `$env:AI_API_KEY`는 현재 터미널과 여기서 실행한 프로그램에만 값을 전달합니다. 터미널을 닫으면 입력한 값은 사라집니다. 실습 후 바로 제거하려면 `Remove-Item Env:AI_API_KEY`를 실행합니다. 이 명령은 현재 터미널의 환경변수만 지웁니다.
## Gemini로 실제 연결을 확인하는 방법

무료 사용이 가능한 Google AI Studio 실습 프로젝트의 키를 위 PowerShell 명령으로 입력하세요. 키는 챗이나 문서에 붙이지 않습니다. 실습에는 직접 만든 예제 저장소를 사용합니다. Google의 무료 API는 전송한 자료를 서비스 개선에 사용할 수 있습니다.

```powershell
python main.py commit C:\경로\실습저장소
python main.py commit C:\경로\실습저장소 --send --model gemini-3.1-flash-lite --endpoint https://generativelanguage.googleapis.com/v1beta/models --max-tokens 1600
python main.py pr C:\경로\실습저장소 --send --model gemini-3.1-flash-lite --endpoint https://generativelanguage.googleapis.com/v1beta/models --max-tokens 1600
```

첫 줄은 변경 파일과 전송 전 내용을 표시합니다. 둘째 줄은 커밋 초안, 셋째 줄은 PR 초안을 생성합니다. `--endpoint`는 Gemini가 요청을 받는 공식 주소입니다. `--max-tokens`는 응답에 사용할 토큰 수를 1,600으로 제한합니다. Gemini에 결과 구조를 직접 전달하고, 받은 초안은 프로그램에서 다시 검증합니다. [Gemini 구조화 응답](https://ai.google.dev/gemini-api/docs/structured-output) · [Gemini 요금 안내](https://ai.google.dev/gemini-api/docs/pricing)

## 파일과 검증

git_reader.py는 읽기 전용 Git, safety.py는 마스킹, ai_client.py는 REST·검증·출력, main.py는 옵션·호출 횟수 관리를 담당합니다. 테스트는 새 임시 Git 저장소에서 파일·HEAD·상태 보존과 마스킹을 확인합니다. API 응답 검사는 mock을 사용하며 실제 AI 호출과 구분합니다. 2026-12-11에 무료 등급 Gemini 3.1 Flash-Lite에 연결해 연습용 Git 변경으로 `commit`과 `pr` 명령을 각각 실행했습니다. 각 명령은 API 호출 1회로 성공했고 기존 커밋과 변경 상태도 그대로였습니다. [실제 API 실행 기록](evidence/live-api.txt)과 [자동 검사 7개 결과](evidence/tests.txt)를 확인할 수 있습니다.

실제 검사 결과는 evidence에 기록합니다. `OK`는 자동 검사 통과, 오류 안내는 비정상 종료 코드 1입니다. 공식 평가 요청은 별도 단계입니다.

참고: [공식 Chat Completions 명세](https://developers.openai.com/api/reference/resources/chat/subresources/completions/methods/create). 계정·모델 지원 파라미터는 호출 시 확인합니다.

학습 질문: staged와 unstaged는 무엇이 다른가? diff를 외부에 보내기 전에 무엇을 확인해야 하나? 초안 출력과 Git commit·GitHub push는 어떻게 다른가?

## 출력 예시

아래는 예시입니다. 실제 AI API 출력의 증거는 아닙니다.

```text
=== COMMIT DRAFT ===
docs: 실행 안내 추가
- README에 실행 예시를 추가

=== PR DRAFT ===
실행 안내 추가

## Why
- 처음 실행하는 사람이 경로를 찾을 수 있게 안내합니다.

## What
- README에 실행 명령 예시를 추가합니다.

## How to Test
- README의 예시 명령을 임시 Git 저장소에서 실행합니다.
```
