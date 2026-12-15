---
draft: true
title: 教員向けメモ：コマ2 JavaScript の基礎②
---

# 教員向けメモ：コマ2 JavaScript の基礎②

### 事前準備

- 課題5で使う `https://jsonplaceholder.typicode.com/` に授業で使うネットワークからアクセスできるか確認しておく。
- kintone の一覧画面（PC 版）のコンソールから `jsonplaceholder.typicode.com` を `fetch` できるかも確かめておく。ページの制限（CSP など）で止められる場合は、講義③と課題5だけ、空のタブ（`about:blank`）のコンソールで行わせる。

### 進行の流れ

| 時間 | 内容 |
|---|---|
| 5-30分 | 前回の `for...of` で書いた処理を、`filter` / `map` で書き直して見せる（同じことが短く書ける、という順で見せると抵抗が少ない） |
| 30-50分 | kintone のレコードの JSON（`record.備品名.value` の形）を見せ、「フィールドコード → value」とたどる読み方を練習させる。この読み方はコマ3以降のすべてのコマで使う |

### 講義のミニ演習の解答例

```js
// 1. 関数
const add = (a, b) => a + b;
console.log(add(2, 3));  // 5

// 2. 配列の操作（filter と map → push の順）
console.log(equipment.filter((e) => e.condition === '要修理').map((e) => e.name));
equipment.push({ name: 'ストップウォッチ', condition: '良好' });
console.log(equipment.length);  // 4

// 4. 入れ子のデータ
console.log(kintoneRecord.状態.value);  // 良好

// 6. fetch
const getPost = async () => {
  const response = await fetch('https://jsonplaceholder.typicode.com/posts/1');
  const post = await response.json();
  console.log(post.title);
};
getPost();
```

- 講義の変数（`greet`・`double`・`hello`・`equipment`・`needRepair`・`allNames`・`jsonText`・`parsed`・`kintoneRecord`・`getUser`）は、演習の雛形の変数（`items`・`adviceFor`・`availableNames`・`text`・`main`）とはぶつからない。ただし、ミニ演習で学生が自分で付けた名前がぶつかることはあるので、演習の前には必ず再読み込みさせる。
- `function` とアロー関数の違い（巻き上げ、`this` の扱い）は、この授業では扱わない。質問が出たら、「`function` で書いた関数は、定義より前の行からも呼び出せる」程度に答える。
- `const` の配列に `push` できることに引っかかる学生が多い。「`const` は変数の付け替えを禁止するだけで、中身の変更は禁止しない」と説明する。

### 解答例

```js
// 課題1
items.push({ name: '譜面台', condition: '良好', status: '貸出可能' });
console.log(items.length);

// 課題2
const adviceFor = (condition) => {
  if (condition === '要修理') {
    return '修理に出してください';
  } else if (condition === '紛失') {
    return '探してください';
  }
  return '問題ありません';
};

// 課題3
const availableNames = items
  .filter((item) => item.status === '貸出可能')
  .map((item) => item.name);

// 課題4
const data = JSON.parse(text);
console.log(data.record.備品名.value);
console.log(data.record.状態.value);

// 課題5
const main = async () => {
  const response = await fetch('https://jsonplaceholder.typicode.com/todos/1');
  const json = await response.json();
  console.log(json);
};
```

### 話す際のポイント

- `await` の付け忘れ（`Promise {<pending>}` が表示される）は必ず起きるので、一度わざと見せておく。
- 課題4は、コマ7以降（Lambda・Webhook）で実際に届くデータと同じ形であることを伝え、「今日の練習がそのまま後で使える」と動機づける。
- `filter` / `map` が難しい学生には、課題3を前回の `for...of` で書いてもよいことにする（完了条件は動作すること）。
