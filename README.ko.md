# paper-ripple

[English](README.md) · **한국어**

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25510781.svg)](https://doi.org/10.5281/zenodo.25510781)

**바뀐 결과 하나가 논문 원고의 어디까지 영향을 주는지 따라간다.** 결과를 정정하거나 다시 분석한 뒤 다시 봐야 할 숫자, 비교, 주장을 찾아 주는 Codex 스킬이다.

원고는 앞뒤가 맞으면서도 이전 결과를 설명하고 있을 수 있다. [태양전지 예제](examples/solar/)에서는 효율을 정정하자 **10% 증가**가 **2% 감소**로 바뀐다. 그런데 제목에는 여전히 *improves*가, 결론에는 *outperformed*가 남아 있다. 두 문장 어디에도 이전 숫자는 없다.

![바뀐 원자료 값 하나가 다시 계산한 값 다섯 개, 원고 구절 아홉 개, 구절마다의 판단으로 이어지는 그림. 여섯 곳은 수정, 한 곳은 보류, 두 곳은 유지](docs/images/ripple-map.ko.png)

*합성 태양전지 예제에서 평균값 하나가 바뀔 때 영향을 받는 구절. 위치와 찾은 방법은 `scripts/ripple.py`의 결과이고, 판단의 이유는 [예제 설명](#1-효과의-방향이-뒤집힐-때)에 있다.*

[빠른 시작](#빠른-시작) · [Codex에서 쓰기](#codex에서-쓰기) · [예제](#예제) · [작동 방식](#작동-방식) · [명령 설명](#명령-설명) · [한계](#한계) · [문제 해결](#문제-해결) · [시험과 소스](#시험과-소스) · [인용](#인용) · [라이선스](#라이선스)

## 빠른 시작

원고 검토에는 [Codex 스킬](SKILL.md)을 쓰고, 계산과 본문 검색만 필요하면 [Python 도우미](scripts/ripple.py)를 따로 실행한다. 도우미는 Python 표준 라이브러리만 쓰므로 설치할 패키지가 없고, 파일을 읽기만 하고 바꾸지 않는다.

### Codex에 설치하기

아래 명령에는 Git과 Bash, Zsh 같은 POSIX 셸이 필요하다. 도우미는 Python 3.9와 3.14에서 시험했다.

```sh
skills_dir="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$skills_dir"
git clone https://github.com/jongsu-king/paper-ripple.git "$skills_dir/paper-ripple"
cd "$skills_dir/paper-ripple"
```

ZIP으로 이미 설치했다면, 바꾸기 전에 그 폴더에서 직접 고친 내용이 있는지 확인한다. Git으로 설치했고 고친 내용이 없다면 저장소 폴더에서 `git pull --ff-only`로 업데이트한다.

새 Codex 세션을 열고 `$paper-ripple`을 부른다. [스킬 지침](SKILL.md)과 [Codex 화면 문구](agents/openai.yaml)는 한국어다.

### Codex 없이 도우미만 써 보기

위에서 스킬을 설치했다면 그 폴더에서 예제를 실행한다. 아니면 작업 폴더에 저장소를 내려받는다.

```sh
git clone https://github.com/jongsu-king/paper-ripple.git
cd paper-ripple
```

저장소 폴더에서 아래 계산을 실행한다. 두 쌍 모두 **이전 값, 새 값** 순서다. 대조군은 두 분석에서 모두 18.00%였다.

```sh
python3 scripts/ripple.py --value 19.80 17.64 --control 18.00 18.00 --unit '%'
```

이렇게 나온다.

```text
value[%]: 19.8 -> 17.64
control[%]: 18 -> 18
difference[pp]: 1.8 -> -0.36
ratio: 1.1 -> 0.98
relative[%]: 10 -> -2
value vs control: > -> <
```

마지막 줄은 처리군 평균이 대조군보다 높았다가 낮아졌다는 뜻이다. 이렇게 뒤집혔다면 제목과 결론을 다시 봐야 한다.

## Codex에서 쓰기

원고를 주고, 각 판본의 근거가 되는 자료가 무엇인지 알려 준다. 그림 설명, 보충 자료, 심사 답변서도 함께 보려면 첨부한다. 작은 정정이면 원래 구절과 고친 결과를 대화에 바로 붙여 넣어도 된다.

### 검토 요청하기

이 저장소가 들어 있는 Codex 작업 폴더에서 이렇게 요청해 본다.

```text
$paper-ripple examples/solar/manuscript.md를 검토해 줘.
초고는 examples/solar/v1.csv로 썼고, examples/solar/v2.csv가 최종본이야.
달라지는 결론부터 보여 줘. 영향받는 구절마다 위치와 근거를 적고,
원고 문체에 맞는 최소 수정문을 줘. 비슷해 보여도 그대로 둘 값과
근거가 더 필요한 주장도 알려 줘. 원본 파일은 건드리지 마.
```

스킬은 시료, 조건, 지표의 정의, 집계 방식을 기준으로 두 판본의 관측값을 짝지으라고 지시한다. 필요하면 단위, 기준점, 배치나 반복 번호도 확인한다. 판본마다 행 순서가 다르거나, 한 표에 같은 시료를 잰 방법이 여러 가지 들어 있을 때 중요하다.

비교마다 원자료 값에서 파생값을 계산한 다음, 원고가 그 값을 어떻게 설명하는지 본다. 문장에 숫자가 없어도 순위, 임계값, "유일하다"는 주장, 인과 표현을 검토한다.

### 수정본 요청하기

```text
$paper-ripple examples/energy/v1.tsv와 examples/energy/v2.tsv를 비교해 줘.
v2가 최종본이야. examples/energy/draft.tex를 고쳐서 checked.tex라는
별도 파일로 저장해 줘. 표시 자릿수와 인용 키는 그대로 둬.
고친 파일을 다시 확인하고, 이전 값이 남아 있다면 이유를 설명해 줘.
```

검토만 요청하면 원고를 바꾸지 않는다. 수정을 요청할 때는 출력 파일, 범위, 서식 조건을 정할 수 있다. 결과가 잠정값이거나 아직 수렴하지 않았다면 그렇다고 알려 준다. 그래야 조건부 초안과 최종 정정을 구별할 수 있다.

## 예제

예제의 자료와 문장은 모두 합성한 것이다.

### 1. 효과의 방향이 뒤집힐 때

[원래 자료](examples/solar/v1.csv)와 [고친 자료](examples/solar/v2.csv)는 집단의 순서가 다르다. 집단과 조명 조건을 맞춘 뒤에 안정화 전력 변환 효율(stabilized power conversion efficiency, PCE)의 평균을 비교한다. 역방향 스캔 최고 PCE는 별개의 측정값이다.

| 항목 | 원래 분석 | 고친 분석 |
|---|---:|---:|
| 안정화 PCE 평균, 중간층 X | 19.80% | 17.64% |
| 안정화 PCE 평균, 비처리군 | 18.00% | 18.00% |
| X − 비처리군 | +1.80%p | −0.36%p |
| 비처리군 대비 상대 차이 | +10.0% | −2.0% |

![안정화 PCE 평균의 꺾은선 그림. 중간층 X가 19.80%에서 17.64%로 내려가 18.00%에 머문 비처리군 아래로 간다](docs/images/solar-change.ko.png)

*합성 자료 두 판본의 평균. X는 비처리군보다 10.0% 높았다가 2.0% 낮아졌고, 그림 2 설명에 나오는 19% 아래로도 내려갔다.*

X 자체는 판본 사이에 **−2.16%p** 바뀌었다. 고친 분석에서 두 집단의 차이는 **−0.36%p**다. 상대 차이를 적을 때는 반올림하지 않은 평균으로 `(17.64 − 18.00) / 18.00 × 100 = −2.0%`를 계산한다. 17.64%를 17.6%로 먼저 반올림하면 약 −2.2%가 된다.

원고에서 숫자 후보와 숫자가 없는 주장을 함께 찾는다.

```sh
python3 scripts/ripple.py --value 19.80 17.64 --control 18 18 --unit '%' \
  --term 'outperformed' --term 'improves' examples/solar/manuscript.md
```

계산 요약은 [빠른 시작](#codex-없이-도우미만-써-보기)과 같고, 그 뒤에 후보가 나온다. 실제로는 후보마다 원문 줄도 함께 나오는데 여기서는 뺐다.

```text
examples/solar/manuscript.md:L1  term=improves
examples/solar/manuscript.md:L4  19.8 value[%]=old | 10.0 relative[%]=old
examples/solar/manuscript.md:L7  19.8 value[%]=old
examples/solar/manuscript.md:L10  19.80 value[%]=old | 1.80 difference[pp]=old
examples/solar/manuscript.md:L16  19.80 value[%]=old
examples/solar/manuscript.md:L17  19.80 value[%]=old
examples/solar/manuscript.md:L22  term=outperformed
examples/solar/manuscript.md: 7 candidate lines/paragraphs
```

일곱 개 가운데 두 개는 상관없는 값이다. 7번째 줄은 막 두께 19.8 nm이고, 16번째 줄은 비처리군의 최고 스캔 값이다. 놓친 구절도 하나 있다. 19번째 줄의 그림 2 설명은 X만 19%를 넘었다(*exceeded*)고 하는데, 두 검색어가 모두 없다. 그래서 숫자를 가리고 원고를 다시 읽어야 한다.

[초고](examples/solar/manuscript.md)를 검토하면 다음 판단이 구별되어야 한다.

| 위치 | 판단 | 이유 또는 제안 문구 |
|---|---|---|
| 제목 | 수정 | “Mean stabilized efficiency of thin-film solar cells with and without interlayer X”로 바꾸면 효과가 있다는 뜻이 사라진다. |
| 초록 | 수정 | “Devices with interlayer X had a mean stabilized PCE of 17.6%, 2.0% lower than that of untreated devices.” |
| 방법 | 유지 | 19.8 nm는 막 두께다. |
| 결과 | 근거가 나올 때까지 보류 | 고친 평균과 표본 수만으로는 이전의 *p* = 0.004가 그대로인지 알 수 없다. 새 검정 결과나 다시 검정할 자료가 필요하다. |
| 표 1 | 한 칸 수정 | X의 평균 열에서 19.80을 17.64로 바꾼다. 비처리군의 역방향 스캔 최고 PCE 19.80은 그대로 둔다. |
| 그림 2 설명 | 수정 | 안정화 PCE 평균이 19%를 넘는 집단이 없다. 그림 파일은 예제에 없어서 확인하지 못한 상태다. |
| 결론 | 수정 | X는 안정화 평균이 더 낮고 역방향 스캔 최고 PCE는 더 높다. 두 결과를 나눠서 쓴다. |

### 2. 반올림 때문에 임계값을 넘은 것이 안 보일 때

[에너지 예제](examples/energy/)의 기준은 `abs(E_A − E_B) < 50 meV`이고, 반올림하기 전 값으로 판정한다. 건조 모델은 −0.0496 eV에서 −0.0504 eV로 바뀐다. 둘 다 −0.05 eV로 적히지만 크기는 임계값의 서로 다른 쪽에 있다.

![meV 수직선 그림. 건조 모델은 49.6에서 50.4로 움직여 50 meV 기준을 넘고, 두 값 모두 0.05 eV로 적히는 구간 안에 있다. 습윤 모델은 30.2에 머문다](docs/images/energy-threshold.ko.png)

*건조 모델은 기준을 넘었는데 적힌 값 −0.05 eV는 그대로다. 합성 자료다.*

```sh
python3 scripts/ripple.py --value -0.0496 -0.0504 --unit eV \
  --scale 1000 meV --term 'criterion' \
  examples/energy/draft.tex examples/energy/revised.tex
```

```text
value[eV]: -0.0496 -> -0.0504
value[meV]: -49.6 -> -50.4
```

![draft.tex와 revised.tex를 줄마다 비교하고 ripple.py가 찾은 항목을 줄 아래에 적은 그림. 제목, 건조 모델의 값, 마지막 주장이 바뀌고 선행 연구의 49.6 meV는 그대로다](docs/images/energy-before-after.png)

*두 발췌문을 줄마다 비교했다. 빨간 줄이 초고, 초록 줄이 수정본이다. 파란 글자는 위 명령으로 `ripple.py`가 그 줄에서 찾은 항목이다.*

[초고](examples/energy/draft.tex)와 [수정본](examples/energy/revised.tex)을 비교해 본다. 이제 습윤 모델만 기준을 만족한다. 모델 A의 에너지가 더 낮다는 것은 두 환경에서 모두 그대로다. 선행 연구에서 인용한 49.6 meV 장벽은 다른 값이므로 그대로 둔다. 그래서 제대로 고친 원고에서도 이전 크기와 일치하는 숫자가 하나 나온다.

## 작동 방식

스킬과 도우미는 일을 나눠 한다. 도우미는 계산하고 찾는다. 근거를 고르고 문장마다 판단하는 일은 Codex와 저자의 몫이다.

```mermaid
flowchart LR
    A["이전 값과 새 값<br/>--value, --control"] --> B["정확한 분수 계산<br/>metrics()"]
    B --> C["값, 차이,<br/>비, 상대 변화율"]
    D["원고<br/>UTF-8 글 또는 DOCX"] --> E["번호를 매긴<br/>줄 또는 문단"]
    C --> F["적힌 숫자와 비교<br/>matches()"]
    E --> F
    E --> G["낱말 그대로 찾기<br/>--term"]
    F --> H["후보 목록"]
    G --> H
    H --> I{"문맥에서 읽기"}
    I --> J["수정"]
    I --> K["유지"]
    I --> L["근거가 나올 때까지 보류"]
```

| 단계 | 맡는 쪽 | 위치 |
|---|---|---|
| 시료, 조건, 지표, 집계 방식으로 행 짝짓기 | Codex 또는 저자 | [`SKILL.md`](SKILL.md) |
| 판본마다 차이, 비, 상대 변화율 다시 계산 | 도우미 | [`scripts/ripple.py`](scripts/ripple.py)의 `metrics()` |
| 줄이나 DOCX 문단에 번호 매기기 | 도우미 | `lines()`, `paragraphs()` |
| 이전 결과나 새 결과일 수 있는 숫자 찾기 | 도우미 | `matches()`, `scan()` |
| 숫자가 없는 주장 찾기 | Codex 또는 저자. 아는 낱말이면 `--term`이 돕는다. | [`SKILL.md`](SKILL.md) |
| 수정, 유지, 보류 결정 | Codex가 제안하고 저자가 정한다 | – |

적힌 숫자 `p`와 결과 `x`의 차이가 마지막 자리의 절반 이하면 일치로 본다. 소수점 아래가 `d`자리면 `|x − p| ≤ 0.5 × 10^(−d)`이다. 그래서 `17.6`은 17.64와 일치하고 `17.60`은 일치하지 않는다. 천 단위 쉼표, 유니코드 빼기 기호, `1.2e-3` 같은 지수 표기도 읽는다. 결과가 음수인데 본문에 양수가 적혀 있으면 크기끼리도 비교한다. "50.4 meV만큼 낮다"처럼 쓰는 일이 많기 때문이다. 두 판본에서 같은 값은 검색하지 않는다.

## 명령 설명

전체 문법은 `python3 scripts/ripple.py --help`로 본다. 한 번에 비교 하나만 넣는다. 파일을 주지 않으면 계산 결과만 나온다.

| 인자 | 뜻 |
|---|---|
| `--value 이전 새값` | 살펴볼 결과. 두 판본의 단위를 맞춘다. `--unit '%'`를 쓸 때 18%는 `18`로 넣는다. |
| `--control 이전 새값` | 판본마다의 기준값. 대조군이 바뀌지 않았으면 같은 값을 두 번 쓴다. |
| `--unit 단위` | 넣은 값의 단위 이름. `%`를 쓰면 차이를 퍼센트포인트(`pp`)로 표시한다. |
| `--scale 배율 단위` | 값, 대조군, 차이에 양의 배율을 곱한 숫자도 찾는다. 단위가 더 있으면 반복해서 쓴다. |
| `--term 글자` | 대소문자를 가리지 않고 글자 그대로 찾는다. 숫자 검색과 별개로 후보를 더한다. 이것만 쓸 때는 파일이 필요하다. |
| `files` | 검사할 UTF-8 글 파일이나 DOCX. 하나 이상 줄 수 있다. 빈칸이 있는 경로는 따옴표로 묶는다. |

숫자가 없는 주장만 빨리 보려면 낱말만 찾는다.

```sh
python3 scripts/ripple.py --term 'exceeded' --term 'outperformed' examples/solar/manuscript.md
```

### 계산

판본마다 살펴볼 값을 `V`, 대조군을 `C`라 하면 `V − C`, `V / C`, `100 × (V / C − 1)`을 계산한다. 어떤 판본에서 `V`가 음수이거나 `C`가 0 이하면 그 판본의 비와 상대 변화율은 내지 않는다. 비를 적기 전에, 그 측정 척도에서 비가 의미 있는지 확인한다.

입력한 십진수는 정확한 분수로 바꿔 비교한다. 계산 요약에서 앞에 붙은 `~`는 십진수로 어림해 표시했다는 뜻이다. 원고를 검색할 때는 적힌 숫자의 자릿수로 반올림해서 맞을 수 있는 값을 찾는다. 예를 들어 `17.6`은 17.6에서 0.05 안에 있는 값과 맞는다. 반올림 규칙은 저마다 다르므로 양 끝 값에는 표시를 붙인다.

### 검색 결과 읽기

| 표시 | 뜻 |
|---|---|
| `L22`, `p19` | 글 파일의 22번째 줄, DOCX 본문의 19번째 XML 문단. 빈 문단과 표 안의 문단도 센다. |
| `old`, `new` | 적힌 숫자가 그 판본의 결과일 수 있다. 시료, 열, 단위, 앞뒤 문장을 확인한다. |
| `old/new` | 그 자릿수에서는 두 판본이 모두 맞는다. 반올림하지 않은 값으로 주장을 확인한다. |
| `(absolute)` | “lower by 50.4 meV”처럼, 음수인 결과의 크기를 양수로 적은 것일 수 있다. |
| `?` | 값이 정확히 반올림 경계에 있다. |
| `INCOMPLETE` | 파일을 끝까지 검사하지 못했다. 오류를 표준 오류로 알리고 다음 파일로 넘어간다. |

마지막 숫자는 후보가 나온 줄이나 문단의 수다. 한 줄에서 여러 개가 맞아도 한 번만 센다. 종료 코드 `0`은 실행이 끝났다는 뜻이고, 후보가 없어도 `0`이다. `1`은 파일 처리 오류, `2`는 잘못된 인자다.

### 입력과 출력

| 파일 | 읽는 방법 | 위치 표시 |
|---|---|---|
| `.docx` | 본문에 있는 모든 문단의 글. 표 안의 칸도 포함한다. | `p19` |
| `.tex`, `.md`, `.txt`, `.csv` 등 나머지 | UTF-8 글로 보고 한 줄씩 읽는다. | `L22` |

결과는 표준 출력으로, 파일 오류는 표준 오류로 나온다. 도우미는 파일을 쓰지 않는다.

## 한계

- **근거 고르기.** 도우미는 직접 넣은 값만 쓴다. 원자료에서 어느 행과 열을 볼지는 Codex나 저자가 정해야 한다. CSV를 검색 대상으로 주면 표 구조를 해석하지 않고 글로만 훑는다.
- **후보일 뿐이다.** 도우미는 바뀌지 않은 값과 흔한 그림·표 번호 일부를 건너뛴다. 숫자의 뜻을 판단하거나 앞뒤 문장에서 단위를 알아내지는 못한다. 고치기 전에 하나씩 확인한다.
- **문서 범위.** UTF-8 글의 줄과 DOCX 본문 문단·표의 일반 글자만 읽는다. LaTeX에서 불러오는 파일은 따로 준다. 수식, 변경 추적, 머리말, 각주, 그림 속 글자, 스캔한 쪽, PDF는 따로 확인한다.
- **과학적 해석.** 평균이 바뀌었다는 것만으로는 유의성, 불확도, 인과를 말할 수 없다. 예제는 특정한 실패 사례를 다룰 뿐이고, 실제 원고에서의 정확도는 측정하지 않았다.

## 문제 해결

| 나오는 말 | 원인과 해결 |
|---|---|
| `INCOMPLETE …: No such file or directory` | 경로가 틀렸다. 예제 명령은 저장소 폴더에서 실행한다고 보고 적었다. |
| `INCOMPLETE …: 'utf-8' codec can't decode …`, `expected UTF-8 text or DOCX` | PDF나 옛 `.doc`이거나 다른 인코딩의 글이다. UTF-8 글이나 `.docx`로 저장한다. |
| `INCOMPLETE …: File is not a zip file` | 이름만 `.docx`이고 실제로는 DOCX가 아니다. |
| `provide --value OLD NEW, or --term with at least one document` | `--control`, `--unit`, `--scale`에는 `--value`가 필요하고, `--term`만 쓸 때는 파일이 필요하다. |
| `ratio: n/a` | 그 판본에서 살펴볼 값이 음수이거나 대조군이 0 이하다. 일부러 비를 내지 않는다. |
| 본문에 있는 말을 `--term`이 못 찾는다 | 한 줄씩 찾기 때문에 다음 줄로 넘어간 구절은 찾지 못한다. 눈에 띄는 낱말 하나로 찾는다. |
| 상관없는 후보가 많다 | `2`, `20`처럼 자릿수가 적은 숫자는 여러 결과와 맞는다. 열, 단위, 앞뒤 낱말로 판단한다. |

문제를 알릴 때는 명령, 출력, 그 문제가 드러나는 짧은 가상 문장을 적어 [이슈를 열어 달라](https://github.com/jongsu-king/paper-ripple/issues). 발표하지 않은 원고나 자료는 올리지 않는다.

## 시험과 소스

저장소 폴더에서 자동 시험을 실행한다.

```sh
python3 -B -m unittest discover -s tests -v
```

[시험 12개](tests/test_ripple.py)는 비교, 바뀌는 대조군, 내지 않는 비, 반올림 경계, 지수 표기, 입력 오류, 글자 검색, DOCX 표를 다룬다. DOCX 시험은 임시 문서를 직접 만들고, 검색한 뒤에도 파일이 그대로인지 확인한다. 이 시험은 Python 도우미만 본다. Codex의 편집 판단을 평가하려면 예제를 따로 검토한다.

| 항목 | 상태 |
|---|---|
| 도우미 시험 | macOS의 Python 3.9.6과 3.14.7에서 12개 통과 |
| 이 README의 명령과 출력 | `examples/`의 파일로 실행한 결과 |
| Windows, Linux | 저장소에 시험 기록이 없음 |
| 스킬을 쓴 편집 판단 | 측정하지 않음 |
| 실제 원고에서의 정확도 | 측정하지 않음 |

그림은 예제 파일과 도우미의 함수로 그렸다. 다시 그리려면 `matplotlib`과 Pillow를 설치하고 실행한다.

```sh
python3 docs/make_figures.py
```

| 파일 | 용도 |
|---|---|
| [SKILL.md](SKILL.md) | 스킬을 쓰는 때, 근거를 따라가는 방법, 수정안을 알리는 방법 |
| [agents/openai.yaml](agents/openai.yaml) | 표시 이름, 짧은 설명, 추천 프롬프트 |
| [scripts/ripple.py](scripts/ripple.py) | 표준 라이브러리만 쓰는 계산과 문서 검색 |
| [examples/](examples/) | 합성 자료 두 벌과 원고 발췌 |
| [tests/test_ripple.py](tests/test_ripple.py) | 명령과 계산을 확인하는 시험 |
| [docs/](docs/) | 두 README에 쓰는 그림과 그림을 그리는 스크립트 |

## 인용

이 소프트웨어를 썼다면 이렇게 인용한다.

> Lim, J. (2026). *paper-ripple: tracing revised results through a scientific manuscript* (v0.1.0). Zenodo. https://doi.org/10.5281/zenodo.25510782

- 모든 버전(항상 최신 버전으로 연결): [10.5281/zenodo.25510781](https://doi.org/10.5281/zenodo.25510781)
- 버전 0.1.0: [10.5281/zenodo.25510782](https://doi.org/10.5281/zenodo.25510782)
- 기계가 읽는 인용 정보: [CITATION.cff](CITATION.cff)

## 라이선스

[MIT License](LICENSE) · Copyright (c) 2026 jongsu-king
