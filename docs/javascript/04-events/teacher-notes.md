---
draft: true
title: 教員向けメモ：カスタマイズ入門（イベント）
---

# 教員向けメモ：カスタマイズ入門（イベント）

### 事前準備

- アプリ設定画面からの JS ファイルのアップロードが実際に動作することを、教員用 PC で事前に確認しておく。VS Code は[開発者ツールと VS Code](../01-setup/index.md)で全員インストール済みの前提。終わっていない学生がいれば、先に済ませておく。
- kintone のアプリ管理画面から「JavaScript / CSS でカスタマイズ」を開き、ブラウザの開発者ツール（ネットワークタブ）で kintone がレコード一覧取得時にどんな REST API を呼んでいるかを事前に一度確認しておく。
- 一覧画面の通信をネットワークタブで開き、学生ページの講義①の説明（Fetch/XHR で絞る、プレビューで JSON が見える）と実際の画面が合っているか確かめておく。画面用の通信の URL（`/k/api/…` など）がどんな形かも見ておく。ボタン名や項目名が違っていれば、学生ページを直す。
- 教員用アプリに解答例をアップロードし、一覧（表形式・カレンダー形式）／詳細／編集／「状態」の変更／保存／［再利用］で、各ログが学生ページの説明どおり出るかを確かめておく。特に次の点は実画面で確認し、違っていれば学生ページを直す。
  - カレンダー形式のビューでの `event.viewType` と `event.records` の形（表形式の配列ではなく、日付をキーにしたオブジェクトになる想定。`event.records.length` が `undefined` になる。発展課題で使う）
  - 課題6の8フィールドの `.value`。値をすべて入れたレコードと、ほとんど空のレコードの両方で確かめ、下の「課題6の想定解答」と違えば直す。特に、空の日付・計算フィールドが `''` か `null` か、空のテーブルが `[]` か空の1行入りか
- 学生のアプリに「付属品」テーブル（[テーブル](../../basic/11-tables/index.md)）と「付属品の合計金額」があるかを確かめておく。ない学生は、表のその行を空欄にしてよいことにする
- JS ファイルのアップロードは、初学者向けにアプリ設定画面からの手動アップロードに統一する。`kintone-customize-uploader` などのツールは、慣れてきた学生への発展として紹介するにとどめる。

### デモの流れ

1. 冒頭で、基本機能編では画面操作だけでアプリを作ってきたことを一言振り返る。続いて、レコード一覧画面を開いた状態で開発者ツールのネットワークタブを見せ、「今まで触ってきたkintoneの画面の裏側では、実はこういうAPI通信が行われている」ことを見せる。JSONレスポンスの中身を実際に開いて見せると効果的。学生ページの講義①は、このデモをあとから自分で再現できるように書いてある。
2. 学生ページの講義②③を画面に映して説明する。イベントの考え方は「○○したときに、この関数を呼んでね、と kintone に頼んでおく」という言い方で伝える。学生ページにイベント名の一覧は載せていないので、cybozu developer network のイベントのページを画面で一度開き、イベント名と `event` で受け取れるものの探し方を見せる。全部覚えさせず、「調べ方」を伝えることを優先する。
3. 準備と課題1・2を全員で。教員画面でアップロードからコンソールを開くところまで一緒に行い、課題1の件数表示までは画面を見せながら書く。
4. 課題3〜5を各自で。使うイベントは各自 cybozu developer network で調べ、`kintone.events.on(…)` から書かせる。1つ書くたびにアップロードして確かめるよう声をかける。
5. 課題6を各自で。表を埋めさせ、問いに答えさせる。机間巡視では、計算フィールドが文字列であること、`[]` は空でも `if` で真になること（→ 文字列の「貸出者」は `!value` で空を判定できるが、配列の「借りる人」は `value.length === 0` が必要。[自動入力・入力チェック](../05-auto-input/index.md)の入力チェックや、[アプリ拡張課題](../../aws/07-app-extension/index.md)で自分のアプリのユーザー選択を判定するときに効いてくる）に気づいているかを見る。

### 解答例

```js
(() => {
  'use strict';

  const userName = kintone.getLoginUser().name;
  const log = (event, ...values) => console.log(`[${userName}] [${event.type}]`, ...values);

  kintone.events.on('app.record.index.show', (event) => {
    log(event, 'ビュー名:', event.viewName, '種類:', event.viewType);
    log(event, 'レコード件数:', event.records.length);
    event.records.forEach((record) => {
      log(event, '備品名:', record['備品名'].value);
    });
    return event;
  });

  kintone.events.on('app.record.detail.show', (event) => {
    log(event, 'レコード番号:', event.recordId);
    log(event, '備品名:', event.record['備品名'].value, '状態:', event.record['状態'].value);
    // 課題6
    console.log(event.record);
    log(event, typeof event.record['付属品の合計金額'].value);
    return event;
  });

  kintone.events.on(['app.record.create.show', 'app.record.edit.show'], (event) => {
    if (event.type === 'app.record.create.show') {
      log(event, '追加画面です', '再利用:', event.reuse);
    } else {
      log(event, '編集画面です');
    }
    return event;
  });

  kintone.events.on(['app.record.create.submit', 'app.record.edit.submit'], (event) => {
    log(event, '保存する備品名:', event.record['備品名'].value, '状態:', event.record['状態'].value);
    return event;
  });

  kintone.events.on(['app.record.create.submit.success', 'app.record.edit.submit.success'], (event) => {
    log(event, '保存したレコード番号:', event.recordId);
    return event;
  });

  kintone.events.on(['app.record.create.change.状態', 'app.record.edit.change.状態'], (event) => {
    log(event, '変わったあとの状態:', event.changes.field.value);
    return event;
  });
})();
```

