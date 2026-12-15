# REST API

:::info[前提]

- [JavaScript の基礎（関数・配列・JSON・非同期処理）](../../javascript/03-basics-async/index.md) を終えていること（JSON の読み方）
- [開発者ツールと VS Code](../../javascript/01-setup/index.md) を終えていること（VS Code のターミナル）
- [データの作り直し](../../basic/11-data-rebuild/index.md) を終えていること

:::

## 学習目標

- kintone REST API の認証方式（API トークンとパスワード認証）の違いを説明し、使い分けられる
- curl を使ってレコードの取得・登録ができる

## 講義

### 講義①: REST API とは

**REST API** は、プログラムから kintone のデータを読んだり書いたりするための窓口です。[UI カスタマイズ](../../javascript/06-ui/index.md)の `kintone.api` も REST API を使っていました。このページでは、kintone の画面の外（自分の PC のターミナル）から呼び出します。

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
| `/k/v1/records/status.json` | ステータス（[UI カスタマイズ](../../javascript/06-ui/index.md)の一括返却） |

- それより多くのレコードを取り出すときは、`offset`（何件目から取るか）をずらして何回かに分けて取ります。ただし、`offset` で飛ばせるのは10,000件までです。もっと多いときは、カーソル API という別の方法を使います（この教材では扱いません）。出典：[cybozu developer network「複数のレコードを取得する」](https://cybozu.dev/ja/kintone/docs/rest-api/records/get-records/)

### 講義②: 認証（API トークンとパスワード認証）

kintone の画面の外から呼び出すときは、「誰が頼んでいるか」を証明する必要があります（**認証**）。kintone REST API には主に2つの方法があり、この教材では **API トークン**を使います。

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

#### 4. UI カスタマイズの `kintone.api` は？

[UI カスタマイズ](../../javascript/06-ui/index.md)で使った `kintone.api` は、kintone の画面の中で動き、**画面にログインしている人として**REST API を呼び出します。そのため、トークンもパスワードも書く必要がありませんでした。画面の外（ターミナルや、[Lambda・Webhook・Slack 通知](../04-lambda-webhook/index.md)以降の Lambda）から呼び出すときに、このページの2つの方法のどちらかが必要になります。

| どこから呼び出すか | 認証 |
|---|---|
| kintone の画面の中（`kintone.api`） | ログイン中のユーザーとして自動で認証される |
| 画面の外（curl、Lambda など） | API トークン、またはパスワード認証 |

#### 5. この教材で API トークンを使う理由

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

**やってみよう**（演習の手順1で API トークンを発行したあとに行う）：自分のアプリの一覧画面でレコード番号を1つ確かめ、上のコマンドの `id=1` をその番号に変えて実行する。[データの作り直し](../../basic/11-data-rebuild/index.md)でデータを読み込み直したので、レコード番号1はありません。保存した `record1.json` を VS Code で開いて、備品名を探す。

### 早見表

| 書き方 | 意味 |
|---|---|
| `GET` / `POST` / `PUT` / `DELETE` | 読む / 追加 / 更新 / 削除 |
| `-H "X-Cybozu-API-Token: トークン"` | API トークンで認証する |
| `-H "X-Cybozu-Authorization: Base64(ログイン名:パスワード)"` | パスワード認証で認証する |
| `curl.exe "URL" -o 保存先` | GET して結果をファイルに保存する |
| `curl.exe -X POST "URL" -H "…" -H "Content-Type: application/json" -d "@body.json"` | 本文付きで POST する |

## 演習内容

### 演習: curl で取得・登録する

1. 自分のアプリの設定 →「API トークン」で API トークンを発行する。アクセス権は「レコード閲覧」「レコード追加」にチェックし、アプリを更新する。
2. 作業用フォルダを VS Code で開き、ターミナル（PowerShell）で、レコード一覧の取得（GET）を実行する。
3. 同じフォルダに `body.json` を作り、新規レコードの登録（POST）を実行する。
4. （任意）同じ登録をパスワード認証で行い、API トークンとの違いを確かめる（下の「比べてみよう」）。

`<サブドメイン>`・`<アプリID>`・`<APIトークン>` は自分のものに置き換えます（授業で使う kintone 環境は <KintoneDomain /> です）。Windows の PowerShell では、次の3点に注意してください。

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

演習の手順3と同じ登録を、パスワード認証で行い、違いを確かめます。

1. PowerShell で、次のコマンドを実行して Base64 にした文字列を作る（`ログイン名`・`パスワード` は自分のものに置き換える。間のコロンを忘れない）。

    ```powershell
    [Convert]::ToBase64String([Text.Encoding]::UTF8.GetBytes("ログイン名:パスワード"))
    ```

2. `body.json` の備品名を `"パスワード認証で登録した備品"` に変えて保存する。
3. 演習の手順3のコマンドの `-H "X-Cybozu-API-Token: <APIトークン>"` だけを `-H "X-Cybozu-Authorization: <Base64にした文字列>"` に差し替えて実行する。
4. kintone の一覧画面で、演習の手順3と、ここで登録した2件のレコードの「作成者」を見比べる（一覧に「作成者」の列がなければ、レコードを開いて確かめる）。
5. 終わったら、PowerShell に残ったパスワードを消す。

    ```powershell
    Clear-History
    Remove-Item (Get-PSReadLineOption).HistorySavePath
    ```

Base64 にした文字列は、スクリーンショットに写さない、ファイルに保存しない、人に見せないでください。

### 成果物と完了条件

提出のタイミングと方法は、教員の指示に従ってください。

- **成果物の例**（API トークン・Base64 の文字列が写らないように注意する）：GET の結果（VS Code で開いた `result.json`）と、POST で登録されたレコードが kintone の画面に表示されているスクリーンショット。比べてみよう（任意）を行った場合は、2件の「作成者」の違いが分かるスクリーンショットも
- **レポート**：教員から指示があれば、[提出物とレポートの書き方](../../report.md)の開発編（JavaScript カスタマイズ編・REST API・AWS連携編）の雛形をもとに書く

**完了条件**: curl で GET・POST のリクエストがそれぞれ1回以上成功している状態。
