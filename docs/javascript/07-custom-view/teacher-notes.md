---
draft: true
title: 教員向けメモ：カスタマイズビューと外部ライブラリ
---

# 教員向けメモ：カスタマイズビューと外部ライブラリ

### 事前準備

- 解答例（下）を教員のアプリで動かし、次の点を確かめる。学生ページの説明と違っていたら直す。
  - [Cybozu CDN](https://cybozu.dev/ja/kintone/sdk/library/cybozu-cdn/) に載っている Chart.js の最新の版と URL。学生ページの例（v4.4.8 の `chart.umd.js`）が古ければ直す。v4 以降は `chart.umd.js` を使う（v3 以前は `Chart.min.js`）。
  - カスタマイズビューの「1ページの表示件数」で選べるいちばん大きい値。100件すべてが1ページに入らない場合、グラフは今のページの貸出中の備品だけになることを学生ページに書き足す。
  - ページを切り替えたとき、HTML 欄の `<canvas>` が作り直されるか（作り直される場合も、`Chart.getChart(canvas)?.destroy()` は何もしないだけなので問題ない）。
  - カスタマイズビューの `event.records` に、一覧に表示していないフィールド（ランク・返却予定日など）の値も入っていること。
- [ビュー・グラフ](../../basic/06-views-and-graphs/index.md)の教員デモ（`docs/basic/06-views-and-graphs/materials/custom-view.js`）は、このページの課題1と同じ考え方のカード表示。デモ用アプリで動いていれば、講義①の導入で見せられる。
- 学内のネットワークで `js.cybozu.com` に接続できることを確かめておく。

### デモの流れ

1. 講義①の前に、ビュー・グラフのデモの「備品カード（デモ）」を見せ、「表でもカレンダーでもない一覧を自分で作る」と目的を伝える。
2. `innerHTML` と `textContent` の違いを、コンソールで見せる（`<b>太字</b>` を両方に入れて、表示の違いを比べる）。そのうえで、レコードの値は誰が入れたものか分からないので、必ず `textContent` を使う、と話す。
3. 講義②で、［URL を追加］の画面と、Chart.js を `customize.js` より上に置くことを見せる。わざと下に置いて「Chart is not defined」のエラーを出し、コンソールで読ませるとよい。
4. 講義③の表で、標準の機能で足りるものを JavaScript で作らない判断を確認する。

### 解答例

```js
    // createCard の TODO
    [
      record['管理番号'].value,
      `ランク ${record['ランク'].value}`,
      `状態：${record['状態'].value}`,
    ].forEach((text) => {
      const line = document.createElement('div');
      line.textContent = text;
      card.appendChild(line);
    });

    // 課題1
    event.records.forEach((record) => area.appendChild(createCard(record)));

    // 課題2
    const onLoan = event.records.filter((record) =>
      record['ステータス'].value === '貸出中' && record['返却予定日'].value);
    const days = onLoan.map((record) => daysBetween(today(), record['返却予定日'].value));
    const colors = days.map((d) => (d < 0 ? '#ef9a9a' : '#90caf9'));
```

- 発展課題1：`card.style.cursor = 'pointer'; card.onclick = () => { location.href = `${location.pathname}show#record=${record.$id.value}`; };`。一覧の URL（`/k/（アプリID）/`）の後ろに `show#record=番号` を付けると詳細画面になる。授業で使う kintone の URL の形を確かめておく。
- 発展課題2：`const order = { S: 0, A: 1, B: 2, C: 3 };` を用意し、`[...event.records].sort((a, b) => order[a['ランク'].value] - order[b['ランク'].value])`。

### よくあるつまずき

- **`Chart is not defined`**：Chart.js の URL が `customize.js` より下にある、URL の打ち間違い、または ［URL を追加］ではなくファイルとしてアップロードしようとしている。
- **カードが出ない**：「ページネーションを表示する」にチェックがなく、`event.records` が空。または、HTML 欄の `id` と JavaScript の `getElementById` の名前が違う。
- **ページを切り替えるとカードが増える**：`area.textContent = ''` で前のカードを消していない。
- **グラフが縦に伸び続ける**：`maintainAspectRatio: false` にしたとき、`<canvas>` を囲む `div` に高さを指定していない（準備の HTML のとおりにさせる）。
