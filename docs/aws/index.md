---
sidebar_position: 4
---

# 3. REST API・AWS連携編

## 概要

[基本機能編](../basic/index.md) で作成した備品貸出管理アプリを、REST API・Webhook・AWS のサービスとつなぎます。たとえば、貸し出しや返却を Slack に知らせたり（[Lambda・Webhook・Slack 通知](./04-lambda-webhook/index.md)）、雨の日に貸出中の屋外用品を知らせたり（[外部データ連携](./06-pipeline/index.md)）します。

この編の一番の特徴は、**AWS のサービス（Lambda、API Gateway、EventBridge など）と kintone を実際に連携させる**ことです。「ノーコードで作ったアプリ」と「クラウドのサービス」がつながる体験を通して、システム間連携の考え方を身につけます。

AWS は初学者を想定しています。[AWS・Slack の準備](./03-setup/index.md)で Slack と AWS Academy Learner Lab を準備し、[Lambda・Webhook・Slack 通知](./04-lambda-webhook/index.md)で Lambda・API Gateway・Webhook の基礎を扱います。最後の[アプリ拡張課題](./07-app-extension/index.md)では、[アプリ作成課題](../basic/14-app-assignment/index.md)で作った自分のアプリを、[JavaScript カスタマイズ編](../javascript/index.md)とこの編で学んだことを使って拡張し、レポートにまとめます。

AWS を使うページでは、[AWS を使うときの共通ルール](./03-setup/index.md#aws-を使うときの共通ルール)を必ず守ってください。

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
