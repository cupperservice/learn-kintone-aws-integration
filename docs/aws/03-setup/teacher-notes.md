---
draft: true
title: 教員向けメモ：AWS・Slack の準備
---

# 教員向けメモ：AWS・Slack の準備

### 事前準備

- **Slack**：授業用ワークスペースを作り（名前と URL を `site.config.js` に設定しておくと学生ページに表示される）、学生1人につき1チャンネル（`#出席番号-備品通知`）を作っておく。参加用の招待リンクを発行し、このページを扱う授業の冒頭で配れるようにしておく。受講者の PC には Slack が入っていない前提で、ブラウザ版（app.slack.com）を使わせる。授業で使うネットワークから app.slack.com を開けること、招待リンクからブラウザだけで参加できることを1台で試しておく。各チャンネルの Incoming Webhook URL は、[Lambda・Webhook・Slack 通知](../04-lambda-webhook/index.md)を扱う日に個別に渡す（[そのページの教員メモ](../04-lambda-webhook/teacher-notes.md)参照）。
- **AWS Academy**：全員がコースに登録済みで、Learner Lab にログインできる状態か確認しておく。「Start Lab」できなかった学生は、[Lambda・Webhook・Slack 通知](../04-lambda-webhook/index.md)に入るまでに必ず解決する（環境が使えないと、それ以降のページがすべて止まる）。

### 扱う時期

- このページは短時間で終わるが、AWS Academy の登録の不備などは解決に日数がかかることがある。[Lambda・Webhook・Slack 通知](../04-lambda-webhook/index.md)の直前ではなく、JavaScript カスタマイズ編の最初など、早めに済ませておくと安全。
- 「AWS を使うときの共通ルール」は、AWS を使う最初の授業の冒頭でもう一度確認させる。

### よくあるトラブル

- Slack の招待リンクが期限切れ・上限到達 → 教員が新しいリンクを発行する。
- Slack への参加の途中でアプリのダウンロードを求められる → 「ブラウザで Slack を使用する」のリンクを選ばせる。
- Learner Lab の「Start Lab」で表示が黄色のまま → 数分待つ。赤になる・始まらない場合は、コースへの登録状況を確認する。
