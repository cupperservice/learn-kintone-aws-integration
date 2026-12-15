# コマ6: REST API

## 学習目標

- kintone REST API の認証方式（API トークンとパスワード認証）の違いを説明し、使い分けられる
- curl を使ってレコードの取得・登録ができる
- Node.js のスクリプトから kintone REST API を呼び出せる
- ライブラリ（npm パッケージ）を入れて使い、複数レコードの一括登録処理を実装できる

## 講義

### 講義①: REST API とは

**REST API** は、プログラムから kintone のデータを読んだり書いたりするための窓口です。コマ5の `kintone.api` も REST API を使っていました。今日は、kintone の画面の外（自分の PC のターミナル）から呼び出します。

REST API への頼みごとは、次の3つの組み合わせでできています。

| 要素 | 意味 | 例 |
|---|---|---|
| URL（エンドポイント） | どのデータか | `https://（サブドメイン）.cybozu.com/k/v1/records.json` |
| メソッド | 何をするか | `GET`（読む）、`POST`（追加）、`PUT`（更新）、`DELETE`（削除） |
| 本文（JSON） | 追加・更新する内容 | `{"app": 12, "record": {"備品名": {"value": "テント"}}}` |

| エンドポイント | 対象 |
|---|---|
| `/k/v1/record.json` | レコード1件 |
| `/k/v1/records.json` | レコード複数件（取得は何も指定しないと100件まで、`limit` を指定すると1回で500件まで。追加・更新・削除は1回で100件まで） |
| `/k/v1/records/status.json` | ステータス（コマ5の一括返却） |

