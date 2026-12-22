# UI カスタマイズ

:::info[前提]

- [カスタマイズ入門（イベント）](../01-events/index.md) を終えていること（`customize.js` とイベント）
- [データの作り直し](../../basic/14-data-rebuild/index.md) を終えていること（自分が「借りる人」になっている貸出中の備品がある）

:::

## 学習目標

- 一覧画面にカスタムボタンを追加できる
- レコードの値に応じて表示（条件付き書式）を変更できる
- 既存のプラグインで同じことが実現できる場合があることを知り、「自分で書くか、既存のものを使うか」を判断する視点を持つ

## 講義

### 講義①: 一覧画面にボタンを置く

#### 1. ボタンを作って置く

画面にボタンを置くには、次の4つを順に行います。

1. `document.createElement('button')` で、ボタン（画面の部品）を作る。
2. `textContent` で、ボタンに表示する文字を入れる。
3. `onclick` に、押したときに実行する関数を入れる。
4. `kintone.app.getHeaderMenuSpaceElement().appendChild(button)` で、一覧の上の空き場所に置く。

一覧の上の空き場所は、`kintone.app.getHeaderMenuSpaceElement()` で取り出せます。一覧画面でコンソールを開き、`kintone.app.getHeaderMenuSpaceElement().textContent = 'テスト';` を実行すると、どこに文字が出るかを確かめられます（再読み込みすると消えます）。

#### 2. 古いボタンを消してから作る

`app.record.index.show` は、一覧のページを切り替えるたびに動きます。そのまま作ると、切り替えるたびにボタンが1つずつ増えてしまいます。そこで、ボタンに `id`（名札）を付けておき、同じ `id` のボタンがあれば消してから作ります。

```js
kintone.events.on('app.record.index.show', (event) => {
  // 前に作ったボタンが残っていれば消す
  const old = document.getElementById('hello-button');
  if (old) {
    old.remove();
  }
  const button = document.createElement('button');
  button.id = 'hello-button';
  button.textContent = '件数を表示';
  button.onclick = () => {
    kintone.showNotification('INFO', `この一覧には ${event.records.length} 件あります`);
  };
  kintone.app.getHeaderMenuSpaceElement().appendChild(button);
  return event;
});
```

**やってみよう**：上のコードを `customize.js` の `(() => { 'use strict'; … })();` の中に足してアップロードし、ボタンを押してみる。画面の上に青いお知らせが出ることと、一覧のページを切り替えてもボタンが1つのままであることを確かめる。

#### 3. kintone の画面でお知らせを出す（`kintone.showNotification`）

2のボタンでは、件数を `kintone.showNotification` で知らせています。ブラウザの `alert` は［OK］を押すまで画面の操作が止まりますが、`kintone.showNotification` は kintone の画面の上にお知らせを出すだけで、作業を止めません。見た目も kintone の画面になじみます。

```js
kintone.showNotification('種類', 'メッセージ');
```

1つ目の引数でお知らせの種類（色）を、2つ目の引数で表示する文字を指定します。

| 種類 | 色 | 使う場面の例 |
|---|---|---|
| `'SUCCESS'` | 緑 | 処理が終わったことを知らせる（例：「3件を返却しました」） |
| `'ERROR'` | 赤 | うまくいかなかったこと・対象がないことを知らせる（演習1の0件のとき） |
| `'INFO'` | 青 | ただのお知らせ（2の件数の表示） |

