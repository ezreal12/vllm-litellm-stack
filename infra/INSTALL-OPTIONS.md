# 설치 경로 선택 — Docker Desktop vs WSL 우분투 Docker CE

이 문서는 `infra/docker-compose.yml` 을 실행할 수 있는 환경을 만드는 **세 가지 경로**를 비교한다. 설치를 대신 실행하지 않는다. 각 경로의 절차·확인 명령·검증 지점만 적는다.

- 대상: Windows 11 호스트, 단일 NVIDIA GPU, `infra/README.md` 의 스택(vLLM + LiteLLM + Prometheus)
- 이 문서의 명령은 실행 기록이 아니다. 실제 판정은 각 절의 **확인 명령 출력**으로만 한다.
- 설치 프로그램·이미지·배포판 버전에 따라 화면과 패키지 이름이 달라질 수 있다. 값이 보이지 않으면 그 버전의 공식 문서를 먼저 확인한다.
- 이 문서의 자동화 예시는 표준 라이브러리만 사용한다(외부 패키지 설치 없음).
- 비밀값은 `infra/.env` 에만 둔다. 이 문서에는 키를 쓰지 않는다.

---

## 경로 A — Docker Desktop

Windows 호스트에 Docker Desktop 을 설치하고 WSL2 백엔드로 Ubuntu-24.04 를 붙이는 경로다. `infra/README.md` 의 사전 조건과 같은 구성이다.

### 설치 절차 (5단계)

1. **사전 확인** — WSL2 기능과 Ubuntu-24.04 배포판이 있는지 본다. 없으면 `wsl --install -d Ubuntu-24.04` 로 배포판을 먼저 만든다.
   ```bat
   wsl --status
   wsl -l -v
   nvidia-smi --query-gpu=name,driver_version,memory.total --format=csv
   ```
   기대: 기본 WSL 버전이 2, `wsl -l -v` 의 `VERSION` 열이 2, `nvidia-smi` 가 GPU 이름과 드라이버를 출력.

2. **설치 실행 (관리자 권한 필요)** — Docker Desktop 설치 파일을 **관리자 권한**으로 실행한다. 설치 마법사에서 **Use WSL 2 instead of Hyper-V** 계열 옵션(WSL2 백엔드)을 선택한다. Hyper-V 백엔드를 고르면 GPU 전달 경로가 달라지므로 이 스택에서는 선택하지 않는다.

3. **재부팅** — 설치 완료 후 **재부팅**한다. WSL2 기능·가상화 계층·드라이버 로딩이 재부팅 후에 정상 초기화된다. 재부팅을 건너뛰면 다음 단계의 WSL 통합이 보이지 않거나 `docker` 명령이 인식되지 않을 수 있다.

4. **WSL 통합 켜기** — Docker Desktop 실행 → **Settings → Resources → WSL Integration** → **Ubuntu-24.04** 토글 켜기 → **Apply & Restart**.
   ```bat
   wsl -d Ubuntu-24.04 -- docker context ls
   ```
   기대: Ubuntu-24.04 셸에서 `docker` 가 Docker Desktop 의 컨텍스트를 가리킨다.

5. **설치 후 확인 (3개)** — 아래 세 명령이 모두 통과해야 경로 A 가 성립한다.
   ```bat
   docker version --format "client={{.Client.Version}} server={{.Server.Version}}"
   docker info --format "os={{.OperatingSystem}} type={{.OSType}} driver={{.Driver}}"
   docker run --rm --gpus all nvidia/cuda:12.4.0-base-ubuntu22.04 nvidia-smi -L
   ```
   판정:
   - 1번: `server=` 값이 비어 있지 않다(데몬 연결됨).
   - 2번: `type=linux` 이다. `windows` 면 WSL2 백엔드가 아니다.
   - 3번: 컨테이너 안에서 GPU UUID/이름이 한 줄 이상 출력된다. 비면 GPU 전달이 안 된 상태이며, 이 경우 `infra/README.md` 의 "실패 시 확인 1번"으로 간다.

---

## 경로 B — WSL 우분투에 Docker CE

Docker Desktop 을 쓰지 않고, Ubuntu-24.04 배포판 안에 Docker Engine(CE)과 compose 플러그인을 직접 설치하는 경로다. 모든 설치는 **WSL 세션 안에서 `sudo`** 로 한다.

### 저장소 등록부터 설치까지

```bash
sudo apt-get update
sudo apt-get install -y ca-certificates curl

# Docker 공식 GPG 키
sudo install -m 0755 -d /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc

# 저장소 등록 (배포판 코드네임을 자동으로 읽는다)
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" \
  | sudo tee /etc/apt/sources.list.d/docker.list > /dev/null

sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
```