- それより多くのレコードを取り出すときは、`offset`（何件目から取るか）をずらして何回かに分けて取ります。ただし、`offset` で飛ばせるのは10,000件までです。もっと多いときは、カーソル API という別の方法を使います（この授業では扱いません）。出典：[cybozu developer network「複数のレコードを取得する」](https://cybozu.dev/ja/kintone/docs/rest-api/records/get-records/)

### 講義②: 認証（API トークンとパスワード認証）

kintone の画面の外から呼び出すときは、「誰が頼んでいるか」を証明する必要があります（**認証**）。kintone REST API には主に2つの方法があり、この授業では **API トークン**を使います。

#### 1. API トークン

- API トークンは、アプリの設定の「API トークン」で発行します。発行するときに、そのトークンでできること（レコード閲覧・追加・編集・削除など）を選びます。
- 呼び出すときに、ヘッダー `X-Cybozu-API-Token` にトークンを付けます。
- 権限は、必要なものだけを付けます（読むだけなら「レコード閲覧」だけ）。漏れたときの被害を小さくするためです。
- API トークンはパスワードと同じです。人に見せない、スクリーンショットに写さない、コードを人に渡すときは消しておく。

#### 2. パスワード認証

kintone にログインするときのログイン名とパスワードでも、REST API を呼び出せます。ヘッダー `X-Cybozu-Authorization` に、「`ログイン名:パスワード`」（間にコロン）を **Base64** という形式に変換した文字列を付けます。

```powershell
curl.exe "https://<サブドメイン>.cybozu.com/k/v1/records.json?app=<アプリID>" -H "X-Cybozu-Authorization: <Base64にした文字列>" -o result.json
```

Base64 は**暗号ではありません**。文字を決まったルールで並べ替えているだけで、誰でもすぐに元のログイン名・パスワードに戻せます。Base64 にした文字列は、パスワードそのものとして扱います。

#### 3. 2つの違い

| | API トークン | パスワード認証 |
|---|---|---|
| 誰として動くか | アプリに対して発行した「鍵」として動く（特定のユーザーではない） | そのユーザー本人として動く |
| 使える範囲 | 発行したアプリだけ | そのユーザーが使えるすべてのアプリ・スペース |
| できること | 発行するときに選んだ権限（閲覧・追加など）だけ | そのユーザーが画面でできることすべて |
| レコードの作成者・更新者 | 「Administrator」と表示される | そのユーザーの名前になる |
| 漏れたときの被害 | そのアプリの、選んだ権限の範囲だけ | そのユーザーができることすべて（画面へのログインもできてしまう） |
| 止め方 | そのトークンを削除する（ほかには影響しない） | パスワードを変える（そのパスワードを使っていたほかのプログラムもすべて止まる） |
| 使えないことがある | ― | 2要素認証などの設定によっては使えない |

たとえると、API トークンは「備品倉庫の、決まった棚だけ開けられる合鍵」、パスワードは「本人のすべての部屋を開けられるマスターキー」です。

#### 4. コマ5の `kintone.api` は？

コマ5で使った `kintone.api` は、kintone の画面の中で動き、**画面にログインしている人として**REST API を呼び出します。そのため、トークンもパスワードも書く必要がありませんでした。画面の外（ターミナルや、コマ7以降の Lambda）から呼び出すときに、今日の2つの方法のどちらかが必要になります。

| どこから呼び出すか | 認証 |
|---|---|
| kintone の画面の中（`kintone.api`） | ログイン中のユーザーとして自動で認証される |
| 画面の外（curl、Lambda など） | API トークン、またはパスワード認証 |

#### 5. この授業で API トークンを使う理由

- 漏れたときの被害を、1つのアプリ・必要な権限だけに小さくできる。
- Lambda などのプログラムに、自分のパスワードを書かずに済む。

一方、「誰が操作したか」をレコードに残したいときや、複数のアプリ・スペースをまとめて扱いたいときは、パスワード認証（または OAuth という別の方法）を検討します。

- 出典：cybozu developer network「[kintone REST API の共通仕様](https://cybozu.dev/ja/kintone/docs/rest-api/overview/kintone-rest-api-overview/)」「[ユーザー認証](https://cybozu.dev/ja/kintone/docs/rest-api/overview/authentication/)」

### 講義③: curl の読み方（デモ）

**curl** は、ターミナルから URL にリクエストを送るコマンドです。Windows の PowerShell では `curl.exe` と打ちます。

```powershell
curl.exe "https://<サブドメイン>.cybozu.com/k/v1/record.json?app=<アプリID>&id=1" -H "X-Cybozu-API-Token: <APIトークン>" -o record1.json
```

| 部分 | 意味 |
|---|---|
| `"https://…/record.json?app=…&id=1"` | アプリ ID とレコード番号1を指定して、1件を読む |
| `-X POST` | メソッドを指定する（書かなければ `GET`） |
| `-H "名前: 値"` | ヘッダーを付ける（API トークンなど） |
| `-d "@body.json"` | 本文としてファイルの中身を送る |
| `-o ファイル名` | 結果をファイルに保存する |

**やってみよう**（演習①の手順1で API トークンを発行したあとに行う）：自分のアプリの一覧画面でレコード番号を1つ確かめ、上のコマンドの `id=1` をその番号に変えて実行する。基本機能編コマ5でデータを読み込み直したので、レコード番号1はありません。保存した `record1.json` を VS Code で開いて、備品名を探す。

### 講義④: Node.js から REST API を呼び出す（デモ）

講義③では curl で REST API を呼び出しました。同じことを Node.js（自分の PC で動く JavaScript）で書くと、データを加工してから送るなど、プログラムならではの処理ができます。

#### 1. API トークンはコードに書かない（`.env`）

コードは、提出したり、人に見せたり、スクリーンショットを撮ったりと、人の目に触れることが多いものです。API トークンをコードに直接書いておくと、コードと一緒に漏れてしまいます。そこで、トークンなどの設定は **`.env`** という別のファイルに書き、コードからはそれを読み込んで使います（コマ7では、Lambda で同じことを環境変数を使って行います）。

作業用フォルダに、VS Code で `.env` という名前のファイル（先頭に `.` が付き、拡張子はない）を作り、自分の値を書きます。

```
KINTONE_SUBDOMAIN=<サブドメイン>
KINTONE_APP_ID=<アプリID>
KINTONE_API_TOKEN=<APIトークン>
```

コードの最初で `.env` を読み込み、`process.env.名前` で値を取り出します（このような、プログラムの外から渡す設定値を**環境変数**といいます）。

```js
process.loadEnvFile();  // 同じフォルダの .env を読み込み、process.env に入れる

const SUBDOMAIN = process.env.KINTONE_SUBDOMAIN;
const APP_ID = Number(process.env.KINTONE_APP_ID);  // 環境変数の値は文字列なので、数値に変える
const API_TOKEN = process.env.KINTONE_API_TOKEN;
```

- `.env` は、**提出しない・人に渡さない・スクリーンショットに写さない**。コードのほうは、トークンが書かれていないので安心して見せられます。
- コードを人に渡すときは、値を空にした `.env.example`（`KINTONE_API_TOKEN=` のように名前だけ書いたもの）を付けておくと、相手は何を用意すればよいか分かります。
- Git を使う場合は、`.gitignore` に `.env` と書いて、Git に入らないようにします。
- `.env` がない（別のフォルダにある、名前が違う）と、`process.loadEnvFile()` が `ENOENT: no such file or directory, open '.env'` というエラーになります。

#### 2. fetch で登録する

```js
// add-one.js：レコードを1件追加する
process.loadEnvFile();

const SUBDOMAIN = process.env.KINTONE_SUBDOMAIN;
const APP_ID = Number(process.env.KINTONE_APP_ID);
const API_TOKEN = process.env.KINTONE_API_TOKEN;

const main = async () => {
  const response = await fetch(`https://${SUBDOMAIN}.cybozu.com/k/v1/record.json`, {
    method: 'POST',
    headers: {
      'X-Cybozu-API-Token': API_TOKEN,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ app: APP_ID, record: { 備品名: { value: 'Node.js から登録した備品' } } }),
  });
  const result = await response.json();
  if (!response.ok) {
    console.error('失敗しました:', result.message);
    return;
  }
  console.log('登録したレコード番号:', result.id);
};

