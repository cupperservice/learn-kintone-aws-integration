# 自動入力・入力チェック

:::info[前提]

- [カスタマイズ入門（イベント）](../04-events/index.md) を終えていること（`customize.js` とイベント）
- [プロセス管理](../../basic/05-process-management/index.md) を終えていること（「申請する」「貸し出す」のアクション）
- [ルックアップ・関連レコード](../../basic/06-lookup/index.md) を終えていること（「貸出者」フィールド）
- [アクセス権](../../basic/04-permissions/index.md) を終えていること（フィールドのアクセス権）

:::

## 学習目標

- kintone のイベント API を使って、プロセス管理のアクションの実行を検知できる
- アクションに合わせてフィールドに値を自動で入れられる
- 入力チェック（バリデーション）を実装し、条件を満たさないアクションを止められる

## 講義

### 講義①: アクションを実行したときのイベント

`app.record.detail.process.proceed` は、レコードの詳細画面で、プロセス管理のボタン（「申請する」「貸し出す」など）を押したときに動くイベントです。ステータスが変わる**前**に動くので、値を入れたり、アクションを止めたりできます。

まず、このイベントで受け取る `event` の中身を見てみます。

```js
kintone.events.on('app.record.detail.process.proceed', (event) => {
  console.log('押したボタン:', event.action.value);
  console.log('今のステータス:', event.status.value);
  console.log('次のステータス:', event.nextStatus.value);
  return event;
});
```

| `event` の中身 | 意味 |
|---|---|
| `event.action.value` | 押したボタン（アクション）の名前 |
| `event.status.value` | 押す前のステータス |
| `event.nextStatus.value` | 押したあとのステータス |
| `event.record` | そのレコード。値を書き換えられる |
| `event.error` | 文字列を入れると、アクションを止められる |

**やってみよう**：上のコードを、[カスタマイズ入門（イベント）](../04-events/index.md)で作った `customize.js` の `(() => { 'use strict'; … })();` の中に足してアップロードし、アプリを更新する。自分のアプリでレコードを開いて「登録する」「申請する」などを押し、コンソールに出る内容を確かめる。押したボタンの名前が、プロセス管理の設定のボタン名と1文字も違わず同じであることを見ておく（演習で、この名前を条件に使います）。

### 講義②: 値を入れる・アクションを止める

**値を入れる**：`event.record` のフィールドに値を入れて `return event;` すると、ステータスの変更と一緒に保存されます。値を書き換えるには、アクションを押した人に、そのレコード・フィールドの編集権限が必要です。

```js
event.record['貸出日'].value = '2026-10-13';
return event;
```

**止める**：`event.error` に文字列を入れて `return event;` すると、画面の上にそのメッセージが表示され、アクションは実行されません（ステータスは変わりません）。

```js
kintone.events.on('app.record.detail.process.proceed', (event) => {
  if (event.action.value === '貸し出す') {
    event.error = '今日は貸し出しを受け付けていません';
  }
  return event;
});
```

**日付の値と `today()`**：kintone の日付フィールドには、`'2026-10-13'` のような `'YYYY-MM-DD'` 形式の文字列で値を入れます。演習の雛形にある `today()` は、今日の日付をこの形にする関数です（配布済みなので、中身は読めれば十分です）。この形の文字列どうしは、`'2026-10-12' < '2026-10-13'` のように `<` で前後を比べられます。

### 講義③: ほかのイベントとの比較

イベントの種類によって、できることが違います。

| いつ動くか | イベント名の例 | 値を書き換えられるか | 止められるか |
|---|---|---|---|
| 画面を表示したとき | `app.record.create.show` | ○（追加・編集画面） | ×（エラーの表示はできる） |
| フィールドの値を変えたとき | `app.record.create.change.返却予定日` | ○ | ×（エラーの表示はできる） |
| 保存するとき | `app.record.create.submit` | ○ | ○（保存を止める） |
| アクションを実行したとき | `app.record.detail.process.proceed` | ○ | ○（アクションを止める） |

