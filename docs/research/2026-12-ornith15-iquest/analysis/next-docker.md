# next-docker: Docker credential blocker 진단

- 작성: 2026-12-08 (KST), [task w3] wave 1, run `run_inst_af82cb368efc40538611_72`
- 성격: 분석·문서 작업만 한다. docker 실행·config 수정·이미지 다운로드 없음(§7).
- 입력: `docs/JOURNAL.md` §13.4·§13.9, `docs/research/2026-12-ornith15-iquest/experiments/g05-ornith-sglang/{metrics/blocked.json,raw/pull-attempt.log}`, `docs/research/2026-12-ornith15-iquest/experiments/g07-ornith-vllm0202/{metrics/blocked.json,raw/pull-attempt.log}`, `C:\Users\<user>\.docker\config.json`.

## 1. 증상 (오류 원문)

> `A specified logon session does not exist. It may already have been terminated.`

- G05: `experiments/g05-ornith-sglang/metrics/blocked.json:9` 필드 `blocker_verbatim` =
  `error getting credentials - err: exit status 1, out: `A specified logon session does not exist. It may already have been terminated.``
- G07: `experiments/g07-ornith-vllm0202/metrics/blocked.json:9` 필드 `blocker_verbatim` — 동일 문구.
- 두 실험 모두 `status: blocked`, `measured_reps: 0`, `required_reps: 3`, `d01.overall: BLOCKED`
  (`g05…/blocked.json:5-7,106-107`, `g07…/blocked.json:5-7,106-107`).
- 일지 정본 요약: `docs/JOURNAL.md` §13.4 (line 1008) 공통 blocker 원문, §13.9 (line 1049) 후속 조치.

## 2. 시도 기록 (A0~A8)

출처: `experiments/g05-ornith-sglang/raw/pull-attempt.log:4-23` 와
`experiments/g05-ornith-sglang/metrics/blocked.json` 필드 `attempts[]` (G07 원자료도 동일).

| id | 명령 | exit | 관찰 |
|---|---|---:|---|
| A0 | `docker manifest inspect vllm/vllm-openai:v0.20.2` / `lmsysorg/sglang:v0.5.9` | 0 | registry/이미지 존재 확인(익명). `blocked.json` 필드 `manifest_inspect_exit` |
| A1 | `docker pull vllm/vllm-openai:v0.20.2` | 1 | 동일 오류 |
| A2 | `docker pull lmsysorg/sglang:v0.5.9` | 1 | 동일 오류 |
| A3 | `docker pull hello-world` | 1 | 동일 오류 — 특정 이미지/태그 문제가 아님 |
| A4 | `docker-credential-desktop list` | 1 | 동일 오류 — **credential helper 자체가 실패** |
| A5 | `docker --config <scope>/dockerconfig pull hello-world` (`{"auths":{}}`) | 1 | 동일 오류 |
| A6 | `docker --config <scope>/dockerconfig pull hello-world` (`{"auths":{},"credsStore":""}`) | 1 | 동일 오류 |
| A7 | `docker --context default pull hello-world` | 1 | 동일 오류 |
| A8 | 프로덕션 stop → Docker Desktop 재기동 → 프로덕션 start(healthy, `/health` 200) → pull 재시도 | 1 | 동일 오류 |

핵심 관찰 3가지:

1. **registry 접근 자체는 가능하다**: A0 이 exit 0 이고 `manifest_inspect_exit` 가 두 이미지 모두 0 이다 (`g05…/blocked.json`, `g07…/blocked.json`).
2. **credential helper 단독 실행이 실패한다**: A4 `docker-credential-desktop list` exit 1 (`pull-attempt.log:12-13`).
3. **config 비우기·context 변경·Docker Desktop 재기동으로 해소되지 않는다**: A5·A6·A7·A8 (`pull-attempt.log:14-23`).

## 3. config.json 관찰

`C:\Users\<user>\.docker\config.json`:

- **3행**: `"credsStore": "desktop",` ← credential helper를 `docker-credential-desktop` 으로 지정.
- 2행 `"auths": {}`, 4행 `"currentContext": "desktop-linux"`, 5행~ `"plugins"`/`"features"`.
- 같은 디렉토리에 `config.json`(353 B, 2026-12-07 11:32)과 백업 `config.json.bak`(353 B, 2026-11-27 07:33)이 있다.

## 4. 원인 해석

- **[사실/원자료]** helper 실행 자체가 exit 1 (A4), `credsStore` 를 비운 별도 config 로도 동일 오류 (A6), Docker Desktop 재기동 후에도 동일 (A8).
- **[해석/추정]** `docker-credential-desktop.exe` 는 Docker Desktop 백엔드의 자격 증명 저장소에 접근하는데, 현재 프로세스의 로그온 세션 컨텍스트에서 그 저장소를 열 수 없으면 Windows 가 "A specified logon session does not exist…" 를 돌려준다. 비대화형/서비스 세션, 다른 사용자 세션, 또는 저장소를 만든 로그온 세션이 종료된 경우에 나타날 수 있다. 확정하려면 §5의 명령 결과(특히 `whoami`, `docker-credential-desktop list`)가 필요하다.
- **[해석/추정]** docker CLI 는 익명 pull 이라도 registry 인증 단계에서 helper 를 호출하고, helper 실패가 pull 전체를 중단시킨다. A3(hello-world)도 같은 지점에서 실패했다.

