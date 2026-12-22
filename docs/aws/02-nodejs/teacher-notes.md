---
draft: true
title: 教員向けメモ：Node.js で一括登録
---

# 教員向けメモ：Node.js で一括登録

### 事前準備

- **受講者の PC**：nvm for Windows のインストーラー（GitHub の Releases）と、`nvm install lts` での Node.js のダウンロード（Node.js の配布サイト）が授業で使うネットワークから届くか、事前に1台で通しで試しておく。nvm の `install`・`use` には管理者の権限が必要なので、受講者の PC で学生が PowerShell を「管理者として実行」できることも確かめる（条件が違う場合は[導入ガイド](../../teacher-guide.md)を参照）。
- 学生の PC の Node.js が v24 以上であることを、演習①の `node -v` の結果で確認する（`fetch` は v18 以上、講義①の `process.loadEnvFile()` は v20.12 以上が必要）。
- API トークンで付属品（テーブル）を送らずに登録したレコードで、付属品の行が0件になり、計算フィールド（付属品の点数・付属品の合計金額・備品の総額・ランク）が `#ERROR!` になるかを確かめておく（[テーブル](../../basic/12-tables/index.md)のページで、テーブルに行がないと `#ERROR!` になると説明している）。なる場合は、学生に「今回は気にしなくてよい（編集して保存し直すと直る）」と伝える。[Lambda・Webhook・Slack 通知](../04-lambda-webhook/index.md)の演習③で画面から追加したレコードは、空の行が1行入るので起きない。
- 受講者の PC・ネットワークで `npm install csv-parse` が通るか確認しておく（プロキシの設定が必要な場合は、その手順を用意する）。通らない場合は、教員が `npm install` 済みの作業用フォルダ（`package.json` と `node_modules` 入り）を zip で配布し、学生は演習②の手順1を飛ばす。
- 演習②の解答例を教員の PC で実行し、kintone に登録されること（「テント（4人用, 防水）」が1つの備品名になること）を確認しておく。

### デモの流れ

| 段階 | 内容 |
|---|---|
| Node.js のデモ | 学生ページ講義①②に沿って、Node.jsスクリプトからkintone REST APIを呼び出す様子を見せる。「curl で1件ずつ打っていた操作を、プログラムにすると加工やまとめての登録ができる」「[アプリ作成と CSV の読み込み](../../basic/03-introduction/index.md)で使った CSV 読み込み機能を、今度は自分のプログラムで再現する」という位置づけを最初に明言する |
| 演習② | 学生が CSV の一括登録スクリプトを完成させる。早く終わった学生には発展課題を勧める |

### 演習②の解答例

```js
const records = rows.map((row) => ({
  備品名: { value: row.備品名 },
  カテゴリ: { value: row.カテゴリ },
  状態: { value: row.状態 },
}));

// （fetch の後）
if (!response.ok) {
  console.error('登録に失敗しました:', result);
  return;
}
console.log(`${result.ids.length} 件登録しました`);
```

#### 発展課題（1行ずつ読み、100件ごとに登録する）の解答例

```js
const fs = require('fs');
const { parse } = require('csv-parse');

process.loadEnvFile();

const SUBDOMAIN = process.env.KINTONE_SUBDOMAIN;
const APP_ID = Number(process.env.KINTONE_APP_ID);
const API_TOKEN = process.env.KINTONE_API_TOKEN;

const addRecords = async (records) => {
  const response = await fetch(`https://${SUBDOMAIN}.cybozu.com/k/v1/records.json`, {
    method: 'POST',
    headers: {
      'X-Cybozu-API-Token': API_TOKEN,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ app: APP_ID, records }),
  });
  const result = await response.json();
  if (!response.ok) {
    throw new Error(`登録に失敗しました: ${result.message}`);
  }
  console.log(`${result.ids.length} 件登録しました`);
};

const main = async () => {
  const parser = fs.createReadStream('items.csv').pipe(
    parse({ columns: true, skip_empty_lines: true, bom: true })
  );

  let records = [];
  for await (const row of parser) {
    records.push({
      備品名: { value: row.備品名 },
      カテゴリ: { value: row.カテゴリ },
      状態: { value: row.状態 },
    });
    if (records.length === 100) {
      await addRecords(records);
      records = [];
    }
  }
  if (records.length > 0) {
    await addRecords(records);
  }
};

