# 貸出履歴を別のアプリに残す

:::info[前提]

- [UI カスタマイズ](../04-ui/index.md) を終えていること（`kintone.api` で kintone にデータの変更を頼む）
- [自動入力・入力チェック](../02-auto-input/index.md) を終えていること（`app.record.detail.process.proceed`・`today()`・「貸出日」）
- [ルックアップ・関連レコード](../../basic/10-lookup/index.md) を終えていること（関連レコード一覧）

:::

## いまのアプリの困りごと

- **前に誰が借りたかが残らない**：「借りる人」は、次に借りるときに上書きされます。誰が、いつ借りて、いつ返したかは、備品のレコードには残りません。
- **履歴を見返しにくい**：ステータスの履歴には残りますが、1件ずつレコードを開かないと見えず、「この1年で何回貸したか」「返却が遅れたのは誰か」のように、まとめて見ることができません。

このページでは、「貸し出す」を押したときに、**貸出履歴アプリ**に1件のレコードを追加し、「返却する」を押したときに、そのレコードに返却日を入れます。貸出履歴は、備品の詳細画面に関連レコード一覧で表示します。

## 学習目標

- アクションを実行したときのイベントで、別のアプリにレコードを登録・更新できる
- 登録が終わるのを `await` で待ち、失敗したときにアクションを止められる
- クエリで、条件に合うレコードを検索できる
- アプリアクション・JavaScript・Webhook の違いを説明できる

## 講義

### 講義①: 別のアプリにレコードを登録する

[UI カスタマイズ](../04-ui/index.md)では、`kintone.api` で、同じアプリのステータスを変えました。`app`（アプリ ID）を変えれば、**別のアプリ**のレコードも登録・更新できます。

```js
const body = {
  app: historyAppId,  // 貸出履歴アプリのアプリ ID
  record: {
    管理番号: { value: 'EQ-0001' },
    貸出日: { value: '2026-10-13' },
    借りる人: { value: [{ code: 'sato' }] },  // ユーザー選択は、ログイン名（code）の配列
  },
};
await kintone.api(kintone.api.url('/k/v1/record.json', true), 'POST', body);
```

