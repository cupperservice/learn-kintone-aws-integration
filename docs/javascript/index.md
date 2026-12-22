---
sidebar_position: 3
---

# 2. JavaScript カスタマイズ編

## 概要

[基本機能編](../basic/index.md) で作成した備品貸出管理アプリ（プロセス管理・借りる人・保管場所・修理依頼）を、JavaScript でカスタマイズします。たとえば、基本機能編では運用で補った「借りる人が空のままの申請」を、JavaScript の入力チェックで防ぎます（[自動入力・入力チェック](./05-auto-input/index.md)）。

JavaScript は初学者を想定し、最初の3ページで開発環境と JavaScript の基礎を扱います。各ページには雛形コードを用意しているので、`// TODO` の部分を自分で書いて完成させてください。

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

1. [開発者ツールと VS Code](./01-setup/index.md)
2. [JavaScript の基礎（文法）](./02-basics-syntax/index.md)
3. [JavaScript の基礎（関数・配列・JSON・非同期処理）](./03-basics-async/index.md)
4. [カスタマイズ入門（イベント）](./04-events/index.md)
5. [自動入力・入力チェック](./05-auto-input/index.md)
6. [UI カスタマイズ](./06-ui/index.md)

この編で作ったアプリを使って、[REST API・AWS連携編](../aws/index.md) に進みます。
