# 시험 (개발용입니다. 키트를 쓰는 데는 필요 없어요)

```
python tests/run_all.py
```

- 필요한 것: Windows, Python 3, Node.js, `pip install playwright` (화면 시험은 PC의 Edge 를 씁니다)
- 진짜 Vercel·npm 은 부르지 않고 가짜 프로그램으로 확인합니다. `test_node` 만 nodejs.org 목록을 읽습니다.
- `test_node` 는 임시 레지스트리 칸만 쓰고 지웁니다. `test_rules` 는 가상 드라이브를 잠깐 만들고 지웁니다.
- 설명서 PDF·화면 그림 도구는 `tools/` 에 있습니다. (예: `python tools/render.py .`, `python tools/check.py .`)
- 이 두 폴더는 내려받는 압축 파일(릴리스·Download ZIP)에는 들어가지 않습니다.
