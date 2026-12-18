# paper-ripple

**재분석한 결과를 논문 어디까지 반영해야 할까?** · A Codex skill for tracing revised results through a manuscript, from numerical comparisons to claims in the title and conclusions.

초록과 표가 서로 일치해도 둘 다 이전 분석 결과일 수 있습니다. `paper-ripple`은 두 버전의 결과를 대조한 뒤, 바뀐 숫자와 그 숫자에 의존하는 문장을 찾아 근거와 수정안을 제시합니다.

## 예시 · 향상이 감소로 바뀌는 경우

[가상 태양전지 원고](examples/solar/manuscript.md)의 처리군 효율을 다시 분석했습니다. 대조군 평균은 두 판본 모두 18.00%입니다.

| 평균 안정화 효율 | [초안 자료](examples/solar/v1.csv) | [정정 자료](examples/solar/v2.csv) |
|---|---:|---:|
| 처리군 | 19.80% | 17.64% |
| 처리군 − 대조군 | +1.80%p | −0.36%p |
| 대조군 대비 상대 변화율 | +10.0% | −2.0% |

- **수정** · 제목의 *improves*와 결론의 *outperformed*를 다시 검토합니다. 초록은 “Devices with interlayer X had a mean stabilized efficiency of 17.6%, 2.0% lower than that of untreated devices.”로 쓸 수 있습니다.
- **유지** · 두께 19.8 nm와 대조군의 역방향 스캔 최고 효율 19.80%는 서로 다른 측정값입니다.
- **보류** · 새 평균만으로는 기존 검정 결과인 *p* = 0.004를 확인할 수 없습니다. 새 검정 결과나 재검정에 필요한 자료를 확인합니다.

## Codex에서 사용하기

Git과 Python 3.9 이상이 있는 환경에서 아래 명령으로 설치합니다. 검산 도구는 Python 표준 라이브러리만 사용합니다. 같은 이름의 스킬이 이미 설치되어 있으면 기존 폴더를 먼저 확인하세요.

```sh
skills_dir="${CODEX_HOME:-$HOME/.codex}/skills"
mkdir -p "$skills_dir"
git clone https://github.com/jongsu-king/paper-ripple.git "$skills_dir/paper-ripple"
```

새 Codex 대화에 원고와 변경 전후 자료를 첨부하고 기준이 되는 판본을 지정합니다.

> $paper-ripple v1.csv가 초안 자료이고 v2.csv가 확정본이야. manuscript.md의 제목, 초록, 표, 캡션, 결론에서 바뀌어야 할 곳을 찾아줘. 원본은 유지하고 위치, 근거, 영문 대체문을 보여줘.

[스킬의 판단 기준](SKILL.md)은 시료, 조건, 지표 정의, 집계 방식으로 자료를 연결합니다. 숫자가 없는 문장도 검토하고, 수정본을 요청하면 편집 후 남은 이전 값과 비교 방향을 다시 확인합니다.

## 터미널에서 검산하기

저장소 루트에서 다음 명령을 실행할 수 있습니다. `--value`와 `--control`에는 각각 구판 값, 신판 값 순서로 넣습니다. `--term`은 원고에서 함께 찾을 표현입니다.

```sh
python3 scripts/ripple.py --value 19.80 17.64 --control 18 18 --unit '%' \
  --term 'outperformed' examples/solar/manuscript.md
```

[에너지 예제](examples/energy/)에서는 절댓값이 49.6에서 50.4 meV로 바뀝니다. 두 값은 eV 단위에서 소수 둘째 자리까지 똑같이 보이지만, 50 meV 미만 기준을 충족하는지는 달라집니다. [초안](examples/energy/draft.tex)과 [수정 예시](examples/energy/revised.tex)를 비교해 보세요.

```sh
python3 scripts/ripple.py --value -0.0496 -0.0504 --unit eV --scale 1000 meV \
  --term 'criterion' examples/energy/draft.tex examples/energy/revised.tex
```

[검산 스크립트](scripts/ripple.py)는 파일을 읽어 수치와 검색 후보를 출력합니다. `old/new`는 해당 자리수로 두 값 모두 표시될 수 있음을, `?`는 반올림 경계를, `absolute`는 절댓값으로 일치하는 후보를 뜻합니다. 스크립트는 원고를 고치지 않습니다. 대체문 작성과 문맥 판단은 Codex에서 수행합니다.

## 검사 범위와 테스트

- UTF-8 텍스트(Markdown, LaTeX 포함)와 DOCX 본문·표의 일반 텍스트에서 검색합니다. DOCX의 `p` 번호는 XML 문단 순서입니다.
- PDF, 그림 속 글자, 복잡한 수식, 각주와 변경 추적은 원본에서 별도로 확인하세요.
- 예제는 모두 합성 자료입니다. 자동 테스트는 검산과 후보 검색 동작을 검사합니다. 실제 연구 원고에서의 정확도는 아직 평가하지 않았습니다.

```sh
python3 -B -m unittest discover -s tests -v
```