- 1件を登録するときは `record.json` に `POST` します。本文の `record` には、`フィールドコード: { value: 値 }` の形で、入れたいフィールドだけを書きます。
- ユーザー選択の値は、`[{ code: 'ログイン名' }]` の配列にします。備品のレコードの「借りる人」の値（`record['借りる人'].value`）は、すでにこの形（`code` と `name` を持つものの配列）なので、そのまま渡せます。
- 出典：[cybozu developer network「1件のレコードを登録する」](https://cybozu.dev/ja/kintone/docs/rest-api/records/add-record/)、[「フィールド形式」](https://cybozu.dev/ja/kintone/docs/overview/field-types/)

#### 貸出履歴アプリのアプリ ID

アプリ ID を数字でコードに書くと、アプリを作り直したときや、ほかの人のアプリでコードを使うときに、書き換えが必要になります。このページでは、備品貸出管理アプリに置いた関連レコード一覧「貸出履歴」から、参照先のアプリ ID を取り出します。

```js
const historyAppId = kintone.app.getRelatedRecordsTargetAppId('貸出履歴');
```

- 引数は、関連レコード一覧のフィールドコードです。フィールドが見つからないときは `null` が返ります。
- 出典：[cybozu developer network「関連レコード一覧の参照先のアプリIDを取得する」](https://cybozu.dev/ja/kintone/docs/js-api/app/get-related-records-target/)

### 講義②: 登録が終わるのを待ち、失敗したら止める

`kintone.api` は、結果が届くまでに時間がかかります。イベントの関数に `async` を付けて `await` で待つと、kintone は登録が終わってからアクションを実行します。

登録に失敗したとき（アプリ ID の間違い、フィールドコードの間違い、権限がないなど）に、そのまま貸し出すと、履歴が残らない貸出ができてしまいます。`try` / `catch` で失敗を受け止め、`event.error` を入れてアクションを止めます。

```js
kintone.events.on('app.record.detail.process.proceed', async (event) => {
  if (event.action.value !== '貸し出す') {
    return event;
  }
  try {
    await kintone.api(kintone.api.url('/k/v1/record.json', true), 'POST', body);
  } catch (error) {
    console.error(error);  // 何が起きたかを、コンソールで確かめられるようにする
    event.error = '貸出履歴を記録できなかったので、貸し出しを止めました';
  }
  return event;
});
```

- 出典：[cybozu developer network「プロセス管理でアクションを実行するときのイベント」](https://cybozu.dev/ja/kintone/docs/js-api/events/detail/detail-process-proceed-event/)

### 講義③: 検索して、更新する

「返却する」を押したときは、**今の貸出の履歴**を探して、返却日を入れます。同じ備品の履歴はたくさんあるので、管理番号が同じもののうち、いちばん新しく作られたもの（レコード番号がいちばん大きいもの）を探します。

```js
const query = `管理番号 = "${record['管理番号'].value}" order by $id desc limit 1`;
const resp = await kintone.api(kintone.api.url('/k/v1/records.json', true), 'GET', {
  app: historyAppId,
  query,
});
// resp.records に、見つかったレコードの配列が入る（見つからなければ空の配列）
```

| クエリの部分 | 意味 |
|---|---|
| `管理番号 = "EQ-0001"` | 管理番号が EQ-0001 のもの |
| `order by $id desc` | レコード番号（`$id`）の大きい順に並べる |
| `limit 1` | 先頭の1件だけを取る |

見つかったレコードは、`record.json` に `PUT` して更新します。どのレコードかは、レコード番号（`id`）で指定します。

```js
await kintone.api(kintone.api.url('/k/v1/record.json', true), 'PUT', {
  app: historyAppId,
  id: resp.records[0].$id.value,
  record: { 返却日: { value: today() } },
});
```

- 出典：[cybozu developer network「クエリの書き方」](https://cybozu.dev/ja/kintone/docs/overview/query/)、[「1件のレコードを更新する」](https://cybozu.dev/ja/kintone/docs/rest-api/records/update-record/)

### 講義④: アプリアクション・JavaScript・Webhook

| 比べる点 | アプリアクション | JavaScript（このページ） | Webhook ＋ Lambda |
|---|---|---|---|
| 動くきっかけ | 詳細画面のボタンを押したとき | 画面でアクションを押したとき | レコードやステータスが変わったとき（画面以外からの変更も含む） |
| できること | 値をコピーした新しいレコードの画面を開く（保存は人が行う） | 登録・検索・更新を自動で行う。失敗したらアクションを止める | 登録・検索・更新・ほかのサービスへの通知 |
| 学んだところ | [アプリアクション](../../basic/11-app-actions/index.md) | このページ | [Lambda・Webhook・Slack 通知](../../aws/04-lambda-webhook/index.md) |

:::caution[JavaScript は、画面で操作したときだけ動く]
このページの JavaScript は、ブラウザで「貸し出す」「返却する」を押したときにだけ動きます。[UI カスタマイズ](../04-ui/index.md)の一括返却ボタン（REST API でステータスを変える）や、REST API・AWS連携編のプログラムからステータスを変えたときは、イベントが起きないので、履歴は更新されません。どの方法で変えても必ず記録したいなら、Webhook で受けて Lambda で記録する方法を選びます。
:::

- 登録・更新は、**ボタンを押した人の権限**で行われます。「返却する」は借りる人（ペアの相手）が押すので、相手が貸出履歴アプリにレコードを追加・編集できる必要があります（アプリのアクセス権を初期の設定のままにしておけば、できます）。

### 早見表

| 書き方 | 意味 |
|---|---|
| `kintone.app.getRelatedRecordsTargetAppId('コード')` | 関連レコード一覧の参照先のアプリ ID を取り出す |
| `await kintone.api(kintone.api.url('/k/v1/record.json', true), 'POST', { app, record })` | 1件を登録する |
| `await kintone.api(kintone.api.url('/k/v1/records.json', true), 'GET', { app, query })` | 検索する（結果は `resp.records`） |
| `await kintone.api(kintone.api.url('/k/v1/record.json', true), 'PUT', { app, id, record })` | レコード番号を指定して、1件を更新する |
| `try { … } catch (error) { event.error = '…'; }` | 失敗したらアクションを止める |
| `フィールドコード = "値" order by $id desc limit 1` | 条件に合ううち、いちばん新しい1件を探すクエリ |

## 演習内容

### 準備

1. 個人スペースに `[出席番号]_貸出履歴` アプリを作り、次のフィールドを追加する。フィールドコードはフィールド名と同じにする。

    | フィールド名 | 型 |
    |---|---|
    | 管理番号 | 文字列（1行） |
    | 備品名 | 文字列（1行） |
    | 借りる人 | ユーザー選択 |
    | 貸出日 | 日付（初期値は空にする） |
    | 返却予定日 | 日付（初期値は空にする） |
    | 返却日 | 日付（初期値は空にする） |

2. 備品貸出管理アプリに、関連レコード一覧を追加する。

    | 設定項目 | 設定する値 |
    |---|---|
    | フィールド名・フィールドコード | 貸出履歴 |
    | 参照するアプリ | `[出席番号]_貸出履歴` |
    | 表示するレコードの条件 | 備品貸出管理の「管理番号」＝ 貸出履歴の「管理番号」 |
    | 表示するフィールド | 貸出日・借りる人・返却予定日・返却日 |
    | レコードのソート | 貸出日の降順（新しい順） |

### 課題

`customize.js` の `(() => { 'use strict'; … })();` の中に、次のコードを足して `TODO` を書く。[自動入力・入力チェック](../02-auto-input/index.md)で書いた `app.record.detail.process.proceed` とは別に登録してかまいません（同じアクションで両方が動きます）。

```js
  kintone.events.on('app.record.detail.process.proceed', async (event) => {
    const record = event.record;
    const action = event.action.value;
    const historyAppId = kintone.app.getRelatedRecordsTargetAppId('貸出履歴');

    try {
      // 課題1: 貸し出すときに、貸出履歴にレコードを登録する
      if (action === '貸し出す') {
        const body = {
          app: historyAppId,
          record: {
            管理番号: { value: record['管理番号'].value },
            // TODO: 備品名・借りる人・返却予定日を、備品のレコードの値から入れる
            //       借りる人は record['借りる人'].value をそのまま使える
            // TODO: 貸出日に today() を入れる
          },
        };
        // TODO: kintone.api で record.json に POST する（await で待つ）
      }

      // 課題2: 返却するときに、いちばん新しい貸出履歴に返却日を入れる
      if (action === '返却する') {
        // TODO: 管理番号が同じで、いちばん新しい1件を探すクエリを作り、records.json を GET する
        // TODO: 見つかったら（resp.records.length が 1 なら）、record.json に PUT して返却日に today() を入れる
      }
    } catch (error) {
      console.error(error);
      // TODO: event.error に「貸出履歴を記録できなかったので、操作を止めました」を入れる
    }
    return event;
  });
```

確かめること（ペアで行う）：

1. 相手に「申請する」を押してもらい、自分が「貸し出す」を押すと、貸出履歴アプリにレコードが1件増え、管理番号・備品名・借りる人・貸出日・返却予定日が入る。
2. 相手が「返却する」を押すと、そのレコードに返却日が入る。
3. 同じ備品で、もう一度、申請 → 貸出 → 返却をすると、備品の詳細画面の「貸出履歴」に2件が新しい順に並ぶ。
4. `getRelatedRecordsTargetAppId('貸出履歴')` のフィールドコードをわざと間違えてアップロードし、「貸し出す」を押すと、メッセージが出て貸し出しが止まる（確かめたら元に戻す）。

### 発展課題

1. [UI カスタマイズ](../04-ui/index.md)の一括返却ボタンでも、返却した備品の貸出履歴に返却日を入れる。複数のレコードをまとめて更新するには、`records.json`（複数形）に `PUT` し、`records: [{ id, record }, …]` の形で渡します。
2. 貸出履歴アプリに、計算フィールド「遅れた日数」（`IF(返却日 = "", "", (返却日 - 返却予定日) / 86400)`）を追加し、遅れて返した貸出を一覧で絞り込めるようにする。

### 成果物と完了条件

提出のタイミングと方法は、教員の指示に従ってください。

- **成果物の例**：
  - 貸出履歴アプリの一覧（返却日が入ったレコードと、まだ入っていないレコードがあるもの）のスクリーンショット
  - 備品の詳細画面の「貸出履歴」に、2件以上が並んでいるスクリーンショット
- **レポート**：教員から指示があれば、[提出物とレポートの書き方](../../report.md)の開発編（JavaScript カスタマイズ編・REST API・AWS連携編）の雛形をもとに書く

**完了条件**: 「貸し出す」で貸出履歴が登録され、「返却する」で返却日が入り、備品の詳細画面に貸出履歴が並ぶ状態。登録に失敗したときは、アクションが止まる。
