---
draft: true
title: 教員向けメモ：コマ8 AWS連携② 定期実行と外部データ連携
---

# 教員向けメモ：コマ8 進行の詳細＋演習運営

### 事前準備

- 学生ページの「講義」は、下の「進行の流れ」のデモ・講義をあとから読み返せるように書いてある。授業前に一度読み、AWS コンソールや kintone の画面の項目名・ボタン名が学生ページと違っていれば、学生ページを直す（表記は変わりやすい）。
- 講義①の2のやってみよう（日本時間の毎日 12:00）の答えは `cron(0 3 * * ? *)`（UTC の 3:00）。
- **Learner Lab のセッションを終了している間もスケジュール実行が動くかを、事前に教員アカウントで確認しておく**（公式資料に明記がない）。1分ごとのルールを作ってからラボを終了し、翌日 CloudWatch Logs に実行記録が残っているかを見る。
  - 動く場合：翌朝の通知を「加点」として扱う（学生向けページの記載どおり）。
  - 動かない場合：学生向けページの「翌朝届いていれば加点」の一文を削除し、「Learner Lab の起動中だけ動く」ことを授業で説明する。
- スケジュールは EventBridge Scheduler ではなく、Lambda の「トリガーを追加」から作る EventBridge ルールを使う。Scheduler は実行ロールの指定が必須で、`LabRole` が選べない可能性があるため。
- デモ用の kintone アプリに、返却予定日が3日以内で、ステータスを「貸出中」まで進めたレコードを数件用意しておく（0 件だとデモの説得力がない）。クエリ `ステータス in ("貸出中")` で検索できることも確かめておく。
- 授業用の天気予報 API（`https://weather-forecast.kappa-as.com`、仕様は `/docs/spec`）が動いているかを、授業の前日と当日の朝に確かめる。`/healthz` が `{"status": "ok"}` を返すこと、`/api/forecast/city/130010` の JSON が雛形の取り出し方（`data.location.city`・`data.forecasts[0].telop`・`data.forecasts[0].chanceOfRain`。値は `'30%'` のような文字列、過ぎた時間帯は `'--%'`）と合っていること、`/api/areas?min=50` に地域が1つ以上出ること（雨の地域で通しで試すため）。
- 授業用の天気予報 API の天気は「地域 ID + 日付」から作る作り物で、同じ日・同じ地域なら何度取っても同じ。発表時刻は 5 時・11 時・17 時で、過ぎた時間帯は本家と同じく `'--%'` になる。17 時台以降は今日の時間帯が `T18_24` だけになるので、夕方の授業では `/api/areas?min=50` の結果も変わりやすい（判定は「今日の、過ぎた時間帯を除いた最大値」で TODO(A) と同じなので、一覧と記録用の関数の結果は一致する）。
- 天気ログアプリの数値フィールド「降水確率」に、REST API で `''`（空）を登録してもエラーにならないことを確かめておく（雛形Aのヒント `pop ?? ''` のため）。
- 教員の天気ログアプリに Webhook を設定し、通知用の関数の CloudWatch Logs で本文を確かめておく。「降水確率」（数値フィールド）が文字列（`"80"`）で届くこと、空のときは `""` になること、REST API で追加したレコードでも Webhook が送られること（記録用の関数 → 通知用の関数が自動でつながる前提）を確認する。
- 授業用の天気予報 API が止まっていた場合は、記録用の関数の `FORECAST_BASE_URL` を本家の天気予報 API `https://weather.tsukumijima.net/api/forecast/city/` に変えさせる。JSON の形が同じなので、ほかのコードはそのまま動く（下の「バックアッププラン」）。
- 地域 ID（`130010`）は、学校や受講者の地域に合わせて変えてもよい。授業用の天気予報 API は、本家と同じ一次細分区域の全 142 地点の ID に対応している（`/api/areas` で一覧が見られる）。
- 授業用の天気予報 API でも、記録用の関数を `rate(1 minute)` などの短い間隔で動かさせない（受講者全員分のアクセスが集まる）。
- 学生の備品貸出管理アプリに、`OUTDOOR_ITEMS`（テント・ブルーシート）のうち貸出中のレコードがあるとは限らない。基本機能編コマ5の演習③の課題6で貸出中にした備品が屋外用品でなければ、`OUTDOOR_ITEMS` を自分の貸出中の備品名に書き換えて試させる。
- クエリ `備品名 in ("テント", "ブルーシート") and ステータス in ("貸出中")` で、文字列（1行）の `in` と、ステータスの `in` が組み合わせて使えることを、授業前に教員のアプリで確かめておく。