- お知らせは**自動では消えません**。同時に出せるのは1つだけで、もう一度呼ぶと、前のお知らせと入れ替わります。
- モバイル版の画面では `kintone.mobile.showNotification` を使います（`kintone.app` と `kintone.mobile.app` の違いと同じです）。
- 「OK」か「キャンセル」かを選ばせてから実行したいときは、お知らせではなく、演習1で使う `kintone.showConfirmDialog`（確認のダイアログ）を使います。
- 詳しくは、cybozu developer network の「[通知を表示する](https://cybozu.dev/ja/kintone/docs/js-api/kintone/show-notification/)」で調べられます。

#### 4. ボタンから kintone を操作する（REST API）

ボタンを押したときに kintone のデータを変えるには、`kintone.api` を使って kintone に頼みます。

```js
button.onclick = async () => {
  const body = {
    app: kintone.app.getId(),
    records: [{ id: 1, action: '返却する' }],  // レコード番号（自分のアプリにある番号に変える）に、このアクションを実行する
  };
  await kintone.api(kintone.api.url('/k/v1/records/status.json', true), 'PUT', body);
  location.reload();  // 画面を読み込み直して、結果を表示する
};
```

- `kintone.api(URL, メソッド, 本文)` は、結果が届くまでに時間がかかるので、`await` で待ちます。`await` を使うために、関数に `async` を付けます。
- 何を変えるかによって、URL が分かれています。
  - フィールドの値を変える：`/k/v1/records.json`
  - ステータスを進める（アクションを実行する）：`/k/v1/records/status.json`。本文にアクション名を書く。
- 演習1の一括返却ボタンは、ステータスを進める方を使います。REST API そのものは、[REST API](../../aws/01-rest-api/index.md)で詳しく学びます。

### 講義②: 条件付き書式

レコードの値に応じて、一覧のセルの色を変えます。kintone には、一覧のセルの見た目を変えるための `kintone.app.setRecordListStyle()` が用意されています。

```js
kintone.events.on('app.record.index.show', async (event) => {
  // 「状態」が「紛失」のレコードだけを取り出し、色の指定の形に変える
  const body = event.records
    .filter((record) => record['状態'].value === '紛失')
    .map((record) => ({
      recordId: record.$id.value,  // どのレコードか
      style: [{
        columnType: 'FIELD',
        column: '状態',  // どの列か（フィールドコード）
        background: { backgroundColor: '#dddddd' },  // 灰色にする
      }],
    }));
  await kintone.app.setRecordListStyle({ body });
  return event;
});
```

- `kintone.app.setRecordListStyle({ body })` は、`body` の配列に書いた「どのレコードの（`recordId`）、どの列を（`column`）、何色にするか」のとおりに、一覧のセルの色を変えます。
- 画面の何行目かではなく、レコード番号で指定するので、色を付ける行がずれません。
- `filter` と `map` の組み合わせは、演習1の一括返却と同じ考え方です。`filter` で条件に合うレコードだけを残し、`map` で kintone に渡す形に変えます。
- 結果を待つ API なので、講義①の4と同じく `await` で待ち、関数に `async` を付けます。
- 色は `#` に続けて6桁で書きます（例：`#ffcccc`）。

:::caution
`kintone.app.getFieldElements()` でセル（画面の部品）を取り出し、`style.backgroundColor` を直接書き換える方法も、インターネット上でよく紹介されています。しかし、この方法は kintone のアップデートで動かなくなったり、色を付ける行がずれたりすることがあり、公式に非推奨とされています（出典：[cybozu developer network「アンチパターンから学ぶ 条件書式の実装（一覧画面）」](https://cybozu.dev/ja/kintone/tips/development/anti-pattern/implement-record-list-conditional-format/)）。調べて出てきたコードを使うときは、kintone が用意している API で同じことができないか確かめましょう。
:::

**やってみよう**：上のコードを `customize.js` に足してアップロードし、「状態」が「紛失」のセルが灰色になることを確かめる。

### 早見表

| 書き方 | 意味 |
|---|---|
| `document.createElement('button')` | ボタンを作る |
| `要素.textContent = '文字'` | 表示する文字を入れる |
| `要素.onclick = () => { … }` | 押したときに実行する関数を入れる |
| `kintone.app.getHeaderMenuSpaceElement().appendChild(要素)` | 一覧の上の空き場所に置く |
| `document.getElementById('id')`、`要素.remove()` | `id` で要素を探す、要素を消す |
| `await kintone.api(kintone.api.url('/k/v1/…', true), 'PUT', 本文)` | kintone にデータの変更を頼む |
| `await kintone.app.setRecordListStyle({ body })` | 一覧の、指定したレコードの列の色を変える |
| `await kintone.showConfirmDialog({ title, body, showCancelButton: true })` | 確認のダイアログを出す。「OK」が押されると `'OK'` が返る |
| `kintone.showNotification('SUCCESS' / 'ERROR' / 'INFO', 'メッセージ')` | 画面の上にお知らせ（成功・エラー・情報）を出す。自動では消えない |

## 演習内容

1. 一覧画面に「一括返却」ボタンを追加する。押すと、一覧に表示されているレコードのうち、ステータスが「貸出中」で、「借りる人」が自分（ログインしているユーザー）のものに、プロセス管理のアクション「返却する」をまとめて実行し、貸出可能に戻す。「返却する」は、作業者である借りる人だけが実行できるので、自分が借りている備品だけを対象にします。
    - 何件もまとめて変える操作は、押し間違えると元に戻すのが大変です。実行する前に `kintone.showConfirmDialog` で「N 件を返却します。よろしいですか？」と確かめ、「OK」が押されたときだけ実行します。
    - 対象が0件のときは、`kintone.showNotification('ERROR', …)` で知らせます。ブラウザの `alert` より kintone の画面になじみ、作業を止めずに知らせられます。
2. 「状態」が「要修理」のレコードを、一覧上で赤背景にする（講義②の `setRecordListStyle` を使う）。
3. 条件付き書式のプラグインを自分のアプリに追加し、「状態」が「紛失」のレコードに色を付ける（手順は下の「演習3: プラグインで同じことをする」）。

※ 一覧に「状態」の列が表示されている必要があります。

```js
(() => {
  'use strict';

  kintone.events.on('app.record.index.show', async (event) => {
    // --- 課題1: 一括返却ボタン ---
    // ページを切り替えるたびにこのイベントが動くので、古いボタンがあれば消してから作り直す
    const oldButton = document.getElementById('bulk-return-button');
    if (oldButton) {
      oldButton.remove();
    }
    const button = document.createElement('button');
    button.id = 'bulk-return-button';
    button.textContent = '一括返却';
    button.onclick = async () => {
      const me = kintone.getLoginUser().code;  // ログインしているユーザーのログイン名
      // TODO: event.records の中から、ステータス（record['ステータス'].value）が '貸出中' で、
      //       借りる人（record['借りる人'].value[0]?.code）が自分（me）のものだけを取り出す
      const targets = [];

      if (targets.length === 0) {
        kintone.showNotification('ERROR', '自分が借りている貸出中の備品はありません');
        return;
      }
      // 実行する前に確かめる。「OK」以外（キャンセル）が押されたら、何もしないで終わる
      const answer = await kintone.showConfirmDialog({
        title: '一括返却',
        body: `${targets.length} 件を返却します。よろしいですか？`,
        showCancelButton: true,
      });
      if (answer !== 'OK') {
        return;
      }
      const body = {
        app: kintone.app.getId(),
        // TODO: targets を { id: レコード番号, action: '返却する' } の形に変換する
        //       ヒント: レコード番号は record.$id.value、変換には targets.map() を使う
        records: [],
      };
      // ステータスを変えるときは、レコード更新（records.json）ではなく records/status.json を使う
      await kintone.api(kintone.api.url('/k/v1/records/status.json', true), 'PUT', body);
      location.reload();
    };
    kintone.app.getHeaderMenuSpaceElement().appendChild(button);

    // --- 課題2: 条件付き書式 ---
    // TODO: 講義②を参考に、event.records から「状態」が '要修理' のレコードだけを filter で取り出し、
    //       map で { recordId: …, style: [{ columnType: 'FIELD', column: '状態', background: { backgroundColor: '#ffcccc' } }] }
    //       の形に変える
    const styleBody = [];
    await kintone.app.setRecordListStyle({ body: styleBody });

    return event;
  });
})();
```

### 演習3: プラグインで同じことをする

kintone には、ほかの人が作った機能を追加できる**プラグイン**があります。演習2の「要修理を赤背景にする」は、条件付き書式のプラグインを使うと、コードを書かずにできます。

1. 自分のアプリの設定 →［設定］タブ →「プラグイン」→［追加する］で、教員が指定したプラグインを追加する（プラグインは教員が kintone に登録済みです）。
2. 追加したプラグインの設定画面で、「状態」が「紛失」なら背景を灰色にする、のように条件と色を設定し、保存してアプリを更新する。講義②の「紛失を灰色にする」コードが `customize.js` に残っていると、どちらで色が付いたか分からないので、プラグインでは別の色（例：黄色 `#ffffcc`）にする。
3. 一覧画面で、JavaScript で付けた色と同じように、プラグインの設定どおりに色が付くことを確かめる。

自分で書くか、既存のプラグインを使うかは、次のような点で決めます。

| 観点 | 自分で書く（JavaScript） | プラグインを使う |
|---|---|---|
| 要件の細かさ | 思いどおりに作れる（一括返却のように、アプリ独自の処理も書ける） | プラグインが用意している設定の範囲でしかできない |
| 作る手間 | コードを書いて確かめる時間がかかる | 設定するだけですぐ使える |
| 保守 | kintone のアップデートで動かなくなったら、自分で直す | 作った人が直してくれる（ただし、更新が止まることもある） |
| 費用 | かからない | 無料のものと有料のものがある |

### 発展課題

一覧の鉛筆マーク（インライン編集）でレコードを編集し、保存またはキャンセルすると、その行に付けた色が消えます。編集が終わると、kintone がその行を作り直すためです。

編集が終わったときに動く `app.record.index.edit.finish` イベントで、編集した行（`event.record`）の「状態」が「要修理」なら、その行にだけ色を付け直してください。保存したときもキャンセルしたときも動くイベントです。

- 出典：[cybozu developer network「インライン編集後に一覧のカスタマイズが消える問題を app.record.index.edit.finish で解決しよう」](https://cybozu.dev/ja/kintone/tips/development/customize/development-know-how/difference-between-index-edit-finish-and-submit-success/)

### 成果物と完了条件

提出のタイミングと方法は、教員の指示に従ってください。

- **成果物の例**：一括返却ボタンを押す前と後の一覧画面、要修理のレコードが赤背景になっている一覧画面、およびプラグインで紛失のレコードに色が付いた一覧画面のスクリーンショット
- **レポート**：教員から指示があれば、[提出物とレポートの書き方](../../report.md)の開発編（JavaScript カスタマイズ編・REST API・AWS連携編）の雛形をもとに書く

**完了条件**: カスタムボタンと条件付き書式（JavaScript）が動作し、プラグインでも色が付いている状態。
