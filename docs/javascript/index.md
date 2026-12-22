---
sidebar_position: 3
---

# 2. JavaScript カスタマイズ編

## 概要

[基本機能編](../basic/index.md) で作成した備品貸出管理アプリ（プロセス管理・借りる人・保管場所・修理依頼）を、JavaScript でカスタマイズします。たとえば、基本機能編では運用で補った「借りる人が空のままの申請」を、JavaScript の入力チェックで防ぎます（[自動入力・入力チェック](./02-auto-input/index.md)）。

各ページには雛形コードを用意しているので、`// TODO` の部分を自分で書いて完成させてください。

## 前提知識

この編では、JavaScript の基礎と開発の道具の使い方は説明しません。次のことができる前提で進めます。

| 分類 | 前提とすること |
|---|---|
| JavaScript の文法 | 変数（`const`・`let`）、データの種類、テンプレート文字列、配列、オブジェクト、条件分岐（`if`）、繰り返し（`for...of`） |
| 関数と配列の操作 | `function` とアロー関数、配列の `push`・`forEach`・`filter`・`map` |
| JSON | `JSON.parse`・`JSON.stringify`。入れ子のデータ（`record.備品名.value` のような形）から値を取り出せる |
| 非同期処理 | `async`/`await`、`fetch` で外部のデータを取ってくる |
| 開発者ツール | ブラウザ（Edge・Chrome）の開発者ツールを開き、コンソールで JavaScript を実行できる。ネットワークタブで通信を見られる |
| VS Code | VS Code をインストールしてあり、ファイルを作って保存できる。ターミナルを開ける |

自信のないところは、下の「参考になるサイト」（たとえば JavaScript Primer）で、この編を始める前に学んでおいてください。VS Code は、インストールしたものが次の授業でも残る PC に入れておきます。

## 参考になるサイト

| 用途 | サイト | 特徴 |
|---|---|---|
| 文法・関数を調べる | [MDN Web Docs（日本語）](https://developer.mozilla.org/ja/docs/Web/JavaScript/Reference) | 事実上の標準リファレンス。`filter`・`fetch` などを名前で引ける |
| 最初から順に学ぶ | [JavaScript Primer](https://jsprimer.net/) | 日本語で無料。この教材と同じ、今の書き方（`const`・アロー関数・`async`/`await`）で書かれている |
| 別の説明で読み直す | [現代の JavaScript チュートリアル](https://ja.javascript.info/) | 例が多い。Promise・`async`/`await` の章が丁寧 |
| kintone の JavaScript API・REST API | [cybozu developer network](https://cybozu.dev/ja/kintone/docs/js-api/) | kintone の公式資料。各 API の「利用できる画面」もここで確かめる |
| カスタマイズの例・避けたい書き方 | [カスタマイズTips](https://cybozu.dev/ja/kintone/tips/development/customize/)、[アンチパターンから学ぶ JavaScript カスタマイズ](https://cybozu.dev/ja/kintone/tips/development/anti-pattern/) | よくあるカスタマイズの例と、「動くけれどアップデートで壊れやすい書き方」とその代わりの API が分かる（cybozu developer network） |


使い分けの目安：書き方が分からない → MDN、考え方から分からない → JavaScript Primer、kintone 固有のこと → cybozu developer network。

## ページ一覧（おすすめの順）

各ページの冒頭の「前提」に、先に終えておくページを書いています。前提を満たしていれば、順番を入れ替えたり、一部のページだけを使ったりできます。

1. [カスタマイズ入門（イベント）](./01-events/index.md)
2. [自動入力・入力チェック](./02-auto-input/index.md)
3. [入力中の画面の制御](./03-field-control/index.md)
4. [UI カスタマイズ](./04-ui/index.md)
5. [今日の日付を使う表示](./05-dates/index.md)
6. [貸出履歴を別のアプリに残す](./06-loan-history/index.md)
7. [カスタマイズビューと外部ライブラリ](./07-custom-view/index.md)

この編で作ったアプリを使って、[REST API・AWS連携編](../aws/index.md) に進みます。