### 進行の流れ

| 段階 | 内容 |
|---|---|
| 定期実行の講義（講義①） | EventBridge のスケジュール実行、バッチ処理の設計を講義する。「Webhook は"何かが起きた時"、EventBridge は"決まった時刻"」という違いを対比させて説明する（コマ7とつなげる）。デモでは動作確認のため `rate(1 minute)` のような短い間隔で一度動かして見せる |
| 演習① | 返却期限が近い備品を知らせるバッチを作らせる。5分ごとの実行を確かめたら、`cron(0 23 * * ? *)` に戻させる |
| パイプラインの講義（講義②） | REST API・Lambda・EventBridge・Webhook・エラーハンドリングの復習と、演習②で作るパイプライン全体像を図示する。記録用の関数（EventBridge が毎朝起動 → 天気予報 API → 天気ログに記録）と通知用の関数（天気ログの Webhook → API Gateway →（降水確率が高ければ）備品貸出管理を検索 → Slack）の2つに分け、天気ログがその間をつなぐことを強調する。授業用の天気予報 API を使う理由（本物の天気では雨の日を試せない）と、本家と同じ形なので URL を変えれば本物で動くことを伝える。ブラウザで `/api/forecast/city/130010` を開き、`location.city`・`forecasts[0].telop`・`forecasts[0].chanceOfRain` を一緒にたどる。降水確率は `'--%'` を除いて `parseInt` し、最大値を取る手順（学生ページの表）を説明する（コードは TODO(A) で学生が書く）。最後に `/api/areas?min=50` で雨の地域を探せることを見せる |
| 演習②の前半（記録用の関数） | 天気ログアプリを作り、記録用の関数を「テスト」で動かしてレコードが1件入るところまで。EventBridge のトリガーも付けさせる |
| 演習②の後半（通知用の関数） | 通知用の関数・API Gateway・天気ログの Webhook を設定し、天気ログに**手で**降水確率 80／20 のレコードを追加して、通知が届く／届かないことを確かめさせる。次に `/api/areas?min=50` の地域を `CITY_ID` にして記録用の関数を「テスト」で動かし、記録 → Webhook → 通知が自動でつながることを2つの関数の CloudWatch Logs で確かめさせる。`?max=40` の地域でも動かし、通知が届かないことも見せる |
| 終了前 | 全員の画面で、演習①・②のスケジュール式が元に戻っているか、記録用の関数の `CITY_ID` を `'130010'` に戻したか、試しに登録・追加した天気ログのレコードを消したかを確認する |

### 解答例

#### 演習①

```js
const names = result.records.map((record) => record.備品名.value);
let message = '';
if (names.length === 0) {
  message = '返却期限が近い備品はありません';
} else {
  message = `返却期限が近い備品: ${names.length} 件（${names.join('、')}）`;
}
```

#### 演習②

記録用の関数（`[出席番号]-weather-log`）

TODO(A)（`fetchWeather` の中）

```js
const weather = today.telop;
const pops = Object.values(today.chanceOfRain)
  .filter((text) => text !== '--%')
  .map((text) => parseInt(text));
const pop = pops.length > 0 ? Math.max(...pops) : null;
```

- `parseInt('30%')` は、数字として読めるところまで（`30`）を数値にする。`Number('30%')` は `NaN` になるので使えない。学生が `Number` を使って `NaN` が記録されたら、ここを確認させる。
- `filter` を忘れると `parseInt('--%')` が `NaN` になり、`Math.max` の結果も `NaN` になる。

handler

