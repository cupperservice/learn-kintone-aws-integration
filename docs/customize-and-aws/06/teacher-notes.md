---
draft: true
title: 教員向けメモ：コマ6 REST API
---

# 教員向けメモ：コマ6 デモ詳細＋演習運営

### 事前準備

- 学生ページの「講義」は、下の「進行の流れ」のデモ・講義をあとから読み返せるように書いてある。授業前に一度読み、kintone の画面の項目名・ボタン名が学生ページと違っていれば、学生ページを直す（表記は変わりやすい）。
- curl は Windows 10 以降に標準で入っている（`curl.exe`）。受講者の PC の VS Code のターミナル（PowerShell）で `curl.exe --version` が動くこと、学生ページの雛形どおりに GET・POST が成功することを事前に確認しておく。Postman は使わない。
- デモ用のkintoneアプリ（基本機能編のアプリを流用）でAPIトークンを事前に1つ発行しておく。
- 学生ページ講義②のパスワード認証について、次の点を教員アカウントで事前に確かめる。違っていれば学生ページの比較表・演習①の「比べてみよう」を直す。
  - パスワード認証（`X-Cybozu-Authorization`）で GET・POST が通るか。授業で使う kintone 環境で、2要素認証や SAML 認証の設定によりパスワード認証が使えなくなっていないか（使えなければ、「比べてみよう」は教員のデモだけにする）。
  - API トークンで登録したレコードの作成者が「Administrator」、パスワード認証で登録したレコードの作成者が本人の名前になるか。
  - 「比べてみよう」の PowerShell のコマンド（Base64 の作成、`Clear-History`・履歴ファイルの削除）が受講者の PC で動くか。
- デモの最中に見せる用のサンプルレコードを数件、デモ用アプリに登録しておく（空のアプリだとGETのレスポンスが寂しく説得力に欠ける）。
- 学生の PC の Node.js が v24 以上であることを、コマ1の成果物の `node -v` の画面で確認しておく（`fetch` は v18 以上、講義④の `process.loadEnvFile()` は v20.12 以上が必要）。
- API トークンで付属品（テーブル）を送らずに登録したレコードで、付属品の行が0件になり、計算フィールド（付属品の点数・付属品の合計金額・返却時の確認）が `#ERROR!` になるかを確かめておく（基本機能編コマ5で、テーブルに行がないと `#ERROR!` になると説明している）。なる場合は、学生に「今回は気にしなくてよい（編集して保存し直すと直る）」と伝える。コマ7の演習③で画面から追加したレコードは、空の行が1行入るので起きない。
- 受講者の PC・ネットワークで `npm install csv-parse` が通るか確認しておく（プロキシの設定が必要な場合は、その手順を用意する）。通らない場合は、教員が `npm install` 済みの作業用フォルダ（`package.json` と `node_modules` 入り）を zip で配布し、学生は演習②の手順1を飛ばす。
- 演習②の解答例を教員の PC で実行し、kintone に登録されること（「テント（4人用, 防水）」が1つの備品名になること）を確認しておく。

### 進行の流れ

| 段階 | 内容 |
|---|---|
| curl の準備 | VS Code で作業用フォルダを開き、ターミナル（PowerShell）を表示する。`curl` ではなく `curl.exe` と打つ理由を説明する |
| GET のデモ | `-H` でヘッダー `X-Cybozu-API-Token` を付けて、レコード一覧取得（GET）を実行し、`-o result.json` で保存したファイルを VS Code で開く。レスポンスのJSON構造（`records` 配列など）を一緒に読み解く |
| POST のデモ | `body.json` に本文を書き、`-d "@body.json"` で POST して新規レコードを1件登録する。本文をファイルに分けると、「リクエストの本文」が目で見て分かることも伝える。登録したレコードがkintoneの画面側にも反映されていることを確認し、「画面操作とAPI操作は同じデータを触っている」ことを印象づける |
| 認証の比較 | 学生ページ講義②の2〜5（パスワード認証・比較表・`kintone.api` との関係）を説明する。ヘッダーだけ差し替えてパスワード認証で POST し、作成者が「Administrator」と本人で違うことを画面で見せる（「比べてみよう」を先にデモする形。学生が行うかは任意） |
| 演習① | 学生が curl で GET・POST を行う |
| Node.js のデモ | 学生ページ講義④⑤に沿って、Node.jsスクリプトからkintone REST APIを呼び出す様子を見せる。「curl で1件ずつ打っていた操作を、プログラムにすると加工やまとめての登録ができる」「基本機能編コマ1のCSVインポート機能を、今度は自分のプログラムで再現する」という位置づけを最初に明言する |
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
- `equipment-import.csv` で試すと、「管理番号」は送っていないので「値の重複を禁止する」には引っかからない。管理番号も送るように変えた学生は、既存レコードと重複してエラーになる（エラーを読む練習になる）。

### 話す際のポイント

#### curl と認証（講義①〜③・演習①）

