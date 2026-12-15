---
sidebar_position: 3
---

# 2. カスタマイズ・AWS連携編

## 概要

[基本機能編](../basic-project/index.md) で作成した備品貸出管理アプリ（プロセス管理・借りる人・部員名簿・修理依頼）を拡張しながら、JavaScript カスタマイズ・REST API・Webhook を学びます。たとえば、基本機能編では運用で補った「貸出者が空のままの申請」を JavaScript の入力チェックで防いだり（コマ4）、貸し出しや返却を Slack に知らせたり（コマ7）、雨の日に貸出中の屋外用品を知らせたり（コマ8）します。  
このブロックの一番の特徴は、**AWS のサービス（Lambda、API Gateway、EventBridge など）と kintone を実際に連携させる**ことです。「ノーコードで作ったアプリ」と「クラウドのサービス」がつながる体験を通して、システム間連携の考え方を身につけます。

JavaScript・AWS ともに初学者を想定し、コマ1で開発環境（VS Code・Node.js・Slack・AWS Academy Learner Lab）を準備し、最初の2コマで JavaScript の基礎を、コマ7で Lambda・API Gateway・Webhook の基礎を扱います。最後のコマ（コマ9）では、基本機能編コマ6で作った自分のアプリを、このブロックで学んだことを使って拡張し、中間レポートにまとめます。各コマには雛形コードを用意しているので、`// TODO` の部分を自分で書いて完成させてください。

## AWS を使うコマの共通ルール

コマ7〜9では AWS Academy Learner Lab を使います。以下を必ず守ってください。

- **リージョン**：`us-east-1`（バージニア北部）に固定する。他のリージョンは使わない。作業を始める前に、AWS コンソール右上のリージョン表示が「バージニア北部」になっていることを毎回確認する。
- **IAM ロール**：Learner Lab ではロールを新しく作れない。Lambda 関数の作成時は、実行ロールで「既存のロールを使用する」→ `LabRole` を選ぶ。
- **作ってはいけないリソース**：EC2・RDS・NAT Gateway など、起動しているだけで課金され続けるもの。
- **予算**：Learner Lab の予算を使い切るとアカウントが無効化され、作ったものがすべて消える。残高表示は数時間遅れて反映されるので、減っていなくても油断しない。
- **授業終了前のチェック**：動作確認用に短い間隔（1分・5分など）で設定したスケジュールを、無効化するか本来の頻度に戻したか確認する。
- **作ったリソースは消さない**：ここで作った Lambda や API Gateway は、[ハッカソン・課題解決編](../hackathon/index.md) でも使う。

## 参考になるサイト

| 用途 | サイト | 特徴 |
|---|---|---|
| 文法・関数を調べる | [MDN Web Docs（日本語）](https://developer.mozilla.org/ja/docs/Web/JavaScript/Reference) | 事実上の標準リファレンス。`filter`・`fetch` などを名前で引ける |
| 最初から順に学ぶ | [JavaScript Primer](https://jsprimer.net/) | 日本語で無料。この授業と同じ、今の書き方（`const`・アロー関数・`async`/`await`）で書かれている |
| 別の説明で読み直す | [現代の JavaScript チュートリアル](https://ja.javascript.info/) | 例が多い。Promise・`async`/`await` の章が丁寧 |
| kintone の JavaScript API・REST API | [cybozu developer network](https://cybozu.dev/ja/kintone/docs/js-api/) | kintone の公式資料。各 API の「利用できる画面」もここで確かめる |
| カスタマイズの例・避けたい書き方 | [カスタマイズTips](https://cybozu.dev/ja/kintone/tips/development/customize/)、[アンチパターンから学ぶ JavaScript カスタマイズ](https://cybozu.dev/ja/kintone/tips/development/anti-pattern/) | よくあるカスタマイズの例と、「動くけれどアップデートで壊れやすい書き方」とその代わりの API が分かる（cybozu developer network） |
| Node.js の機能 | [Node.js API ドキュメント](https://nodejs.org/api/) | コマ6の `fs` など（英語） |

使い分けの目安：書き方が分からない → MDN、考え方から分からない → JavaScript Primer、kintone 固有のこと → cybozu developer network。

## コマ一覧

1. [環境準備と JavaScript の基礎①](./01/index.md)
2. [JavaScript の基礎②](./02/index.md)
3. [JavaScript カスタマイズ入門](./03/index.md)
4. [フィールドの自動計算・入力チェック](./04/index.md)
5. [UI カスタマイズ](./05/index.md)
6. [REST API](./06/index.md)
7. [AWS連携① — Lambda・Webhook・Slack 通知](./07/index.md)
8. [AWS連携② — 定期実行と外部データ連携](./08/index.md)
9. [アプリ拡張課題](./09/index.md)
