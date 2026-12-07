# skill-generate-reception-list-from-square-order

Square のオーダーCSVから、イベントの受付名簿を生成する Codex スキルです。
分割されたCSVをまとめ、「名前」「チケット種別」の2カラムで出力します。

```csv
名前,チケット種別
サンプル太郎,standard
sample-handle,on-site
```

既定では購入時に入力された受付名を使います。注文の氏名への切り替えにも対応しています。
Square APIや認証情報は使わず、手元にダウンロードしたCSVを処理します。

## 必要なもの

- Python 3（外部パッケージのインストールは不要）
- 日本語の列名で出力された Square のオーダーCSV
- スキルとして使う場合は Codex。Pythonスクリプトだけでも実行できます。

## Square 側の商品設定例

このスキルで読み取れる設定の例です。商品名・価格・SKUはイベントに合わせて変更できます。

| 設定項目 | 例 | 用途 |
|---|---|---|
| 商品名 | `Sample Event 2026 ticket` | 対象イベントのチケット |
| バリエーション | `standard` | オンライン決済用 |
| standard の価格 | 3,000円 | 購入時に決済する金額 |
| standard のSKU | `sample2026-ticket` | 商品管理用。スクリプトの抽出条件には使いません |
| バリエーション | `on-site` | 当日現金払いの予約用 |
| on-site の価格 | 0円 | 予約時には徴収せず、会場で参加費を受け取る運用 |
| on-site のSKU | `sample2026-onsite-ticket` | 商品管理用 |
| 商品のテキスト入力型カスタマイズ | `受付名（ハンドルネーム可）` | 参加者が受付で名乗る名前。入力必須に設定 |
| 購入数量 | 1人につき1枚 | 現在のスクリプトは商品数1の行を処理します |

1. Square の商品ライブラリでチケット商品を作成します。
2. 商品のバリエーションとして、必要なチケット種別と価格を登録します。
3. オンライン販売の商品設定で、受付名を入力するテキスト型カスタマイズを商品に追加します。
4. 商品を販売する決済リンクを作成し、購入画面にチケット種別と受付名の入力欄が表示されることを確認します。