main().catch((error) => console.error(error));
```

- 途中の100件で失敗すると、それより前の100件は登録済みのまま残る（一括登録は「100件ごと」にまとめて成功・失敗する）。全体をまとめて取り消す仕組みはないことを、下の「一括登録と1件ずつの違い」と合わせて考えさせる。
- `equipment-clean.csv` で試すと、「管理番号」は送っていないので「値の重複を禁止する」には引っかからない。管理番号も送るように変えた学生は、既存レコードと重複してエラーになる（エラーを読む練習になる）。

### 話す際のポイント

- 「カテゴリ」「状態」はドロップダウンなので、CSV に選択肢にない値（例：「スポーツ」）が入っているとエラーになる。表記をそろえる前の `equipment-import.csv` を使うと、この理由でエラーになる。わざと1行間違えさせてエラーを読ませると、エラーの読み方の練習になる。
- 講義①の1（`.env`）では、「API トークンをコードに書かない」理由を、コードを提出・共有・スクリーンショットする場面と結びつけて話す。PC で動かすスクリプトは `.env`、AWS の Lambda は[Lambda・Webhook・Slack 通知](../04-lambda-webhook/index.md)で使う環境変数、と同じ考え方であることを予告する。`process.loadEnvFile()` は Node.js 標準の機能で、ライブラリは不要（v20.12 以降。学生は演習①で v24 以上を入れている）。
- `.env` まわりのよくあるつまずき：
  - `.env` を作業用フォルダ以外に作った、またはメモ帳で保存して `.env.txt` になった → `ENOENT … open '.env'` になる。VS Code の「新しいファイル」で作らせ、エクスプローラーでファイル名を確かめさせる
  - 同じ名前の環境変数（`KINTONE_API_TOKEN` など）が PC にすでに設定されていると、`.env` の値では**上書きされず**、元の値が使われる。`.env` を直しても認証エラーが変わらない学生がいたら、PowerShell で `$env:KINTONE_API_TOKEN` を実行して、値が入っていないかを確かめさせる
  - `=` の前後の空白や、値を `'…'` で囲んだ場合は、取り除いて読まれるのでエラーにはならない
- 講義②では、`'"テント（4人用, 防水）",スポーツ用品,良好'.split(',')` をブラウザのコンソールか `node` で実行し、4つに分かれてしまう様子を見せてから csv-parse に進む。「自分で `split` を工夫する」より「よくある処理は、信頼できるライブラリを探して使う」のが実務の考え方であることを伝える。
- 講義②の5（1行ずつ読む）は紹介にとどめ、全員に書かせなくてよい（発展課題で扱う）。ストリームは「動画を全部ダウンロードしてから見る」と「届いた分から再生する（ストリーミング）」の違いに例えると伝わりやすい。`for await` は、[JavaScript の基礎（関数・配列・JSON・非同期処理）](../../javascript/03-basics-async/index.md)や講義①の `await` の延長（「次の1行が届くのを待つ」）として説明する。
- `node_modules` は成果物や Git に含めないこと、`package.json` があれば `npm install` で入れ直せることを強調する。[Lambda・Webhook・Slack 通知](../04-lambda-webhook/index.md)以降の Lambda でライブラリを使う場合にも同じ考え方になる。
- npm まわりのよくあるつまずき：
  - 作業用フォルダ以外（ホームフォルダなど）で `npm init` / `npm install` を実行し、`Cannot find module 'csv-parse/sync'` になる → ターミナルの今いるフォルダを確認させる
  - 全体を読む方式は `require('csv-parse/sync')`、1行ずつ読む方式は `require('csv-parse')`。取り違えるとエラーになる（全体を読む方式で `/sync` を忘れると、`parse` が配列を返さず `rows.map is not a function` などになる）
  - `columns: true` を付け忘れ、`row` が配列（`['サッカーボール', …]`）になって `row.備品名` が `undefined` になる
- 一括登録と1件ずつの違い：一括登録（`records.json`）は、1件でも不正な値があると全件が登録されない。1件ずつ登録する方式との違い（途中まで登録される／まったく登録されない）を考えさせる。
- Node.js では `kintone.api()` は使えず、`fetch` で直接 URL を呼ぶことを強調する（ブラウザの JS カスタマイズとの違い）。curl で打っていたヘッダー・本文が、`fetch` の `headers`・`body` にそのまま対応していることも見せる。

### よくあるトラブル（Node.js の準備）

- `nvm` で「認識されません」と出る → PowerShell を一度閉じて開き直す（インストール直後は PATH が反映されていないことが多い）。
- `nvm use` で「exit status 1」や権限のエラーが出る → PowerShell を「管理者として実行」で開いていない。開き直してやり直させる。
- `node -v` で「認識されません」と出る → `nvm use lts` を実行したか確認し、VS Code（ターミナル）を一度閉じて開き直す。
- `node -v` で古いバージョンが出る、または `nvm use` が効かない → 以前の Node.js が残っていて PATH が競合している。Node.js をアンインストールし、`C:\Program Files\nodejs` が残っていれば削除してから、`nvm use lts` をやり直す。`nvm debug` で競合を確かめられる。
- Node.js のバージョンが v24 未満 → `nvm install lts` と `nvm use lts` をやり直す。
- 2026年10月時点の最新の LTS は v24.21.0。v26 は例年どおりなら10月下旬に LTS になるので、それ以降に入れた学生は v26 系になる。v24 以上なら問題ない。
