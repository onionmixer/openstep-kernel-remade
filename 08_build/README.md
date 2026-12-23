# 빌드 환경과 산출물

최종 컴파일러는 **GCC 2.7**이다. [호환 기준](GCC27_COMPATIBILITY.md)에 따라
정확한 패치 버전/NeXT 수정판·target을 고정하고 전체 커널 컴파일·링크를 검증한다.

- `runs/<RID>/`(로컬 전용, git 제외): 실기 빌드 실행 하나마다의 스테이징 사본·명령·로그·출력(`kr_run.py`; 같은 RID 는 다시 쓰지 않음, `runs/REGISTRY`). `runs/tools/` 에 스테이지와 명령 파일이 있습니다.
- `artifacts/`(로컬 전용): 실행별 기록, 실기 도구 지문(`tools-pre.txt`·`tools-post.txt` 와 앞붙이가 있는 `*-tools-pre.txt`·`*-tools-post.txt`), SDK 사본(`m0p413/sdk-m68k`, `m0p792/sdk-sparc`), 관문 사본(`m3p<N>/gates`).
- `toolchains/`(로컬 전용): 실기 도구의 해시 기록(`real-i386-20261001/`, `real-cross-20261009/`).
- `native/`: 저장소의 파일만으로 실기 혼자서 하는 빌드(`BUILDING_ON_OPENSTEP.md`, 계획 1130).
- `configs/`, `logs/`: 처음 준비 때의 빈 자리입니다(지금은 쓰지 않음).

빌드 명령과 절차는 `HOWTOCOMPILE.md` 에 있습니다. 세 아키텍처 모두 OPENSTEP 4.2 i386 실기의 `cc-744.13`(GCC 2.7.2.1)로 컴파일·링크하며, 결과 커널은 원본과 바이트까지 같습니다(`02_plan/STATUS.md`). `environment.json` 은 2026-09 준비 당시 호스트 PATH 의 도구 목록이며, 커널 빌드에는 쓰지 않습니다.
