# Kobo 한글 패치

[English instructions](README.en.md) · [릴리스 및 체크섬](https://github.com/2J/kobo-korean/releases/tag/v1.0.0)

코보를 켤 때 책 제목, 저자, 컬렉션 이름이 □□□로 보이면 이 글꼴 패치를 사용하세요. 책을 먼저 열지 않아도 한글이 표시됩니다.

**[Kobo Aura ONE (N709)](https://help.kobo.com/hc/en-us/articles/360019127213-Kobo-Aura-ONE) · 소프트웨어 4.38.23852 전용**<br>
기기에서 **More → Settings → Device information → Software version**을 확인하세요. [버전 확인 방법](https://help.kobo.com/hc/en-us/articles/360024773213-Find-your-eReader-s-software-version)<br>
다른 모델이나 버전에는 설치하지 마세요. 이 파일은 기종을 자동으로 확인하지 않습니다.

## [한글 패치 다운로드 ↓  KoboRoot.tgz](https://github.com/2J/kobo-korean/releases/download/v1.0.0/KoboRoot.tgz)

1. 코보를 충분히 충전하고 중요한 책과 메모를 백업하세요. USB로 컴퓨터에 연결한 뒤 코보에서 **Connect**를 누르세요.
2. 다운로드한 `KoboRoot.tgz`를 **압축을 풀지 않고** `KOBOeReader` 안의 **`.kobo`** 폴더에 복사하세요. 같은 이름의 파일이 이미 있으면 기존 업데이트부터 완료하세요.
3. 컴퓨터에서 코보를 **안전하게 꺼내기** 한 뒤 자동 업데이트와 재시작이 끝날 때까지 기다리세요. 업데이트 중에는 전원을 끄지 마세요.

```text
KOBOeReader
└── .kobo
    └── KoboRoot.tgz
```

폴더가 안 보이면 Mac의 Finder에서 **⌘ ⇧ .** 을 누르거나 Windows 탐색기에서 **보기 → 표시 → 숨긴 항목**을 켜세요.<br>
Safari가 파일을 자동으로 풀었다면 [ZIP으로 받기](https://github.com/2J/kobo-korean/releases/download/v1.0.0/Kobo-Korean-Aura-ONE.zip)를 선택하세요. ZIP만 한 번 풀고 안에 있는 `KoboRoot.tgz`를 복사하세요.

## 설치 확인

재시작 직후 **My Books → Books**와 **Collections**에서 한글을 확인하세요. 본문에만 네모가 보이면 책에서 **Aa → Font Face → Georgia**를 선택해 보세요. 책에 지정된 글꼴이 우선할 수도 있습니다.

이 비공식 패치는 시스템 글꼴 8개를 교체해 영문 메뉴의 글꼴도 달라집니다. 메뉴 번역이나 한글 키보드는 포함하지 않습니다. 한자와 다른 언어의 글꼴 지원 범위는 다를 수 있습니다.

## 원래 글꼴로 되돌리기

같은 버전의 Aura ONE에서 [Kobo 정식 펌웨어 ZIP](https://ereaderfiles.kobo.com/firmwares/kobo6/Oct2026/kobo-update-4.38.23852.zip)을 받아 [공식 설치 안내](https://help.kobo.com/hc/en-us/articles/35059171032727-Manually-Updating-your-Kobo-eReader-device-Firmware)에 따라 복원하세요. 정식 펌웨어는 바깥쪽 ZIP을 풀고 **내용물 전체**를 복사합니다. 다른 사용자 설정 패치도 교체될 수 있습니다. 더 최신 버전에서 이전 버전으로 되돌리지 마세요.

펌웨어를 업데이트하면 한글 패치가 사라질 수 있습니다. 그때는 새 버전과 호환되는 패치를 확인하세요.

[구성 파일, 테스트 및 라이선스](BUILD.md)
