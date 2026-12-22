---
draft: true
title: 教員向けメモ：Lambda・Webhook・Slack 通知
---

# 教員向けメモ：Lambda・Webhook・Slack 通知

### 事前準備

- 学生ページの「講義」は、下の「デモの流れ」のデモ・講義をあとから読み返せるように書いてある。授業前に一度読み、AWS コンソール・kintone・Slack の画面の項目名・ボタン名が学生ページと違っていれば、学生ページを直す（表記は変わりやすい）。
- 受講者は AWS 初学者の想定。このページは Lambda を初めて触る回として進める。受講者が別の授業で AWS を学んだことがある場合も、多くは座学中心で Lambda を自分で作った経験はないので、「振り返り」として飛ばさずに手を動かさせる。
- 全員が[AWS・Slack の準備](../03-setup/index.md)で Learner Lab を「Start Lab」できたか（そのページの成果物）を確認しておく。できなかった学生は、このページに入るまでに必ず解決しておく。環境が使えない学生がいると、その学生はこのページ以降すべて止まる。
- 実行ロールの選択画面で `LabRole` を選ばないとエラーになる。スクリーンショット付きの手順を画面に映せるよう準備しておく。
- **Learner Lab で API Gateway が使えるかを、教員アカウントで必ず事前に確認する**（最新のラボ内 Readme のサービス一覧も確認）。使えない場合は、演習③の手順1〜2を以下に差し替える。
  - Lambda の「設定」タブ →「関数 URL」→「関数 URL を作成」、認証タイプ「NONE」で作成し、表示された URL を Webhook の送信先にする。Lambda のコードは同じものがそのまま動く。
- あわせて、Lambda の「トリガーを追加」から作った HTTP API について、(1) エンドポイント URL がどんな形になるか（`/default/関数名` のようにステージ名が入ることがある）、(2) 自動デプロイが有効になっているか、を実機で確認しておく。
- 授業用の Slack ワークスペースと、学生1人につき1チャンネル（例：`#05-備品通知`）は、[AWS・Slack の準備](../03-setup/index.md)で準備・参加済み。このページを扱う日までに、各チャンネルの Incoming Webhook URL を発行しておく。配布は個別に（URL を知っていれば誰でも投稿できるため、全体チャットには貼らない）。
- Incoming Webhook の URL は、発行したときに選んだ1つのチャンネルに固定される（送る JSON でチャンネルは変えられない）。そのため、学生の人数分の URL を発行する。手順の目安は次のとおり。Slack の画面の項目名は変わりやすいので、授業前に確かめる。
  1. api.slack.com/apps で Slack アプリ（例：「備品通知」）を1つ作り、授業用ワークスペースに対して Incoming Webhooks を有効にする。
  2. 「Add New Webhook to Workspace」を押し、学生のチャンネルを1つ選んで許可する。これを人数分くり返す（1つのアプリに、チャンネルごとの Webhook をいくつも追加できる）。
  3. 発行した URL と出席番号の対応表を手元に残し、個別に配る。配り間違えると、ほかの学生のチャンネルに通知が届く。
- ステータス更新時に Webhook の本文へどのような形でステータスと「借りる人」が入るかを、教員の Lambda の CloudWatch Logs で事前に確認しておく（雛形のヒント `webhook.record.ステータス.value`・`webhook.record.借りる人.value[0].name` が実際の形と合っているか）。あわせて、`action`・`status`・`nextStatus` が本文に入っているか、「更新者」（`webhook.record.更新者.value.name`）がアクションを押した人になっているかも確かめる（解答例の補足と、[アプリ拡張課題](../07-app-extension/index.md)の「誰が何をしたか」で使う）。
- 発展課題（修理依頼アプリからの通知）を試す学生のために、修理依頼アプリの Webhook 本文に「依頼内容」が入ることも確認しておく。
- 講義②の6（Lambda Web Functions の紹介）は、Learner Lab で使えることを確認済み（2026年12月）。学生ページのコードで kintone の Webhook を受けてログが出るところまでデモする。2026年10月発表の新機能なので、画面名（「Web Functions」「Create Web Function」「Endpoints」など）と、実行ロールに `LabRole` を選ぶ場所（「Additional configurations」）は授業前に確かめる。

### デモの流れ

