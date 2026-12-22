---
draft: true
title: 教員向けメモ：今日の日付を使う表示
---

# 教員向けメモ：今日の日付を使う表示

### 事前準備

- 解答例（下）を教員のアプリで動かし、次の点を確かめる。学生ページの説明と違っていたら直す。
  - スペースフィールドの要素 ID を `days_info` にでき、`getSpaceElement('days_info')` で取り出せること
  - `setRecordListStyle` の `content`（`color`・`fontWeight: 'BOLD'`）で、文字の色と太さが変わること
  - UI カスタマイズの `setRecordListStyle`（「状態」の列）と、このページの `setRecordListStyle`（「返却予定日」の列）を両方登録したとき、両方の色が残るか（後から呼んだほうで上書きされて片方が消える場合は、学生ページの注意書きを「1つの `body` にまとめて1回だけ呼ぶ」に変える）
- 配布データの購入日は 2019〜2025年なので、授業の時期によっては、ほとんどの備品に点検の表示が出る。確かめ（学生ページの「確かめること」の2）で、購入日を今日にした新しいレコードを作らせるのはそのため。
- 返却予定日は、[データの作り直し](../../basic/14-data-rebuild/index.md)の課題6で学生が入れた値なので、遅れている備品がないことが多い。学生ページの「準備」で、1件を過去の日付に変えさせる。

### デモの流れ

1. 困りごとを確認したあと、`new Date('2026-10-13')` と `new Date(2026, 9, 13)` をコンソールで表示して、時刻が9時間ずれていることを見せる。`toLocalDate` が必要な理由をここで納得させる。
2. 講義①のやってみようを全員で行う。
3. 講義③の表で、計算フィールド（基本機能編）・リマインダー（基本機能編）・JavaScript・定期実行（AWS）の使い分けを確認する。「値は保存されないので絞り込めない」点は、定期実行（REST API で検索する）につながる。

### 解答例

```js
  kintone.events.on('app.record.detail.show', (event) => {
    const record = event.record;
    const space = kintone.app.record.getSpaceElement('days_info');
    const messages = [];

    if (record['ステータス'].value === '貸出中' && record['返却予定日'].value) {
      const days = daysBetween(today(), record['返却予定日'].value);
      messages.push(days >= 0 ? `返却まであと ${days} 日` : `${Math.abs(days)} 日遅れています`);
    }
    if (record['購入日'].value && daysBetween(record['購入日'].value, today()) >= 365) {
      messages.push('購入から1年以上たっています：点検してください');
    }

    space.textContent = messages.join(' ／ ');
    return event;
  });

  kintone.events.on('app.record.index.show', async (event) => {
    if (event.viewType !== 'list') {
      return event;
    }
    const body = event.records
      .filter((record) =>
        record['ステータス'].value === '貸出中' &&
        record['返却予定日'].value &&
        record['返却予定日'].value < today())
      .map((record) => ({
        recordId: record.$id.value,
        style: [{
          columnType: 'FIELD',
          column: '返却予定日',
          content: { color: '#c62828', fontWeight: 'BOLD' },
          background: { backgroundColor: '#ffebee' },
        }],
      }));
    await kintone.app.setRecordListStyle({ body });
    return event;
  });
```

- 発展課題1：`const interval = ['S', 'A'].includes(record['ランク'].value) ? 182 : 365;` として、365 の代わりに使う。

### よくあるつまずき

- **`new Date(文字列)` で引き算して、1日ずれる**：講義①の1の落とし穴。配布の `daysBetween` を使わせる。
- **`getSpaceElement` が `null`**：要素 ID の打ち間違いか、スペースを置いたあとにアプリを更新していない。
- **返却予定日が空のレコードでエラー**：`toLocalDate('')` は不正な日付になる。値が入っているかを先に確かめる（解答例の `&& record['返却予定日'].value`）。
- **一覧に色が付かない**：一覧に「返却予定日」の列がない。または、カレンダー形式の一覧を開いている（`viewType` が `'list'` でないので何もしない）。