設定方法は、Square公式の[商品バリエーションとオプションを作成・編集する](https://squareup.com/help/jp/ja/article/6689-item-options)、[カスタマイズを作成・編集する](https://squareup.com/help/jp/ja/article/5119-create-and-manage-item-modifiers)、[決済リンクを作成・共有する](https://squareup.com/help/jp/ja/article/6692-get-started-with-square-checkout-links)を参照してください。

**このスクリプトとの接続点は、実際に出力されるCSVの値です。** 受付名は `商品カスタマイズ` 列に次の形式で入っている必要があります。

```text
1 x 受付名（ハンドルネーム可）: sample-handle
```

受付名のラベルは上記と同じ文字列にしてください。決済リンク単位の「カスタムフィールド」は、商品のカスタマイズと同じ列へ出力されるとは限りません。販売前にテスト注文をエクスポートし、この形式になっていることを確認してください。別のラベルや複数のカスタマイズを使う場合は、スクリプト側の対応が必要です。

`on-site` の0円は、この運用では「現地で支払うための予約」を意味します。名簿には含めますが、CSVだけで当日の入金や出席を判定することはできません。

## オーダーCSVのエクスポート

1. Square データにログインし、対象のオーダー一覧を開きます。
2. イベントの販売期間などで対象を絞り込み、エクスポートします。
3. 形式を選べる場合は、下表の列を含む形式を選びます。「レガシーSquare オンラインビジネスCSV」が表示される環境では、その形式も確認してください。
4. ZIPでダウンロードされた場合は展開し、同じイベントのCSVを入力用フォルダにまとめます。

オーダーの出力形式については、[Square公式コミュニティ「注文、オーダーのエクスポートについて」](https://community.squareup.com/t5/Square-%E3%82%B3%E3%83%9F%E3%83%A5%E3%83%8B%E3%83%86%E3%82%A3%E3%83%95%E3%82%A9%E3%83%A9%E3%83%A0/%E6%B3%A8%E6%96%87-%E3%82%AA%E3%83%80%E3%81%AE%E3%82%A8%E3%82%AF%E3%82%B9%E3%83%9D%E3%83%88%E3%81%AB%E3%81%A4%E3%81%84%E3%81%A6/m-p/716092)のSquare担当者による案内を参照してください。画面名や選択できる形式は環境によって異なるため、出力後に列を確認してください。

CSV出力の公式ヘルプには[取引履歴を表示・検索する](https://squareup.com/help/jp/ja/article/5145-transaction-search)もあります。ただし、取引履歴CSVとオーダーCSVは別形式です。このスキルには、次の列が含まれる**オーダーCSV**を使用してください。

| 列名 | 必要な内容 |
|---|---|
| `レシート番号` | 空でない注文識別子。重複の検出に使用 |
| `商品数` | `1` |
| `注文が返金された金額` | 空欄または `0` |
| `商品バリエーション` | `standard`、`on-site` などのチケット種別 |
| `商品カスタマイズ` | 受付名モードで必要。上記形式の受付名 |
| `注文名` | 注文の氏名モードで必要 |

対応する文字コードはBOM付きUTF-16、UTF-8（BOMの有無は不問）。区切り文字はタブまたはカンマです。Excelなどで変換せず、ダウンロードしたファイルをそのまま入力できます。

## スキルの導入

### このリポジトリ内で使う

```sh
git clone https://github.com/LEFTFORU/skill-generate-reception-list-from-square-order.git
cd skill-generate-reception-list-from-square-order
```

このディレクトリをCodexで開きます。付属の [AGENTS.md](AGENTS.md) が [SKILL.md](skills/square-reception-list/SKILL.md) を参照するため、スキルフォルダを移動せず利用できます。

### 別のプロジェクトに導入する

クローンしたリポジトリのルートで、導入先のプロジェクトを指定してコピーします。以下はmacOS / Linuxのシェル向けです。

```sh
target_project="/path/to/event-project"
mkdir -p "$target_project/.agents/skills"
test ! -e "$target_project/.agents/skills/square-reception-list" && \
  cp -R skills/square-reception-list "$target_project/.agents/skills/"
```

コピー先がすでに存在する場合はコピーしません。更新する場合は既存の内容を確認してください。導入先をCodexで開き、スキルが表示されない場合は新しいセッションで確認します。

Codexのスキル配置先は[公式ドキュメント「Build skills」](https://learn.chatgpt.com/docs/build-skills#where-codex-loads-local-skills)を参照してください。

## 使い方

### Codexに依頼する

このリポジトリでは、次のように依頼できます。

```text
skills/square-reception-list/SKILL.md を使って、orders/ 内のオーダーCSVから
名前・チケット種別の2カラムで受付名簿を作って。出力先は受付名簿.csv。
```

`.agents/skills/` に導入した場合は、スキル名で呼び出せます。

```text
$square-reception-list
orders/ 内のSquareオーダーCSVから受付名簿.csvを作って。
名前には受付名を使って。
```

注文の氏名を使いたい場合は「受付名ではなく、注文名を使って」と指定します。欠席者の除外やCSVにない追加参加者の反映が必要な場合は、その条件も伝えてください。

### スクリプトを直接実行する

入力CSVを `orders/` に置き、このリポジトリのルートで実行します。

```sh
python3 skills/square-reception-list/scripts/generate.py \
  --output 受付名簿.csv \
  orders/*.csv
```

注文の氏名を使う場合：

```sh
python3 skills/square-reception-list/scripts/generate.py \
  --name-source order \
  --output 受付名簿_注文名.csv \
  orders/*.csv
```

別プロジェクトへコピーした場合、スクリプトのパスは `.agents/skills/square-reception-list/scripts/generate.py` に読み替えてください。

出力はUTF-8 BOM付きCSVです。処理後に人数・チケット種別ごとの件数・重複除外件数が表示され、保存したCSVの読み戻し検証も行います。行は入力ファイルの指定順・ファイル内の行順に並びます。商品名やSKUによる自動絞り込みは行わないため、入力には対象イベントのチケット注文だけを含めてください。

## 重複・エラー時の動作

| 状態 | 動作 |
|---|---|
| レシート番号と全項目が同一 | 重複行を除外 |
| 同じレシート番号で内容が異なる | 停止。複数商品や更新された注文の内容を確認 |
| 返金あり | 停止。名簿に含めるか確認 |
| 商品数が1以外 | 停止。参加者ごとの名前を確認 |
| 必須列・名前・種別・レシート番号が不足 | 停止。設定や出力形式を確認 |
| 出力先がすでに存在 | 上書きせず停止。別のファイル名を指定 |

注文の氏名が本名であることや、注文した人が当日の参加者であることは保証しません。元CSVに含まれるメールアドレス・電話番号・住所は名簿には出力しません。
