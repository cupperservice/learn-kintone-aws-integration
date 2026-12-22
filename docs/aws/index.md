---
sidebar_position: 4
---

# 3. REST API・AWS連携編

## 概要

[基本機能編](../basic/index.md) で作成した備品貸出管理アプリを、REST API・Webhook・AWS のサービスとつなぎます。たとえば、貸し出しや返却を Slack に知らせたり（[Lambda・Webhook・Slack 通知](./04-lambda-webhook/index.md)）、雨の日に貸出中の屋外用品を知らせたり（[外部データ連携](./06-pipeline/index.md)）します。

この編の一番の特徴は、**AWS のサービス（Lambda、API Gateway、EventBridge など）と kintone を実際に連携させる**ことです。「ノーコードで作ったアプリ」と「クラウドのサービス」がつながる体験を通して、システム間連携の考え方を身につけます。

AWS は初学者を想定しています。[AWS・Slack の準備](./03-setup/index.md)で Slack と AWS Academy Learner Lab を準備し、[Lambda・Webhook・Slack 通知](./04-lambda-webhook/index.md)で Lambda・API Gateway・Webhook の基礎を扱います。最後の[アプリ拡張課題](./07-app-extension/index.md)では、[アプリ作成課題](../basic/15-app-assignment/index.md)で作った自分のアプリを、[JavaScript カスタマイズ編](../javascript/index.md)とこの編で学んだことを使って拡張し、レポートにまとめます。

AWS を使うページでは、[AWS を使うときの共通ルール](./03-setup/index.md#aws-を使うときの共通ルール)を必ず守ってください。

## 何を使って実現するか

やりたいことが決まったら、まず「kintone の設定だけでできないか」を考え、できないときに JavaScript や AWS を使います。設定でできることをコードで書くと、直す人がコードを読めないと直せなくなるからです。[アプリ拡張課題](./07-app-extension/index.md)やハッカソン編で仕組みを選ぶときにも、この表を使います。

| 実現したいこと | 使う仕組み | 学ぶページ |
|---|---|---|
| ほかのフィールドの値から計算して表示したい | 計算フィールド | [計算フィールド](../basic/13-calculated-fields/index.md) |
| 申請・承認のように、状態と担当者を順に進めたい | プロセス管理 | [プロセス管理](../basic/09-process-management/index.md) |
| 期限が近づいたら、kintone の中で知らせたい | 通知・リマインダー | [通知・リマインダー](../basic/07-reminders/index.md) |
| 入力中に値を自動で入れたい・保存前に入力をチェックしたい | JavaScript カスタマイズ | [自動入力・入力チェック](../javascript/02-auto-input/index.md) |
| 画面にボタンや表示を足したい | JavaScript カスタマイズ | [UI カスタマイズ](../javascript/04-ui/index.md) |
| kintone の外のプログラムから、レコードを読み書きしたい | REST API | [REST API](./01-rest-api/index.md)・[Node.js で一括登録](./02-nodejs/index.md) |
| レコードの追加や変更をきっかけに、kintone の外（Slack など）へ知らせたい | Webhook ＋ API Gateway ＋ Lambda | [Lambda・Webhook・Slack 通知](./04-lambda-webhook/index.md) |
| 毎朝・毎週など、決まった時刻に処理を動かしたい | EventBridge ＋ Lambda | [定期実行](./05-scheduled/index.md) |
| 外部の API のデータを取ってきて、kintone のデータと組み合わせたい | EventBridge ＋ Lambda ＋ REST API ＋ Webhook | [外部データ連携](./06-pipeline/index.md) |

## この編で作る仕組みの全体図

この編の最後には、次の図の仕組みができあがります（[外部データ連携](./06-pipeline/index.md)）。上から下へ処理が流れます。各ページで部品を1つずつ作り、最後につなげます。

```
EventBridge（毎朝）                              … 定期実行
   ↓
Lambda（記録用） ──取得──→ 天気予報 API          … 外部データ連携
   ↓ レコードを追加                               … REST API
kintone「天気ログ」
   ↓ Webhook（レコードの追加）                    … Lambda・Webhook・Slack 通知
API Gateway
   ↓
Lambda（通知用） ──検索──→ kintone「備品貸出管理」 … REST API・定期実行
   ↓ 通知
Slack                                            … Lambda・Webhook・Slack 通知
```

右側の「…」は、その部分を学ぶページです。

この図のどこかで止まったときは、CloudWatch Logs を見て、どこまで動いたかを確かめます。

## 参考になるサイト

| 用途 | サイト | 特徴 |
|---|---|---|
| kintone の JavaScript API・REST API | [cybozu developer network](https://cybozu.dev/ja/kintone/docs/js-api/) | kintone の公式資料。各 API の「利用できる画面」もここで確かめる |
| Node.js の機能 | [Node.js API ドキュメント](https://nodejs.org/api/) | `fs` など（英語） |

JavaScript の書き方は、[JavaScript カスタマイズ編の参考になるサイト](../javascript/index.md#参考になるサイト)も参照してください。

## ページ一覧（おすすめの順）

各ページの冒頭の「前提」に、先に終えておくページを書いています。前提を満たしていれば、順番を入れ替えたり、一部のページだけを使ったりできます。

1. [REST API](./01-rest-api/index.md)
2. [Node.js で一括登録](./02-nodejs/index.md)
3. [AWS・Slack の準備](./03-setup/index.md)
4. [Lambda・Webhook・Slack 通知](./04-lambda-webhook/index.md)
5. [定期実行](./05-scheduled/index.md)
6. [外部データ連携](./06-pipeline/index.md)
7. [アプリ拡張課題](./07-app-extension/index.md)