| 段階 | 内容 |
|---|---|
| 全体像 | 学生ページ冒頭の図（kintone → Webhook → API Gateway → Lambda → Slack）を示し、このページで1つずつ組み立てていくことを伝える。完成版の Slack 通知を教員の環境で先に動かして見せると、ゴールが伝わりやすい |
| Lambda（演習①・②） | Lambda 関数の作成とテスト実行を、教員が画面を映しながら学生と同時に進める（デモを見せてから各自でやらせるより、初学者には同時進行の方がはぐれにくい）。続けて講義①（`handler`・`event`・戻り値）を説明し、CloudWatch Logs がこの後のページで頻繁に使う動作確認手段であることを強調する |
| Webhook と API Gateway（講義②） | Webhook を REST API と対比させて説明する（「聞きに行く」と「知らせてくる」）。届く JSON の `type`・`record` を、演習②のテストイベントと見比べさせる。API Gateway を「Lambda の受付窓口」としてたとえ、kintone（呼ぶ側）→ API Gateway（窓口）→ Lambda（処理）の図を描く。[REST API](../01-rest-api/index.md)で使った kintone の REST API のエンドポイントと同じ考え方であることにも触れる |
| 参考：Lambda Web Functions（講義②の6、5分程度） | 「URL（窓口）が最初から付いた Lambda」として、API Gateway + Lambda の図と並べて見せる。コードは演習②と比べ、「`handler` の代わりにサーバーを起動しておく」「`event.body` の代わりにリクエストから本文を読む」の2点だけ押さえる。演習では使わないことをはっきり伝える |
| 演習③ | トリガーの追加から、kintone の Webhook の設定画面（講義②の5）でエンドポイント URL を登録してレコードを追加し、ログが出るまでを通しで見せてから、各自で行わせる |
| Slack（講義③） | Slack Incoming Webhooks の URL の発行場所を見せ、Lambda から Slack へメッセージを送信する様子を見せる。「Webhook URL に POST するだけで通知が送れる」というシンプルさを強調する。URL を個別に配る |
| 演習④ | 環境変数の設定と、ステータスごとのメッセージ作り。ペアで「申請する」「貸し出す」「返却する」を進めさせる |

### 解答例

#### 演習②

```js
console.log('備品名:', webhook.record.備品名.value);
```

#### 演習④

```js
if (String(webhook.app?.id) !== KINTONE_APP_ID) {
  console.log('想定していないアプリからのデータなので、通知しません。アプリ ID:', webhook.app?.id);
  return { statusCode: 200, body: 'skip' };
}
const itemName = webhook.record.備品名.value;

let message = '';
if (webhook.type === 'ADD_RECORD') {
  message = `新しい備品が登録されました: ${itemName}`;
} else if (webhook.type === 'UPDATE_STATUS') {
  const status = webhook.record.ステータス.value;
  const borrower = webhook.record.借りる人.value[0]?.name ?? '（借りる人が空）';
  if (status === '申請中') {
    message = `${borrower}さんから貸出申請: ${itemName}`;
  } else if (status === '貸出中') {
    message = `貸し出しました: ${itemName}`;
  } else if (status === '貸出可能') {
    message = `貸出可能になりました: ${itemName}`;
  } else {
    message = `ステータスが変わりました: ${itemName} → ${status}`;
  }
}
if (message === '') {
  return { statusCode: 200, body: 'skip' };
}
```

- 上記のように、想定外のアプリ・想定外の `type` のときは Slack に送らずに終える処理まで書けていれば十分。
- アプリの確認（講義④）：Webhook の本文の `app.id` が文字列か数値かを、事前準備の CloudWatch Logs で確かめておく。雛形では `String(…)` でそろえているので、どちらでも動く。`app` のない演習②のテストイベントで「通知しない」ログが出ることを、学生に確かめさせる。想定外の呼び出しに `403` などを返す書き方もあるが、通知しない場合を `skip` にそろえた方が初学者にはログが読みやすいので、`200` にしている。
- 環境変数 `KINTONE_APP_ID` を設定し忘れると、すべての通知が `skip` になる。「何も届かない」学生は、まずログの「通知しません。アプリ ID: …」を確かめさせる。
- 雛形の最後の `try`〜`catch` と `sendSlack` は配布済み。わざと環境変数 `SLACK_WEBHOOK_URL` の値の末尾を1文字消して動かし、CloudWatch Logs に「通知に失敗しました（ステータス 4xx）」が出ることを見せると、「`fetch` はエラーでも例外を投げない」「だから `response.ok` を確かめる」が実感できる（見せたあとは値を戻す）。ステータスの番号は Slack の返し方によるので、事前に確かめておく。
- kintone の Webhook は、送信先がエラーを返しても送り直さない。失敗したかどうかは CloudWatch Logs で確かめる、と説明する。
- 「貸出可能」には、返却・却下・登録する のどれでも入る。kintone のヘルプでは、ステータスの更新の本文に、押したアクション（`webhook.action.value`）・前のステータス（`webhook.status.value`）・新しいステータス（`webhook.nextStatus.value`）も入ることになっている（事前準備で実際のログを確かめる）。どのアクションで来たかまで分けたい学生には、CloudWatch Logs で本文全体を見て、これを探させる発展として扱う。
- 発展課題の解答例：アプリの確認を `const appId = String(webhook.app?.id); if (appId !== KINTONE_APP_ID && appId !== process.env.REPAIR_APP_ID) { … skip … }` に変え、`type` で分ける前に `` if (appId === process.env.REPAIR_APP_ID) { message = `修理依頼: ${itemName}（${webhook.record.依頼内容.value}）`; } `` のように分岐する。修理依頼アプリには「借りる人」がないので、`webhook.record.借りる人` を読む処理より先に判定する。