```js
export const handler = async () => {
  try {
    const { area, weather, pop } = await fetchWeather();

    const added = await fetch(`https://${SUBDOMAIN}.cybozu.com/k/v1/record.json`, {
      method: 'POST',
      headers: { 'X-Cybozu-API-Token': WEATHER_API_TOKEN, 'Content-Type': 'application/json' },
      body: JSON.stringify({
        app: WEATHER_APP_ID,
        record: {
          日付: { value: todayInJapan() },
          地域: { value: area },
          天気: { value: weather },
          降水確率: { value: pop ?? '' },
        },
      }),
    });
    if (!added.ok) {
      console.error('天気ログへの登録に失敗しました:', await added.json());
    }
  } catch (error) {
    console.error('天気の記録に失敗しました:', error);
  }
};
```

通知用の関数（`[出席番号]-weather-notify`）

```js
export const handler = async (event) => {
  try {
    const bodyText = event.isBase64Encoded
      ? Buffer.from(event.body, 'base64').toString('utf-8')
      : event.body;
    const webhook = JSON.parse(bodyText);

    if (webhook.type !== 'ADD_RECORD') {
      return { statusCode: 200, body: 'skip' };
    }

    const date = webhook.record.日付.value;
    const popText = webhook.record.降水確率.value;

    // (1) 降水確率が低い（または空）なら終える
    if (popText === '' || Number(popText) < RAIN_POP) {
      return { statusCode: 200, body: 'skip' };
    }

    // (2) 貸出中の屋外用品を探す
    // GET なので Content-Type は付けない（本文が空なのでエラーになるため）
    const names = OUTDOOR_ITEMS.map((name) => `"${name}"`).join(', ');
    const query = `備品名 in (${names}) and ステータス in ("貸出中")`;
    const found = await fetch(
      `https://${SUBDOMAIN}.cybozu.com/k/v1/records.json?app=${EQUIPMENT_APP_ID}&query=${encodeURIComponent(query)}`,
      { headers: { 'X-Cybozu-API-Token': EQUIPMENT_API_TOKEN } },
    );
    if (!found.ok) {
      console.error('備品の検索に失敗しました:', await found.json());
      return { statusCode: 200, body: 'error' };
    }
    const { records } = await found.json();
    if (records.length === 0) {
      return { statusCode: 200, body: 'skip' };
    }

    // (3) Slack に知らせる
    const list = records
      .map((record) => `${record.備品名.value}（${record.借りる人.value[0]?.name ?? '借りる人なし'}さん）`)
      .join('、');
    await fetch(SLACK_WEBHOOK_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ text: `${date} は雨や雪の予報です（降水確率 ${popText}%）。貸出中の屋外用品: ${list}` }),
    });
  } catch (error) {
    console.error('通知に失敗しました:', error);
  }
  return { statusCode: 200, body: 'ok' };
};
```

- GET のリクエストに `Content-Type: application/json` を付けると、本文が空のため kintone がエラーを返す。演習①の雛形のように GET には付けない、という点は学生もつまずきやすいので、エラーが出たらまずヘッダーを確認させる。
- 通知用の関数は、失敗しても `statusCode: 200` を返している。kintone の Webhook はエラーが返っても送り直さないので、失敗は CloudWatch Logs で確かめる、と説明する。

### 話す際のポイント

#### 定期実行（講義①・演習①）

- デモや演習で設定した短い間隔のスケジュールを消し忘れると、無駄な Lambda 実行と Slack 通知が続く。終了前に「スケジュールを `cron(0 23 * * ? *)` に変更したか」を全員の画面で確認する。
- UTC と日本時間のずれ（9時間）は、ほぼ全員が一度間違える。`cron(0 8 * * ? *)` にすると日本時間の17時に届くことを例に説明する。
- クエリの `FROM_TODAY(3, DAYS)` や `in ("貸出中")` の書き方は kintone 独自のもの。一覧画面の絞り込み条件と同じことを文字で書いている、と説明すると理解しやすい。

#### パイプライン（講義②・演習②）

- これまで学んだ要素を一本のパイプラインとして統合する演習であることを強調し、「今までバラバラに学んだことが、ここで全部つながる」という位置づけを最初に伝える。
- 授業用の天気予報 API への接続（`fetch`・エラー処理）だけを配布し、JSON から天気と降水確率を取り出す部分（TODO(A)）は学生に書かせる。外部 API の JSON をブラウザで見て、どこをたどれば欲しい値に届くかを自分で決める練習（コマ2の入れ子のデータの応用）。つまずいたら、まずブラウザで JSON を開かせ、`forecasts[0].chanceOfRain` までたどらせる。
- 早く終わった学生には、別の地域（地域 ID を変える）や、明日の天気・明日の降水確率（`forecasts[1]`）を記録するように改造させる。
- 雨の判定を天気の文章（「くもり　時々　雨」など）ではなく降水確率（数値）で行うのは、判定の基準をはっきり決められ、しきい値（`RAIN_POP`）を変えるだけで調整できるため。「50% 以上で知らせる」が妥当か、団体の使い方に合わせて決めてよいことにも触れる。
- 降水確率は `'30%'` のような文字列で、過ぎた時間帯は `'--%'` になる。外部のデータは「数値に見えても文字列」「欠けている値が特別な文字で入っている」ことがよくあるので、取り出したら `console.log` で確かめる習慣をつけさせる。
- 降水確率は「雨または雪が降る確率」なので、雪の日も含まれる。授業用の天気予報 API の `?min=50` の一覧にも雪の地域（例：留萌「雪時々止む」）が入るため、通知の文面は「雨や雪の予報です」にしている。
- 授業用の天気予報 API を使うのは、「めったに起きない状況（雨の日）を、テスト用のデータで再現して試す」ため。本番と同じ形のテスト用 API を用意し、URL を定数（`FORECAST_BASE_URL`）にしておけば、テストと本番を差し替えられる。この考え方は、コマ9以降で自分の仕組みを作るときにも使える、と伝える。
- 本物の天気予報 API（本家）に切り替えるときは、個人が運営する無料の API を使うときのマナーにも触れる：短い間隔で何度も呼ばない（0.5 秒以上あける）、どのアプリからのアクセスか分かるように User-Agent を付ける、止まることもあるので `try/catch` で失敗をログに残す。
- 記録と通知を2つの関数に分ける理由を、講義②の1の4点（きっかけが違う／天気ログが2つをつなぐ／試しやすい／鍵を必要な関数にだけ置ける）で説明する。「1つにまとめた方が短いのでは？」という疑問が出たら、天気ログに手でレコードを足すだけで通知を試せることを、分けた効果として実際に見せる。
- 天気ログへの記録は、通知用の関数が判断に使うデータであり、あとから見返す記録でもある。「記録しておいて、別の処理がそれを使う」という形は、コマ9以降で自分の仕組みを設計するときにも使える、と伝える。
- 雨の日でなくても通知を試すために定数を書き換える必要がなくなった（手でレコードを追加すればよい）。書き換えたまま提出・放置する事故も起きない。
- 記録用の関数を「テスト」で何度も実行すると、天気ログに同じ日付のレコードが増え、そのたびに通知用の関数も動く。早く終わった学生には、発展として「同じ日付のレコードがもうあれば登録しない」（記録の前に GET で検索する）を作らせてよい。
- `FORECAST_URL` をわざと壊して実行し、`try/catch` でエラーがログに出るだけで処理が止まらないことを確認させる。

### バックアッププラン：本家の天気予報 API に切り替える

授業用の天気予報 API が止まっているときは、記録用の関数（雛形A）の `FORECAST_BASE_URL` を本家の天気予報 API に変えさせる。JSON の形が同じなので、TODO(A) の解答も `handler` もそのまま動く。

```js
const FORECAST_BASE_URL = 'https://weather.tsukumijima.net/api/forecast/city/';
```

あわせて `fetch` に User-Agent を付けさせる（本家の API のページで、テスト用途以外では独自の User-Agent を付けるよう求められている）。学校名・個人名は入れない。

```js
const response = await fetch(FORECAST_BASE_URL + CITY_ID, {
  headers: { 'User-Agent': 'WeatherLogLesson/1.0' },
});
```

- 本家は本物の天気予報なので、雨の地域を選んで試すことはできない（`/api/areas` は授業用の API だけの機能）。演習②の後半の手順5は、天気ログに手でレコードを追加して試す（手順4）だけにし、提出物も手で追加したレコードの通知でよいことにする。
- 本家も無料・無保証で、連続してアクセスするときは 0.5 秒以上あけるよう求められている。短い間隔のスケジュールで動かさせない。
