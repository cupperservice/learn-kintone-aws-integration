---
draft: true
title: 教員向けメモ：JavaScript の基礎（文法）
---

# 教員向けメモ：JavaScript の基礎（文法）

### 事前準備

- 特になし（コンソールだけで進められる）。

### デモの流れ

- 文法の講義は、すべて「備品データ」を題材にする（抽象的な例より、基本機能編で作ったアプリとつなげた方が定着しやすい）。ミニ演習は1つの文法につき1問程度にとどめる。

### 講義のミニ演習の解答例

```js
// 1. 変数
const place = '体育館倉庫';
console.log(place);

// 2. データの種類
const needsRepair = true;
console.log(needsRepair);

// 3. テンプレート文字列
console.log(`${itemName}を貸し出しました`);

// 4. 配列
console.log(names[1]);

// 5. オブジェクト
console.log(item.status);

// 6. 条件分岐：condition を '紛失' にすると「探してください」と表示される

// 7. 繰り返し
for (const name of names) {
  console.log(`備品：${name}`);
}
```

- 講義の例とミニ演習は、上から順にコンソールに貼っていく前提で、前の例で作った変数（`itemName`・`names`・`item`）を使っている。途中で再読み込みした学生は、変数を作り直す必要がある。
- 変数名に `location` は使わない（ブラウザに既にある名前で、`const location = …` はエラーになる）。学生が自分で名前を付けてエラーになったら、「名前がぶつかる」ことの例として扱う。
- 6 のミニ演習と演習の前は、ページの再読み込みが必要（`const` の変数を同じ名前で作り直せないため。講義の3の `repairCount` と演習の `repairCount` もぶつかる）。学生ページにも書いてあるが、口頭でも伝える。

### 解答例

```js
// 課題1
for (const item of items) {
  if (item.status === '貸出中') {
    console.log(item.name);
  }
}

// 課題2
for (const item of items) {
  if (item.condition === '要修理') {
    repairCount = repairCount + 1;
  }
}
```

### 話す際のポイント

- `=`（代入）と `===`（比較）の混同は必ず起きる。ミニ演習の段階で一度わざと間違えて見せる。
- 繰り返しは3つ見せるが、演習で使うのは `for...of` だけ。クラシックな `for` と `for...in` は「こういう書き方もある」と紹介する程度にとどめ、講義が長くなりすぎないようにする。
- 再代入する変数（課題2の `repairCount`）は `let`、それ以外は `const` を使う、というルールだけ覚えさせれば十分。
- コンソールに同じ `const` 変数を2回貼り付けると「already been declared」エラーになる。ページを再読み込みすればリセットできることを最初に伝えておく。
- 早く終わった学生には、「状態ごとの件数をオブジェクト（`{ 良好: 2, 要修理: 2, 紛失: 1 }`）で数える」を発展課題として出す。