main();
```

- ターミナルで `node add-one.js` と打つと実行されます。
- `fetch` の2つ目の引数に、`method`（メソッド）、`headers`（ヘッダー）、`body`（本文）を渡します。本文は `JSON.stringify` で文字列にします（コマ2）。
- `response.ok` は、成功したら `true`、失敗したら `false` です。失敗したときも `response.json()` でエラーの中身（`message` など）を読めます。

### 講義⑤: ファイルを読み込む

#### 1. `fs` でファイルを読む

Node.js では、`fs`（ファイルを扱う機能）を使って、PC のファイルを読み込めます。

```js
const fs = require('fs');

const text = fs.readFileSync('items.csv', 'utf-8');  // ファイルの中身を1つの文字列として読む
```

#### 2. CSV を `split(',')` で分けると困ること

CSV の1行は `'サッカーボール,スポーツ用品,良好'` のような文字列なので、`split(',')` で `,` ごとに分ければよさそうに見えます。ところが、値の中に `,` が入っているとうまくいきません。CSV では、そういう値を `"` で囲む決まりになっています。

```js
'"テント（4人用, 防水）",スポーツ用品,良好'.split(',');
// → ['"テント（4人用', ' 防水）"', 'スポーツ用品', '良好']  ← 3つのはずが4つに分かれてしまう
```

ほかにも、改行コードが Windows（`\r\n`）と Mac（`\n`）で違う、Excel で保存した CSV の先頭に見えない文字（BOM）が付く、など CSV には細かい決まりや癖があります。これを全部自分で書くのは大変なので、CSV の決まりを知っている**ライブラリ**（ほかの人が作って公開している便利なプログラム）に任せます。

#### 3. ライブラリを入れる（npm）

Node.js のライブラリは、**npm**（Node.js と一緒にインストールされているコマンド）で入れます。今日は、CSV を読むためのライブラリ **csv-parse** を使います。作業用フォルダを VS Code で開き、ターミナルで次の2つを実行します。

```powershell
npm init -y
npm install csv-parse
```

| できるもの | 意味 |
|---|---|
| `package.json` | このフォルダで使っているライブラリの一覧（`npm init -y` で作られ、`npm install` で書き足される） |
| `node_modules` フォルダ | ダウンロードされたライブラリの本体。人に渡したり提出したりするときは含めない（`package.json` があれば、`npm install` だけで入れ直せる） |

#### 4. csv-parse で読む

```js
const fs = require('fs');
const { parse } = require('csv-parse/sync');

const text = fs.readFileSync('items.csv', 'utf-8');
const rows = parse(text, { columns: true, skip_empty_lines: true, bom: true });
console.log(rows[0]);  // { 備品名: 'サッカーボール', カテゴリ: 'スポーツ用品', 状態: '良好' }
```

| オプション | 意味 |
|---|---|
| `columns: true` | 1行目を見出しとして使い、各行を「見出しをキーにしたオブジェクト」にする（見出しの行を自分で取り除かなくてよい） |
| `skip_empty_lines: true` | 空の行を無視する |
| `bom: true` | Excel などが先頭に付ける BOM を取り除く |

- `rows` は、1行が1つのオブジェクトになった配列です。`"` で囲まれた `,` 入りの値も、改行コードの違いも、正しく扱われます。
- 1行の値は `row.備品名` や `row['備品名']` で取り出せます。あとは、コマ2の `map` で kintone のレコードの形に変換します。

