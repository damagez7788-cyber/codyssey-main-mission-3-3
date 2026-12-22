# Git 변경 설명 AI 도우미

강준권 · 본과정 3-3.
Python 3.10 이상 표준 라이브러리와 설치된 Git을 사용합니다. Git 상태와 diff를 읽어 커밋 메시지·PR 초안을 출력합니다. add/commit/push와 원격 PR 생성 기능은 없습니다.

## 과제 목표와 확인 위치

**코드 변경을 설명하는 AI 도우미** · 인용문은 코디세이의 과제 목표 원문입니다.

Git에서 변경한 부분을 모아 AI에 전달하고, 돌려받은 초안을 검토하는 과정입니다. 예제는 학습 체크리스트에 설정 안내 한 줄을 추가한 변경입니다.

### 1. AI에 요청을 보내고 응답과 오류를 구별하는 과정

> AI API를 REST API 방식으로 연동하는 과정에서 요청을 구성하고, 응답을 처리하며, 예외를 대응하는 전체 흐름을 말로 설명할 수 있다.

**쉽게 이해하기**

API는 두 프로그램이 정해진 형식으로 질문과 답을 주고받는 방법입니다. 변경 내용을 보냈다면 답이 도착했는지, 그 안에 실제로 쓸 문장이 있는지 순서대로 살핍니다.

**구현 원리**

**REST API**는 정해진 주소로 요청을 보내고 결과를 받는 방식입니다. 이 프로그램은 전송을 선택하면 인증 정보와 변경 내용을 담아 HTTP POST 요청을 보냅니다. 응답에서 필요한 문장을 꺼내 JSON 형식을 검사한 후 터미널에 표시합니다.

**예시와 확인 방법**

요청 코드에서 서비스별 주소와 인증 방식을 확인합니다. 네트워크 연결 실패, 서버가 돌려준 오류, 본문 형식 오류를 나눕니다. 실제 기록에서는 커밋용과 PR용 요청이 각각 한 번 실행되고 종료 코드 0을 반환했습니다.

**관련 소스코드**

