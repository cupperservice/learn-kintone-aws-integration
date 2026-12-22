# Node.js で一括登録

:::info[前提]

- [REST API](../01-rest-api/index.md) を終えていること（API トークン）
- [JavaScript の基礎（関数・配列・JSON・非同期処理）](../../javascript/03-basics-async/index.md) を終えていること（`map`・`async`/`await`・`fetch`）

:::

## 学習目標

- 自分の PC に Node.js を準備できる
- Node.js のスクリプトから kintone REST API を呼び出せる
- ライブラリ（npm パッケージ）を入れて使い、複数レコードの一括登録処理を実装できる

## 講義

### 講義①: Node.js から REST API を呼び出す（デモ）

[REST API](../01-rest-api/index.md)では curl で REST API を呼び出しました。同じことを Node.js（自分の PC で動く JavaScript）で書くと、データを加工してから送るなど、プログラムならではの処理ができます。

#### 1. API トークンはコードに書かない（`.env`）

コードは、提出したり、人に見せたり、スクリーンショットを撮ったりと、人の目に触れることが多いものです。API トークンをコードに直接書いておくと、コードと一緒に漏れてしまいます。そこで、トークンなどの設定は **`.env`** という別のファイルに書き、コードからはそれを読み込んで使います（[Lambda・Webhook・Slack 通知](../04-lambda-webhook/index.md)では、Lambda で同じことを環境変数を使って行います）。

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
- `fetch` の2つ目の引数に、`method`（メソッド）、`headers`（ヘッダー）、`body`（本文）を渡します。本文は `JSON.stringify` で文字列にします（[JavaScript の基礎（関数・配列・JSON・非同期処理）](../../javascript/03-basics-async/index.md)）。
- `response.ok` は、成功したら `true`、失敗したら `false` です。失敗したときも `response.json()` でエラーの中身（`message` など）を読めます。

### 講義②: ファイルを読み込む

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

Node.js のライブラリは、**npm**（Node.js と一緒にインストールされているコマンド）で入れます。このページでは、CSV を読むためのライブラリ **csv-parse** を使います。作業用フォルダを VS Code で開き、ターミナルで次の2つを実行します。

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
- 1行の値は `row.備品名` や `row['備品名']` で取り出せます。あとは、[JavaScript の基礎（関数・配列・JSON・非同期処理）](../../javascript/03-basics-async/index.md)で学んだ `map` で kintone のレコードの形に変換します。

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

### 演習①: Node.js の準備

自分の PC で JavaScript のスクリプトを動かすために、Node.js を入れます。インストールしたものが消えずに残る PC を使ってください。

- nvm for Windows は、Node.js のバージョンを入れたり切り替えたりする道具です。[Lambda・Webhook・Slack 通知](../04-lambda-webhook/index.md)以降の Lambda と同じバージョンに合わせたいときなどに使えます。
1. すでに Node.js が入っている場合は、先に「設定」→「アプリ」から Node.js をアンインストールする（残っていると nvm と競合する）。
2. [nvm for Windows](https://nvm-windows.com/) のページから、インストーラー（`nvm-setup.exe`）をダウンロードし、設定は変えずにインストールする。
3. スタートメニューで「PowerShell」を右クリックし、「管理者として実行」で開く（`nvm install`・`nvm use` には管理者の権限が必要）。
4. `nvm -v` を実行し、バージョンが表示されることを確認する。表示されなければ、PowerShell を開き直す。
5. `nvm install lts` を実行し、Node.js の最新の LTS 版（推奨版）を入れる。
6. `nvm use lts` を実行し、入れたバージョンを使う設定にする。
7. VS Code を一度閉じて開き直し、ターミナルで `node -v` を実行する。`v24` 以上のバージョン（例：`v24.21.0`）が表示されればよい。

うまくいかないところがあれば、そのままにせず教員に伝えてください。

### 演習②: Node.js で CSV を一括登録する

Node.js スクリプトを作成し、CSV ファイルを読み込んで kintone に一括登録する処理を実装する（[アプリ作成と CSV の読み込み](../../basic/03-introduction/index.md)の CSV インポートを、プログラムで再現するイメージ）。

1. 作業用フォルダを VS Code で開き、ターミナルで `npm init -y` と `npm install csv-parse` を実行する（講義②の3）。
2. 同じフォルダに、`.env`（講義①の1の形で、自分のサブドメイン・アプリ ID・[REST API](../01-rest-api/index.md)で発行したレコード追加権限のある API トークンを書く）と、以下の `items.csv`・`import.js` を作成する。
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

`import.js` を、講義②の5の方法（1行ずつ読む）に書き換えます。1行読むたびに `records` に追加し、100件たまったら登録して `records` を空に戻します。最後に、100件に満たずに残った分も登録します。こうすると、100件を超える CSV でも登録できます。

- `fetch` で登録する部分は、`addRecords(records)` という関数にまとめておくと、2か所から呼び出せます。
- 動作確認には、[フィールドの型を見直す](../../basic/04-field-types/index.md)で表記をそろえたあとの備品リスト <Download href="/kintone/materials/equipment-clean.csv">equipment-clean.csv</Download>（100件）の最後に数行足して、100件を超えるようにしたファイルが使えます。この CSV には「管理番号」などほかの列もありますが、`columns: true` なので、`row.備品名`・`row.カテゴリ`・`row.状態` だけを取り出せば、そのまま使えます。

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

### 成果物と完了条件

提出のタイミングと方法は、教員の指示に従ってください。

- **成果物の例**（API トークンが写らないように注意する。`.env` と `node_modules` フォルダは提出しない）：
  - VS Code のターミナルで `node -v` を実行し、v24 以上が表示された画面
  - `node import.js` の実行結果と、登録されたレコード（「テント（4人用, 防水）」を含む）が表示された kintone の一覧画面のスクリーンショット
- **レポート**：教員から指示があれば、[提出物とレポートの書き方](../../report.md)の開発編（JavaScript カスタマイズ編・REST API・AWS連携編）の雛形をもとに書く

**完了条件**: スクリプトの実行により6件以上のレコードが一括登録でき、`,` を含む備品名も正しく登録されている状態。