#### 5. 1行ずつ読み込んで処理する（ストリーム）

4の方法は、**ファイル全体を読んでから**処理します。小さいファイルならこれで十分ですが、数万〜数百万行の CSV では、全体を一度に読むとパソコンのメモリをたくさん使ってしまいます。そういうときは、ファイルを少しずつ読み、**1行（1レコード）読めるたびに処理する**方法（**ストリーム**）を使います。

```js
const fs = require('fs');
const { parse } = require('csv-parse');  // 1行ずつ読むときは '/sync' を付けない

const main = async () => {
  // ファイルを少しずつ読み、csv-parse に流し込む
  const parser = fs.createReadStream('items.csv').pipe(
    parse({ columns: true, skip_empty_lines: true, bom: true })
  );

  // 1行（1レコード）読めるたびに、中の処理が1回動く
  for await (const row of parser) {
    console.log(row.備品名);
  }
  console.log('すべて読み終わりました');
};

main();
```

| 書き方 | 意味 |
|---|---|
| `fs.createReadStream('items.csv')` | ファイルを、全体ではなく少しずつ読む |
| `.pipe(parse({ … }))` | 読んだ分を、次々に csv-parse へ流し込む（オプションは4と同じ） |
| `for await (const row of parser) { … }` | 1行読めるたびに、`{ … }` の中が1回動く。`await` で次の行が届くのを待つ |

2つの方法の違いをまとめます。

| | ファイル全体を読む（4） | 1行ずつ読む（5） |
|---|---|---|
| 読み込み | `fs.readFileSync` ＋ `require('csv-parse/sync')` の `parse` | `fs.createReadStream` ＋ `require('csv-parse')` の `parse` |
| 結果 | 全行の配列 `rows` が一度に手に入る | `for await` で1行ずつ手に入る |
| メモリ | ファイル全体の分を使う | 少しずつしか使わない |
| 向いている場面 | 小さいファイル。全体を並べ替えたり、件数を数えたりしたいとき | 大きいファイル。読みながら少しずつ kintone に送りたいとき |

Node.js 標準の `readline` という機能でも、テキストファイルを1行ずつ読めます。ただ、CSV は `"` で囲めば値の中に改行も入れられるため、「ファイルの1行」と「CSV の1レコード」がずれることがあります。CSV を1行ずつ読むときも、csv-parse を使います。