- [요청 구성과 응답 처리 · `ai_client.py` 46~92줄](https://github.com/damagez7788-cyber/codyssey-main-mission-3-3/blob/main/ai_client.py#L46-L92)
- [실제 호출 기록 · `evidence/live-api.txt` 1~26줄](https://github.com/damagez7788-cyber/codyssey-main-mission-3-3/blob/main/evidence/live-api.txt#L1-L26)

### 2. 표현의 다양성과 답변 길이를 조절하는 방법

> temperature, max_tokens 등 주요 파라미터가 결과 품질에 어떤 영향을 주는지 구분하고 설명할 수 있다.

**쉽게 이해하기**

같은 수정을 여러 번 요약할 때 표현을 얼마나 다양하게 할지와 답을 얼마나 길게 허용할지는 별개입니다. 토큰은 모델이 글을 나누어 처리하는 단위라서 글자 수와 일치하지 않습니다.

**구현 원리**

`temperature`는 다음에 어떤 표현을 고를지에 영향을 줍니다. 낮추면 대체로 표현이 일정해지며 사실 여부까지 보장하지는 않습니다. `max_tokens`는 답변을 구성하는 글자나 단어 조각인 토큰 수의 상한입니다. 너무 작으면 JSON이 끝까지 작성되기 전에 잘릴 수 있습니다.

**예시와 확인 방법**

기본값은 각각 0.2와 800입니다. 문장 길이를 줄이는 규칙은 별도로 두고, 답변이 잘렸다면 길이 제한 안내를 먼저 확인합니다. Gemini 요청에서는 출력 상한을 `maxOutputTokens`라는 이름으로 전달합니다.

**관련 소스코드**

- [기본값과 범위 검사 · `main.py` 18~27줄](https://github.com/damagez7788-cyber/codyssey-main-mission-3-3/blob/main/main.py#L18-L27)
- [서비스별 설정과 길이 제한 · `ai_client.py` 56~85줄](https://github.com/damagez7788-cyber/codyssey-main-mission-3-3/blob/main/ai_client.py#L56-L85)

### 3. Git 변경 사항을 프로그램 입력으로 연결하기

> git status, git diff 등 Git 명령 실행 결과를 프로그램 입력으로 연결하는 방식과 자동화 흐름을 설명할 수 있다.

**쉽게 이해하기**

바뀐 파일 이름만으로는 오타를 고쳤는지 기능을 추가했는지 알기 어렵습니다. 그래서 변경 파일 목록과 실제로 추가·삭제된 줄을 함께 확인합니다.

**구현 원리**

`git status`는 어떤 파일이 바뀌었는지, `git diff`는 어떤 줄이 바뀌었는지 알려줍니다. 저장소에서 커밋할 준비를 마친 변경과 아직 준비하지 않은 변경을 구분해서 읽습니다. 민감한 경로는 제외하고 전송할 내용에서 비밀값으로 보이는 문자열을 가립니다.

**예시와 확인 방법**

`--send` 없이 실행하면 보낼 자료만 확인할 수 있습니다. 새 파일이 목록에 있어도 추적 중인 파일의 변경 내용이 비어 있으면 AI를 호출하지 않습니다. 자동 가림이 놓친 정보가 없는지 전송 전에 직접 확인합니다.

**관련 소스코드**

- [상태와 변경 줄 수집 · `git_reader.py` 14~30줄](https://github.com/damagez7788-cyber/codyssey-main-mission-3-3/blob/main/git_reader.py#L14-L30)
- [민감한 경로와 문구 검사 · `safety.py` 4~9줄](https://github.com/damagez7788-cyber/codyssey-main-mission-3-3/blob/main/safety.py#L4-L9)
- [전송 전 확인 · `main.py` 27~34줄](https://github.com/damagez7788-cyber/codyssey-main-mission-3-3/blob/main/main.py#L27-L34)

### 4. 커밋과 Pull Request의 목적에 맞게 요청하기

> Commit/Pull Request 양식과 코드 변경 맥락을 포함해 AI가 요구사항에 맞는 요약을 생성하도록 프롬프트를 구성하는 원리를 설명할 수 있다.

**쉽게 이해하기**

프롬프트는 AI에 주는 작업 지시문입니다. 같은 변경이라도 변경 이력에는 짧은 제목이 필요하고, 검토 요청에는 이유와 확인 방법도 필요하므로 먼저 원하는 양식을 정합니다.

**구현 원리**

커밋 메시지는 이번 변경을 짧게 기록합니다. **Pull Request(PR)**는 다른 사람이 변경을 검토할 수 있도록 이유와 확인 방법까지 설명하는 글입니다. AI에 보내는 지시문인 프롬프트에 출력 양식과 변경 내용을 구분해 넣고, 변경 파일에 적힌 문장을 지시로 따르지 않도록 했습니다.

**예시와 확인 방법**

예제의 커밋 제목과 PR을 비교합니다. PR의 **Why**는 설정 안내가 필요한 이유, **What**은 추가한 문장, **How to Test**는 파일을 열어 확인할 방법입니다. 확인 방법을 제안한 것과 테스트를 실제로 마친 것은 구분합니다.

**관련 소스코드**

- [요청 양식과 작성 규칙 · `ai_client.py` 30~46줄](https://github.com/damagez7788-cyber/codyssey-main-mission-3-3/blob/main/ai_client.py#L30-L46)
- [같은 변경의 두 초안 · `evidence/live-api.txt` 5~24줄](https://github.com/damagez7788-cyber/codyssey-main-mission-3-3/blob/main/evidence/live-api.txt#L5-L24)

### 5. 초안을 검증하고 사람이 최종 확인하는 이유

> 생성된 커밋/PR 텍스트가 실무 규칙(길이·템플릿·표현 제한)을 만족하도록 내용을 검증하고 필요한 부분을 다듬는 이유와 방법을 설명할 수 있다

**쉽게 이해하기**

‘검사를 통과했다’는 문장이 있어도 실행 기록이 있어야 믿을 수 있습니다. 제목 길이와 필수 칸은 규칙으로 확인하고, 실제 수행 여부는 변경 내역과 대조합니다.

**구현 원리**

AI가 만든 문장이 자연스러워도 제목이 너무 길거나 필수 항목이 빠질 수 있습니다. 커밋 제목은 한 줄에 최대 72자, PR 제목은 최대 80자로 제한했습니다. 커밋 본문은 선택 사항이며 작성하면 글머리표 두 줄까지, PR은 이유·변경 내용·확인 방법을 모두 검사합니다.

**예시와 확인 방법**

형식 검사에 실패하면 조건을 덧붙여 한 번 더 요청합니다. 통과한 초안도 실제 변경과 비교해 과장이나 실행하지 않은 테스트 표현을 고쳐야 합니다. 실행 기록 끝에서 초안 생성 후 Git 커밋과 작업 상태가 그대로였는지 확인합니다.

**관련 소스코드**

- [길이와 필수 항목 검사 · `ai_client.py` 95~123줄](https://github.com/damagez7788-cyber/codyssey-main-mission-3-3/blob/main/ai_client.py#L95-L123)
- [한 번의 재요청 · `main.py` 35~42줄](https://github.com/damagez7788-cyber/codyssey-main-mission-3-3/blob/main/main.py#L35-L42)
- [작업 상태 확인 · `evidence/live-api.txt` 24~26줄](https://github.com/damagez7788-cyber/codyssey-main-mission-3-3/blob/main/evidence/live-api.txt#L24-L26)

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

## 출력 일관성과 토큰 예산

온도(temperature)가 낮은 0~0.2면 같은 diff에 대해 “Fix: 빈 입력을 거부”처럼 비슷한 제목을 반복하기 쉽습니다. 0.8 이상은 “Fix: 공백만 있는 작업 저장 방지”와 같이 어휘 제안이 다양해질 수 있어 아이디어 비교용입니다. 같은 값에서도 결과가 항상 같다고 보장되지 않으며 제공자가 이 옵션을 지원하는지 확인합니다. 정해진 JSON 구조가 필요한 초안에는 기본값 0.2를 먼저 사용합니다.

max-tokens는 생성되는 출력 길이의 상한입니다. CLI 기본은 800, 허용 범위는 1~4000입니다. 초안의 예산은 제목·요약 한 줄과 Why·What·How to Test 각각 1~3개 불릿을 기준으로 잡습니다. 커밋만 작성하면 200~400, PR 또는 두 초안을 함께 만들면 600~1200을 출발점으로 사용합니다. 모델별 tokenizer나 API 사용량을 통해 마스킹 전송 자료의 **입력 토큰**도 따로 계산합니다. 예를 들어 컨텍스트가 8,000이고 마스킹한 입력이 5,500토큰이며 출력 800을 사용하면 1,700토큰 여유가 있습니다. 초과하면 파일 단위로 분리하거나 diff를 줄이고, JSON이 끝에서 잘렸다면 출력 상한을 조금 올립니다. 문자 수를 그대로 토큰 수로 간주하지 않습니다.

드라이런 → 허용 경로 및 마스킹 확인 → 명시적 --send → 응답 JSON 검증 → 커밋/PR 양식 렌더. 목적과 제약을 전달하는 프롬프트를 출력 양식과 분리해 검증·수정을 독립적으로 합니다. 스키마와 제목·불릿 규칙을 내용의 다양성보다 우선합니다. 재생성은 누락된 구조를 회복할 수 있으나 API 비용이 생깁니다. 후처리는 빠르지만 없는 사실을 채울 수 없어 포맷 검증에 우선 사용합니다. 키 미설정은 README 설정 절차, 인증 오류는 키·모델·엔드포인트, 일시적 제한은 원인을 확인하고 시간을 둔 재실행이 대응입니다.

커밋 본문의 예는 “빈 제목에서 저장 요청 전송을 막았습니다.”입니다. PR의 Why는 원인, What은 변경 동작, How to Test는 검증 명령과 실제 결과를 각 1~3개로 씁니다. 제출 전 비밀·개인정보, 수정한 기능, 영향 경로, 근거 없는 시험 결과를 사람이 비교합니다. 정규식 마스킹은 알 수 없는 형식과 문맥상 비밀을 모두 찾지 못하므로 전송 전 사람이 확인합니다.

| 순위 | 팀에서 추가할 항목과 근거 |
| --- | --- |
| 1 | 전송 전 사용량·대상 파일 표시와 프로젝트별 제외 규칙. 비밀 노출 및 무단 호출 방지가 우선 |
| 2 | 언어·작성 양식 설정, 검증 실패 원인 안내. 팀별 정책 차이와 반복 오류를 줄임 |
| 3 | 사람이 승인한 초안만 복사·공유하고 성공률과 응답 시간을 측정. 자동 게시 전 실제 도움이 되는지 확인 |
