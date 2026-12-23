# GSX-80 예제 프로그램

`GSXROSE`, `GSXCHART`, `GSXDRAW`의 소스입니다. GSX-80(BDOS 115)을 호출해 280x192 화면에 그림을 표시합니다.

```
python build.py [출력.dsk]
```

`../GSX80D1.DSK`를 읽어 세 프로그램을 더한 `../GSX80D1-ROSE.DSK`를 만듭니다. Python 3 표준 라이브러리만 씁니다.

| 파일 | 내용 |
|---|---|
| `pictures.py` | 그림 (원형 그물, 막대그래프, DR Graph와 DR Draw 화면을 본뜬 그림) |
| `build.py` | Z80 재생 프로그램, `.COM` 만들기, CP/M 디스크에 파일 추가 |
| `hershey.json` | 획 글꼴. ASCII 32-126의 획 문자열 |

- `.COM` 앞부분 `380h`바이트는 `ALSDEMO.COM`에 붙어 있는 GSX 로더(GENGRAF)를 그대로 씁니다.
- 그래프의 수치는 원본 화면을 눈으로 읽은 값입니다.
- 글꼴은 A. V. Hershey가 미국 National Bureau of Standards에서 만든 Hershey Fonts이며, OpenCV에 들어 있는 데이터에서 가져왔습니다.
