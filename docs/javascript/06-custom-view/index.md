# カスタマイズビューと外部ライブラリ

:::info[前提]

- [今日の日付を使う表示](../05-dates/index.md) を終えていること（`daysBetween`・`today()`）
- [UI カスタマイズ](../04-ui/index.md) を終えていること（`document.createElement` で画面の部品を作る）
- [計算フィールド](../../basic/13-calculated-fields/index.md)・[データの作り直し](../../basic/14-data-rebuild/index.md) を終えていること（「ランク」がすべての備品に入っている）

:::

## いまのアプリの困りごと

- **一覧が表のままで、備品の様子をつかみにくい**：部室で備品を探すとき、表形式の一覧では、どれが大切な備品なのか（ランク）や、壊れていないか（状態）がひと目で分かりません。
- **返却の遅れ具合をまとめて見たい**：[今日の日付を使う表示](../05-dates/index.md)で、1件ずつの「あと何日」は出せるようになりました。貸出中の備品をまとめて見て、どれが遅れそうかを比べたいのですが、今日の日付を使うので、kintone の標準のグラフでは作れません。

このページでは、一覧を自分で作った HTML で表示する**カスタマイズビュー**と、ほかの人が作ったプログラム（**外部ライブラリ**）を使ったグラフで、この2つを解決します。

## 学習目標

- 一覧の表示形式「カスタマイズ」で、レコードを自分で作った画面に並べられる
- レコードの値を、HTML として解釈させずに画面に入れられる
- 外部ライブラリ（Chart.js）を kintone に読み込み、グラフを描ける
- 標準の機能・プラグイン・自分で書く JavaScript を、目的に応じて使い分けられる

## 講義

### 講義①: カスタマイズビュー

[ビュー・グラフ](../../basic/06-views-and-graphs/index.md)で、一覧の表示形式には「表形式」「カレンダー形式」のほかに「**カスタマイズ**」があることを紹介しました。カスタマイズを選ぶと、一覧の場所に、自分で書いた HTML が表示されます。そこに JavaScript でレコードを並べれば、自由な形の一覧が作れます。

**設定のしかた**

1. アプリの設定 →「一覧」→ 一覧を追加し、表示形式を「カスタマイズ」にする。
2. HTML の欄に、レコードを並べる場所を書く（例：`<div id="equipment-cards"></div>`）。
3. 「ページネーションを表示する」にチェックを入れる。チェックしないと、JavaScript に渡されるレコード（`event.records`）が空になります。

**JavaScript の側**

```js
kintone.events.on('app.record.index.show', (event) => {
  if (event.viewType !== 'custom') {
    return event;  // カスタマイズの一覧のときだけ動かす
  }
  const area = document.getElementById('equipment-cards');
  if (!area) {
    return event;  // ほかのカスタマイズの一覧には、この場所がない
  }
  area.textContent = `${event.records.length} 件の備品があります`;
  return event;
});
```

