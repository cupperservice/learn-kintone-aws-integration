# JavaScript の基礎（関数・配列・JSON・非同期処理）

:::info[前提]

- [JavaScript の基礎（文法）](../02-basics-syntax/index.md) を終えていること

:::

## 学習目標

- 関数（`function`・アロー関数）を定義して呼び出せる
- 配列の操作（`push` で追加、`forEach` で1つずつ処理、`filter` で絞り込み、`map` で変換）ができる
- JSON を読み、入れ子になったデータから値を取り出せる
- `async` / `await` と `fetch` を使った非同期処理の書き方を知る

## 講義

[JavaScript の基礎（文法）](../02-basics-syntax/index.md)と同じく、自分の備品貸出管理アプリの一覧画面（PC 版）でコンソールを開き、例を上から順に貼って実行します。講義の例で作る変数は、後の演習の雛形とぶつからない名前にしてありますが、**演習に入る前にはページを再読み込み**してください。

### 講義①: 関数と配列の操作

#### 1. 関数（`function` とアロー関数）

何度も使う処理に名前を付けてまとめたものが**関数**です。関数に渡す値を**引数**、関数が `return` で返す値を**戻り値**といいます。関数は、`function` というキーワードを使って作れます。

```js
function hello(name) {
  return `${name}さん、こんにちは`;
}
console.log(hello('山田'));  // 山田さん、こんにちは
```

同じ関数は、`=>`（矢印）を使った**アロー関数**でも書けます。次の `greet` は、上の `hello` と同じ働きをします。

```js
const greet = (name) => {
  return `${name}さん、こんにちは`;
};
console.log(greet('山田'));  // 山田さん、こんにちは
```

アロー関数は、処理が `return` の1行だけのときは、`{ }` と `return` を省略して1行で書けます。

```js
const double = (x) => x * 2;
console.log(double(5));  // 10
```

どちらで書いても、呼び出し方（`関数名(引数)`）は同じです。この教材の雛形はアロー関数で書きますが、kintone のサンプルや Web で見つかるコードには `function` で書かれたものも多いので、どちらも読めるようにしておきましょう。

**やってみよう**：2つの数を受け取って合計を返す関数 `add` を作り、`add(2, 3)` で `5` が表示されることを確かめる。

#### 2. 配列の操作（`push`・`forEach`・`filter`・`map`）

配列には、中身を追加したり、1つずつ処理したり、絞り込んだり、変換したりするための操作（**メソッド**）が用意されています。`配列.メソッド名(…)` の形で使います。

| 操作 | 書き方 | 結果 |
|---|---|---|
| 追加する | `配列.push(値)` | 元の配列の末尾に値が加わる |
| 1つずつ処理する | `配列.forEach((要素) => { 処理 })` | 要素ごとに処理を実行する。新しい配列は作らない |
| 絞り込む | `配列.filter((要素) => 条件)` | 条件が `true` になる要素だけを集めた、**新しい**配列ができる |
| 変換する | `配列.map((要素) => 変換)` | 要素を1つずつ変換した、**新しい**配列ができる |

- `push` は元の配列を変えます。`filter` と `map` は元の配列はそのままで、新しい配列を作ります。`forEach` は処理を実行するだけで、何も返しません。
- `forEach`・`filter`・`map` の `( )` の中には、1. で学んだアロー関数を渡します。「要素を1つ受け取って、条件（または変換した値）を返す関数」です。

**追加する（`push`）**

```js
const equipment = [
  { name: 'テント', condition: '良好' },
  { name: 'ブルーシート', condition: '要修理' },
];
equipment.push({ name: '譜面台', condition: '要修理' });
console.log(equipment.length);  // 3
```

`const` で作った配列でも、中身を足すことはできます（`const` が禁止するのは、`equipment = ...` のように変数そのものを入れ替えることです）。

**1つずつ処理する（`forEach`）**

```js
equipment.forEach((e) => {
  console.log(`${e.name}（${e.condition}）`);  // テント（良好）、ブルーシート（要修理）、譜面台（要修理）の3行
});
```