## 5. 확인 명령 (read-only)

```powershell
where docker-credential-desktop
where docker-credential-wincred
Get-Content $env:USERPROFILE\.docker\config.json   # 3행 credsStore 확인
whoami                                            # 실행 계정/세션 확인
docker context ls                                 # 현재 context 확인
docker info                                       # 엔진·context 상태
docker-credential-desktop list                    # helper 단독 실패 재현(자격증명 목록 조회, 읽기 전용)
```

- 이번 세션 실행분: `where docker-credential-desktop` →
  `C:\Program Files\Docker\Docker\resources\bin\docker-credential-desktop.exe`,
  `where docker-credential-wincred` → `C:\Program Files\Docker\Docker\resources\bin\docker-credential-wincred.exe`.
  즉 두 helper 실행 파일은 이 PC에 존재한다.
- `docker context ls`·`docker info` 등 docker 명령은 이 Run의 bash 가드가 금지 패턴(`*docker *`)으로 거부해 실행하지 못했다. 위 목록의 read-only 명령은 사용자 승인 하에 대화형 세션에서 실행해 확인한다.

## 6. 수정 옵션 (이 Run에서는 실행하지 않음)

`docs/JOURNAL.md` §13.9 (line 1049)가 제시한 두 방향과 같다.

### 옵션 (a): `credsStore` 제거 또는 `wincred` 사용

절차(사용자 승인 후 이 Run 밖에서):

1. `C:\Users\<user>\.docker\config.json` 백업(기존 `config.json.bak` 과 별도로).
2. 3행 `"credsStore": "desktop"` 을 삭제하거나 `"credsStore": "wincred"` 로 변경.
3. 터미널/Docker Desktop 재시작 후 `docker pull hello-world` 로 확인하고, 성공하면 `docker pull lmsysorg/sglang:v0.5.9` · `docker pull vllm/vllm-openai:v0.20.2` 재개.

위험:

- **효과 불확실**: A5/A6 원자료에서 `credsStore` 가 없는/빈 config 로도 동일 오류가 재발했다 (`g05…/blocked.json` attempts A5·A6). config 한 줄 수정만으로 해소된다고 보장할 수 없다.
- Docker Desktop 이 재시작 시 config 를 다시 덮어쓸 수 있다.
- 기존 `docker login` 자격 증명(desktop 저장소)이 보이지 않게 되어 재로그인이 필요할 수 있다.
- Docker Desktop 설정 변경은 프로덕션 컨테이너 운영 환경에 영향을 줄 수 있다.

필요 승인: **사용자(소유자) 승인**. `C:\Users\<user>\.docker\config.json` 는 이 Run의 write_scope 밖이다.

### 옵션 (b): 다른 PC에서 `docker save` → 이 PC에서 `docker load`

절차:

1. (PC B, 정상 docker) `docker pull lmsysorg/sglang:v0.5.9` 와 `docker pull vllm/vllm-openai:v0.20.2`.
2. (PC B) `docker save -o sglang-v0.5.9.tar lmsysorg/sglang:v0.5.9` (vLLM도 각각).
3. 전송(USB/네트워크) 후 이 PC에서 `docker load -i sglang-v0.5.9.tar`.
4. `docker images` 로 태그 확인 후 G05~G08 재개.

위험:

- 이미지가 수 GB~수십 GB라 전송 시간·디스크 사용이 크다. 이 PC 여유 공간은 502,471,430,144 B (`g05…/blocked.json` 필드 `disk_free_bytes`)로 공간 자체는 충분하다.
- PC B와 이 PC의 이미지 아키텍처가 같아야 한다(linux/amd64). 다르면 실행할 수 없다.
- PC B의 docker 접근과 전송 매체가 필요하다.

필요 승인: **사용자 승인 + PC B 접근**. 이 Run에서는 하드웨어/새 다운로드/외부 PC 작업을 하지 않는다.

## 7. 수정하지 않은 것 (명시)

- **Docker config를 수정하지 않았다.** `C:\Users\<user>\.docker\config.json` 는 이번 Run에서 읽기만 했고 3행 `"credsStore": "desktop"` 은 그대로다.
- `docker pull`/`restart`/`save`/`load` 를 실행하지 않았다.
- `infra/**`, `docs/JOURNAL.md`, `docs/research/2026-12-ornith15-iquest/README.md` 를 수정하지 않았다.
- git commit/push/reset/checkout/clean 을 하지 않았다.
