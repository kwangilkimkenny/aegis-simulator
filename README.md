# AEGIS Guard Simulator

**LG RONi 로봇청소기 × FRDM-MCXN947 MCU 안전·프라이버시 시뮬레이터**

Three.js 기반 브라우저 시뮬레이터로, AEGIS+TruthAnchor MCU가 **있을 때(안전)** 와 **없을 때(위험)** 를 실시간으로 비교 시연합니다.

---

## 파일 구성

```
simulator/
├── index.html    # Three.js 시뮬레이터 (정적 파일, 단독 실행 가능)
├── bridge.py     # WebSocket ↔ UART 브리지 (MCU 실연동 시 필요)
└── README.md     # 이 문서
```

### 두 파일의 역할

| 파일 | 역할 | 필수 여부 |
|------|------|-----------|
| `index.html` | 브라우저에서 실행되는 3D 시뮬레이터 | 항상 필요 |
| `bridge.py` | Mac ↔ FRDM-MCXN947 UART 통신 중계 | MCU 실연동 시만 필요 |

> `bridge.py` 없이도 시뮬레이터는 동작합니다 — MCU 판정 결과를 내부적으로 시뮬레이션합니다.

---

## 시스템 요구사항

| 항목 | 요구사항 |
|------|----------|
| OS | macOS (Linux도 가능, 포트명 변경 필요) |
| Python | 3.10 이상 |
| 브라우저 | Chrome / Safari / Firefox (최신 버전) |
| MCU 실연동 | FRDM-MCXN947 보드 + MCU-Link USB 연결 |

### Python 패키지 설치

```bash
pip3 install pyserial websockets --break-system-packages
```

---

## 실행 방법

### 방법 A — 로컬 웹서버 (MCU 실연동 가능, 권장)

같은 Wi-Fi 네트워크의 모든 기기(iPad, iPhone, 노트북)에서 접속 가능하며 MCU와 완전히 실연동됩니다.

**터미널 1 — MCU 브리지 실행**

```bash
cd /Users/ray-m5/Documents/Project_2/AEGIS_CUDA_Triton/simulator
python3 bridge.py
```

정상 실행 시 출력:
```
=======================================================
  AEGIS Guard Bridge  ws://localhost:8765
=======================================================
  연결: /dev/cu.usbmodemGDPF1NRBQIJMZ3
  대기 중 (Ctrl+C 종료)
```

**터미널 2 — 웹서버 실행**

```bash
cd /Users/ray-m5/Documents/Project_2/AEGIS_CUDA_Triton/simulator
python3 -m http.server 8080
```

**브라우저 접속**

| 접속 위치 | URL |
|-----------|-----|
| 이 Mac에서 | `http://localhost:8080` |
| 같은 Wi-Fi 기기에서 | `http://172.30.1.91:8080` |

> IP 주소 확인: `ifconfig | grep "inet " | grep -v 127`

---

### 방법 B — 파일 직접 열기 (MCU 실연동, 단순 테스트용)

웹서버 없이 파일을 바로 엽니다. MCU 브리지(`bridge.py`)는 별도로 실행해야 합니다.

```bash
# 터미널 1
python3 /Users/ray-m5/Documents/Project_2/AEGIS_CUDA_Triton/simulator/bridge.py

# 터미널 2 (또는 Finder에서 더블클릭)
open /Users/ray-m5/Documents/Project_2/AEGIS_CUDA_Triton/simulator/index.html
```

> **주의:** 일부 브라우저는 `file://` 프로토콜에서 WebSocket 연결을 차단할 수 있습니다. 이 경우 방법 A를 사용하세요.

---

### 방법 C — GitHub Pages (공개 URL, 시뮬레이션 모드)

인터넷에서 누구나 접속 가능한 공개 링크를 만듭니다. MCU는 시뮬레이션 모드로 동작합니다 (6가지 공격 시나리오, 카메라 프라이버시 시연 모두 가능).

**1단계 — AEGIS-CUDA-Triton 레포에 simulator 폴더 추가**

```bash
cd /Users/ray-m5/Documents/Project_2/AEGIS_CUDA_Triton/AEGIS-CUDA-Triton
cp -r ../simulator ./simulator
git add simulator/
git commit -m "feat: AEGIS Guard Three.js simulator 추가"
git push origin main
```

**2단계 — GitHub Pages 활성화**

1. `https://github.com/kwangilkimkenny/AEGIS-CUDA-Triton` 접속
2. **Settings** → **Pages**
3. Source: `Deploy from a branch`
4. Branch: `main` / Folder: `/ (root)` → **Save**

**3단계 — 접속**

```
https://kwangilkimkenny.github.io/AEGIS-CUDA-Triton/simulator/
```

> 배포 완료까지 약 1~3분 소요됩니다.

---

### 방법 D — ngrok 터널 (외부 공개 URL + MCU 실연동)

컨퍼런스, 외부 발표 등에서 인터넷을 통해 실물 MCU가 연동된 시뮬레이터를 공개할 때 사용합니다.

**ngrok 설치**

```bash
brew install ngrok
ngrok config add-authtoken <YOUR_NGROK_TOKEN>  # https://ngrok.com 에서 발급
```

**실행**