- `event.viewType` は、表形式なら `'list'`、カレンダー形式なら `'calendar'`、カスタマイズなら `'custom'` です。
- ページネーションを表示する設定のとき、`event.records` には、今のページに表示するレコードが入ります。
- 出典：[cybozu developer network「レコード一覧画面を表示した後のイベント」](https://cybozu.dev/ja/kintone/docs/js-api/events/idx/index-show-event/)

#### レコードの値は `textContent` で入れる

画面に文字を入れる方法には、`textContent` と `innerHTML` があります。`innerHTML` は、入れた文字を HTML として読みます。備品名に `<img src=x onerror=…>` のような文字が入っていると、それがプログラムとして動いてしまいます（クロスサイトスクリプティング）。**レコードの値は、必ず `textContent` で入れます。** 部品の形は `document.createElement` で作ります。

### 講義②: 外部ライブラリを読み込む

グラフを描く、日付を扱う、のようによくある処理は、ほかの人が作って公開しているプログラム（**ライブラリ**）を使うと、少ないコードで書けます。kintone では、サイボウズが **Cybozu CDN** でよく使われるライブラリを配信しています。このページでは、グラフを描く **Chart.js** を使います。

**読み込み方**

1. [Cybozu CDN](https://cybozu.dev/ja/kintone/sdk/library/cybozu-cdn/) のページで、Chart.js の URL を確かめる（例：`https://js.cybozu.com/chartjs/v4.4.8/chart.umd.js`。版の番号は、ページに載っているものに合わせます）。
2. アプリの設定 →「JavaScript / CSS でカスタマイズ」→「PC 用の JavaScript ファイル」で［URL を追加］を押し、1の URL を入れる。
3. **Chart.js の URL を、`customize.js` より上に置く**。ファイルは上から順に読み込まれるので、`customize.js` が先だと、まだ Chart.js がなくてエラーになります。
4. 保存して、アプリを更新する。

**グラフの描き方**

```js
const canvas = document.getElementById('days-chart');  // HTML に置いた <canvas>
new Chart(canvas, {
  type: 'bar',                            // 棒グラフ
  data: {
    labels: ['テント', 'ホルン'],          // 棒の名前
    datasets: [{
      label: '返却までの日数',
      data: [3, -2],                       // 棒の長さ
      backgroundColor: ['#90caf9', '#ef9a9a'],
    }],
  },
  options: { indexAxis: 'y' },             // 横向きの棒にする
});
```

- ページを切り替えるたびに `app.record.index.show` が動くので、前に描いたグラフがあれば、`Chart.getChart(canvas)?.destroy();` で消してから描きます（[UI カスタマイズ](../04-ui/index.md)の「古いボタンを消してから作る」と同じ考え方）。
- Chart.js の使い方は、[Chart.js の公式ドキュメント](https://www.chartjs.org/docs/latest/)で調べられます。

### 講義③: 標準の機能・プラグイン・自分で書く

| やりたいこと | 使うもの | 理由 |
|---|---|---|
| カテゴリ別の件数・購入金額の合計 | kintone の標準のグラフ | 保存されている値の集計なので、設定だけで作れる（[ビュー・グラフ](../../basic/06-views-and-graphs/index.md)） |
| 条件に合う行に色を付ける | プラグイン、または JavaScript | 設定でできるならプラグインが早い（[UI カスタマイズ](../04-ui/index.md)） |
| 返却までの日数のグラフ | JavaScript ＋ 外部ライブラリ | 今日の日付が必要で、標準のグラフでは作れない |
| カード形式の一覧 | カスタマイズビュー | 表やカレンダーの形では表せない |

自分で書くものほど、作る手間と、kintone や外部ライブラリが更新されたときに直す手間がかかります。標準の機能で足りるなら標準の機能を使い、足りないところだけを自分で書きます。

### 早見表

| 書き方 | 意味 |
|---|---|
| `event.viewType === 'custom'` | カスタマイズの一覧かどうか |
| `event.records` | 今のページに表示するレコード（ページネーションを表示する設定のとき） |
| `要素.textContent = 値` | 値を、HTML として解釈させずに入れる |
| `new Chart(canvas, { type, data, options })` | Chart.js でグラフを描く |
| `Chart.getChart(canvas)?.destroy()` | その場所に描いたグラフがあれば消す |

## 演習内容

### 準備

1. 講義②のとおりに、Chart.js の URL を `customize.js` より上に追加する。
2. 一覧「備品カード」を追加する。表示形式は「カスタマイズ」、「ページネーションを表示する」にチェックを入れ、1ページの表示件数はいちばん大きい値にする。HTML の欄には次を貼り付ける。

```html
<div style="max-width: 800px; height: 300px;"><canvas id="days-chart"></canvas></div>
<div id="equipment-cards" style="display: flex; flex-wrap: wrap; gap: 8px;"></div>
```

### 課題

`customize.js` の `(() => { 'use strict'; … })();` の中に、次のコードを足して `TODO` を書く（`daysBetween`・`today()` は[今日の日付を使う表示](../05-dates/index.md)で足したものを使う）。

```js
  // ランクごとのカードの枠の色
  const RANK_COLORS = { S: '#c62828', A: '#ef6c00', B: '#1565c0', C: '#757575' };

  // 1件のレコードから、カード（画面の部品）を作る
  const createCard = (record) => {
    const card = document.createElement('div');
    card.style.border = `3px solid ${RANK_COLORS[record['ランク'].value] || '#cccccc'}`;
    card.style.padding = '8px';
    card.style.width = '180px';

    const name = document.createElement('div');
    name.style.fontWeight = 'bold';
    name.textContent = record['備品名'].value;  // 値は textContent で入れる
    card.appendChild(name);

    // TODO: 管理番号・ランク・状態を、それぞれ div を作って textContent で入れ、card に足す
    //       （例: 「EQ-0001」「ランク B」「状態：要修理」）

    return card;
  };

  kintone.events.on('app.record.index.show', (event) => {
    if (event.viewType !== 'custom') {
      return event;
    }
    const area = document.getElementById('equipment-cards');
    const canvas = document.getElementById('days-chart');
    if (!area || !canvas) {
      return event;
    }

    // 課題1: カードを並べる
    area.textContent = '';  // 前のページのカードを消す
    // TODO: event.records の1件ずつに createCard を使い、area に足す（forEach と appendChild）

    // 課題2: 貸出中の備品の、返却までの日数のグラフ
    // TODO: event.records から、ステータスが '貸出中' で返却予定日が入っているものを filter で取り出す
    const onLoan = [];
    const labels = onLoan.map((record) => `${record['備品名'].value}（${record['管理番号'].value}）`);
    // TODO: onLoan を map で、daysBetween(today(), 返却予定日) の配列にする
    const days = [];
    // TODO: days を map で、0 より小さい（遅れている）なら '#ef9a9a'、そうでなければ '#90caf9' の配列にする
    const colors = [];

    Chart.getChart(canvas)?.destroy();
    new Chart(canvas, {
      type: 'bar',
      data: { labels, datasets: [{ label: '返却までの日数（負は遅れ）', data: days, backgroundColor: colors }] },
      options: { indexAxis: 'y', maintainAspectRatio: false },
    });
    return event;
  });
```

確かめること：

1. 一覧「備品カード」で、備品がカードで並び、ランクごとに枠の色が違う。
2. 貸出中の備品だけが、グラフに棒で出る。[今日の日付を使う表示](../05-dates/index.md)の準備で返却予定日を過去にした備品は、赤い棒で左に伸びる。
3. 表形式の一覧（「貸出中の備品一覧」など）に切り替えると、カードもグラフも出ず、これまでどおりに表示される。

### 発展課題

1. カードをクリックすると、そのレコードの詳細画面が開くようにする。詳細画面の URL は、`` `${location.pathname}show#record=${record.$id.value}` `` で作れます（`card.onclick` で `location.href` に入れる）。
2. カードを、ランクの高い順（S → A → B → C）に並べ替えてから表示する。配列を並べ替えるには、`sort` を使います。

### 成果物と完了条件

提出のタイミングと方法は、教員の指示に従ってください。

- **成果物の例**：カードが並び、上に返却までの日数のグラフが出ている一覧「備品カード」のスクリーンショット
- **レポート**：教員から指示があれば、[提出物とレポートの書き方](../../report.md)の開発編（JavaScript カスタマイズ編・REST API・AWS連携編）の雛形をもとに書く

**完了条件**: 一覧「備品カード」で、ランクごとに色分けしたカードと、貸出中の備品の返却までの日数のグラフが表示され、表形式の一覧はこれまでどおりに表示される状態。