#### 課題6の想定解答

| フィールド名 | 型 | 値を入れたときの `.value`（想定） | 空のときの `.value`（想定） | 気づいてほしいこと |
|---|---|---|---|---|
| 備品名 | 文字列（1行） | `'バスケットボール'` | `''` | 基本の形 |
| 状態 | ドロップダウン | `'良好'` | `''` | 選んだ選択肢の文字列 |
| 返却予定日 | 日付 | `'2026-11-10'` | `''`（要確認） | `'YYYY-MM-DD'` の文字列。`Date` ではない |
| 付属品の合計金額 | 計算 | `'1200'`（`typeof` は `string`） | `''`（要確認） | 数値の計算結果でも文字列 |
| 貸出者 | ルックアップ | `'1001'`（部員番号） | `''` | 同じ部員を表すのに、借りる人（配列）と違って文字列 |
| 借りる人 | ユーザー選択 | `[{ code: 'taro', name: '山田 太郎' }]` | `[]` | オブジェクトの配列 |
| 作成者 | 作成者 | `{ code: 'taro', name: '山田 太郎' }` | （空にならない） | 同じユーザーでも配列ではない |
| 付属品 | テーブル | `[{ id: '123', value: { 付属品名: { type, value }, 数量: { type, value: '2' }, … } }]` | `[]` か、空の1行（要確認） | 行の配列で、行ごとにさらに `value` がある入れ子 |

- 「要確認」の値は、事前準備で実画面で確かめて、この表を直す。
- 問いの想定解答：
  - 計算フィールドは文字列。`'1200' + 300` は `'1200300'` になる（足し算でなく文字列の連結）。`Number()` で数値にしてから計算する
  - 借りる人は**配列**（複数人を選べる）、作成者は**オブジェクト1つ**（作成者は必ず1人）
  - `[]` は空でも `if` で真になるので、`if (value)` では空を判定できない。配列は `value.length === 0` で確かめる。[自動入力・入力チェック](../05-auto-input/index.md)で判定する「貸出者」はルックアップ（文字列）なので `!value` で判定できるが、「借りる人」（配列）で判定しようとすると、この違いでつまずく
  - 貸出者は文字列（部員番号）、借りる人はオブジェクトの配列。ルックアップは「キーの値」だけを持ち、コピー先の「借りる人」にユーザーの情報が入る
  - 数量は `event.record['付属品'].value[0].value['数量'].value`。`value` が3回出てくる

#### 発展課題（カレンダー形式のビュー）の補足

- `viewType` が `calendar` になり、`event.records` が日付ごとのオブジェクトになるので、件数は `undefined` と表示される。
- `forEach` でエラーになる学生がいれば、「ビューの種類によって `event` の形が変わる」ことの実例として取り上げる（`event.viewType === 'list'` のときだけ処理する、で直せる）。

### 話す際のポイント

- 「これから作るのはこの通信を自分でコントロールするプログラム」という位置づけを明確に伝える。ここで結ぶ糸が、後の[REST API](../../aws/01-rest-api/index.md)・[Webhook](../../aws/04-lambda-webhook/index.md)につながる。
- これまでのコンソール練習と、このページの「ファイルに書いて kintone にアップロードする」の違いを明確にする。
- よくあるつまずき：
  - JS をアップロードしたのに動かない → アプリの「アプリを更新」ボタンの押し忘れ、ブラウザのキャッシュ（スーパーリロード）を疑う
  - ログが出ない（エラーも出ない） → イベント名の打ち間違い。存在しないイベント名でもエラーにならない。追加・編集の片方しか登録していない場合も、もう片方の画面では何も出ない
  - 課題5が動かない → イベント名のフィールドコード（`状態`）がアプリの設定と違う。フィールドコードとフィールド名を混同していないかも確認する
  - `Cannot read properties of undefined (reading 'value')` → `record['備品名']` のフィールドコードの打ち間違い
  - カレンダー形式のビューで件数が `undefined`、または `forEach` でエラー → 想定どおり。発展課題の題材にする
  - 課題6で、コンソールの `{…}` の中身が見えない → ▶ を順にクリックして展開する。テーブルは `付属品` → `value` → `0` → `value` の順に開く
  - モバイル版の画面で開いている → PC 用ファイルは動かない
- 早く終わった学生をペア役に回せるよう、机間巡視の順路を決めておく（想定の9名程度なら全員の画面を一巡できる）。
