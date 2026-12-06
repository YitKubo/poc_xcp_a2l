# 用語集

| 用語 | 意味 |
|---|---|
| **ECU** | Electronic Control Unit。車載の制御用コンピュータ |
| **VECU** | Virtual ECU。ECU のソフトを PC 上で動かしたもの |
| **SILS** | Software-In-the-Loop Simulation。実機なしでソフトだけで閉ループを試す方式 |
| **Plant（プラント）** | 制御される側（モータ、車両など）のモデル |
| **RAM 計測** | 動作中の変数（RAM）の値を外から読むこと |
| **XCP** | 計測・適合のための通信プロトコル（ASAM 標準）。X = 色々なトランスポートで使える |
| **マスタ / スレーブ** | XCP で、頼む側（ツール、pyXCP）/ 応える側（ECU、XCPlite） |
| **CONNECT** | XCP の接続開始コマンド |
| **SHORT_UPLOAD** | 番地とバイト数を指定して RAM を 1 回読むコマンド |
| **DAQ** | Data AcQuisition。設定しておくと ECU が周期的に値を送る仕組み |
| **イベント** | DAQ がサンプリングする ECU 内の瞬間（例: 10ms タスク） |
| **ODT / DAQ リスト** | DAQ の設定単位。どの変数を 1 パケットに詰めるか |
| **アドレス拡張** | XCP の番地に付く 1 バイトの補助情報。このサンプルでは 0（絶対アドレス） |
| **A2L (ASAP2)** | 変数の名前・番地・型・単位を書いたテキストファイル |
| **MEASUREMENT** | A2L で「観測する値」の定義 |
| **CHARACTERISTIC** | A2L で「調整するパラメータ」の定義 |
| **IF_DATA** | A2L の中の、トランスポート固有の情報を書く場所 |
| **ELF** | コンパイル結果の実行ファイル形式 |
| **DWARF** | ELF に入るデバッグ情報（変数名・型・番地） |
| **PIE / ASLR** | 実行ごとにロード先を変える仕組み。A2L の番地が「ロード先からの距離」である理由 |
| **TCP / UDP** | ネットワークの運び方。TCP=確実・接続あり（このサンプルの既定）、UDP=軽い・保証なし |
| **CTR** | XCP on Ethernet ヘッダのカウンタ。欠落の検出に使う |
| **CAN** | 車載の通信線。1 フレーム最大 8 バイト（FD 以外） |
| **DBC** | CAN のフレームと信号の定義ファイル |
| **SIL Kit** | Vector 社の OSS。SILS の参加者同士をつなぐライブラリ |
| **participant** | SIL Kit に参加する 1 プログラム |
| **registry** | SIL Kit の受付。参加者の接続を仲介する |
| **a2ltool** | ELF から A2L を作る/更新する OSS |
| **XCPlite** | XCP スレーブの軽量な OSS 実装 |
| **pyXCP** | Python の XCP マスタ OSS |
| **cantools** | DBC を読み、Python と C のコードを作る OSS |
| **ADR** | Architecture Decision Record。設計判断の記録 |