`sudo` 없이 `docker` 를 쓰려면 사용자를 `docker` 그룹에 넣고 셸을 다시 연다. 그룹 추가는 권한 상승과 같으므로, 필요할 때만 한다.

```bash
sudo usermod -aG docker "$USER"
```

### NVIDIA Container Toolkit 설치

GPU 를 컨테이너에 전달하려면 WSL 배포판 안에 툴킷을 설치하고 Docker 런타임에 등록한다. Windows 호스트의 NVIDIA 드라이버는 그대로 두고, 배포판 안에는 드라이버를 설치하지 않는다.

```bash
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey \
  | sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg

curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list \
  | sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' \
  | sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list

sudo apt-get update
sudo apt-get install -y nvidia-container-toolkit

# Docker 런타임 등록 후 재시작
sudo nvidia-ctk runtime configure --runtime=docker
sudo service docker restart
```

`sudo service docker restart` 대신 WSL 자체를 재시작해도 된다. 이 경로는 Windows 재부팅을 요구하지 않는다(드라이버·커널을 바꾼 경우는 예외).

### 설치 후 확인 (3개)

```bash
docker version --format "client={{.Client.Version}} server={{.Server.Version}}"
docker compose version
docker run --rm --gpus all nvidia/cuda:12.4.0-base-ubuntu22.04 nvidia-smi -L
```

판정:
- 1번: `server=` 값이 비어 있지 않다. 비면 `sudo service docker start` 후 재확인.
- 2번: `Docker Compose version` 줄이 출력된다. 없으면 `docker-compose-plugin` 설치 누락이다.
- 3번: 컨테이너 안에서 GPU 가 보인다. `could not select device driver "" with capabilities: [[gpu]]` 가 나오면 `nvidia-ctk runtime configure` 와 데몬 재시작이 빠진 것이다.

---

## 비교

용량은 절대값을 단정하지 않는다. 같은 호스트에서 설치 후 측정해 기록한다.

| 항목 | 경로 A (Docker Desktop) | 경로 B (WSL Ubuntu + Docker CE) |
|---|---|---|
| 관리자 권한 | 필요 — 설치 프로그램과 WSL 기능 활성화에 관리자 권한이 든다 | 필요 — WSL 안 `sudo`(패키지 설치·데몬 등록·그룹 추가) |
| 재부팅 | 필요 — 설치 후 Windows 재부팅을 전제로 한다 | 불필요 — 데몬 재시작으로 반영. 드라이버/커널 변경 시에만 재부팅 |
| 용량 | 상대적으로 큼 — 데스크톱 앱과 관리용 가상 디스크가 함께 잡힌다. 실측 필요 | 상대적으로 작음 — 엔진·CLI·플러그인과 이미지/볼륨이 차지하는 만큼. 실측 필요 |
| GPU 경로 | Docker Desktop 이 관리하는 WSL2 백엔드를 통해 GPU 전달. `--gpus all` 은 Desktop 설정에 의존 | WSL 배포판의 `nvidia-container-toolkit` 이 Docker 런타임에 직접 등록. 경로가 배포판 안에서 닫힌다 |
| 갱신 방식 | Docker Desktop 앱의 업데이트 알림/설치 파일 재실행 | `apt-get update && apt-get upgrade` (저장소 고정) |
| 라이선스 확인 필요 여부 | **확인 필요** — 조직 규모·용도에 따라 유료 조건이 적용될 수 있어 공식 약관 확인이 필요하다 | **확인 필요** — Docker Engine 및 배포판·툴킷 구성요소의 라이선스를 각각 확인해야 한다. 경로 A 보다 조건이 단순하다고 단정하지 않는다 |

추가 비교(참고):

| 항목 | 경로 A | 경로 B |
|---|---|---|
| `infra/README.md` 와의 일치 | 문서가 전제하는 구성과 같다 | 문서의 "Docker Desktop" 전제를 바꿔야 한다(문서 수정 필요) |
| 장애 지점 | Desktop 설정(WSL 통합·백엔드)이 꺼지면 `docker` 가 안 보인다 | 데몬이 WSL 세션과 함께 내려갈 수 있다(자동 시작 설정 필요) |
| 재현성 | 설치 파일 버전에 의존 | 저장소·패키지 버전을 고정하면 재현이 쉽다 |

---

## 라이선스

Docker Desktop 은 **조직 규모와 사용 조건에 따라 유료일 수 있다.** 무료 사용 가능 범위, 유료 전환 기준, 요금은 이 문서에서 단정하지 않는다. 도입 전에 Docker 공식 약관과 조직의 구매 조건을 **확인 필요** 항목으로 두고 검토한다.