- あえて一度、間違ったAPIトークンやフィールドコードでリクエストを送り、エラーのレスポンスを見せ、エラーコードとメッセージの読み方を確かめる。
- エンドポイントURL（`https://(サブドメイン).cybozu.com/k/v1/records.json` 等）は、コマ7で自分で作る API Gateway のエンドポイントと同じ考え方であることを予告しておく。
- API トークンの権限を「レコード閲覧」だけにして POST すると権限エラーになる。トークンに必要最小限の権限だけを付ける考え方を、ここで実感させる。
- パスワード認証のデモでは、Base64 にした文字列をその場でデコードして（`[Text.Encoding]::UTF8.GetString([Convert]::FromBase64String("…"))`）、元のログイン名・パスワードに戻ることを見せる。「Base64 は暗号ではない」を目で見て分かるようにする。デモ用のアカウント・パスワードを使い、本物のパスワードは映さない。
- 比較表は「合鍵（API トークン）とマスターキー（パスワード）」の例えで説明し、「漏れたときに何ができてしまうか」「止めるとき何が巻き込まれるか」の2点を強調する。コマ7以降で Lambda の環境変数にトークンを置く場面の伏線になる。
- 「この授業でパスワード認証を使わない理由」を学生に一言で言わせると、理解の確認になる。
- 「比べてみよう」のよくあるつまずき：`ログイン名:パスワード` のコロン忘れ、Base64 の文字列を `X-Cybozu-API-Token` ヘッダーに入れている、2要素認証が有効なアカウントでエラーになる。
- 演習①のよくあるつまずき：`curl.exe` ではなく `curl` と打っている（PowerShell の別のコマンドが動いてエラーになる）、`body.json` を別のフォルダに保存している、ヘッダー名のタイプミス、Content-Typeの設定漏れ、フィールドコードと表示名の取り違え。机間巡視ではこれらの点を優先的にチェックする。

#### Node.js と一括登録（講義④⑤・演習②）

- 「カテゴリ」「状態」はドロップダウンなので、CSV に選択肢にない値（例：「スポーツ」）が入っているとエラーになる。わざと1行間違えさせてエラーを読ませると、エラーの読み方の練習になる。
- 講義④の1（`.env`）では、「API トークンをコードに書かない」理由を、コードを提出・共有・スクリーンショットする場面と結びつけて話す。PC で動かすスクリプトは `.env`、AWS の Lambda はコマ7の環境変数、と同じ考え方であることを予告する。`process.loadEnvFile()` は Node.js 標準の機能で、ライブラリは不要（v20.12 以降。学生はコマ1で v24 以上を入れている）。
- `.env` まわりのよくあるつまずき：
  - `.env` を作業用フォルダ以外に作った、またはメモ帳で保存して `.env.txt` になった → `ENOENT … open '.env'` になる。VS Code の「新しいファイル」で作らせ、エクスプローラーでファイル名を確かめさせる
  - 同じ名前の環境変数（`KINTONE_API_TOKEN` など）が PC にすでに設定されていると、`.env` の値では**上書きされず**、元の値が使われる。`.env` を直しても認証エラーが変わらない学生がいたら、PowerShell で `$env:KINTONE_API_TOKEN` を実行して、値が入っていないかを確かめさせる
  - `=` の前後の空白や、値を `'…'` で囲んだ場合は、取り除いて読まれるのでエラーにはならない
- 講義⑤では、`'"テント（4人用, 防水）",スポーツ用品,良好'.split(',')` をブラウザのコンソールか `node` で実行し、4つに分かれてしまう様子を見せてから csv-parse に進む。「自分で `split` を工夫する」より「よくある処理は、信頼できるライブラリを探して使う」のが実務の考え方であることを伝える。
- 講義⑤の5（1行ずつ読む）は紹介にとどめ、全員に書かせなくてよい（発展課題で扱う）。ストリームは「動画を全部ダウンロードしてから見る」と「届いた分から再生する（ストリーミング）」の違いに例えると伝わりやすい。`for await` は、コマ5や講義④の `await` の延長（「次の1行が届くのを待つ」）として説明する。
- `node_modules` は提出物や Git に含めないこと、`package.json` があれば `npm install` で入れ直せることを強調する。コマ7以降の Lambda でライブラリを使う場合にも同じ考え方になる。
- npm まわりのよくあるつまずき：
  - 作業用フォルダ以外（ホームフォルダなど）で `npm init` / `npm install` を実行し、`Cannot find module 'csv-parse/sync'` になる → ターミナルの今いるフォルダを確認させる
  - 全体を読む方式は `require('csv-parse/sync')`、1行ずつ読む方式は `require('csv-parse')`。取り違えるとエラーになる（全体を読む方式で `/sync` を忘れると、`parse` が配列を返さず `rows.map is not a function` などになる）
  - `columns: true` を付け忘れ、`row` が配列（`['サッカーボール', …]`）になって `row.備品名` が `undefined` になる
- 一括登録と1件ずつの違い：一括登録（`records.json`）は、1件でも不正な値があると全件が登録されない。1件ずつ登録する方式との違い（途中まで登録される／まったく登録されない）を考えさせる。
- Node.js では `kintone.api()` は使えず、`fetch` で直接 URL を呼ぶことを強調する（ブラウザの JS カスタマイズとの違い）。curl で打っていたヘッダー・本文が、`fetch` の `headers`・`body` にそのまま対応していることも見せる。
