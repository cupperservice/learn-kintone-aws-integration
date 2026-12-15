# 定期実行

:::info[前提]

- [Lambda・Webhook・Slack 通知](../04-lambda-webhook/index.md) を終えていること（Lambda 関数の作り方、環境変数、Slack への通知を使う）
- [REST API](../01-rest-api/index.md) を終えていること（REST API でレコードを検索する）

:::

## 学習目標

- EventBridge を使った定期実行の仕組みを理解し、kintone REST API を使ったバッチ処理を Lambda で実装できる
- 「操作をきっかけに動く Webhook」と「決まった時刻に動く定期実行」を使い分けられる

## 講義

### 講義: 定期実行とバッチ処理（EventBridge）

#### 1. 定期実行とバッチ処理

[Lambda・Webhook・Slack 通知](../04-lambda-webhook/index.md)の Webhook は、「誰かが kintone を操作したとき」に動く仕組みでした。「返却予定日の3日前になったら知らせる」のように、**時刻**をきっかけに動かしたいときは使えません。

そこで、**EventBridge** で「毎朝8時」のように決めた時刻に Lambda を呼び出します。決まった時刻に、たまったデータをまとめて調べて処理することを**バッチ処理**といいます。

| | Webhook（[Lambda・Webhook・Slack 通知](../04-lambda-webhook/index.md)） | 定期実行（このページ） |
|---|---|---|
| きっかけ | kintone の操作 | 決めた時刻 |
| 例 | 申請されたらすぐ知らせる | 毎朝、返却が近い備品をまとめて知らせる |

#### 2. rate 式と cron 式

スケジュールは、次の2つのどちらかで書きます。

| 書き方 | 意味 | 例 |
|---|---|---|
| `rate(数 単位)` | 一定の間隔で | `rate(5 minutes)`（5分ごと）、`rate(1 hour)`（1時間ごと） |
| `cron(分 時 日 月 曜日 年)` | 決めた日時に | `cron(0 23 * * ? *)`（毎日 23:00 UTC） |

- cron 式は6つの欄でできています。`*` は「毎〜」、`?` は「指定しない」の意味です。「日」と「曜日」は両方を指定できないので、どちらかを `?` にします。
- EventBridge の時刻は、日本時間ではなく**協定世界時（UTC）**です。日本時間は UTC より9時間進んでいます。

| 日本時間 | UTC | cron 式 |
|---|---|---|
| 毎朝 7:00 | 前日の 22:00 | `cron(0 22 * * ? *)` |
| 毎朝 8:00 | 前日の 23:00 | `cron(0 23 * * ? *)` |
| 毎朝 9:00 | 当日の 0:00 | `cron(0 0 * * ? *)` |
| 平日の朝 8:00 | 前日（日〜木曜日）の 23:00 | `cron(0 23 ? * SUN-THU *)` |

**やってみよう**：日本時間の毎日 12:00 に動かす cron 式を書く。

#### 3. EventBridge の設定（デモ）

1. Lambda 関数の画面の「関数の概要」→「トリガーを追加」→「EventBridge (CloudWatch Events)」を選ぶ。
2. 「新規ルールを作成」、ルールタイプは「スケジュール式」にし、`rate(5 minutes)` のような式を入れて追加する。
3. 動いたかどうかは、CloudWatch Logs に記録が増えることで確かめる。

試すときは短い間隔（5分ごとなど）にし、確かめ終わったら、必ず本来の頻度（毎朝1回など）に戻します。短い間隔のままにすると、Learner Lab の予算を無駄に使います。

### 早見表

| 書き方 | 意味 |
|---|---|
| `rate(5 minutes)` | 5分ごと |
| `cron(分 時 日 月 曜日 年)` | 決めた日時（UTC） |
| `cron(0 23 * * ? *)` | 毎日 23:00 UTC（日本時間の毎朝 8:00） |
| 日本時間 − 9時間 | UTC |

## 演習内容

### 演習: 返却期限が近い備品を毎朝知らせる（定期実行バッチ）

毎朝決まった時刻に、kintone REST API で「返却予定日が3日以内（または過ぎている）なのに、まだ貸出中の備品」を検索し、件数と備品名を Slack に通知する。