- このページではアクションを実行したときのイベントを使います。発展課題（貸出期間の自動計算）では、値を変えたときのイベントも使えます。
- 出典：cybozu developer network「[プロセス管理のアクション実行イベント](https://cybozu.dev/ja/kintone/docs/js-api/events/detail/detail-process-proceed-event/)」「[レコード追加画面のイベント](https://cybozu.dev/ja/kintone/docs/js-api/events/create/)」

### 早見表

| 書き方 | 意味 |
|---|---|
| `kintone.events.on('app.record.detail.process.proceed', (event) => { … });` | アクションを実行したときに動く関数を登録する |
| `event.action.value` | 押したボタンの名前 |
| `event.record['フィールドコード'].value = 値;` | フィールドに値を入れる |
| `event.error = 'メッセージ';` | メッセージを出して、アクションを止める |
| `return event;` | 書き換えた内容やエラーを、kintone に渡す（忘れると反映されない） |

## 演習内容

基本機能編の[プロセス管理](../../basic/05-process-management/index.md)では、「貸出者（借りる人）が空のまま申請された場合は、管理者役が却下する」という運用で補いました。ノーコードの設定では防げなかったこの問題を、JavaScript で防ぎます。あわせて、「貸し出す」を押した日を自動で記録します。

### 課題

#### 追加するフィールド

| フィールド名 | 型 | 設定 |
|---|---|---|
| 貸出日 | 日付 | 「貸し出す」を押したときに JavaScript で自動入力する |

「返却予定日」は[ビュー・グラフ](../../basic/02-views-and-graphs/index.md)で、「貸出者」は[ルックアップ・関連レコード](../../basic/06-lookup/index.md)で追加済みのものを使います。

「貸出日」にも、[アクセス権](../../basic/04-permissions/index.md)と同じフィールドのアクセス権（管理者役は閲覧・編集、Everyone は閲覧だけ）を設定します。「貸し出す」を押すのは管理者役なので、JavaScript で値を入れても問題ありません。

#### やること

1. 「貸し出す」を押したら、「貸出日」に今日の日付を自動で入れる。
2. 次のときはエラーメッセージを表示して、アクションを止める。
    - 「申請する」を押したのに、「貸出者」が空のとき
    - 「貸し出す」を押したのに、「返却予定日」が空か、今日より前の日付のとき

```js
(() => {
  'use strict';

  // 今日の日付を 'YYYY-MM-DD' の形で返す（配布済み）
  const today = () => {
    const d = new Date();
    const mm = String(d.getMonth() + 1).padStart(2, '0');
    const dd = String(d.getDate()).padStart(2, '0');
    return `${d.getFullYear()}-${mm}-${dd}`;
  };

  // プロセス管理のアクションを実行したときに動く
  kintone.events.on('app.record.detail.process.proceed', (event) => {
    const record = event.record;
    const action = event.action.value; // 押したボタンの名前（例: '申請する'、'貸し出す'）

    // 課題2-1: 申請するときに、貸出者が入っているかをチェックする
    // TODO: action が '申請する' で、record['貸出者'].value が空なら、
    //       event.error に「貸出者を選んでから申請してください」を入れる
    //       （event.error に文字列を入れると、メッセージが表示されてアクションが止まる）

    // 課題2-2: 貸し出すときに、返却予定日をチェックする
    // TODO: action が '貸し出す' で、record['返却予定日'].value が空か today() より前なら、
    //       event.error にメッセージを入れる
    //       ヒント: 'YYYY-MM-DD' 形式の文字列は、そのまま < で前後を比べられる

    // 課題1: 貸し出すときに、貸出日に今日の日付を入れる
    // TODO: action が '貸し出す' なら、record['貸出日'].value に today() を入れる

    return event;
  });
})();
```

### 発展課題

「貸出期間」（数値、単位「日」）フィールドを追加し、「貸出日」と「返却予定日」から日数を自動計算する。日付の差（ミリ秒）は `new Date(end) - new Date(start)` で、1日は `24 * 60 * 60 * 1000` ミリ秒です。

#### 比べてみよう：計算フィールドで作る場合

「貸出期間」は、[計算フィールド](../../basic/10-calculated-fields/index.md)で使った計算フィールドでも作れます。kintone の計算式では日付を秒の単位で扱うので、1日（86400秒）で割ると日数になります。

```
IF(貸出日 = "", "", (返却予定日 - 貸出日) / 86400)
```

どちらでも作れるときは、コードを書かずに済む計算フィールドを選ぶのが基本です。一方、たとえば「返却予定日まであと何日か」は今日の日付が必要なので、計算フィールドでは作れず、JavaScript が必要です（[計算フィールドと JavaScript の比較](../../basic/10-calculated-fields/index.md#計算フィールドと-javascript-の比較)）。余裕があれば、計算フィールド版の「貸出期間（計算）」も追加し、JavaScript 版と同じ日数になるか、いつ値が入るかを比べてみましょう。

### 成果物と完了条件

提出のタイミングと方法は、教員の指示に従ってください。

- **成果物の例**：「貸し出す」を押して「貸出日」が自動で入ったレコードと、入力チェックのエラーメッセージ（貸出者が空での申請、または返却予定日が空・過去での貸し出し）が表示された画面のスクリーンショット
- **レポート**：教員から指示があれば、[提出物とレポートの書き方](../../report.md)の開発編（JavaScript カスタマイズ編・REST API・AWS連携編）の雛形をもとに書く

**完了条件**: 「貸し出す」で貸出日が自動で入り、2つの入力チェックがどちらも正しくアクションを止める状態。
