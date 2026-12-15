/*
 * 「ビュー・グラフ」のデモ用：カスタマイズ形式の一覧「備品カード（デモ）」（教員向け）
 *
 * 一覧の HTML 欄に custom-view.html の内容（<div id="equipment-cards"></div>）を貼り付け、
 * 「ページネーションを表示する」にチェックを入れた一覧でだけ動く。
 * 表形式・カレンダー形式の一覧には #equipment-cards がないので、何もしない。
 */
(() => {
  'use strict';

  // 状態ごとのバッジの色
  const STATUS_COLORS = {
    良好: '#2e7d32',
    要修理: '#ef6c00',
    紛失: '#757575',
  };

  const createElement = (tag, styles, text) => {
    const el = document.createElement(tag);
    Object.assign(el.style, styles);
    if (text !== undefined) {
      // レコードの値は HTML として解釈させない
      el.textContent = text;
    }
    return el;
  };

  const createBadge = (text, color) =>
    createElement('span', {
      display: 'inline-block',
      padding: '2px 8px',
      marginRight: '6px',
      borderRadius: '10px',
      fontSize: '12px',
      color: '#fff',
      backgroundColor: color,
    }, text);

  const createCard = (record, appId) => {
    const card = createElement('div', {
      padding: '12px 14px',
      border: '1px solid #ddd',
      borderRadius: '8px',
      backgroundColor: '#fff',
      boxShadow: '0 1px 2px rgba(0, 0, 0, 0.08)',
      cursor: 'pointer',
    });
    // カードをクリックすると、そのレコードの詳細画面を開く
    card.addEventListener('click', () => {
      window.location.href = `/k/${appId}/show#record=${record.$id.value}`;
    });

    const status = record['状態'].value;
    const badges = createElement('div', { marginBottom: '8px' });
    badges.appendChild(createBadge(status || '未設定', STATUS_COLORS[status] || '#9e9e9e'));
    // 「ビュー・グラフ」の時点では貸出中フラグ、「プロセス管理」を入れたあとはステータスで判定する
    const processStatus = record['ステータス'] ? record['ステータス'].value : '';
    const lendingFlag = record['貸出中フラグ'] ? record['貸出中フラグ'].value : [];
    if (processStatus === '貸出中' || lendingFlag.includes('貸出中')) {
      badges.appendChild(createBadge('貸出中', '#1565c0'));
    }
    card.appendChild(badges);

    card.appendChild(createElement('div', {
      marginBottom: '6px',
      fontSize: '16px',
      fontWeight: 'bold',
    }, record['備品名'].value));

    const details = [
      `カテゴリ：${record['カテゴリ'].value}`,
      `管理番号：${record['管理番号'].value}`,
      `保管場所：${record['保管場所'].value}`,
    ];
    details.forEach((line) => {
      card.appendChild(createElement('div', { fontSize: '13px', color: '#555' }, line));
    });

    return card;
  };

  kintone.events.on('app.record.index.show', (event) => {
    const container = document.getElementById('equipment-cards');
    if (!container) {
      return event;
    }

    // ページを切り替えるたびにこのイベントが動くので、前のカードを消してから作り直す
    container.replaceChildren();
    Object.assign(container.style, {
      display: 'grid',
      gridTemplateColumns: 'repeat(auto-fill, minmax(220px, 1fr))',
      gap: '12px',
      padding: '12px 0',
    });

    const appId = kintone.app.getId();
    event.records.forEach((record) => {
      container.appendChild(createCard(record, appId));
    });
    return event;
  });
})();
