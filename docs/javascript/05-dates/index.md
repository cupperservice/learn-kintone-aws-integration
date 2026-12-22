# 今日の日付を使う表示

:::info[前提]

- [UI カスタマイズ](../04-ui/index.md) を終えていること（`setRecordListStyle` で一覧に色を付ける）
- [自動入力・入力チェック](../02-auto-input/index.md) を終えていること（`today()` と、`'YYYY-MM-DD'` 形式の日付）

:::

## いまのアプリの困りごと

- **返却が遅れているのか、一覧を見ても分からない**：「貸出中の備品一覧」には返却予定日が並んでいますが、今日と見比べないと、どれが遅れているのか分かりません。
- **点検の時期が分からない**：購入から1年たった備品は点検したいのですが、購入日を見て、自分で計算しなければなりません。

[計算フィールド](../../basic/13-calculated-fields/index.md)では、今日の日付を使えないので、どちらも作れませんでした。[通知・リマインダー](../../basic/07-reminders/index.md)は、決まった日に通知を送るだけで、画面には何も出ません。このページでは、JavaScript で今日の日付と比べて、画面に表示します。

## 学習目標

- 日付の文字列から、2つの日付の間の日数を計算できる
- 詳細画面のスペースに、計算した結果を表示できる
- 今日の日付に応じて、一覧の色を変えられる
- 計算フィールド・リマインダー・JavaScript を、目的に応じて使い分けられる

## 講義

### 講義①: 日数を計算する

#### 1. `new Date('2026-10-13')` の落とし穴

kintone の日付フィールドの値は、`'2026-10-13'` のような文字列です。これを `new Date('2026-10-13')` で日付にすると、日本時間の0時ではなく、**世界標準時（UTC）の0時**、つまり日本時間の朝9時として扱われます。今日の日付（`new Date()` は今の時刻）と引き算すると、時刻の差の分だけ日数がずれることがあります。

そこで、このページでは次の関数を使います（配布済み。中身は読めれば十分です）。

```js
// 'YYYY-MM-DD' を、日本時間のその日の0時の日付にする
const toLocalDate = (text) => {
  const [y, m, d] = text.split('-').map(Number);
  return new Date(y, m - 1, d);  // 月は 0 から数えるので 1 を引く
};

// from から to まで何日あるか（to が後なら正、前なら負、同じ日なら 0）
const daysBetween = (from, to) => {
  const ONE_DAY = 24 * 60 * 60 * 1000;  // 1日のミリ秒
  return Math.round((toLocalDate(to) - toLocalDate(from)) / ONE_DAY);
};

// 今日の日付を 'YYYY-MM-DD' の形で返す（自動入力・入力チェックと同じ）
const today = () => {
  const d = new Date();
  const mm = String(d.getMonth() + 1).padStart(2, '0');
  const dd = String(d.getDate()).padStart(2, '0');
  return `${d.getFullYear()}-${mm}-${dd}`;
};
```

| 書き方 | 結果 |
|---|---|
| `daysBetween('2026-10-13', '2026-10-16')` | `3`（3日後） |
| `daysBetween('2026-10-13', '2026-10-10')` | `-3`（3日前） |
| `daysBetween(today(), record['返却予定日'].value)` | 返却予定日まであと何日か（過ぎていれば負） |

**やってみよう**：3つの関数をコンソールに貼り付けてから、上の表の1行目と2行目を実行し、同じ結果になることを確かめる。`daysBetween('2026-10-31', '2026-11-01')` のように月をまたいでも、正しく `1` になることも確かめる。

#### 2. 詳細画面のスペースに表示する

フォームに［スペース］フィールドを置き、**要素 ID** を付けておくと、`kintone.app.record.getSpaceElement('要素ID')` でその場所を取り出せます。

```js
kintone.events.on('app.record.detail.show', (event) => {
  const space = kintone.app.record.getSpaceElement('days_info');
  space.textContent = 'ここに表示されます';
  return event;
});
```

