---
draft: true
title: 教員向けメモ：UI カスタマイズ
---

# 教員向けメモ：UI カスタマイズ

### 事前準備

- 解答例を教員側で動かしておく。教員のアプリにも[プロセス管理](../../basic/09-process-management/index.md)の設定をし、「借りる人」が教員自身になっている貸出中のレコードを数件用意したうえで、「返却する」を `records/status.json` から実行できることを確かめる。借りる人が別の人のレコードに実行するとエラーになる（作業者でないため）ことも確かめておく。
- 講義②と課題2の `kintone.app.setRecordListStyle()`、課題1の `kintone.showConfirmDialog()`／`kintone.showNotification()` が、授業で使う kintone で動くことを教員のアプリで確かめる。あわせて、次の3点も確かめ、学生ページの説明と違っていたら直す。
  - 色を付けるレコードが0件（`body` が空の配列）のときにエラーにならないか
  - 一覧に「状態」の列がないときにどうなるか（エラーになるか、色が付かないだけか）
  - インライン編集のあとに色が消え、発展課題の `app.record.index.edit.finish` で付け直せるか
- 既存プラグイン紹介用に、kintone プラグインストア等から「条件付き書式」を設定できる無料プラグインを1つ選び、事前に動作確認しておく。
- プラグインのアップロード（kintone システム管理画面への登録）は環境全体で1回でよいので、教員が事前に済ませておく。学生は自分のアプリの設定画面からプラグインを追加するだけにする（受講者がそれぞれ同じプラグインを登録して重複するのを防ぐ）。プラグインの利用を特定のアプリに限定する設定にしていると学生が追加できないので、利用範囲は全アプリにしておく。

### デモの流れ

1. 学生ページの講義①の1〜3に沿って、一覧画面にカスタムボタンを追加する例（「件数を表示」ボタン）を見せ、やってみようをさせる。件数は `alert` ではなく `kintone.showNotification` で出す。画面が止まらないこと、kintone の見た目になじむこと、自動では消えないことを、実際に押して見せる。
2. 学生ページの講義①の4に沿って、ボタンを押したときに REST API でまとめてステータスを変える流れを見せる。フィールドの値を変えるときは `PUT /k/v1/records.json`、ステータスを変えるときは `PUT /k/v1/records/status.json`（アクション名を指定する）と、API が分かれていることを補足する。
3. 学生ページの講義②を映して説明し、「紛失」を灰色にするやってみようまで全員にさせてから演習に入る。
4. 学生ページの「演習3: プラグインで同じことをする」（必須課題）に沿って、条件付き書式プラグインを自分のアプリに追加させ、このページで JS で書いた色付けと同じことがコードなしでできることを体験させる。プラグイン名を板書し、学生ページの手順（設定 →「プラグイン」→［追加する］）が実際の画面と合っているかを事前に確かめておく。

### 解答例

```js
button.onclick = async () => {
  const me = kintone.getLoginUser().code;
  const targets = event.records.filter((record) =>
    record['ステータス'].value === '貸出中' && record['借りる人'].value[0]?.code === me,
  );
  if (targets.length === 0) {
    kintone.showNotification('ERROR', '自分が借りている貸出中の備品はありません');
    return;
  }
  const answer = await kintone.showConfirmDialog({
    title: '一括返却',
    body: `${targets.length} 件を返却します。よろしいですか？`,
    showCancelButton: true,
  });
  if (answer !== 'OK') {
    return;
  }
  const body = {
    app: kintone.app.getId(),
    records: targets.map((record) => ({
      id: record.$id.value,
      action: '返却する',
    })),
  };
  await kintone.api(kintone.api.url('/k/v1/records/status.json', true), 'PUT', body);
  location.reload();
};

// 条件付き書式
const styleBody = event.records
  .filter((record) => record['状態'].value === '要修理')
  .map((record) => ({
    recordId: record.$id.value,
    style: [{ columnType: 'FIELD', column: '状態', background: { backgroundColor: '#ffcccc' } }],
  }));
await kintone.app.setRecordListStyle({ body: styleBody });
```

発展課題（インライン編集のあと）の解答例：

```js
kintone.events.on('app.record.index.edit.finish', async (event) => {
  if (event.record['状態'].value === '要修理') {
    await kintone.app.setRecordListStyle({
      body: [{
        recordId: event.record.$id.value,
        style: [{ columnType: 'FIELD', column: '状態', background: { backgroundColor: '#ffcccc' } }],
      }],
    });
  }
  return event;
});
```

- 発展課題で、「要修理」から「良好」に直した行の色を消すには、`background: { backgroundColor: 'DEFAULT' }` を指定する。余裕のある学生への追加の問いにできる。

- `records/status.json` で一度に変えられるのは100件まで。一覧の1ページ（最大100件）分なら上限に収まる。
- アクション名は、[プロセス管理](../../basic/09-process-management/index.md)で設定したボタン名と1文字でも違うとエラーになる。エラーが出たら、まずプロセス管理の設定画面でアクション名を確かめさせる。

### 話す際のポイント

- 条件付き書式は、セル（画面の部品）を直接書き換える `getFieldElements` ＋ `style` ではなく、`setRecordListStyle` を使う。ネットで見つかるサンプルの多くは直接書き換える方法で、アップデートで壊れる・行がずれることがあり、公式に非推奨とされている。「動くコード」と「長く使えるコード」は違う、という視点を伝える（cybozu developer network「アンチパターンから学ぶ JavaScript カスタマイズ」）。
- `setRecordListStyle` は「どのレコードの、どの列か」で指定するので、色を付ける列が一覧に表示されている必要がある。色が付かないときは、まず一覧の列に「状態」が入っているかを確認させる。
- `showConfirmDialog`・`showNotification` も、ブラウザの `alert`・`confirm` の代わりに kintone が用意している API。一括返却のようにまとめてデータを変える操作の前には確認を挟む、という設計の考え方として伝える。
- 講義①の「件数を表示」ボタンは、演習1の一括返却ボタンと同じ骨組み（古いボタンを消す → 作る → onclick → 置く）。違うのは onclick の中身だけ、と伝える。
- 完璧を目指して時間を溶かす学生が出ないよう、最初に「雛形の TODO を埋めればよい」ことを明確に伝えておく。
- プラグイン紹介では、「自分で書く」と「既存のものを使う」のどちらが良いかは、要件の細かさ・保守の手間・費用で判断することを伝える。ハッカソン編での技術選択の判断材料になる。
