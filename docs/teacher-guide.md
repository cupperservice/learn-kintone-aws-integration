---
draft: true
sidebar_position: 99
title: 教員向け導入ガイド
---

# 教員向け導入ガイド

この教材を自分の授業で使う教員のためのガイドです。このページと各ページの「教員向けメモ」（`teacher-notes.md`）は `draft: true` にしてあるので、`pnpm start` の開発サーバーでは表示されますが、公開サイト（`pnpm build` の出力）には含まれません。GitHub 上で直接読むこともできます。

## 授業の前提

| 項目 | 前提 |
|---|---|
| 人数 | 9名程度を想定（ハッカソン編は3人1組）。人数が多い場合の調整は各ページの教員向けメモに書いてある |
| 受講者 | JavaScript・AWS ともに初学者でよい |
| kintone | 授業専用の環境。受講者全員にシステム管理者権限を付与する |
| AWS | AWS Academy Learner Lab（リージョン `us-east-1`、IAM ロール `LabRole`）。[Lambda・Webhook・Slack 通知](./aws/04-lambda-webhook/index.md)以降で使う |
| PC | Windows。VS Code・nvm for Windows・Node.js をインストールでき、インストールしたものが次の授業でも残ること |
| 通知先 | Slack（ブラウザ版でよい）。学生1人につき1チャンネル |

学生向けページの手順は、この前提に合わせて書いてあります。前提が違う場合の差し替え方は、下の「前提が違う場合」を参照してください。

## 授業の組み方

教材は、授業の回（コマ）ではなく、テーマごとのページで分けてあります。どのページを何回の授業で扱うか、どこまで扱うかは、授業の回数と受講者に合わせて決めてください。各ページの冒頭の「前提」に、先に終えておくページを書いてあります。

### ページの依存関係

各ページの「前提」をまとめたものです。この関係を崩さなければ、順番を入れ替えたり、一部のページを省いたりできます。基本機能編の後半のページは、自分の備品貸出管理アプリにその前のページで作ったフィールドがあることを前提にしているので、省く場合はフィールドを先に追加させてください。