[JavaScript の基礎（文法）](../02-basics-syntax/index.md)の `for (const e of equipment) { … }` と同じことができます。[UI カスタマイズ](../06-ui/index.md)では、一覧のレコード（`event.records`）を `forEach` で1件ずつ処理します。

**絞り込む（`filter`）**

```js
const needRepair = equipment.filter((e) => e.condition === '要修理');
console.log(needRepair);  // ブルーシートと譜面台の2件
```

これまで `for...of` と `if` を組み合わせて書いていた処理が、1行で書けます。

**変換する（`map`）**

```js
const allNames = equipment.map((e) => e.name);
console.log(allNames);  // ['テント', 'ブルーシート', '譜面台']
```

`filter` のあとに続けて `.map` を書くと、「絞り込んでから変換する」を1つの式で書けます。

**やってみよう**：

1. `equipment` から、要修理の備品の名前だけの配列（`['ブルーシート', '譜面台']`）を作って表示する。
2. `equipment` に好きな備品を1つ追加し、件数（`equipment.length`）が 4 になったことを表示する。

### 講義②: JSON

#### 3. JSON とは

**JSON** は、オブジェクトや配列を文字列で表す書き方です。アプリどうしがデータをやり取りするときに使われ、kintone の REST API や Webhook のデータも JSON で届きます。

```js
const jsonText = '{"name":"テント","condition":"良好"}';  // ただの文字列
const parsed = JSON.parse(jsonText);   // 文字列 → オブジェクト
console.log(parsed.name);              // テント
console.log(JSON.stringify(parsed));   // オブジェクト → 文字列（元の形に戻る）
```

JSON の文字列のままでは `.name` で値を取り出せません。`JSON.parse` でオブジェクトに変えてから取り出します。

#### 4. 入れ子のデータから値を取り出す

kintone のレコードは、フィールドごとに「型（`type`）」と「値（`value`）」を持つ、入れ子のオブジェクトになっています。

```js
const kintoneRecord = {
  備品名: { type: 'SINGLE_LINE_TEXT', value: 'テント' },
  状態: { type: 'DROP_DOWN', value: '良好' },
};
console.log(kintoneRecord.備品名.value);  // テント
```

「フィールドコード → `value`」の順にたどるのがポイントです。`kintoneRecord.備品名` だけでは、`{ type: …, value: … }` というオブジェクトが表示されます。この読み方は、この先のページ（JavaScript カスタマイズ、Webhook、Lambda）で毎回使います。

**やってみよう**：`kintoneRecord` から「状態」の値（`良好`）を取り出して表示する。

### 講義③: `async` / `await` と `fetch`

#### 5. 時間のかかる処理を待つ

インターネットの向こうからデータを取ってくる処理（`fetch`）は、結果が届くまでに時間がかかります。そのため `fetch` は、結果そのものではなく「あとで結果が届く約束（**Promise**）」をすぐに返します。

```js
console.log(fetch('https://jsonplaceholder.typicode.com/users/1'));  // Promise {<pending>}（まだ届いていない）
```

結果が届くまで待つには `await` を付けます。`await` は、`async` を付けた関数の中で使います。

#### 6. `fetch` で外部のデータを取ってくる

```js
const getUser = async () => {
  const response = await fetch('https://jsonplaceholder.typicode.com/users/1');
  const user = await response.json();  // 届いた JSON をオブジェクトに変える（これも await が必要）
  console.log(user.name);              // Leanne Graham
};
getUser();
```

`https://jsonplaceholder.typicode.com/` は、練習用のダミーデータを返してくれる公開 API です。

**やってみよう**：`https://jsonplaceholder.typicode.com/posts/1` からデータを取ってきて、`title` を表示する。

#### 7. この先のページで出てくる書き方

この先のページの雛形には、次の書き方が出てきます。ここで形だけ知っておき、出てきたらこの表に戻って確かめてください。

| 書き方 | 意味 | 例 |
|---|---|---|
| `配列.join('、')` | 配列の中身を、区切り文字でつないだ1つの文字列にする | `['テント', 'ロープ'].join('、')` → `'テント、ロープ'` |
| `条件 ? 値1 : 値2` | 条件が正しければ値1、そうでなければ値2になる（三項演算子） | `count > 0 ? 'あり' : 'なし'` |
| `a?.b` | `a` が `undefined` のときはエラーにせず `undefined` を返す（オプショナルチェーン） | `record.借りる人.value[0]?.name` |
| `const { a, b } = obj;` | オブジェクトから、同じ名前の値を取り出して変数にする（分割代入） | `const { area, weather } = forecast;` |