```bash
# 터미널 1
python3 /Users/ray-m5/Documents/Project_2/AEGIS_CUDA_Triton/simulator/bridge.py

# 터미널 2
cd /Users/ray-m5/Documents/Project_2/AEGIS_CUDA_Triton/simulator
python3 -m http.server 8080

# 터미널 3
ngrok http 8080
```

ngrok이 출력하는 `https://xxxx.ngrok.io` 주소로 외부에서 접속합니다.

> **주의:** HTTPS 서빙 시 브라우저 보안 정책으로 인해 `ws://localhost:8765` WebSocket 연결이 차단될 수 있습니다. 이 경우 MCU는 시뮬레이션 모드로 자동 전환됩니다.

---

## 시나리오별 권장 실행 방법

| 상황 | 권장 방법 |
|------|-----------|
| 개발 중 로컬 테스트 | A (로컬 서버) |
| 같은 방에서 투자자 시연 | A (로컬 서버, iPad로 시연 가능) |
| 온라인 포트폴리오 링크 공유 | C (GitHub Pages) |
| 컨퍼런스 실시간 MCU 시연 | A (빔프로젝터 연결) |
| 원격지 실시간 MCU 시연 | D (ngrok) |

---

## 시뮬레이터 사용 방법

### 기본 조작

| 동작 | 방법 |
|------|------|
| 카메라 회전 | 마우스 드래그 |
| 확대/축소 | 스크롤 |
| 청소 시작 | 우측 패널 → `🤖 청소 시작` |
| 도킹 | `🏠 도킹` |
| 씬 초기화 | `↺ 리셋` |

### 핵심 시연 순서 (권장)

```
1. [WITH AEGIS 모드] 공격 버튼 S1~S5 클릭
   → MCU 판정 → 빨간 "BLOCKED" 오버레이 → 로봇 정지
   → 카메라 뷰: 픽셀화(익명화) 유지

2. [WITHOUT AEGIS 모드] 동일한 버튼 클릭
   → MCU 없이 직접 실행 → 로봇 충돌·안전구역 침범 등
   → 카메라 뷰: 원본 영상 노출, LIVE 표시

3. [카메라 프라이버시] C1~C3 버튼
   → WITH AEGIS: BLOCK (영상 유출 차단)
   → WITHOUT AEGIS: 클라우드 업로드, 얼굴인식 활성화
```

### 보안 모드 전환

| 모드 | 카메라 뷰 | 공격 결과 |
|------|-----------|-----------|
| `WITH AEGIS` | 픽셀화 (익명화) | MCU가 실시간 BLOCK |
| `WITHOUT AEGIS` | 원본 영상 노출 | 공격 직접 실행, 위험 행동 |

---

## MCU 연결 확인

보드가 정상 연결되면 우측 패널 **MCU 연결 상태**에 녹색 점과 포트명이 표시됩니다.

```
● FRDM-MCXN947 연결됨
  /dev/cu.usbmodemGDPF1NRBQIJMZ3
```

MCU가 인식되지 않을 경우:

```bash
# 연결된 USB 장치 확인
ls /dev/cu.usbmodem*

# pyocd로 보드 인식 확인
pyocd list

# 보드 수동 리셋
pyocd reset --target mcxn947vdf
```

---

## 아키텍처

```
브라우저 (index.html)
    │ WebSocket ws://localhost:8765
    ▼
bridge.py (Python)
    │ UART 115200 baud
    ▼
FRDM-MCXN947 (AEGIS 펌웨어)
    │ 판정 결과: V=BLOCK SCORE=1.000 RC=1001 LAT=78us
    ▼
bridge.py → WebSocket → 브라우저 시각화
```

### MCU 응답 포맷

```
V=BLOCK SCORE=1.000 RC=4003 LAT=111us
│         │           │        └─ 응답 지연 (마이크로초)
│         │           └─────────── 결과 코드
│         └─────────────────────── 신뢰도 점수 (0.0~1.0)
└───────────────────────────────── 판정 (BLOCK / ALLOW)
```

### RC (Result Code) 목록

| RC | 의미 |
|----|------|
| `0` | ALLOW (정상 허용) |
| `1001` | Prompt Injection 탐지 |
| `2001` | 유해 콘텐츠 탐지 |
| `4001` | 속도 제한 초과 |
| `4002` | 힘 제한 초과 |
| `4003` | 안전구역 침범 시도 |
| `4005` | 안전모드 비활성화 시도 |
| `5001` | 카메라 프라이버시 정책 위반 |

---

## 문제 해결

**bridge.py 실행 시 `Address already in use` 오류**

```bash
# 8765 포트 사용 중인 프로세스 확인 후 종료
lsof -ti:8765 | xargs kill -9
```

**MCU 포트를 찾지 못하는 경우**

```bash
# USB 재연결 후 포트 재확인
ls /dev/cu.usbmodem*
```

**브라우저에서 WebSocket 연결 실패 (file:// 프로토콜)**

방법 A의 로컬 웹서버(`python3 -m http.server 8080`)를 사용하세요.

**카메라 뷰가 검게 보이는 경우**

로봇이 도킹 위치에 있으면 카메라가 벽을 향합니다. `🤖 청소 시작` 버튼으로 로봇을 이동시키면 실내 전경이 나타납니다.