| 編 | ページ | 前提（先に終えておくページ） |
|---|---|---|
| 基本機能編 | [ノーコード・ローコードとは](./basic/01-no-code-low-code/index.md) | なし |
| 基本機能編 | [kintone の基本（スペース・アプリ・レコード）](./basic/02-kintone-basics/index.md) | なし |
| 基本機能編 | [アプリ作成と CSV の読み込み](./basic/03-introduction/index.md) | [kintone の基本（スペース・アプリ・レコード）](./basic/02-kintone-basics/index.md) |
| 基本機能編 | [フィールドの型を見直す](./basic/04-field-types/index.md) | [アプリ作成と CSV の読み込み](./basic/03-introduction/index.md) |
| 基本機能編 | [レコードの操作・コメント・変更履歴](./basic/05-record-operations/index.md) | [フィールドの型を見直す](./basic/04-field-types/index.md)<br />[アプリ作成と CSV の読み込み](./basic/03-introduction/index.md)（ペアの相手の招待） |
| 基本機能編 | [ビュー・グラフ](./basic/06-views-and-graphs/index.md) | [フィールドの型を見直す](./basic/04-field-types/index.md) |
| 基本機能編 | [通知・リマインダー](./basic/07-reminders/index.md) | [ビュー・グラフ](./basic/06-views-and-graphs/index.md) |
| 基本機能編 | [アクセス権](./basic/08-permissions/index.md) | [アプリ作成と CSV の読み込み](./basic/03-introduction/index.md)<br />[ビュー・グラフ](./basic/06-views-and-graphs/index.md)・[通知・リマインダー](./basic/07-reminders/index.md) |
| 基本機能編 | [プロセス管理](./basic/09-process-management/index.md) | [アクセス権](./basic/08-permissions/index.md)<br />[ビュー・グラフ](./basic/06-views-and-graphs/index.md)・[通知・リマインダー](./basic/07-reminders/index.md) |
| 基本機能編 | [ルックアップ・関連レコード](./basic/10-lookup/index.md) | [プロセス管理](./basic/09-process-management/index.md)<br />[アクセス権](./basic/08-permissions/index.md) |
| 基本機能編 | [アプリアクション](./basic/11-app-actions/index.md) | [フィールドの型を見直す](./basic/04-field-types/index.md)<br />[アプリ作成と CSV の読み込み](./basic/03-introduction/index.md)（ペアの相手の招待） |
| 基本機能編 | [テーブル](./basic/12-tables/index.md) | [アプリアクション](./basic/11-app-actions/index.md)<br />（望ましい）[ルックアップ・関連レコード](./basic/10-lookup/index.md) |
| 基本機能編 | [計算フィールド](./basic/13-calculated-fields/index.md) | [テーブル](./basic/12-tables/index.md) |
| 基本機能編 | [データの作り直し](./basic/14-data-rebuild/index.md) | [計算フィールド](./basic/13-calculated-fields/index.md)<br />[プロセス管理](./basic/09-process-management/index.md)・[ルックアップ・関連レコード](./basic/10-lookup/index.md) |
| 基本機能編 | [アプリ作成課題](./basic/15-app-assignment/index.md) | 必須課題：[アプリ作成と CSV の読み込み](./basic/03-introduction/index.md)・[フィールドの型を見直す](./basic/04-field-types/index.md)・[ビュー・グラフ](./basic/06-views-and-graphs/index.md)・[プロセス管理](./basic/09-process-management/index.md) |
| JavaScript カスタマイズ編 | [カスタマイズ入門（イベント）](./javascript/01-events/index.md) | [JavaScript カスタマイズ編の前提知識](./javascript/index.md#前提知識)<br />[データの作り直し](./basic/14-data-rebuild/index.md) |
| JavaScript カスタマイズ編 | [自動入力・入力チェック](./javascript/02-auto-input/index.md) | [カスタマイズ入門（イベント）](./javascript/01-events/index.md)<br />[プロセス管理](./basic/09-process-management/index.md)<br />[アクセス権](./basic/08-permissions/index.md) |
| JavaScript カスタマイズ編 | [入力中の画面の制御](./javascript/03-field-control/index.md) | [自動入力・入力チェック](./javascript/02-auto-input/index.md) |
| JavaScript カスタマイズ編 | [UI カスタマイズ](./javascript/04-ui/index.md) | [カスタマイズ入門（イベント）](./javascript/01-events/index.md)<br />[データの作り直し](./basic/14-data-rebuild/index.md) |
| JavaScript カスタマイズ編 | [今日の日付を使う表示](./javascript/05-dates/index.md) | [UI カスタマイズ](./javascript/04-ui/index.md)<br />[自動入力・入力チェック](./javascript/02-auto-input/index.md) |
| JavaScript カスタマイズ編 | [貸出履歴を別のアプリに残す](./javascript/06-loan-history/index.md) | [UI カスタマイズ](./javascript/04-ui/index.md)<br />[自動入力・入力チェック](./javascript/02-auto-input/index.md)<br />[ルックアップ・関連レコード](./basic/10-lookup/index.md) |
| JavaScript カスタマイズ編 | [カスタマイズビューと外部ライブラリ](./javascript/07-custom-view/index.md) | [今日の日付を使う表示](./javascript/05-dates/index.md)<br />[UI カスタマイズ](./javascript/04-ui/index.md)<br />[計算フィールド](./basic/13-calculated-fields/index.md)・[データの作り直し](./basic/14-data-rebuild/index.md) |
| REST API・AWS連携編 | [REST API](./aws/01-rest-api/index.md) | [JavaScript カスタマイズ編の前提知識](./javascript/index.md#前提知識)<br />[データの作り直し](./basic/14-data-rebuild/index.md) |
| REST API・AWS連携編 | [Node.js で一括登録](./aws/02-nodejs/index.md) | [REST API](./aws/01-rest-api/index.md) |
| REST API・AWS連携編 | [AWS・Slack の準備](./aws/03-setup/index.md) | なし |
| REST API・AWS連携編 | [Lambda・Webhook・Slack 通知](./aws/04-lambda-webhook/index.md) | [REST API](./aws/01-rest-api/index.md)<br />[AWS・Slack の準備](./aws/03-setup/index.md)<br />[プロセス管理](./basic/09-process-management/index.md) |
| REST API・AWS連携編 | [定期実行](./aws/05-scheduled/index.md) | [Lambda・Webhook・Slack 通知](./aws/04-lambda-webhook/index.md)<br />[REST API](./aws/01-rest-api/index.md) |
| REST API・AWS連携編 | [外部データ連携](./aws/06-pipeline/index.md) | [定期実行](./aws/05-scheduled/index.md)<br />[Lambda・Webhook・Slack 通知](./aws/04-lambda-webhook/index.md) |
| REST API・AWS連携編 | [アプリ拡張課題](./aws/07-app-extension/index.md) | [アプリ作成課題](./basic/15-app-assignment/index.md)<br />必須1：[自動入力・入力チェック](./javascript/02-auto-input/index.md)<br />必須2：[Lambda・Webhook・Slack 通知](./aws/04-lambda-webhook/index.md) |
| ハッカソン編 | [チームづくり](./hackathon/01-team-building/index.md) | [基本機能編](./basic/index.md)<br />（望ましい）[JavaScript カスタマイズ編](./javascript/index.md)・[REST API・AWS連携編](./aws/index.md) |
| ハッカソン編 | [企画](./hackathon/02-planning/index.md) | [チームづくり](./hackathon/01-team-building/index.md) |
| ハッカソン編 | [設計](./hackathon/03-design/index.md) | [企画](./hackathon/02-planning/index.md) |
| ハッカソン編 | [開発](./hackathon/04-development/index.md) | [設計](./hackathon/03-design/index.md) |
| ハッカソン編 | [レビューと発表準備](./hackathon/05-review/index.md) | [開発](./hackathon/04-development/index.md) |
| ハッカソン編 | [最終発表](./hackathon/06-final-presentation/index.md) | [レビューと発表準備](./hackathon/05-review/index.md) |

### 一部だけを使う場合の例

| 使い方 | 扱うページ |
|---|---|
| kintone の基本機能だけ | [基本機能編](./basic/index.md) のすべて（短くするなら、[基本機能編の時間の目安](#基本機能編の時間の目安)の下に挙げたページを省き、アプリ作成課題の選択課題を減らす） |
| JavaScript カスタマイズまで | 基本機能編 → [JavaScript カスタマイズ編](./javascript/index.md)。[アプリ拡張課題](./aws/07-app-extension/index.md) を必須1（JavaScript）だけで行わせてもよい |
| kintone と AWS の連携が中心 | 基本機能編 → [REST API・AWS連携編](./aws/index.md)。アプリ拡張課題は必須2（AWS）だけで行わせてもよい |
| ハッカソンだけ | 基本機能編を終えた受講者に、[ハッカソン編](./hackathon/index.md) を行う。開発のスプリントの回数は[開発の教員向けメモ](./hackathon/04-development/teacher-notes.md)を参照 |

### 基本機能編の時間の目安

初学者がペアで、各ページの説明・デモ・課題まで授業内で行い、レポートは宿題にする場合の目安です。実機で通して測った時間ではありません。事前準備で教員が通したときの時間をもとに調整してください。

| ページ | 目安 |
|---|---|
| [ノーコード・ローコードとは](./basic/01-no-code-low-code/index.md) | 20分 |
| [kintone の基本](./basic/02-kintone-basics/index.md) | 30分 |
| [アプリ作成と CSV の読み込み](./basic/03-introduction/index.md) | 70分 |
| [フィールドの型を見直す](./basic/04-field-types/index.md) | 80分（Excel での置換と読み込みのやり直しで、人によって差が出やすい） |
| [レコードの操作・コメント・変更履歴](./basic/05-record-operations/index.md) | 45分 |
| [ビュー・グラフ](./basic/06-views-and-graphs/index.md) | 60分 |
| [通知・リマインダー](./basic/07-reminders/index.md) | 30分（通知が届くのを待つ間は、先へ進める） |
| [アクセス権](./basic/08-permissions/index.md) | 45分 |
| [プロセス管理](./basic/09-process-management/index.md) | 70分 |
| [ルックアップ・関連レコード](./basic/10-lookup/index.md) | 75分（マスタのアプリを2つ作る） |
| [アプリアクション](./basic/11-app-actions/index.md) | 35分 |
| [テーブル](./basic/12-tables/index.md) | 40分 |
| [計算フィールド](./basic/13-calculated-fields/index.md) | 40分 |
| [データの作り直し](./basic/14-data-rebuild/index.md) | 50分（ステータスのやり直しをペアで行う） |
| [アプリ作成課題](./basic/15-app-assignment/index.md) | 2コマ（ステップ1・2） |

01〜14 の合計は約690分（約7.7コマ）で、アプリ作成課題を含めると約10コマです。遅れが出たときは、次のどれかで調整します。

- [レコードの操作・コメント・変更履歴](./basic/05-record-operations/index.md)を省く（後のページの前提になっていない）
- [ルックアップ・関連レコード](./basic/10-lookup/index.md)の品目アプリを宿題にする
- [アプリアクション](./basic/11-app-actions/index.md)を省く

### 90分 × 31コマでの割り振り例

90分の授業31回で全ページを扱う場合の例です。1コマに複数のページを入れたり、1ページを2コマに分けたりしています。

| コマ | 扱うページ |
|---|---|
| 1 | 基本機能編：[ノーコード・ローコードとは](./basic/01-no-code-low-code/index.md)・[kintone の基本](./basic/02-kintone-basics/index.md)・[アプリ作成と CSV の読み込み](./basic/03-introduction/index.md)（演習①②） |
| 2 | 基本機能編：[アプリ作成と CSV の読み込み](./basic/03-introduction/index.md)（演習③）・[フィールドの型を見直す](./basic/04-field-types/index.md) |
| 3 | 基本機能編：[フィールドの型を見直す](./basic/04-field-types/index.md)（残り）・[レコードの操作・コメント・変更履歴](./basic/05-record-operations/index.md) |
| 4 | 基本機能編：[ビュー・グラフ](./basic/06-views-and-graphs/index.md)・[通知・リマインダー](./basic/07-reminders/index.md) |
| 5 | 基本機能編：[アクセス権](./basic/08-permissions/index.md)・[プロセス管理](./basic/09-process-management/index.md) |
| 6 | 基本機能編：[ルックアップ・関連レコード](./basic/10-lookup/index.md) |
| 7 | 基本機能編：[アプリアクション](./basic/11-app-actions/index.md)・[テーブル](./basic/12-tables/index.md)・[計算フィールド](./basic/13-calculated-fields/index.md) |
| 8 | 基本機能編：[データの作り直し](./basic/14-data-rebuild/index.md)（残りの時間は、遅れている人の追いつきに使う） |
| 9〜10 | 基本機能編：[アプリ作成課題](./basic/15-app-assignment/index.md)（1コマ目にステップ1、2コマ目にステップ2） |
| 11 | [Node.js で一括登録](./aws/02-nodejs/index.md)の演習①（Node.js の準備）、[AWS・Slack の準備](./aws/03-setup/index.md) |
| 12 | [カスタマイズ入門（イベント）](./javascript/01-events/index.md) |
| 13 | [自動入力・入力チェック](./javascript/02-auto-input/index.md) |
| 14 | [入力中の画面の制御](./javascript/03-field-control/index.md) |
| 15 | [UI カスタマイズ](./javascript/04-ui/index.md) |
| 16 | [今日の日付を使う表示](./javascript/05-dates/index.md) |
| 17 | [貸出履歴を別のアプリに残す](./javascript/06-loan-history/index.md) |
| 18 | [カスタマイズビューと外部ライブラリ](./javascript/07-custom-view/index.md) |
| 19 | [REST API](./aws/01-rest-api/index.md)・[Node.js で一括登録](./aws/02-nodejs/index.md)（演習②） |
| 20 | [Lambda・Webhook・Slack 通知](./aws/04-lambda-webhook/index.md) |
| 21 | [定期実行](./aws/05-scheduled/index.md)・[外部データ連携](./aws/06-pipeline/index.md) |
| 22 | [アプリ拡張課題](./aws/07-app-extension/index.md) |
| 23 | [チームづくり](./hackathon/01-team-building/index.md) |
| 24 | [企画](./hackathon/02-planning/index.md) |
| 25 | [設計](./hackathon/03-design/index.md) |
| 26〜29 | [開発](./hackathon/04-development/index.md)（1コマ1スプリント。27・28・29コマ目の終わりにチェックポイント） |
| 30 | [レビューと発表準備](./hackathon/05-review/index.md) |
| 31 | [最終発表](./hackathon/06-final-presentation/index.md) |

この割り振りでは、毎コマ、そのコマで扱ったページの成果物とレポートを提出させる。アプリ作成課題・アプリ拡張課題では、通常のレポートの代わりに800〜1200字のレポートを書かせる。

### 評価方法の例

上の31コマの割り振りで評価する場合の例です。

| 評価対象 | 内容 |
|---|---|
| 毎回の提出物 | 発表の回を除く各回で、演習の「成果物」と、それについての「レポート」を<SubmissionApp />に提出させる。完了条件を満たしているか、レポートで作ったもの・工夫・つまずきを自分の言葉で説明できているかを確認する（[提出物とレポートの書き方](./report.md)・[レポートの評価の教員向けメモ](./report-teacher-notes.md)） |
| 基本機能編のまとめ | [アプリ作成課題](./basic/15-app-assignment/index.md)で、自分で決めた題材のアプリを新しく作り、その成果物とレポートを提出させる |
| JavaScript カスタマイズ編・REST API・AWS連携編のまとめ | [アプリ拡張課題](./aws/07-app-extension/index.md)で、アプリ作成課題で作ったアプリを拡張し、その成果物とレポートを提出させる |
| 発表 | ハッカソン編の[最終発表](./hackathon/06-final-presentation/index.md) |
| ハッカソンでの個人貢献 | 各回のレポート（自分の担当とやったこと）と、最終発表での担当部分の説明 |

## 学期前の準備チェックリスト

### 基本機能編の開始前

- [ ] 授業専用の kintone 環境を用意し、受講者全員のアカウントを作ってシステム管理者権限を付与する
- [ ] 課題提出アプリを作る。フィールドの例は[アプリ作成と CSV の読み込みの教員向けメモ](./basic/03-introduction/teacher-notes.md)を参照。全編で使うので、最初の授業までに作っておく（課題提出アプリを使わない場合は不要）
- [ ] `site.config.js` に課題提出アプリの URL（`submissionAppUrl`）と kintone のサブドメイン（`kintoneSubdomain`）を設定する（自校用のサイトを公開する場合）
- [ ] [アプリ作成と CSV の読み込み](./basic/03-introduction/index.md)の配布物（台帳の xlsx・CSV、整えた CSV、失敗例の CSV）を `docs/basic/03-introduction/materials/` のスクリプトで作る

### JavaScript カスタマイズ編・REST API・AWS連携編の開始前

- [ ] AWS Academy で Learner Lab のクラスを作り、受講者を登録する
- [ ] Slack ワークスペースを作り、学生1人につき1チャンネル（`#出席番号-備品通知`）を作る。参加用の招待リンクを用意する。名前と URL を `site.config.js` の `slackWorkspaceName`・`slackWorkspaceUrl` に設定する
- [ ] 受講者の PC と授業で使うネットワークで、VS Code・nvm for Windows・Node.js のインストールと、app.slack.com・AWS コンソールへのアクセスができることを1台で試す（VS Code は受講者が事前にインストールしておく前提。詳しくは[Node.js で一括登録](./aws/02-nodejs/teacher-notes.md)・[AWS・Slack の準備](./aws/03-setup/teacher-notes.md)の教員向けメモ）
- [ ] Learner Lab で API Gateway が使えるか、セッション終了中もスケジュール実行が動くかを教員アカウントで確かめる（[Lambda・Webhook・Slack 通知](./aws/04-lambda-webhook/teacher-notes.md)・[定期実行](./aws/05-scheduled/teacher-notes.md)の教員向けメモ）

各ページに固有の準備は、そのページの教員向けメモの「事前準備」に書いてあります。

## 学期末の後片付け

学生には、[最終発表](./hackathon/06-final-presentation/index.md#授業の終わりの後片付け)のページのチェックリストで、自分が作ったもの（EventBridge のスケジュール、kintone の Webhook と API トークン、Lambda 関数と API Gateway）を片付けさせます。ハッカソン編を扱わない場合は、最後に扱うページの終わりに同じチェックをさせてください。教員は次のものを片付けます。

- [ ] 学生のチェックリストが済んだことを確かめる。Lambda 関数や API Gateway を削除させるか、残させるかを決めて伝えておく
- [ ] 各チャンネルの Slack の Incoming Webhook を無効化する（URL を学生に渡しているので、使い終わったら URL を鍵として使えなくする）
- [ ] Learner Lab の利用状況（予算の残り）を確かめ、動き続けているリソースがないかを見る
- [ ] kintone 環境を次の学期も使う場合は、学生のアカウント・権限・アプリの扱い（削除するか残すか）を決める

## site.config.js の設定項目

学校ごとに変える値は、リポジトリ直下の `site.config.js` にまとめてあります。空のままの項目は、どの学校でも通じる一般的な文言で表示されます。

| 項目 | 内容 | 空のときの表示 |
|---|---|---|
| `title`・`navbarTitle`・`tagline` | サイト名・ナビバーの表示名・キャッチコピー | 共通サイトの名前 |
| `url`・`baseUrl` | 公開先の URL（GitHub Pages なら `https://<ユーザー名>.github.io` と `/<リポジトリ名>/`） | ― |
| `organizationName`・`projectName` | GitHub のユーザー名（組織名）とリポジトリ名 | ― |
| `submissionAppUrl` | 課題提出アプリの URL | 「課題提出アプリ」（リンクなし）・「URL は教員から案内されます」 |
| `kintoneSubdomain` | kintone 環境のサブドメイン | `<サブドメイン>.cybozu.com` |
| `slackWorkspaceName`・`slackWorkspaceUrl` | 通知の演習で参加する Slack ワークスペースの名前と URL | 「授業用の Slack ワークスペース」 |

本文では `<SubmissionApp />`・`<SubmissionAppUrl />`・`<KintoneDomain />`・`<SlackWorkspace />` という部品で値を表示しています（`src/components/SiteValue.js`）。コードブロックの中の `<サブドメイン>` などは、学生が自分の値に書き換える場所として、伏せ字のまま残してあります。

## 自校用のサイトを公開する

共通の公開サイトをそのまま使ってもかまいません（課題提出アプリの URL などは授業で伝えてください）。自校の値を表示したサイトを公開したい場合は、次の手順で作れます。

1. GitHub でこのリポジトリを fork する。
2. `site.config.js` を書き換える（`url`・`baseUrl`・`organizationName`・`projectName` は fork 先に合わせる）。
3. fork したリポジトリの「Settings」→「Pages」で、Source を「GitHub Actions」にする。
4. main ブランチに push すると、`.github/workflows/deploy.yml` によってビルドされ、GitHub Pages に公開される。

上流（このリポジトリ）の更新は、GitHub の「Sync fork」で取り込めます。学校ごとの値を `site.config.js` だけに書いておけば、取り込むときに衝突しにくくなります。

## 前提が違う場合

- **人数**：ハッカソン編のチーム数や発表時間の調整は、[チームづくり](./hackathon/01-team-building/teacher-notes.md)・[レビューと発表準備](./hackathon/05-review/teacher-notes.md)・[最終発表](./hackathon/06-final-presentation/teacher-notes.md)の教員向けメモを参照。
- **出席番号**：アプリ名やチャンネル名の命名規則に使う「出席番号」は、学籍番号など受講者の間で重複しない番号なら何でもよい。
- **Mac の PC**：学生向けページは Windows の手順（nvm for Windows・PowerShell・`curl.exe`）で書いてある。Mac の場合は、Node.js は nvm（または公式インストーラー）、ターミナルは標準の「ターミナル」、`curl.exe` は `curl` に読み替える。
- **Slack 以外のチャットツール**：Microsoft Teams などにも Incoming Webhook に当たる仕組みがあり、Lambda から JSON を POST する流れは同じ。ただし送る JSON の形と、Webhook URL の発行手順が違うので、[Lambda・Webhook・Slack 通知](./aws/04-lambda-webhook/index.md)・[定期実行](./aws/05-scheduled/index.md)・[外部データ連携](./aws/06-pipeline/index.md)の雛形を書き換える必要がある。
- **AWS Academy を使わない場合**：通常の AWS アカウントでも演習はできるが、`LabRole` の代わりに Lambda 用の実行ロールを作り、予算アラートを設定するなど、学生向けページの「[AWS を使うときの共通ルール](./aws/03-setup/index.md#aws-を使うときの共通ルール)」を書き換える必要がある。

## 天気予報 API について

[外部データ連携](./aws/06-pipeline/index.md)では、授業用の天気予報 API（`https://weather-forecast.kappa-as.com`）を使います。授業の前日と当日の朝に、`/healthz` が `{"status": "ok"}` を返すことを確かめてください。止まっている場合は、JSON の形が同じ本家の天気予報 API（`https://weather.tsukumijima.net/api/forecast/city/`）に差し替えれば、ほかのコードはそのまま動きます。詳しくは[外部データ連携の教員向けメモ](./aws/06-pipeline/teacher-notes.md)を参照してください。
