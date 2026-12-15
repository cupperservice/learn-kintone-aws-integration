---
draft: true
sidebar_position: 99
title: 教員向け導入ガイド
---

# 教員向け導入ガイド

この教材を自分の授業で使う教員のためのガイドです。このページと各コマの「教員向けメモ」（`teacher-notes.md`）は `draft: true` にしてあるので、`pnpm start` の開発サーバーでは表示されますが、公開サイト（`pnpm build` の出力）には含まれません。GitHub 上で直接読むこともできます。

## 授業の前提

| 項目 | 前提 |
|---|---|
| 時間 | 90分 × 28コマ（基本機能編 10・カスタマイズ・AWS連携編 9・ハッカソン編 9） |
| 人数 | 9名程度を想定（ハッカソン編は3人1組）。人数が多い場合の調整は各コマの教員向けメモに書いてある |
| 受講者 | JavaScript・AWS ともに初学者でよい |
| kintone | 授業専用の環境。受講者全員にシステム管理者権限を付与する |
| AWS | AWS Academy Learner Lab（リージョン `us-east-1`、IAM ロール `LabRole`）。カスタマイズ・AWS連携編コマ7以降で使う |
| PC | Windows。VS Code・nvm for Windows・Node.js をインストールでき、インストールしたものが次の授業でも残ること |
| 通知先 | Slack（ブラウザ版でよい）。学生1人につき1チャンネル |

学生向けページの手順は、この前提に合わせて書いてあります。前提が違う場合の差し替え方は、下の「前提が違う場合」を参照してください。

## 学期前の準備チェックリスト

### 基本機能編の開始前

- [ ] 授業専用の kintone 環境を用意し、受講者全員のアカウントを作ってシステム管理者権限を付与する
- [ ] 課題提出アプリを作る。フィールドの例は[基本機能編コマ1の教員向けメモ](./basic-project/01/teacher-notes.md)を参照。全ブロックで使うので、最初の授業までに作っておく
- [ ] `site.config.js` に課題提出アプリの URL（`submissionAppUrl`）と kintone のサブドメイン（`kintoneSubdomain`）を設定する（自校用のサイトを公開する場合）
- [ ] 基本機能編コマ1の配布物（備品台帳の xlsx・失敗例の CSV）を `docs/basic-project/01/materials/` のスクリプトで作る

### カスタマイズ・AWS連携編の開始前

- [ ] AWS Academy で Learner Lab のクラスを作り、受講者を登録する
- [ ] Slack ワークスペースを作り、学生1人につき1チャンネル（`#出席番号-備品通知`）を作る。参加用の招待リンクを用意する。名前と URL を `site.config.js` の `slackWorkspaceName`・`slackWorkspaceUrl` に設定する
- [ ] 受講者の PC と授業で使うネットワークで、VS Code・nvm for Windows・Node.js のインストールと、app.slack.com・AWS コンソールへのアクセスができることを1台で試す（詳しくは[コマ1の教員向けメモ](./customize-and-aws/01/teacher-notes.md)）
- [ ] Learner Lab で API Gateway が使えるか、セッション終了中もスケジュール実行が動くかを教員アカウントで確かめる（[コマ7](./customize-and-aws/07/teacher-notes.md)・[コマ8](./customize-and-aws/08/teacher-notes.md)の教員向けメモ）

各コマに固有の準備は、そのコマの教員向けメモの「事前準備」に書いてあります。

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

- **人数**：ハッカソン編のチーム数や発表時間の調整は、[ハッカソン編コマ1](./hackathon/01/teacher-notes.md)・[コマ8](./hackathon/08/teacher-notes.md)・[コマ9](./hackathon/09/teacher-notes.md)の教員向けメモを参照。
- **出席番号**：アプリ名やチャンネル名の命名規則に使う「出席番号」は、学籍番号など受講者の間で重複しない番号なら何でもよい。
- **Mac の PC**：学生向けページは Windows の手順（nvm for Windows・PowerShell・`curl.exe`）で書いてある。Mac の場合は、Node.js は nvm（または公式インストーラー）、ターミナルは標準の「ターミナル」、`curl.exe` は `curl` に読み替える。
- **Slack 以外のチャットツール**：Microsoft Teams などにも Incoming Webhook に当たる仕組みがあり、Lambda から JSON を POST する流れは同じ。ただし送る JSON の形と、Webhook URL の発行手順が違うので、コマ7・8の雛形を書き換える必要がある。
- **AWS Academy を使わない場合**：通常の AWS アカウントでも演習はできるが、`LabRole` の代わりに Lambda 用の実行ロールを作り、予算アラートを設定するなど、学生向けページの「AWS を使うコマの共通ルール」を書き換える必要がある。

## 天気予報 API について

カスタマイズ・AWS連携編コマ8では、授業用の天気予報 API（`https://weather-forecast.kappa-as.com`）を使います。授業の前日と当日の朝に、`/healthz` が `{"status": "ok"}` を返すことを確かめてください。止まっている場合は、JSON の形が同じ本家の天気予報 API（`https://weather.tsukumijima.net/api/forecast/city/`）に差し替えれば、ほかのコードはそのまま動きます。詳しくは[コマ8の教員向けメモ](./customize-and-aws/08/teacher-notes.md)を参照してください。