- 出典：csv-parse 公式ドキュメント「[csv-parse](https://csv.js.org/parse/)」「[Stream API](https://csv.js.org/parse/api/stream/)」「[Async iterator](https://csv.js.org/parse/recipes/async_iterator/)」

### 早見表

| 書き方 | 意味 |
|---|---|
| `GET` / `POST` / `PUT` / `DELETE` | 読む / 追加 / 更新 / 削除 |
| `-H "X-Cybozu-API-Token: トークン"` | API トークンで認証する |
| `-H "X-Cybozu-Authorization: Base64(ログイン名:パスワード)"` | パスワード認証で認証する |
| `curl.exe "URL" -o 保存先` | GET して結果をファイルに保存する |
| `curl.exe -X POST "URL" -H "…" -H "Content-Type: application/json" -d "@body.json"` | 本文付きで POST する |
| `node ファイル名.js` | Node.js でファイルを実行する |
| `process.loadEnvFile();` | 同じフォルダの `.env` を読み込む |
| `process.env.名前` | 環境変数（`.env` に書いた値）を取り出す。値は文字列 |
| `Number(文字列)` | 文字列を数値に変える |
| `fetch(URL, { method, headers, body: JSON.stringify(…) })` | 本文付きでリクエストを送る |
| `response.ok`、`await response.json()` | 成功したか、届いた JSON を読む |
| `fs.readFileSync('ファイル名', 'utf-8')` | ファイルを文字列として読む |
| `npm init -y` | フォルダに `package.json` を作る（最初に1回） |
| `npm install パッケージ名` | ライブラリを入れる |
| `const { parse } = require('csv-parse/sync');` | csv-parse を読み込む |
| `parse(text, { columns: true, skip_empty_lines: true, bom: true })` | CSV の文字列を、見出しをキーにしたオブジェクトの配列にする |
| `const { parse } = require('csv-parse');` | csv-parse を、1行ずつ読む用に読み込む |
| `fs.createReadStream('ファイル名').pipe(parse({ … }))` | ファイルを少しずつ読んで csv-parse に流し込む |
| `for await (const row of parser) { … }` | 1行読めるたびに処理する |

## 演習内容

### 演習①: curl で取得・登録する

1. 自分のアプリの設定 →「API トークン」で API トークンを発行する。アクセス権は「レコード閲覧」「レコード追加」にチェックし、アプリを更新する。
2. 作業用フォルダを VS Code で開き、ターミナル（PowerShell）で、レコード一覧の取得（GET）を実行する。
3. 同じフォルダに `body.json` を作り、新規レコードの登録（POST）を実行する。
4. （任意）同じ登録をパスワード認証で行い、API トークンとの違いを確かめる（下の「比べてみよう」）。

`<サブドメイン>`・`<アプリID>`・`<APIトークン>` は自分のものに置き換えます（授業の kintone 環境は <KintoneDomain /> です）。Windows の PowerShell では、次の3点に注意してください。

- `curl` ではなく **`curl.exe`** と打つ（PowerShell では `curl` が別のコマンドの別名になっている）。
- コマンドは途中で改行せず、**1行で**書く。
- 送る JSON はコマンドに直接書かず、**ファイル（`body.json`）に書いて** `-d "@body.json"` で送る（引用符や日本語が崩れないようにするため）。

**手順2. レコード一覧の取得（GET）**：結果を `result.json` に保存し、VS Code で開いて中身を確認する（ターミナルにそのまま表示すると日本語が文字化けすることがある）。

```powershell
curl.exe "https://<サブドメイン>.cybozu.com/k/v1/records.json?app=<アプリID>" -H "X-Cybozu-API-Token: <APIトークン>" -o result.json
```

**手順3. 新規レコードの登録（POST）**：まず `body.json` を作る（VS Code で新しいファイルを作り、次の内容を書いて保存する）。

```json
{"app": <アプリID>, "record": {"備品名": {"value": "API から登録した備品"}}}
```

続けて、次のコマンドを実行する。成功すると、登録されたレコードの番号（`id`）が返ってくる。

```powershell
curl.exe -X POST "https://<サブドメイン>.cybozu.com/k/v1/record.json" -H "X-Cybozu-API-Token: <APIトークン>" -H "Content-Type: application/json" -d "@body.json"
```

API トークンはパスワードと同じです。人に見せたり、スクリーンショットに写したりしないでください。

#### 比べてみよう：パスワード認証で登録する（任意）

演習①の手順3と同じ登録を、パスワード認証で行い、違いを確かめます。

1. PowerShell で、次のコマンドを実行して Base64 にした文字列を作る（`ログイン名`・`パスワード` は自分のものに置き換える。間のコロンを忘れない）。

    ```powershell
    [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes("ログイン名:パスワード"))
    ```

2. `body.json` の備品名を `"パスワード認証で登録した備品"` に変えて保存する。
3. 演習①の手順3のコマンドの `-H "X-Cybozu-API-Token: <APIトークン>"` だけを `-H "X-Cybozu-Authorization: <Base64にした文字列>"` に差し替えて実行する。
4. kintone の一覧画面で、演習①の手順3と、ここで登録した2件のレコードの「作成者」を見比べる（一覧に「作成者」の列がなければ、レコードを開いて確かめる）。
5. 終わったら、PowerShell に残ったパスワードを消す。

    ```powershell
    Clear-History
    Remove-Item (Get-PSReadLineOption).HistorySavePath
    ```

Base64 にした文字列は、スクリーンショットに写さない、ファイルに保存しない、人に見せないでください。

### 演習②: Node.js で CSV を一括登録する

Node.js スクリプトを作成し、CSV ファイルを読み込んで kintone に一括登録する処理を実装する（基本機能編コマ1の CSV インポートを、プログラムで再現するイメージ）。

1. 作業用フォルダを VS Code で開き、ターミナルで `npm init -y` と `npm install csv-parse` を実行する（講義⑤の3）。
2. 同じフォルダに、`.env`（講義④の1の形で、自分のサブドメイン・アプリ ID・演習①で発行したレコード追加権限のある API トークンを書く）と、以下の `items.csv`・`import.js` を作成する。
3. `import.js` の `// TODO` を完成させる。
4. ターミナルで `node import.js` を実行し、kintone にレコードが登録されたことを確認する。「テント（4人用, 防水）」が、途中で切れずに1つの備品名として登録されていることも確かめる。

`items.csv`（1行目は見出し。6行以上にする。`,` を含む値は `"` で囲む）

```csv
備品名,カテゴリ,状態
サッカーボール,スポーツ用品,良好
トランペット,楽器,要修理
折りたたみ椅子,備品,良好
ホワイトボード,備品,良好
バスケットボール,スポーツ用品,紛失
"テント（4人用, 防水）",スポーツ用品,良好
```

`import.js`

```js
const fs = require('fs');
const { parse } = require('csv-parse/sync');

// .env から、サブドメイン・アプリ ID・API トークンを読み込む
process.loadEnvFile();

const SUBDOMAIN = process.env.KINTONE_SUBDOMAIN;
const APP_ID = Number(process.env.KINTONE_APP_ID);
const API_TOKEN = process.env.KINTONE_API_TOKEN;

const main = async () => {
  // CSV を読み込んで、見出しをキーにしたオブジェクトの配列にする
  const text = fs.readFileSync('items.csv', 'utf-8');
  const rows = parse(text, { columns: true, skip_empty_lines: true, bom: true });

  // TODO: rows の各行（例: { 備品名: 'サッカーボール', カテゴリ: 'スポーツ用品', 状態: '良好' }）を
  //       map で kintone のレコード形式に変換する
  //       例: { 備品名: { value: 'サッカーボール' }, カテゴリ: { value: 'スポーツ用品' }, 状態: { value: '良好' } }
  const records = [];

  try {
    const response = await fetch(`https://${SUBDOMAIN}.cybozu.com/k/v1/records.json`, {
      method: 'POST',
      headers: {
        'X-Cybozu-API-Token': API_TOKEN,
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ app: APP_ID, records }),
    });
    const result = await response.json();
    // TODO: response.ok が false なら、エラー内容（result）を表示する
    //       成功したら、登録された件数（result.ids の長さ）を表示する
  } catch (error) {
    console.error('通信に失敗しました:', error);
  }
};