### 早見表

| 書き方 | 意味 |
|---|---|
| `function f(引数) { return 値; }` | 関数を作る。`f(引数)` で呼び出す |
| `const f = (引数) => { return 値; };` | アロー関数で関数を作る（呼び出し方は同じ） |
| `配列.push(値)` | 配列の末尾に値を追加する |
| `配列.forEach((x) => { 処理 })` | 要素を1つずつ処理する |
| `配列.filter((x) => 条件)` | 条件に合う要素だけの配列を作る |
| `配列.map((x) => 変換)` | 要素を1つずつ変換した配列を作る |
| `JSON.parse(文字列)`、`JSON.stringify(値)` | JSON の文字列 → オブジェクト、オブジェクト → JSON の文字列 |
| `record.フィールドコード.value` | kintone のレコードから値を取り出す |
| `const f = async () => { const r = await fetch(URL); const data = await r.json(); };` | 外部のデータを取ってきて、オブジェクトに変える |
| `配列.join('、')` | 配列をつないで1つの文字列にする |
| `条件 ? 値1 : 値2` | 条件によって値を選ぶ |
| `a?.b` | `a` が `undefined` でもエラーにしない |
| `const { a, b } = obj;` | オブジェクトから値を取り出して変数にする |

## 演習内容

以下の雛形をコンソールに貼り付け、`// TODO` の部分を書いて完成させる。

```js
// condition は「状態」フィールド、status はプロセス管理の「ステータス」にあたる
const items = [
  { name: 'サッカーボール', condition: '良好', status: '貸出中' },
  { name: 'トランペット', condition: '要修理', status: '貸出可能' },
  { name: '折りたたみ椅子', condition: '良好', status: '貸出可能' },
  { name: 'ホワイトボード', condition: '紛失', status: '貸出可能' },
];

// 課題1: items の末尾に、新しい備品（名前・状態・ステータスは自由）を1つ追加し、
//        items の件数（items.length）が 5 になったことを表示する
// TODO

// 課題2: 状態を受け取り、要修理なら「修理に出してください」、紛失なら「探してください」、
//        それ以外なら「問題ありません」を返す関数を作る
const adviceFor = (condition) => {
  // TODO
};
console.log(adviceFor('要修理'));

// 課題3: filter と map を使って、ステータスが「貸出可能」の備品の名前だけの配列を作って表示する
//        （結果の例: ['トランペット', '折りたたみ椅子', 'ホワイトボード', （課題1で追加した備品）]
//         課題1で追加した備品も、貸出可能なら含まれる）
const availableNames = []; // TODO
console.log(availableNames);

// 課題4: kintone から届くデータ（JSON 文字列）を読み、備品名と状態を表示する
const text = '{"type":"ADD_RECORD","record":{"備品名":{"type":"SINGLE_LINE_TEXT","value":"サッカーボール"},"状態":{"type":"DROP_DOWN","value":"良好"}}}';
// TODO: JSON.parse で変換し、備品名（サッカーボール）と状態（良好）を表示する

// 課題5: 公開 API からデータを取得して、中身をコンソールに表示する
const main = async () => {
  const response = await fetch('https://jsonplaceholder.typicode.com/todos/1');
  // TODO: response.json() で JSON に変換して console.log で表示する
};
main();
```

課題4のデータの形は、[Lambda・Webhook・Slack 通知](../../aws/04-lambda-webhook/index.md)で kintone の Webhook から実際に届くデータと同じ構造です。

### 成果物と完了条件

提出のタイミングと方法は、教員の指示に従ってください。

- **成果物の例**：課題1〜5の実行結果が表示されたコンソール画面のスクリーンショット
- **レポート**：教員から指示があれば、[提出物とレポートの書き方](../../report.md)の開発編（JavaScript カスタマイズ編・REST API・AWS連携編）の雛形をもとに書く

**完了条件**: 課題1〜5がすべて動作している状態。
