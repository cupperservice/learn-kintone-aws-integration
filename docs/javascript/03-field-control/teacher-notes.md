---
draft: true
title: 教員向けメモ：入力中の画面の制御
---

# 教員向けメモ：入力中の画面の制御

### 事前準備

- 解答例（下）を教員のアプリで動かし、次の点を確かめる。学生ページの説明と違っていたら直す。
  - `app.record.detail.show` で `setFieldShown` を呼ぶと、詳細画面でも修理メモが出し分けられること
  - `app.record.create.change.状態`（ドロップダウン）で、選んだ瞬間に表示が切り替わること
  - `app.record.create.submit`・`app.record.edit.submit` で `event.error` を入れると、画面の上にメッセージが出て保存が止まること（ヘルプのイベントのページには `event.error` が明記されていないので、必ず実機で確かめる。動かない場合は、`event.record['修理メモ'].error` に入れる書き方に学生ページを変える）
  - 「修理メモ」にフィールドのアクセス権（Everyone は閲覧だけ）を付けたとき、一般部員役のユーザーで「要修理」に変えようとするとどうなるか（状態の編集もできないはずなので、この組み合わせは起きないことを確かめる）
- 一覧のインライン編集で「状態」を「要修理」に変えた場合は、このページのチェックが働かない（一覧のイベント `app.record.index.edit.submit` は登録していない）。質問が出たら、発展として一覧のイベントも足せば防げると答える。

### デモの流れ

1. 困りごとを確認したあと、講義①の `setFieldShown` をコンソールで1行ずつ実行し、修理メモが消えたり出たりする様子を見せる（編集画面で実行する）。
2. 「画面を開いたとき」と「状態を変えたとき」の両方が必要なことを、片方だけ登録した状態で見せる（開いたときだけ → 変えても切り替わらない、変えたときだけ → 開いた直後は出たまま）。
3. 講義②の caution を必ず説明する。画面で隠しても REST API からは変えられることを、[REST API](../../aws/01-rest-api/index.md)の予告として話す。

### 解答例

```js
  const showRepairMemo = (record) => {
    kintone.app.record.setFieldShown('修理メモ', record['状態'].value === '要修理');
  };

  kintone.events.on(['app.record.create.show', 'app.record.edit.show', 'app.record.detail.show'], (event) => {
    showRepairMemo(event.record);
    if (event.type === 'app.record.edit.show') {
      event.record['管理番号'].disabled = true;
    }
    return event;
  });

  kintone.events.on(['app.record.create.change.状態', 'app.record.edit.change.状態'], (event) => {
    showRepairMemo(event.record);
    return event;
  });

  kintone.events.on(['app.record.create.submit', 'app.record.edit.submit'], (event) => {
    const record = event.record;
    if (record['状態'].value === '要修理' && !record['修理メモ'].value) {
      event.error = '要修理のときは、修理メモに壊れているところを書いてください';
    }
    return event;
  });
```

- 発展課題1：`app.record.edit.show` で `record['ステータス'].value === '貸出中'` なら `record['借りる人'].disabled = true`。
- 発展課題2：隠しても値は残る。空にしたいなら、変更イベントで「要修理」以外になったときに `event.record['修理メモ'].value = ''` を入れて `event` を返す（変更イベントでは値の書き換えができる）。

### よくあるつまずき

- **フィールドコードの打ち間違い**：`setFieldShown` は、存在しないフィールドコードでもエラーにならない。動かないときは、まずフォームの設定でフィールドコードを確かめさせる。
- **変更イベント名の書き間違い**：`app.record.edit.change.状態` の「状態」はフィールドコード。フィールド名ではない。
- **`return event;` を忘れる**：`disabled` や `event.error` は、`event` を返さないと反映されない。
- **修理メモで変更イベントを使おうとする**：文字列（複数行）には変更イベントがない。課題2のように、保存するときにチェックする。
