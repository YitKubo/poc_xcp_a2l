# xcp-a2l-sils

SILS 環境で **XCP による RAM 計測** と **A2L による RAM リード** を、手を動かして理解するためのサンプルです。

```
pytest ──XCP(TCP 既定 / UDP)──> VECU (C) <──SIL Kit 仮想CAN──> Plant (Python)
```

- VECU（C）: PI 制御 + XCPlite。ビルド時に a2ltool が ELF から **A2L を自動生成**
- Plant（Python）: モータモデル。SIL Kit の仮想 CAN（DBC）で VECU とつながる
- pytest: Plant を操作し、XCP で VECU の RAM を計測して合否判定

## クイックスタート

```bash
docker compose build
docker compose run --rm dev bash      # 以降はコンテナ内
  uv sync
  cmake --preset default && cmake --build --preset default
  pytest                              # 24 件が通れば成功（約 55 秒）
  pytest --xcp-transport udp          # UDP でも
```

## ドキュメント
**[docs/index.md](docs/index.md)** から章順に読んでください（XCP・TCP/UDP が初めてでも読めるようにしています）。
図は `scripts/render_diagrams.sh` で PlantUML から SVG を再生成できます。

## 使っている OSS
[XCPlite](https://github.com/vectorgrp/XCPlite) / [a2ltool](https://github.com/DanielT/a2ltool) / [pyXCP](https://github.com/christoph2/pyxcp) / [pya2ldb](https://github.com/christoph2/pya2l) / [SIL Kit](https://github.com/vectorgrp/sil-kit) / [cantools](https://github.com/cantools/cantools) / pytest / CMake / uv / PlantUML