### 話す際のポイント

#### Lambda（講義①・演習①②）

- **Lambda のコードは「Deploy」ボタンを押さないと反映されない**。テストしても結果が変わらない学生は、ほぼこれが原因。
- テストイベントの `body` が「JSON の中に、文字列になった JSON が入っている」形なのは、API Gateway 経由で届くときと同じ形にするため。初学者には分かりにくいので、「封筒（event）の中に手紙（body）が入っている」のようにたとえて説明する。
- 全員のリージョンが `us-east-1` になっているかを確認する。別リージョンに作ると「関数が消えた」と勘違いする原因になる。
- 早く終わった学生には、テストイベントの `type` を `UPDATE_RECORD` に変えて実行し、ログが変わることを確かめさせる。

#### Webhook と API Gateway（講義②・演習③）

- 自動デプロイが有効なステージなら、API の変更は自動で反映される（事前確認で有効だと確かめておく）。Lambda のコードの方は「Deploy」を押さないと反映されないことは、引き続き注意させる。
- API エンドポイントの URL には、ステージ名と Lambda 関数名のパス（例：`/default/05-kintone-webhook`）が付く。パスまで含めてコピーしないと届かないので、「トリガー欄の URL をそのままコピー」と指示する。
- 演習②のテストイベントで動いていたなら、届かない原因はほぼ「URL の誤り」か「Webhook が有効になっていない」のどちらか。
- セキュリティ「オープン」の API は誰でも呼べる状態になっている。URL を人に見せない・公開しないよう伝える。
- Webhook の設定後、レコードを追加してから届くまで数秒〜数十秒のタイムラグがあることを先に伝えておく。伝えていないと「動いていない」と勘違いする学生が出やすい。
- ログが出たら、届いた JSON で `record.備品名.value` のようにどうたどれば値を取り出せるかを、CloudWatch Logs を見ながら一緒に読む。演習④でこの JSON からメッセージを作る。
- 演習③で「レコードの編集」も条件に入れているのは、演習④の雛形が編集でも届く前提で書かれているため。

#### Lambda Web Functions（講義②の6）

- Web Functions の登場に合わせて、従来の Lambda は「Lambda Event Functions」に改称された（名前だけで、コードや設定の変更は不要）。学生が AWS のドキュメントや画面で「Event Functions」を見て混乱しないよう触れておく。
- 演習を API Gateway で行う理由は、「トリガーをきっかけに関数が動く」という Lambda の基本の形（[定期実行](../05-scheduled/index.md)も同じ形）を学ぶため、と説明する。Web Functions は Learner Lab でも使えるので、演習④まで終わった学生には試させてよい。
- 違いの要点は「窓口が別（API Gateway）か内蔵か」と「呼ばれるたびに動く関数か、待ち受け続けるサーバーか」。課金も、Web Functions は CPU が実際に動いた時間とメモリに対してかかる（待ち時間には CPU 分がかからない）。
- Web Functions のログは CloudWatch Logs のロググループ `/aws/lambda/web/関数名` に出る（Event Functions の `/aws/lambda/関数名` とは場所が違う）。デモでログを見せるときに注意する。
- 「Application-managed authentication」は Lambda 側で認証しない設定（誰でも呼べる）。本番で Webhook を受けるなら送り主を確かめる必要があることは、講義④で扱う。

#### 公開した窓口を守る（講義④）

- 演習で書くのは「届いた中身を確かめる」（アプリと `type`）だけ。表のほかの行は知識として紹介し、深入りしない。
- 「送り主を確かめる」で、kintone の Webhook が署名や独自ヘッダーを付けられるかは、学生ページでは断定していない。説明する場合は、授業前に kintone のヘルプで現在の仕様を確かめる。
- アプリ ID の確認は、送り主の確認の代わりにはならない（アプリ ID は秘密ではなく、誰でも同じ形のデータを作れる）。「間違って届いたデータで、変な通知を流さない」ための確認だと説明する。

#### Slack 通知（講義③・演習④）

- Slack の URL をコードに直接書かず環境変数に置く理由（コードは提出したり人に見せたりするもの）を伝える。環境変数は関数ごとに設定するので、[定期実行](../05-scheduled/index.md)で新しい関数を作ったときも設定が要ることを予告しておく。
