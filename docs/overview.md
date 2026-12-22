---
sidebar_position: 1
slug: /
---

# この教材について

## 概要

kintone はサイボウズ社が提供するクラウド型業務アプリ構築プラットフォームです。  
この教材では、kintone を活用してノーコード・ローコードによるシステム開発の基礎を学びます。

機能のリファレンスとしては [kintone ヘルプ](https://jp.kintone.help/k/ja/) を、JavaScript カスタマイズや REST API など開発者向けの情報については [cybozu developer network](https://cybozu.dev/ja/kintone/getting-started/) を随時参照しますが、この教材ではヘルプを読むだけでは得られない「自分たちの困りごとを実際に解決する」経験を重視します。

## 学習目標

kintone を使用して以下を学習します。

- kintone の基本機能を使い、業務アプリを構築できる
- JavaScript / REST API / Webhook を使って kintone をカスタマイズ・拡張できる
- AWS のサービスと kintone を連携させ、システム間連携の考え方を理解する
- 自分たちで見つけた課題に対して、企画から開発・発表までを自走して行える

### 前提知識

JavaScript の基礎（変数・関数・配列・条件分岐・JSON・非同期処理）と、ブラウザの開発者ツール・VS Code の基本操作は、前提知識として扱い、この教材では説明しません（詳しくは [2. JavaScript カスタマイズ編の前提知識](./javascript/index.md#前提知識)）。AWS は初学者であることを想定し、[Lambda・Webhook・Slack 通知](./aws/04-lambda-webhook/index.md) で Lambda の作成・テスト実行といった最初の一歩から進めます。

### 授業環境

| 項目 | 内容 |
|---|---|
| kintone | 授業専用の共有環境。受講者全員にシステム管理者権限を付与する。アプリは各自の個人スペースに作成する（命名規則は [基本機能編](./basic/index.md) を参照） |
| AWS | AWS Academy Learner Lab（リージョンは `us-east-1` に固定、IAM ロールは既存の `LabRole` を使用） |
| プログラミング言語 | JavaScript に統一（kintone カスタマイズ・Node.js スクリプト・Lambda すべて） |
| PC | Windows PC（VS Code・Node.js などをインストールでき、インストールしたものが次の授業でも残ること）。VS Code は受講前にインストールしておく。Node.js は [Node.js で一括登録](./aws/02-nodejs/index.md) でインストールする |
| 通知先 | <SlackWorkspace />（1人1チャンネル） |
| 課題提出アプリ | 提出物の提出先の例。kintone 上に教員が用意する（<SubmissionAppUrl />）。提出のタイミングと方法は教員が指示する |

## 全体構成

教材は4つの編に分かれています。各編はテーマごとのページでできていて、各ページの冒頭の「前提」に、先に終えておくページを書いています。後の編に進むほど、学習者自身の裁量と AWS との接続が増えていきます。どのページを何回の授業で扱うかは、教員が決めます。

| 編 | ページ数 | 狙い |
|---|---|---|
| [1. 基本機能編](./basic/index.md) | 14 | 部活動・サークルの備品貸出管理など、身近な題材のアプリをクラス全体で作りながら kintone の標準機能を一通り習得する。最後に、自分で決めた題材のアプリを一から作る |
| [2. JavaScript カスタマイズ編](./javascript/index.md) | 7 | JavaScript で、kintone の画面に自動入力・入力チェック・ボタン・日数の表示・独自の一覧などを加え、別のアプリに履歴を残す |
| [3. REST API・AWS連携編](./aws/index.md) | 7 | REST API・Webhook を学び、AWS（Lambda、API Gateway、EventBridge など）と連携させて通知や外部データ連携を作る。最後に、自分のアプリを拡張する |
| [4. ハッカソン・課題解決編](./hackathon/index.md) | 6 | 学習者自身が選んだ「困りごと」を題材に、3人1組のチームで企画・開発・発表を行う |

提出物とレポートについては、[提出物とレポートの書き方](./report.md)を参照してください。
