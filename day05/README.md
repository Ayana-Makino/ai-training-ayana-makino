# Day 05

## 受講者が実装する場所

- `day05/app.py` の `answer_with_rag()`

## 目的

- 公開データを使ってRAGの最小構成を作る
- 回答に根拠（出典）を必ず付ける

## ゴール（完了条件）

- `Answer:` と `Sources:` が必ず出力される
- ヒットなしの場合でも `Sources:` に `- (none)` が出る

## データ出典/ライセンス

- データ名：Python公式ドキュメント（json、venv、Logging HOWTO）
- URL：
  - https://docs.python.org/3.13/library/json.html
  - https://docs.python.org/3.13/library/venv.html
  - https://docs.python.org/3.13/howto/logging.html
- ライセンス：
  - Python Software Foundation License Version 2
  - https://docs.python.org/3.13/license.html

## 機能要件

コマンド

- `python -m day05.app` で起動できること（モジュール名は固定）

データ配置

- `day05/data/` 配下に、取り込むドキュメントを配置する
  - 形式はテキスト（`.txt`）でOK
  - 公開データから取得した本文を貼り付けてもよい

必須オプション

- `--question`：質問（文字列、必須）

出力（標準出力）

以下の形式で出力してください。

1. `Answer:` 行に回答
2. `Sources:` の下に参照元を列挙（最低1件）

例：

```
Answer: ...
Sources:
- <URL or ファイル名> (excerpt: "...")
```

検索ヒットなし時

- `Answer:` は「該当する根拠が見つからない」旨を返す
- `Sources:` は空にせず、代わりに `- (none)` を出す

終了コード

- 正常終了：`0`
- 入力不備：`2`
- 実行失敗（データ読み込み失敗等）：`1`

## 実装タスク

- `day05/app.py` の `answer_with_rag()` を実装し、機能要件を満たす
- `day05/data/` にデータを配置し、出典/ライセンスを README に記載する

## 実行方法

## 事前設定

Day02と同様にAWS認証情報を設定する。

```powershell
$env:AWS_PROFILE = "training"
$env:AWS_REGION = "ap-northeast-1"
$env:BEDROCK_MODEL_ID = "amazon.nova-lite-v1:0"
```

### データの取得/配置方法

1. 公開データ（テキスト形式）を用意する
2. `day05/data/` ディレクトリを作成し、テキストファイルを配置する

```bash
mkdir -p day05/data
# 例：公開データをテキストで保存
# ※ 出典とライセンスを上記「データ出典/ライセンス」セクションに記載すること
```

Windows（PowerShell）の場合：

```powershell
New-Item -ItemType Directory -Force -Path day05\data
```

### 実行コマンド例

```bash
# 基本的な実行
python -m day05.app --question "〇〇について教えて"
```

### 期待する出力例

```
Answer: 〇〇は...です。

Sources:
- day05/data/sample.txt (excerpt: "〇〇は...")
```

---

**以下は受講者が記入してください**

## 提出物

- `day05/app.py`
- `day05/README.md`

## セルフレビュー

- 正常系：答えと根拠がセットで出る
- 正常系：JSON、仮想環境、ログに関する質問を入力し、回答と対応する出典が表示されることを確認した（終了コード0）
- 正常系：複数の資料に関連する質問で、複数の出典が表示されることを確認した（終了コード0）
- 異常系：検索ヒットがない場合に、根拠が見つからない旨とSourcesに-が表示されることを確認した（終了コード0）
- 異常系：必須引数の未指定時にエラーとなることを確認した（終了コード2）
- 境界：長文入力でも正常に回答と出典が表示されることを確認した（終了コード0）
- 再実行：同じ質問で複数回実行しても出典が欠けないことを確認した（終了コード0）

## 根拠提示

- 検索で取得したファイル名と本文の抜粋をsourcesに表示する
- 出典はLLMに生成させず、プログラム側で実際の検索結果から作成する
- 検索ヒットなしの場合はLLMを呼び出さず、根拠が見つからない旨を表示する

## リサーチメモ（任意）

調べたURLや、理解した要点をメモしてください。

- RAGとは、外部資料を検索し、取得した情報をもとにLLMが回答を生成する仕組みである
- チャンクとは、文書を検索しやすい単位に分割したものである
- Embeddingとは、文章等の特徴をベクトルに変換する技術である
- ベクトル検索では、意味の類似性を利用して関連情報を検索できる
- 根拠提示によって、回答の内容を人間が確認しやすくなる
- RAGを利用してもハルシネーションを完全に防止できるわけではない