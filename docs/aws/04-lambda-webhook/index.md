# Lambda・Webhook・Slack 通知

:::info[前提]

- [REST API](../01-rest-api/index.md) を終えていること（`fetch` で POST する書き方と API トークンを使う）
- [AWS・Slack の準備](../03-setup/index.md) を終えていること（Slack のチャンネルと Learner Lab を使う。[AWS を使うときの共通ルール](../03-setup/index.md#aws-を使うときの共通ルール)を守る）
- [プロセス管理](../../basic/09-process-management/index.md) を終えていること（ステータスごとに通知を変える）

:::

## 学習目標

- AWS Academy Learner Lab を起動し、AWS コンソールを操作できる
- Lambda 関数を作成し、テストイベントで実行して、CloudWatch Logs で実行ログを確認できる
- kintone の Webhook の仕組み（REST API との違い）を説明し、アプリに設定できる
- API Gateway の役割（外部からの HTTP リクエストを受け付けて Lambda を呼び出す）を説明し、kintone の Webhook を受信する仕組みを構築できる
- Lambda から Slack Incoming Webhooks を使ってメッセージを送信でき、通知の自動化がもたらす運用上の価値を説明できる
- 誰でも呼べる窓口で届いたデータを確かめてから使い、実際のシステムで必要な守り方を説明できる

このページでは、次の流れを1つずつ組み立てます。

```
kintone（操作が起きる）→ Webhook → API Gateway → Lambda → Slack（通知が届く）
                                                  └→ CloudWatch Logs（記録）
```

## 講義

### 講義①: Lambda（はじめての Lambda）

#### 1. サーバーレスとは

これまでのように自分の PC で `node` を実行すると、PC の電源が切れていればプログラムは動きません。いつでも動かすには、ずっと動いているコンピューター（サーバー）が必要ですが、用意して管理するのは大変です。

**AWS Lambda** は、プログラム（関数）を置いておくと、呼ばれたときだけ AWS が動かしてくれるサービスです。サーバーの用意や管理を自分でしなくてよいので、**サーバーレス**と呼ばれます。料金も、動いた回数と時間の分だけです。

#### 2. Lambda の関数の仕組み

```js
export const handler = async (event) => {
  console.log('届いたデータ:', event);   // CloudWatch Logs に記録される
  return { statusCode: 200, body: 'ok' };  // 呼び出し元に返す
};
```

| 部分 | 意味 |
|---|---|
| `handler` | Lambda が最初に呼び出す関数（入口） |
| `event` | 呼び出し元から届いたデータ（演習③からは、kintone の Webhook のデータが入る） |
| `return` の値 | 呼び出し元に返す結果 |
| `console.log` | 実行の記録として **CloudWatch Logs** に残る（Lambda には画面がないので、ここで動きを確かめる） |

`export const` は「この関数を外（Lambda）から呼べるようにする」という意味です。毎回この形で書きます。

#### 3. 「Deploy」と「テスト」

- コードを書き換えたら、必ず「**Deploy**」を押します。押すまでは、前のコードのまま動きます。
- 「**テスト**」では、呼び出し元の代わりに、自分で用意したデータ（テストイベント）を `event` として渡して動かせます。本物の kintone からデータが届く前に、動きを確かめられます。
- テストの結果と `console.log` の内容は、テスト結果の画面と、「モニタリング」タブ →「CloudWatch Logs を表示」で見られます。

### 講義②: kintone の Webhook を API Gateway で受け取る

#### 1. kintone の Webhook とは

[REST API](../01-rest-api/index.md)は、こちらから kintone に「データをください」と聞きに行く仕組みでした。**Webhook** はその逆で、kintone で何かが起きたときに、kintone の方から決めておいた URL へ「こんなことが起きました」と知らせてくれる仕組みです。

| | REST API | Webhook |
|---|---|---|
| 向き | 自分 → kintone（聞きに行く） | kintone → 自分（知らせてくる） |
| きっかけ | 自分のプログラムを動かしたとき | kintone でレコードの追加・編集・削除、コメント、ステータスの更新があったとき |
| 使うページ | [REST API](../01-rest-api/index.md)・[Node.js で一括登録](../02-nodejs/index.md)・[定期実行](../05-scheduled/index.md) | このページ |

Webhook があると、「誰かが貸出申請をしたら、すぐに Slack に知らせる」（講義③・演習④）のように、kintone の操作をきっかけに外のサービスを動かせます。

Webhook は、起きたことを JSON で送ってきます。主な中身は次のとおりです。

| 中身 | 意味 |
|---|---|
| `type` | 何が起きたか（`ADD_RECORD`：追加、`UPDATE_RECORD`：編集、`UPDATE_STATUS`：ステータスの更新 など） |
| `app` | どのアプリか（`id` と `name`） |
| `record` | そのレコードの中身（`record.備品名.value` の形） |
| `url` | そのレコードの画面の URL |

`record` の形は、[JavaScript の基礎（関数・配列・JSON・非同期処理）](../../javascript/03-basics-async/index.md)の演習の課題4や、[カスタマイズ入門（イベント）](../../javascript/04-events/index.md)の `event.record` と同じです。

Webhook が送られるのは、レコードの追加・編集・削除、コメントの書き込み、ステータスの更新といった**操作が行われたとき**です。「返却予定日の3日前になったら」のような、日付や時刻をきっかけにした送信はできません（それは[定期実行](../05-scheduled/index.md)で扱います）。

#### 2. API Gateway の役割

講義①の Lambda は、AWS のコンソールの「テスト」からしか動かせませんでした。kintone の Webhook から呼べるようにするには、インターネットからの呼び出しを受け付ける**窓口**が必要です。その窓口になるのが **API Gateway** です。

```
kintone（Webhook で知らせる）
   ↓ インターネット（URL に送る）
API Gateway（受付の窓口。URL を持つ）
   ↓
Lambda（届いたデータを処理する）
   ↓
CloudWatch Logs（記録）
```

API Gateway をトリガー（きっかけ）として Lambda に追加すると、専用の URL（エンドポイント）ができます。この URL を、kintone の Webhook の送信先にします。

#### 3. Lambda に届く `event` の形

API Gateway を通ると、Webhook のデータは `event` の中に次の形で届きます。

| 中身 | 意味 |
|---|---|
| `event.body` | Webhook のデータ（JSON の**文字列**） |
| `event.isBase64Encoded` | `body` が Base64 という形に変換されているか（`true` なら元に戻す必要がある） |
| `event.queryStringParameters` | URL の `?` より後ろの値 |
| `event.headers` | リクエストのヘッダー |

`event.body` は文字列なので、`JSON.parse` でオブジェクトに変えてから `webhook.record.備品名.value` のように取り出します（[JavaScript の基礎（関数・配列・JSON・非同期処理）](../../javascript/03-basics-async/index.md)の演習の課題4と同じ）。

#### 4. トリガーの追加とエンドポイント URL（デモ）

1. Lambda 関数の画面の「関数の概要」→「トリガーを追加」→「API Gateway」を選ぶ。
2. 「新規 API を作成」「HTTP API」、セキュリティは「オープン」で追加する。
3. 「設定」タブ →「トリガー」に表示される API エンドポイントの URL をコピーする。

- URL の末尾には `/default/関数名` のようなパスが付いています。途中で切ると別の場所を指してしまうので、最後までコピーします。
- 「オープン」は、URL を知っていれば誰でも呼べる設定です。URL を人に見せたり、公開したりしないようにしましょう。

#### 5. kintone の Webhook の設定（デモ）

4でコピーしたエンドポイント URL を、kintone の Webhook の送信先にします。

1. 自分のアプリで「アプリの設定」→「設定」タブ →「カスタマイズ/サービス連携」の「**Webhook**」を開く。
2. ［追加する］を押し、「説明」（例：`Lambda へ通知`）と「Webhook URL」（4でコピーした URL）を入れる。
3. 「通知を送信する条件」で、送りたい操作にチェックを入れる（レコードの追加・編集・削除、コメントの書き込み、ステータスの更新）。
4. 「この Webhook を有効にする」にチェックが入っていることを確かめて［保存］を押し、アプリの設定画面に戻って［アプリを更新］を押す。

- 送信先は、1つのアプリにいくつも登録できます。条件に合う操作が起きると、登録したすべての URL に同じ内容が送られます。
- 操作してから届くまで、数秒〜数十秒かかることがあります。すぐにログが出なくても、少し待ってから確かめます。
- Webhook URL を知っていれば、誰でもその URL を呼べます。人に見せたり、公開したりしないようにしましょう。

#### 6. 参考：Lambda Web Functions で受け取る

演習では、ここまでの **API Gateway + Lambda** で Webhook を受け取ります。ここでは、別の受け取り方として、2026年10月に Lambda に追加された **Lambda Web Functions** を紹介します（演習では使いません）。

Lambda Web Functions は、**URL（窓口）を最初から持っている Lambda** です。API Gateway を用意しなくても、関数を作るとエンドポイントの URL（`https://〜.lambda-web.us-east-1.on.aws` のような形）が付きます。これに合わせて、これまでの Lambda は「**Lambda Event Functions**」と呼ばれるようになりました（中身は変わりません）。

```
kintone（Webhook で知らせる）
   ↓ インターネット（URL に送る）
Lambda Web Functions（URL を持ち、届いたデータを処理する）
   ↓
CloudWatch Logs（記録）
```

| | API Gateway + Lambda（演習で使う） | Lambda Web Functions |
|---|---|---|
| URL（窓口） | API Gateway をトリガーに追加して作る | 関数を作るときに一緒にできる |
| コードの書き方 | `handler(event)` を書き、呼ばれるたびに動く | HTTP サーバーを起動しておき、届いたリクエストに答える |
| 届いたデータ | `event.body`（JSON の文字列） | リクエストから本文を読み出す |
| 同時に届いたとき | 1つの実行環境で1件ずつ処理する | 1つの実行環境で複数件をまとめて処理できる |
| 向いている用途 | Webhook・定期実行など、出来事をきっかけに動く処理 | Webhook のほか、Web アプリや API など、HTTP で呼ばれ続ける処理 |

演習②と同じ処理（届いた Webhook の備品名をログに出す）を Web Functions で書くと、次のようになります。

```js
import http from 'node:http';

// Lambda が「host:port」の形で、待ち受ける場所を教えてくれる
const [host, port] = process.env.AWS_LAMBDA_HTTP_ENDPOINT.split(':');

http.createServer(async (req, res) => {
  // 届いた本文（文字列）を読み出す
  let bodyText = '';
  for await (const chunk of req) bodyText += chunk;
  const webhook = JSON.parse(bodyText);

  console.log('操作の種類:', webhook.type);
  console.log('備品名:', webhook.record.備品名.value);

  res.writeHead(200).end('ok'); // 呼び出し元に返す
}).listen(port, host);
```

- `handler` の代わりに、**サーバーを起動して待ち受けておく**書き方です。待ち受ける場所は環境変数 `AWS_LAMBDA_HTTP_ENDPOINT` で決まります。
- `event.body` の代わりに、届いたリクエスト（`req`）から本文を読み出します。`JSON.parse` してからあとは、演習②と同じです。
- `console.log` の内容は、これまでと同じく CloudWatch Logs に残ります。

作成の流れ（概要）：Lambda のコンソールで「**Web Functions**」→「**Create Web Function**」を選び、関数名などと「Endpoint configuration」（URL の設定）を入れて作成します。できた URL は「Endpoints」タブで確かめられ、これを kintone の Webhook の送信先にします。

- 認証を「Application-managed authentication」にすると、API Gateway の「オープン」と同じく、URL を知っていれば誰でも呼べます。URL を人に見せたり、公開したりしないようにしましょう。
- 新しい機能なので、画面の項目名は変わることがあります。
- Learner Lab でも使えます。演習④まで終わって時間がある人は、試してみてもかまいません（Slack 通知は API Gateway の方で完成させてください）。

### 講義③: Slack に通知する

#### 1. Slack Incoming Webhooks（デモ）

kintone の通知は、kintone を開かないと気づけません。部員がふだん見ている Slack に知らせれば、管理者役は kintone を開いていなくても申請にすぐ気づけて、貸し出しまでの待ち時間が短くなります。「確認し忘れ」を人の注意力に頼らず、仕組みで防げるのが通知を自動にする価値です。

Slack の **Incoming Webhooks** は、決められた URL に JSON を送るだけで、チャンネルにメッセージを投稿できる仕組みです。

- **送り先のチャンネルは URL で決まります**：Incoming Webhook の URL は、発行したときに選んだ1つのチャンネルに結び付いています。送る JSON でチャンネルを変えることはできず、その URL に送ったメッセージは、必ずそのチャンネルに届きます。
- **URL は一人ひとり別です**：教員が、一人ひとりのチャンネル（`#出席番号-備品通知`、例：`#05-備品通知`）用に別々の URL を発行して、個別に配ります。自分に配られた URL に送れば、自分のチャンネルに届きます。ほかの人の URL に送ると、その人のチャンネルに届いてしまうので、取り違えないようにします。

送る JSON は、最小では次の形です。

```json
{ "text": "テントが貸し出されました" }
```

この URL を知っていれば誰でも自分のチャンネルに投稿できてしまうので、API トークンと同じく人に見せないでください。そのため、URL はコードに直接書かず、Lambda の**環境変数**に置きます（3）。

#### 2. Lambda から Slack に送る

[REST API](../01-rest-api/index.md)・[Node.js で一括登録](../02-nodejs/index.md)の `fetch` と同じ形で、URL に POST します。

```js
const SLACK_WEBHOOK_URL = process.env.SLACK_WEBHOOK_URL; // 環境変数から読む（3）

// Slack に送る。送れなかったとき（HTTP のステータスが 200 番台でないとき）はエラーにする
const sendSlack = async (text) => {
  const response = await fetch(SLACK_WEBHOOK_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text }),
  });
  if (!response.ok) {
    // URL は鍵なので、ログやエラーメッセージに出さない。ステータスだけを出す
    throw new Error(`Slack への送信に失敗しました（ステータス ${response.status}）`);
  }
};

export const handler = async () => {
  await sendSlack('Lambda から送ったテストです');
  return { statusCode: 200, body: 'ok' };
};
```

**送れたかどうかは、自分で確かめる**：`fetch` は、相手がエラー（`400`・`403`・`404`・`500` など）を返しても、それだけでは例外を投げません。何も確かめないと、送れていないのに処理は成功したように見えてしまいます。そこで、[Node.js で一括登録](../02-nodejs/index.md)で kintone の REST API に使ったのと同じように、`response.ok`（ステータスが 200 番台なら `true`）を確かめ、`false` ならエラーにします。この `sendSlack` は、演習④と、[定期実行](../05-scheduled/index.md)・[外部データ連携](../06-pipeline/index.md)でもそのまま使います。

エラーメッセージには、ステータスなど調べるのに必要なことだけを入れ、Slack の URL や API トークンは入れません。CloudWatch Logs は、あとから人が見るものだからです。

**やってみよう**（演習③のあと、Slack の URL が配られてから行う）：演習①で作った関数に、3の手順で環境変数 `SLACK_WEBHOOK_URL` を設定し、コードを一時的にこの内容に置き換えて「Deploy」→「テスト」で動かす。自分のチャンネルにメッセージが届いたら、コードを演習②・③のものに戻しておく（演習④では、Slack に送る処理を演習②・③のコードに組み込みます）。

#### 3. URL を Lambda の環境変数に置く

Slack の URL や API トークンのような「鍵」は、コードに直接書かず、Lambda の**環境変数**に置きます。コードは提出したり、人に見せたり、スクリーンショットを撮ったりするものなので、鍵を書いておくと一緒に漏れてしまうからです。[Node.js で一括登録](../02-nodejs/index.md)の `.env` と同じ考え方です。

1. Lambda 関数の画面で「設定」タブ →「環境変数」を開き、［編集］を押す。
2. ［環境変数の追加］を押し、キーに `SLACK_WEBHOOK_URL`、値に配布された URL を入れて［保存］を押す。
3. コードからは `process.env.SLACK_WEBHOOK_URL` で読み出せる。

```js
const SLACK_WEBHOOK_URL = process.env.SLACK_WEBHOOK_URL;
```

- 環境変数は**関数ごと**に設定します。別の関数で同じ URL を使うときは、その関数にも設定します。
- 値は Lambda の画面で見えるので、環境変数の画面をスクリーンショットに写さないようにします。
- [定期実行](../05-scheduled/index.md)の API トークンも、同じように環境変数に置きます。

### 講義④: 公開した窓口を守る

演習③で作った API Gateway の URL は、セキュリティを「オープン」にしたので、**URL を知っていれば誰でも呼べます**。kintone 以外の誰かが、でたらめなデータを送ってくることもありえます。授業では「URL を人に見せない」で守りますが、実際のシステムでは、それだけに頼りません。

#### 1. 演習で行うこと：届いた中身を確かめる

届いたデータを、そのまま信じて使わないようにします。演習④では、**想定したアプリから届いたか**（`webhook.app.id` が備品貸出管理のアプリ ID か）を確かめ、違えば Slack に送らずに、理由をログに残して終えます。届いた操作の種類（`type`）が想定外なら送らない処理も、演習④で書きます。

アプリ ID は、kintone でアプリを開いたときの URL の `/k/` のあとの数字です（`https://○○.cybozu.com/k/12/` なら `12`）。秘密の値ではありませんが、学生ごとに違うので、環境変数 `KINTONE_APP_ID` に置きます。

#### 2. 知っておくこと：実際のシステムで使うなら

| 守り方 | 内容 | この教材では |
|---|---|---|
| 送り主を確かめる | 送り主と自分だけが知っている値（トークンや署名）を確かめる、API Gateway の認証を使う、など。どの方法が使えるかは、送り主のサービスの仕様で確かめる | 扱わない（URL を見せないことで代わりにする） |
| 届いた中身を確かめる | 想定したアプリ・操作か、値の形が正しいかを確かめ、おかしければ処理しない | 演習④で、アプリと操作の種類を確かめる |
| ログに秘密を残さない | Slack の URL や API トークンを `console.log` しない。エラーメッセージにも入れない | 講義③の2の `sendSlack` で行っている |
| 鍵の置き場所を選ぶ | 環境変数は Lambda の画面から見える。実際のシステムでは、鍵を保管する専用のサービス（AWS Secrets Manager など）を使うことが多い | 環境変数に置く |
| 権限を小さくする | API トークンには、必要な権限だけを付ける | [定期実行](../05-scheduled/index.md)で、レコード閲覧だけのトークンを作る |
| 使い終わったら止める | 使わなくなった Webhook・API トークン・Slack の URL を、無効化・削除する | [最終発表](../../hackathon/06-final-presentation/index.md#授業の終わりの後片付け)の後片付けで行う |

### 早見表

| 書き方・用語・操作 | 意味 |
|---|---|
| `export const handler = async (event) => { …; return 結果; };` | Lambda の関数の形 |
| `console.log(…)` | CloudWatch Logs に記録する |
| `console.error(…)` | CloudWatch Logs に、エラーとして記録する |
| `response.ok` | `fetch` の応答のステータスが 200 番台なら `true`。`fetch` は相手がエラーを返しても例外を投げないので、これで確かめる |
| 「Deploy」 | 書き換えたコードを反映する |
| 「テスト」 | テストイベントを `event` として渡して動かす |
| 「モニタリング」→「CloudWatch Logs を表示」 | 実行の記録を見る |
| Webhook | kintone で何かが起きたときに、kintone から指定した URL へ知らせる仕組み |
| `type` | 起きたことの種類（`ADD_RECORD`・`UPDATE_RECORD`・`UPDATE_STATUS` など） |
| `webhook.app.id` | Webhook を送ってきたアプリの ID。想定したアプリから届いたかを確かめるのに使う |
| アプリの設定 →「Webhook」 | 送信先の URL と、送信する条件を設定する。送信先は複数登録できる |
| API Gateway | インターネットからの呼び出しを受け付けて、Lambda に渡す窓口 |
| エンドポイント URL | API Gateway が用意する、呼び出し先の URL |
| Lambda Web Functions | URL を最初から持ち、HTTP サーバーとして動く Lambda（参考。演習では使わない） |
| `process.env.AWS_LAMBDA_HTTP_ENDPOINT` | Web Functions で、サーバーが待ち受ける `host:port` |
| `JSON.parse(event.body)` | 届いた Webhook のデータをオブジェクトにする |
| `event.queryStringParameters` | URL の `?` 以降の値 |
| `{ "text": "メッセージ" }` | Slack に送る JSON の最小の形 |
| `fetch(URL, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ text }) })` | Slack の Incoming Webhook に送る |
| `process.env.キー` | Lambda の環境変数の値を読む（設定は「設定」タブ →「環境変数」） |

## 演習内容

### 演習①: Lambda 関数を作る

1. Lambda のコンソールで「関数の作成」を選び、以下の設定で作成する。
   - 関数名：`[出席番号]-kintone-webhook`（例：`05-kintone-webhook`）
   - ランタイム：Node.js（一覧にある最新の LTS バージョン）
   - 実行ロール：**「既存のロールを使用する」→ `LabRole`**（「基本的な Lambda アクセス権限で新しいロールを作成」のままだとエラーになる）
2. 「テスト」タブで、空のテストイベントを作ってテスト実行する。
3. 「モニタリング」タブ →「CloudWatch Logs を表示」から、実行ログを確認する。

### 演習②: kintone から届くデータを模したテストで動かす

演習③では、kintone の Webhook から届いたデータをこの Lambda 関数で受け取ります。ここではその準備として、Webhook から届くのと同じ形のデータをテストイベントにして動かします。

1. Lambda のコードを以下の雛形に置き換え、`// TODO` を完成させて「Deploy」を押す。
2. 「テスト」タブで新しいテストイベントを作り、下の「テストイベント」の JSON を貼り付けて保存する。
3. テスト実行し、CloudWatch Logs に備品名が出力されることを確認する。

```js
export const handler = async (event) => {
  // 届いた本文（文字列）を取り出す
  const bodyText = event.isBase64Encoded
    ? Buffer.from(event.body, 'base64').toString('utf-8')
    : event.body;
  const webhook = JSON.parse(bodyText);

  console.log('操作の種類:', webhook.type);
  // TODO: レコードの「備品名」を console.log で出力する
  //       ヒント: 「JavaScript の基礎（関数・配列・JSON・非同期処理）」の課題4と同じデータの形

  return { statusCode: 200, body: 'ok' };
};
```

テストイベント

```json
{
  "isBase64Encoded": false,
  "body": "{\"type\":\"ADD_RECORD\",\"record\":{\"備品名\":{\"type\":\"SINGLE_LINE_TEXT\",\"value\":\"サッカーボール\"}}}"
}
```

### 演習③: API Gateway で kintone の Webhook を受信する

演習①で作成した Lambda 関数 `[出席番号]-kintone-webhook` を、kintone の Webhook から呼び出せるようにする。

1. 関数の概要の「トリガーを追加」→「API Gateway」→「新規 API を作成」→「HTTP API」、セキュリティは「オープン」で追加する。
2. 「設定」タブ →「トリガー」に表示される API エンドポイントの URL を、そのままコピーする。URL の末尾には `/default/関数名` のようなパスが付いているので、途中で切らずにパスまで含めてコピーする。
3. 自分の備品貸出管理アプリに、講義②の5の手順で Webhook を追加する。Webhook URL は手順2でコピーした URL、通知を送信する条件は「レコードの追加」と「レコードの編集」にする。
4. kintone でレコードを追加し、CloudWatch Logs に備品名が出力されることを確認する。
5. 続けてそのレコードを編集し、ログの操作の種類（`type`）が `UPDATE_RECORD` になることを確認する。

Lambda のコードは、演習②で書いたものをそのまま使います。テストイベントと同じ形のデータが、今度は本物の kintone から届きます。

### 演習④: kintone の操作を Slack に知らせる

演習①〜③で作った Lambda 関数を拡張し、kintone で**貸出申請・貸し出し・返却（ステータスの更新）**や、新しい備品の登録（レコードの追加）が行われたときに、自分の Slack チャンネルへ通知メッセージを送る。[プロセス管理](../../basic/09-process-management/index.md)で作った流れ（貸出可能 → 申請中 → 貸出中 → 貸出可能）に合わせて、ステータスごとにメッセージを変えます。

1. kintone の Webhook の設定で、通知を送信する条件に「ステータスの更新」も追加する。
2. 教員から配布された、自分のチャンネル用の Incoming Webhook URL を、演習①で作った関数の環境変数 `SLACK_WEBHOOK_URL` に設定する（講義③の3）。あわせて、環境変数 `KINTONE_APP_ID` に、備品貸出管理のアプリ ID を設定する（講義④の1）。
3. Lambda のコードを以下の雛形に置き換えて完成させ、「Deploy」を押す。
4. ペアの相手に「申請する」を押してもらい、自分が「貸し出す」、相手が「返却する」と進めて、ステータスごとに違うメッセージが Slack に届くことを確認する。

```js
// Slack の Incoming Webhook URL（環境変数から読む）
const SLACK_WEBHOOK_URL = process.env.SLACK_WEBHOOK_URL;
// 備品貸出管理のアプリ ID（環境変数から読む）
const KINTONE_APP_ID = process.env.KINTONE_APP_ID;

// Slack に送る。送れなかったとき（HTTP のステータスが 200 番台でないとき）はエラーにする
const sendSlack = async (text) => {
  const response = await fetch(SLACK_WEBHOOK_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text }),
  });
  if (!response.ok) {
    // URL は鍵なので、ログやエラーメッセージに出さない。ステータスだけを出す
    throw new Error(`Slack への送信に失敗しました（ステータス ${response.status}）`);
  }
};

export const handler = async (event) => {
  const bodyText = event.isBase64Encoded
    ? Buffer.from(event.body, 'base64').toString('utf-8')
    : event.body;
  const webhook = JSON.parse(bodyText);

  // TODO: 届いたデータのアプリ ID（webhook.app?.id）が KINTONE_APP_ID と違えば、
  //       理由とアプリ ID を console.log して、Slack に送らずに return { statusCode: 200, body: 'skip' }; で終える
  //       ヒント: 2つの型をそろえて比べるため、String(webhook.app?.id) として比べる
  //       （ほかのアプリや、kintone 以外から届いたデータには、備品名がないことがある。だから備品名を読む前に確かめる）

  const itemName = webhook.record.備品名.value;

  // TODO: webhook.type が 'ADD_RECORD' なら「新しい備品が登録されました: (備品名)」というメッセージを作る
  // TODO: webhook.type が 'UPDATE_STATUS' なら、新しいステータスごとにメッセージを作る
  //       申請中   →「(借りる人)さんから貸出申請: (備品名)」
  //       貸出中   →「貸し出しました: (備品名)」
  //       貸出可能 →「貸出可能になりました: (備品名)」（返却・却下・登録のあと）
  //       それ以外 →「ステータスが変わりました: (備品名) → (新しいステータス)」
  //       ヒント: 新しいステータスは webhook.record.ステータス.value
  //               借りる人の表示名は webhook.record.借りる人.value[0]?.name（空のときは undefined）
  let message = '';

  // TODO: message が空のまま（レコードの編集など、上のどれにも当たらないとき）なら、
  //       Slack に送らずに return { statusCode: 200, body: 'skip' }; で終える
  //       （演習③で「レコードの編集」も Webhook の条件にしているので、編集のたびに空のメッセージが届いてしまう）

  try {
    await sendSlack(message);
    console.log('通知しました:', message);
    return { statusCode: 200, body: 'ok' };
  } catch (error) {
    // 送れなかったことを、ログで分かるようにする
    console.error('通知に失敗しました:', error.message);
    return { statusCode: 500, body: 'error' };
  }
};
```

最後の `try`〜`catch` で、「通知した」「通知に失敗した」が CloudWatch Logs で見分けられるようにしています（「通知しなかった」ときは、その前の `return` で `skip` を返します）。

アプリの確認を書いたら、Lambda の「テスト」で、演習②のテストイベント（`app` が入っていない）を実行してみてください。Slack には送られず、ログに「通知しない理由」が出れば、確認が働いています。

「返却予定日が近いものを知らせる」通知は、操作ではなく日付がきっかけになるため、Webhook ではできません。[定期実行](../05-scheduled/index.md)で作ります。

#### 発展課題

[アプリアクション](../../basic/11-app-actions/index.md)で作った修理依頼アプリにも、同じ API Gateway の URL を送信先にした Webhook（「レコードの追加」）を設定し、修理依頼が登録されたら「修理依頼: (備品名)（(依頼内容)）」を Slack に送る。同じ Lambda 関数で受けるので、修理依頼アプリのアプリ ID を環境変数 `REPAIR_APP_ID` に置き、アプリの確認を「`KINTONE_APP_ID` か `REPAIR_APP_ID` なら通す」形に変える。どちらのアプリから届いたかは、`webhook.app.id` で見分ける。

### 終了前チェック

- [ ] 作成・変更したリソースのリージョンが `us-east-1` になっている
- [ ] Lambda のコードの中に、Slack の URL が直接書かれていない。`console.log` で URL を出していない
- [ ] EC2・RDS・NAT Gateway などを作成していない

### 成果物と完了条件

提出のタイミングと方法は、教員の指示に従ってください。

- **成果物の例**（Slack の URL・環境変数の画面が写らないように注意する）：
  - 演習②：テスト実行で CloudWatch Logs に備品名が出力されている画面のスクリーンショット
  - 演習③：kintone でのレコード追加後に、CloudWatch Logs に備品名が出力されている画面のスクリーンショット
  - 演習④：Slack に届いた通知（貸出申請・貸し出し・返却のそれぞれ）のスクリーンショット
- **レポート**：教員から指示があれば、[提出物とレポートの書き方](../../report.md)の開発編（JavaScript カスタマイズ編・REST API・AWS連携編）の雛形をもとに書く

**完了条件**: kintone の Webhook から Lambda が呼び出されてログが確認でき、kintone 上での操作をきっかけに Slack へ通知が届く状態。
