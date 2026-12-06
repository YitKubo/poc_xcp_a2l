# ADR-0008 XCP のトランスポートは UDP を既定にし、TCP も選べる

## 背景
XCP on Ethernet には TCP と UDP があり、どちらを標準にするか決める必要がある。学習者が違いを体験できることも大事。

## 選択肢
- UDP を既定、TCP も選択可
- TCP のみ
- UDP のみ

## 決定
既定は UDP。VECU の `--xcp-transport tcp|udp` と pytest の `--xcp-transport` で切り替える。両方で全テストが通ることを確認済み。

## 理由
- DAQ は高頻度で一方向に流すため、軽い UDP が一般的
- 同じ PC の中では欠落が起きにくく、UDP の弱点が出にくい
- 切り替えを残すことで、違いを [04 章](../04_xcp_ram_read.md) で体験できる

## 差し替えるには
実行時のオプションだけで切り替えられる。固定したいなら `conftest.py` の既定値を変える。
