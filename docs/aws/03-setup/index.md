# AWS・Slack の準備

:::info[前提]

- 特になし（[Lambda・Webhook・Slack 通知](../04-lambda-webhook/index.md) より前に終えておく）

:::

この編の後半（[Lambda・Webhook・Slack 通知](../04-lambda-webhook/index.md)から）で使う、Slack と AWS Academy Learner Lab を準備します。あわせて、AWS を使うときに必ず守るルールを確認します。

## 学習目標

- ブラウザ版の Slack で、授業用ワークスペースの自分のチャンネルに投稿できる
- AWS Academy Learner Lab を起動・終了できる
- AWS を使うときの共通ルールを説明できる

## AWS を使うときの共通ルール

[Lambda・Webhook・Slack 通知](../04-lambda-webhook/index.md)以降のページでは AWS Academy Learner Lab を使います。以下を必ず守ってください。

- **リージョン**：`us-east-1`（バージニア北部）に固定する。他のリージョンは使わない。作業を始める前に、AWS コンソール右上のリージョン表示が「バージニア北部」になっていることを毎回確認する。
- **IAM ロール**：Learner Lab ではロールを新しく作れない。Lambda 関数の作成時は、実行ロールで「既存のロールを使用する」→ `LabRole` を選ぶ。
- **作ってはいけないリソース**：EC2・RDS・NAT Gateway など、起動しているだけで課金され続けるもの。
- **予算**：Learner Lab の予算を使い切るとアカウントが無効化され、作ったものがすべて消える。残高表示は数時間遅れて反映されるので、減っていなくても油断しない。
- **作業を終える前のチェック**：動作確認用に短い間隔（1分・5分など）で設定したスケジュールを、無効化するか本来の頻度に戻したか確認する。
- **公開した窓口**：API Gateway の「オープン」の URL は、知っていれば誰でも呼べる。URL を人に見せず、届いたデータは確かめてから使う（[Lambda・Webhook・Slack 通知](../04-lambda-webhook/index.md)の講義④）。
- **作ったリソースは消さない**：ここで作った Lambda や API Gateway は、[ハッカソン編](../../hackathon/index.md) でも使う。

## 演習内容

### 演習①: Slack

インストールせずに、ブラウザ版を使います。

1. 教員から配られた招待リンクを、ブラウザ（Edge か Chrome）で開く。
2. 案内に従ってアカウントを作り、<SlackWorkspace /> に参加する。途中で「アプリをダウンロード」などの案内が出ても、「ブラウザで Slack を使用する」を選ぶ。
3. 自分のチャンネル（`#出席番号-備品通知`、例：`#05-備品通知`）を開き、「テスト」と投稿する。
4. これ以降は、ブラウザで [app.slack.com](https://app.slack.com) を開けば使える。ブックマークしておく。

- 自分の PC やスマートフォンに Slack のアプリ（デスクトップ版・モバイル版）を入れて使ってもかまいません。

### 演習②: AWS Academy Learner Lab

- AWS Academy にログインし、Learner Lab の「Start Lab」を押す。AWS の表示が緑になれば起動できている。確認できたら「End Lab」を押して終了する。

### 成果物と完了条件

提出のタイミングと方法は、教員の指示に従ってください。

- **成果物の例**（すべてスクリーンショット）：
  - 自分の Slack チャンネルに「テスト」と投稿した画面
  - Learner Lab の AWS の表示が緑になった画面

**完了条件**: Slack の自分のチャンネルに投稿でき、Learner Lab を起動できる状態。