- 使えるのは、詳細・追加・編集画面（と印刷画面）です。要素 ID が見つからないときは `null` が返ります。`null` の `textContent` を変えようとするとエラーになるので、動かないときは要素 ID を確かめます。
- 出典：[cybozu developer network「スペースフィールドの要素を取得する」](https://cybozu.dev/ja/kintone/docs/js-api/record/get-space-element/)

### 講義②: 一覧の文字の色を変える

[UI カスタマイズ](../04-ui/index.md)の `setRecordListStyle` では、背景の色（`background`）を変えました。文字の色や太さは、`content` で変えられます。

```js
style: [{
  columnType: 'FIELD',
  column: '返却予定日',
  content: { color: '#c62828', fontWeight: 'BOLD' },  // 赤い太字
  background: { backgroundColor: '#ffebee' },        // うすい赤の背景
}],
```

- 出典：[cybozu developer network「レコードの一覧（表形式）のスタイルの設定」](https://cybozu.dev/ja/kintone/docs/js-api/app/set-record-list-style/)

### 講義③: 計算フィールド・リマインダー・JavaScript の使い分け

| やりたいこと | 向いているもの | 理由 |
|---|---|---|
| 貸出期間（貸出日から返却予定日まで）を出す | 計算フィールド | レコードの中の値だけで決まる（[自動入力・入力チェック](../02-auto-input/index.md)の発展課題） |
| 返却予定日の3日前に、借りる人に知らせる | リマインダー | 決まった日に通知を送る（[通知・リマインダー](../../basic/07-reminders/index.md)） |
| 返却まであと何日か・遅れているかを画面に出す | JavaScript | 今日の日付が必要で、画面に出したい |
| 遅れている備品を毎朝 Slack に知らせる | 定期実行（AWS） | 画面を開いていなくても動かしたい（[定期実行](../../aws/05-scheduled/index.md)） |

JavaScript の表示は、**画面を開いたときに計算する**だけで、値は保存されません。そのため、「返却まであと何日か」で一覧を絞り込んだり、並べ替えたりはできません。

### 早見表

| 書き方 | 意味 |
|---|---|
| `toLocalDate('YYYY-MM-DD')` | 日付の文字列を、日本時間のその日の0時の日付にする（配布済み） |
| `daysBetween(from, to)` | from から to まで何日あるか（配布済み） |
| `kintone.app.record.getSpaceElement('要素ID')` | スペースフィールドの場所を取り出す |
| `content: { color: '#c62828', fontWeight: 'BOLD' }` | `setRecordListStyle` で、文字の色と太さを変える |

## 演習内容

### 追加するフィールド

| フィールド名 | 型 | 設定 |
|---|---|---|
| （名前なし） | スペース | 要素 ID を `days_info` にする。「返却予定日」の近くに置く |

### 準備

課題3で遅れている備品を確かめるため、貸出中のレコードを1件選び、編集画面で「返却予定日」を昨日より前の日付に変えて保存しておく（管理者役の自分なら編集できます）。

### 課題

`customize.js` の `(() => { 'use strict'; … })();` の中に、講義①の `toLocalDate`・`daysBetween` と次のコードを足して `TODO` を書く。`today` は[自動入力・入力チェック](../02-auto-input/index.md)で足したものをそのまま使います（同じ名前の `const` を2回書くと、エラーになって全体が動かなくなります）。

```js
  // 課題1・2: 詳細画面に、返却までの日数と、点検の時期を表示する
  kintone.events.on('app.record.detail.show', (event) => {
    const record = event.record;
    const space = kintone.app.record.getSpaceElement('days_info');
    const messages = [];

    // 課題1: ステータスが '貸出中' で、返却予定日が入っているとき
    // TODO: daysBetween(today(), 返却予定日) で日数を求め、
    //       0 以上なら「返却まであと N 日」、負なら「N 日遅れています」（N は正の数にする）を messages に push する
    //       ヒント: 負の数を正にするには Math.abs(数)

    // 課題2: 購入日が入っているとき
    // TODO: daysBetween(購入日, today()) が 365 以上なら、
    //       「購入から1年以上たっています：点検してください」を messages に push する

    space.textContent = messages.join(' ／ ');
    return event;
  });

  // 課題3: 一覧で、返却予定日を過ぎた貸出中の備品の「返却予定日」を赤くする
  kintone.events.on('app.record.index.show', async (event) => {
    if (event.viewType !== 'list') {
      return event;  // 表形式の一覧のときだけ動かす
    }
    // TODO: event.records から、ステータスが '貸出中' で、返却予定日が今日より前のものを filter で取り出し、
    //       map で講義②の style の形（column は '返却予定日'）に変える
    //       ヒント: 'YYYY-MM-DD' の文字列は < で比べられる（自動入力・入力チェックと同じ）
    const body = [];
    await kintone.app.setRecordListStyle({ body });
    return event;
  });
```

[UI カスタマイズ](../04-ui/index.md)の `app.record.index.show` がすでにある場合も、イベントは何個登録してもかまいません。ただし、`setRecordListStyle` は後から呼んだほうの色で上書きされることがあるので、色を付ける列が重ならないようにします（UI カスタマイズでは「状態」、このページでは「返却予定日」）。

確かめること：

1. 準備で返却予定日を過去にしたレコードの詳細画面に「N 日遅れています」、ほかの貸出中のレコードに「返却まであと N 日」が出る。貸出中でないレコードには出ない。
2. 購入日が1年以上前のレコードに、点検の表示が出る。購入日を今日にした新しいレコードを作ると、点検の表示が出ない。
3. 「貸出中の備品一覧」で、遅れている備品の返却予定日だけが赤くなる。

### 発展課題

1. ランクが「S」か「A」の備品は、点検の間隔を半年（182日）にする。ランクの値は `record['ランク'].value` で取り出せます。
2. 課題1の表示を、遅れているときは赤、あと3日以内なら黄色、のように色分けする（`space.style.color` で文字の色を変えられます）。

### 成果物と完了条件

提出のタイミングと方法は、教員の指示に従ってください。

- **成果物の例**：
  - 「N 日遅れています」と点検の表示が出ている詳細画面のスクリーンショット
  - 遅れている備品の返却予定日が赤くなっている「貸出中の備品一覧」のスクリーンショット
- **レポート**：教員から指示があれば、[提出物とレポートの書き方](../../report.md)の開発編（JavaScript カスタマイズ編・REST API・AWS連携編）の雛形をもとに書く

**完了条件**: 詳細画面に返却までの日数（または遅れている日数）と点検の表示が正しく出て、一覧で遅れている備品の返却予定日が赤くなる状態。