main();
```

一度に登録できるのは100件までです。

#### 発展課題：1行ずつ読み、100件ごとに登録する

`import.js` を、講義⑤の5の方法（1行ずつ読む）に書き換えます。1行読むたびに `records` に追加し、100件たまったら登録して `records` を空に戻します。最後に、100件に満たずに残った分も登録します。こうすると、100件を超える CSV でも登録できます。

- `fetch` で登録する部分は、`addRecords(records)` という関数にまとめておくと、2か所から呼び出せます。
- 動作確認には、基本機能編コマ1で使った <Download href="/kintone/materials/basic-01/equipment-import.csv">equipment-import.csv</Download>（100件）の最後に数行足して、100件を超えるようにしたファイルが使えます。この CSV には「管理番号」などほかの列もありますが、`columns: true` なので、`row.備品名`・`row.カテゴリ`・`row.状態` だけを取り出せば、そのまま使えます。

```js
const fs = require('fs');
const { parse } = require('csv-parse');

// … process.loadEnvFile() と SUBDOMAIN・APP_ID・API_TOKEN は import.js と同じ …

// records（最大100件）を kintone に登録する
const addRecords = async (records) => {
  // TODO: import.js の fetch の部分をここに移す
};

const main = async () => {
  const parser = fs.createReadStream('items.csv').pipe(
    parse({ columns: true, skip_empty_lines: true, bom: true })
  );

  let records = [];
  for await (const row of parser) {
    // TODO: row を kintone のレコード形式に変換して、records に追加する（push）
    if (records.length === 100) {
      await addRecords(records);
      records = [];
    }
  }
  // 100件に満たずに残った分を登録する
  if (records.length > 0) {
    await addRecords(records);
  }
};

main();
```

### 提出物

- **成果物**（API トークン・Base64 の文字列が写らないように注意する。`.env` と `node_modules` フォルダは提出しない）：
  - 演習①：GET の結果（VS Code で開いた `result.json`）と、POST で登録されたレコードが kintone の画面に表示されているスクリーンショット。比べてみよう（任意）を行った場合は、2件の「作成者」の違いが分かるスクリーンショットも
  - 演習②：`node import.js` の実行結果と、登録されたレコード（「テント（4人用, 防水）」を含む）が表示された kintone の一覧画面のスクリーンショット
- **レポート**：[カスタマイズ・AWS連携編のレポート雛形](../../report.md)をもとに書いた Markdown ファイル（400〜800字）

**完了条件**: curl で GET・POST のリクエストがそれぞれ1回以上成功し、スクリプトの実行により6件以上のレコードが一括登録でき、`,` を含む備品名も正しく登録されている状態。