- 이 문서는 특정 요금, 직원 수, 매출 기준을 제시하지 않는다.
- 경로 B 역시 Docker Engine 과 NVIDIA Container Toolkit, Ubuntu 배포판의 라이선스를 각각 확인해야 한다. "무료"라고 단정하지 않는다.
- 라이선스 검토 결과는 이 문서가 아니라 별도 검토 기록에 남긴다.

---

## 경로 C — 설치하지 않음

지금 저장소에 있는 산출물만으로 진행하는 경로다. 새 소프트웨어를 설치하지 않는다.

### 확인 명령

설치·기동 검증이 아니라 현재 상태 진단이다. 셋 다 저장소 루트에서 실행한다.

```bat
docker --version
python infra/scripts/check_config.py
python infra/scripts/phase2_check.py --list
```

- `docker --version` — Docker CLI 가 설치되어 있는지만 본다. 없으면 cmd 기준 exit 9009(명령 없음)이며, 이 경로에서는 정상이다. 설치 여부 판정용이 아니다.
- `python infra/scripts/check_config.py` — `infra/docker-compose.yml`·LiteLLM·Prometheus 설정을 읽기 전용으로 정합성 검토한다. 컨테이너를 띄우지 않는다.
- `python infra/scripts/phase2_check.py --list` — 2단계 점검 항목 ID 10개(P01~P10)를 출력하고 종료한다. Docker 가 없어도 동작하며, 실제 점검은 `--only P01,P02` 처럼 따로 실행한다.

### 할 수 있는 것

- `docs/research/16gb-agents/` 의 B01~B14 판단 근거를 읽고, 모델·양자화·컨텍스트·동시성 선택을 문서로 확정한다.
- `infra/docker-compose.yml`, `infra/.env.example`, `infra/litellm/config.yaml`, `infra/prometheus/prometheus.yml` 을 읽고 정합성을 검토한다(서비스 이름, 포트, 볼륨, 환경변수 참조).
- `infra/README.md` 의 실행 순서·합격선·실패 시 확인 절차를 리뷰하고, 이 환경에 맞게 문구를 고친다.
- 용량·KV·토큰당 비용 같은 **산술**을 문서 수치로 재계산하고, 가정과 한계를 표시한다.
- 키 생성·`.env` 값 점검 같은 로컬 작업을 표준 라이브러리로 수행한다(예: `python -c "import secrets; ..."`).
- 측정 스크립트(`infra/scripts/measure_5stream.py`)를 작성·리뷰한다. 단, 실행은 못 한다.

### 할 수 없는 것

- `docker compose up` 으로 스택을 기동하지 못한다. 컨테이너 상태·healthcheck 를 볼 수 없다.
- 컨테이너 안에서 GPU 가 보이는지 확인하지 못한다(`--gpus all` 검증 불가).
- vLLM 이미지의 실제 플래그 이름을 `--help` 로 확인하지 못한다. compose 의 플래그가 그 이미지에 존재하는지는 **미확인**으로 남는다.
- TTFT·ITL·tok/s·5 동시 성공률을 측정하지 못한다. `infra/README.md` 의 합격선은 **미판정** 상태이고, CANON에서도 스택 미기동 조건의 MS-01~03은 **미측정**이다 [CANON MS-01~MS-03].
- LiteLLM 경유 라우팅, Prometheus 스크레이프, 401/403 동작을 실제로 검증하지 못한다.
- compose 파일의 문법·스키마 검증(`docker compose config`)을 못 한다.

즉 경로 C 는 **문서·설정 검토까지**다. "동작 확인"이나 "설치 완료"를 주장할 수 없다.

---

## 선택 기준

- **경로 A**: Windows 호스트에서 GUI 관리와 자동 업데이트를 원하고, `infra/README.md` 의 전제를 그대로 유지하며, Docker Desktop 라이선스 검토를 통과할 수 있을 때.
- **경로 B**: 라이선스 검토 부담을 줄이고, 설치·갱신을 WSL 배포판 안 `apt` 로 통일하며, Windows 재부팅 없이 반복 설치/제거를 하고 싶을 때. 이 경우 `infra/README.md` 의 Docker Desktop 전제를 함께 고쳐야 한다.
- **경로 C**: 아직 설치 권한·시간이 없거나, 문서와 compose 를 먼저 검토·확정하는 단계일 때. 이 경로에서는 GPU·성능·기동 검증을 완료로 표시하지 않는다.

---

## 정정 이력

| 날짜 | 문서/절 | 이전 서술 → 새 서술 | 근거 |
|---|---|---|---|
| 2026-11-28 | `infra/INSTALL-OPTIONS.md` §할 수 없는 것 | '합격선 미판정'에 CANON MS-01~03 미측정 근거 병기 | CANON MS-01~MS-03, MEASURE |

- 이 문서는 설치 경로 비교 문서다. 측정값을 제시하지 않으며, 성능 수치 인용 시 CANON을 따른다.