1. 備品貸出管理アプリの設定 →「API トークン」で、アクセス権に「レコード閲覧」だけをチェックした API トークンを新しく発行し、保存してアプリを更新する。この処理は検索するだけなので、追加や編集の権限は付けない（漏れたときの被害を小さくするため）。[外部データ連携](../06-pipeline/index.md)でもこのトークンを使う。
2. 新しい Lambda 関数 `[出席番号]-kintone-batch` を作成する（実行ロールは `LabRole`）。「設定」タブ →「環境変数」に、`API_TOKEN`（手順1のトークン）と `SLACK_WEBHOOK_URL`（配布された URL）を設定する（[Lambda・Webhook・Slack 通知](../04-lambda-webhook/index.md)の講義③の3）。
3. 以下の雛形を完成させ、「テスト」で実行して Slack に届くことを確認する。
4. 関数の概要の「トリガーを追加」→「EventBridge (CloudWatch Events)」→「新規ルールを作成」、ルールタイプ「スケジュール式」に `rate(5 minutes)` と入力して追加する。
5. 5分ごとに Slack へ通知が届くことを確認する。
6. 確認できたら、スケジュールを `cron(0 23 * * ? *)` に変更する。Lambda 関数の「設定」タブ →「トリガー」で EventBridge のルール名のリンクを開き、ルールの画面の［編集］からスケジュール式を書き換えて保存する。

EventBridge の時刻は日本時間ではなく**協定世界時（UTC）**です。日本時間の朝8時は、UTC では前日の23時になります。

```js
const SUBDOMAIN = '<サブドメイン>';
const APP_ID = <アプリID>;
const API_TOKEN = process.env.API_TOKEN; // 手順1で発行した、レコード閲覧だけのトークン（環境変数）
const SLACK_WEBHOOK_URL = process.env.SLACK_WEBHOOK_URL;

// 「Lambda・Webhook・Slack 通知」の講義③で作った sendSlack と同じ
const sendSlack = async (text) => {
  const response = await fetch(SLACK_WEBHOOK_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text }),
  });
  if (!response.ok) {
    throw new Error(`Slack への送信に失敗しました（ステータス ${response.status}）`);
  }
};

export const handler = async () => {
  // 貸出中で、返却予定日が今日から3日後以前のレコードを探す
  // 何も指定しないと100件までしか返らない。100件を超えそうなときは、最後に「 limit 500」を付ける
  const query = 'ステータス in ("貸出中") and 返却予定日 <= FROM_TODAY(3, DAYS)';
  const url = `https://${SUBDOMAIN}.cybozu.com/k/v1/records.json`
    + `?app=${APP_ID}&query=${encodeURIComponent(query)}`;

  const response = await fetch(url, {
    headers: { 'X-Cybozu-API-Token': API_TOKEN },
  });
  const result = await response.json();
  if (!response.ok) {
    // 検索に失敗したときは、「0件」と区別するために、通知せずにエラーで終える
    throw new Error(`kintone の検索に失敗しました（ステータス ${response.status}）: ${result.message}`);
  }

  // TODO: result.records から備品名を取り出し、
  //       「返却期限が近い備品: N 件（サッカーボール、トランペット）」のようなメッセージを作る
  //       0 件のときは「返却期限が近い備品はありません」にする
  let message = '';

  await sendSlack(message);
  console.log('通知しました:', message);
};
```

**「失敗」と「0件」を分ける**：検索に失敗したのに「返却期限が近い備品はありません」と送ってしまうと、本当は期限が近い備品があっても見落とします。そのため雛形では、`response.ok` が `false` のときは通知せずにエラーで終え、CloudWatch Logs に失敗の記録を残します。

### 終了前チェック

- [ ] 作成・変更したリソースのリージョンが `us-east-1` になっている
- [ ] 演習のスケジュールを `rate(5 minutes)` から `cron(0 23 * * ? *)` に変更した（5分ごとのままにしない）
- [ ] EC2・RDS・NAT Gateway などを作成していない

### 成果物と完了条件

提出のタイミングと方法は、教員の指示に従ってください。

- **成果物の例**（Slack の URL・API トークン・環境変数の画面が写らないように注意する）：
  - 5分ごとの実行で Slack に届いた通知と、`cron(0 23 * * ? *)` に変更したスケジュールの設定画面のスクリーンショット。翌朝8時に通知が届いていれば、そのスクリーンショットも追加で提出する
- **レポート**：教員から指示があれば、[提出物とレポートの書き方](../../report.md)の開発編（JavaScript カスタマイズ編・REST API・AWS連携編）の雛形をもとに書く

**完了条件**: 演習のバッチが EventBridge のスケジュールに沿って実行されて Slack に集計結果が届き、スケジュールを毎朝1回に変更している状態。
