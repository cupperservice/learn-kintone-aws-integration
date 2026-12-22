---
draft: true
title: 教員向けメモ：貸出履歴を別のアプリに残す
---

# 教員向けメモ：貸出履歴を別のアプリに残す

### 事前準備

- 解答例（下）を教員のアプリで動かし、次の点を確かめる。学生ページの説明と違っていたら直す。
  - `app.record.detail.process.proceed` の関数を `async` にして `await kintone.api(…)` で待ったとき、登録が終わってからステータスが変わること。cybozu developer network のイベントのページには「Promise 対応」とだけあり、待つことの詳しい説明はないので、必ず実機で確かめる。
  - `try` / `catch` で `event.error` を入れたとき、アクションが止まること（ステータスが変わらないこと）。
  - 自動入力・入力チェックの `app.record.detail.process.proceed` と、このページのものを別々に登録したとき、両方が動くこと。片方で `event.error` を入れたときに、もう片方の登録が済んでしまわないか（入力チェックで止まったのに履歴だけ登録される、ということが起きないか）も確かめる。起きる場合は、学生ページで「入力チェックと同じ関数の中に書き、チェックを通ったあとで登録する」ように変える。
  - 備品のレコードの「借りる人」の値（`code` と `name` を持つ配列）を、そのまま POST の値に渡して登録できること（REST API の資料の書き込みの例は `code` だけ。`name` が付いていてエラーになる場合は、学生ページを `record['借りる人'].value.map((user) => ({ code: user.code }))` に変える）。
  - `kintone.app.getRelatedRecordsTargetAppId('貸出履歴')` が、詳細画面のアクションのイベントの中で、貸出履歴アプリのアプリ ID を返すこと。
  - 借りる人（ペアの相手）のユーザーで「返却する」を押したとき、貸出履歴アプリの GET と PUT ができること（アプリのアクセス権が初期のままなら、できるはず）。
- 返却のときの検索は、「管理番号が同じで、レコード番号がいちばん大きいもの」を今の貸出とみなしている。このページより前に貸し出して、まだ返却されていない備品では、貸出履歴がないので何も更新されない（エラーにはしていない）。授業で使う備品は、このページで新しく貸し出したものにさせる。

### デモの流れ

1. 困りごとを確認し、ステータスの履歴（詳細画面の右側）では、まとめて見られないことを見せる。
2. 講義①の POST を、コンソールで1回実行して見せる（アプリ ID は数字で書いてよい）。貸出履歴アプリにレコードが増えることを確かめる。
3. 講義②で、`await` を付けない場合と付けた場合の違い（待たずにアクションが進む）を説明する。失敗したら止める理由（履歴が残らない貸出を作らない）を強調する。
4. 講義④の caution で、一括返却ボタンでは動かないことを、実際に押して見せるとよい。Webhook ＋ Lambda（AWS 編）への導入になる。

### 解答例

```js
  kintone.events.on('app.record.detail.process.proceed', async (event) => {
    const record = event.record;
    const action = event.action.value;
    const historyAppId = kintone.app.getRelatedRecordsTargetAppId('貸出履歴');

    try {
      if (action === '貸し出す') {
        const body = {
          app: historyAppId,
          record: {
            管理番号: { value: record['管理番号'].value },
            備品名: { value: record['備品名'].value },
            借りる人: { value: record['借りる人'].value },
            返却予定日: { value: record['返却予定日'].value },
            貸出日: { value: today() },
          },
        };
        await kintone.api(kintone.api.url('/k/v1/record.json', true), 'POST', body);
      }

      if (action === '返却する') {
        const query = `管理番号 = "${record['管理番号'].value}" order by $id desc limit 1`;
        const resp = await kintone.api(kintone.api.url('/k/v1/records.json', true), 'GET', {
          app: historyAppId,
          query,
        });
        if (resp.records.length === 1) {
          await kintone.api(kintone.api.url('/k/v1/record.json', true), 'PUT', {
            app: historyAppId,
            id: resp.records[0].$id.value,
            record: { 返却日: { value: today() } },
          });
        }
      }
    } catch (error) {
      console.error(error);
      event.error = '貸出履歴を記録できなかったので、操作を止めました';
    }
    return event;
  });
```

- 発展課題1：一括返却の `targets` から、管理番号ごとに GET して id を集め、`PUT /k/v1/records.json` に `records: [{ id, record: { 返却日: { value: today() } } }, …]` で渡す。件数分の GET が要るので、`Promise.all` を紹介してもよい。

### よくあるつまずき

- **`historyAppId` が `null`**：関連レコード一覧のフィールドコードが「貸出履歴」になっていない（フィールド名だけ変えて、コードが「関連レコード一覧」のまま）。
- **POST で「フィールドコードが存在しない」エラー**：貸出履歴アプリのフィールドコードが、フィールド名と違っている。エラーの内容をコンソール（`console.error(error)`）で読ませる。
- **`await` を付け忘れる**：エラーにならないが、失敗してもアクションが止まらない。講義②の目的を思い出させる。
- **相手が返却しても返却日が入らない**：相手に貸出履歴アプリの編集権限がない、またはこのページより前に貸し出した備品で、履歴がない。
- **クエリのダブルクォーテーション**：管理番号の値は `"` で囲む。テンプレート文字列の `` ` `` と、値を囲む `"` を取り違えやすい。
