# 外部データ連携

:::info[前提]

- [定期実行](../05-scheduled/index.md) を終えていること（EventBridge の定期実行と、そこで発行したレコード閲覧だけの API トークンを使う）
- [Lambda・Webhook・Slack 通知](../04-lambda-webhook/index.md) を終えていること（API Gateway で Webhook を受け取り、Slack に通知する）

:::

## 学習目標

- REST API・Lambda・EventBridge・エラーハンドリングを組み合わせて、「外部の公開データを取得し、kintone のデータと組み合わせて自動で知らせる」パイプラインを設計・実装できる

## 講義

### 講義: 外部データ連携パイプライン

#### 1. パイプラインの全体像

演習では、これまでに学んだことを1本につなげて、「毎朝、外部のデータを取ってきて kintone に記録し、その記録と kintone のデータを組み合わせて知らせる」仕組み（**パイプライン**）を作ります。処理を**記録用**と**通知用**の2つの Lambda 関数に分け、kintone の「天気ログ」アプリでつなぎます。

```
【記録用の関数】[出席番号]-weather-log
EventBridge（毎朝7時に起動）                … 定期実行
   ↓
Lambda
   ├─ 天気予報 API から天気予報を取得        … JavaScript の基礎（fetch）
   └─ 天気ログアプリに記録（POST）           … REST API
          ↓ Webhook（レコードの追加）        … Lambda・Webhook
【通知用の関数】[出席番号]-weather-notify
API Gateway
   ↓
Lambda
   ├─ 降水確率が高ければ、備品貸出管理を検索（GET） … 定期実行
   └─ 見つかったら Slack に通知              … Lambda・Webhook
（どちらの関数も、失敗したら try/catch でログに残す … REST API）
```

1つの関数にまとめず、2つに分けるのは次の理由からです。

- **きっかけが違う**：天気の記録は「毎朝7時」という**時刻**で動き（定期実行）、通知は「天気ログにレコードが増えた」という**操作**で動きます（Webhook）。[定期実行](../05-scheduled/index.md)の講義の1の表の2つを、両方使います。
- **天気ログが2つをつなぐ**：通知用の関数は、天気予報 API を見に行かず、天気ログに記録された降水確率を見て判断します。記録は、あとから「いつ雨の予報だったか」を見返すのにも使えます。
- **試しやすい**：天気ログに降水確率 `80` のレコードを**手で追加**すれば、晴れの日でも通知を試せます。授業用の天気予報 API（講義の2）で雨の地域を選べば、記録から通知まで通しで試すこともできます。
- **鍵を必要な関数にだけ置ける**：天気ログの API トークンは記録用だけに、備品貸出管理の API トークンと Slack の URL は通知用だけに置きます。片方の関数がおかしくなっても、もう片方の鍵は使われません。

一度に全部を書こうとせず、1段ずつ動かして、CloudWatch Logs で確かめながら進めます。

#### 2. 天気予報 API の JSON を読む（デモ）

天気予報 API（`https://weather.tsukumijima.net/`）は、気象庁が発表している天気予報を、分かりやすい形の JSON にして配っている無料の API です。ただ、本物の天気予報なので、雨の日がいつ来るかは分からず、授業中に「雨の日の通知」を試せません。

そこで授業では、天気予報 API と**同じ形の JSON を返す、授業用の天気予報 API** を使います。天気は本物ではなく、地域と日付から作った作り物です（同じ日・同じ地域なら、何度取っても同じ天気になります）。URL を本物の天気予報 API に変えれば、同じコードのまま本物の天気予報で動きます。

東京の天気予報は、ブラウザで次の URL を開くと見られます。末尾の `130010` は東京の地域 ID です。地域 ID が間違っていると、`{"error": "The specified city ID is invalid."}` が返ります。

```
https://weather-forecast.kappa-as.com/api/forecast/city/130010
```

API の仕様は `https://weather-forecast.kappa-as.com/docs/spec` で見られます。

外部のデータは、自分で決めた形ではないので、まず中身を見て、どこをたどれば欲しい値に届くかを調べます（[JavaScript の基礎（関数・配列・JSON・非同期処理）](../../javascript/03-basics-async/index.md)の「入れ子のデータ」と同じ読み方）。演習で使うのは、次の部分です。

| たどり方 | 中身 | 例 |
|---|---|---|
| `data.location.city` | 地域名 | `'東京'` |
| `data.forecasts[0]` | 今日の予報（`[1]` は明日、`[2]` は明後日） | |
| `data.forecasts[0].telop` | 今日の天気 | `'晴のち曇'` |
| `data.forecasts[0].chanceOfRain` | 今日の6時間ごとの降水確率 | `{ T00_06: '--%', T06_12: '10%', T12_18: '30%', T18_24: '20%' }` |

降水確率は、`T00_06`（0時〜6時）・`T06_12`・`T12_18`・`T18_24` の4つの時間帯に分かれています。値は `'30%'` のような **`%` 付きの文字列**で、すでに過ぎた時間帯は `'--%'` になります。演習では、この中で一番高い値を「今日の降水確率」として記録します。取り出す手順は次のとおりです。

| 手順 | 使う書き方 | 結果の例 |
|---|---|---|
| 1. 4つの値を配列にする | `Object.values(オブジェクト)` | `['--%', '10%', '30%', '20%']` |
| 2. 過ぎた時間帯（`'--%'`）を除く | `配列.filter(…)` | `['10%', '30%', '20%']` |
| 3. 数値にする | `parseInt('30%')` は `30` になる（`%` から後ろは無視される） | `[10, 30, 20]` |
| 4. 一番高い値を取る | `Math.max(...配列)` | `30` |

すべての時間帯が `'--%'` だった（手順2で0個になった）ときは、降水確率を `null`（なし）にします。

##### 雨の地域を探す

授業用の天気予報 API には、今日の降水確率で地域を探す機能があります。ブラウザで次の URL を開くと、今日の降水確率が 50% 以上の地域の一覧が出ます。

```
https://weather-forecast.kappa-as.com/api/areas?min=50
```

```json
{ "date": "2026-12-01", "count": 39, "areas": [{ "id": "012020", "city": "留萌", … }, …] }
```

- `areas` の中の `id` が地域 ID、`city` が地点名です。
- `?max=40` にすると、今日の降水確率が 40% 以下の（雨でない）地域が出ます。
- ここでの「今日の降水確率」は、上の手順と同じく、過ぎた時間帯を除いた一番高い値です。

演習では、記録用の関数の地域 ID をこの一覧の地域に変えて、雨の日の動きを通しで試します。

**やってみよう**（演習の前半の手順2で、記録用の関数を作ったあとに行う）：`fetchWeather` の TODO(A) を完成させたら、雛形の `handler` の中で `fetchWeather` だけを実行して `console.log` し、「テスト」で動かして、CloudWatch Logs に地域名・天気・降水確率が出ることを確かめる。

### 早見表

| 段 | 使う書き方 | 学んだところ |
|---|---|---|
| 毎朝起動する | `cron(0 22 * * ? *)` | [定期実行](../05-scheduled/index.md) |
| 外部のデータを取る | `await fetch(URL)`、`await response.json()` | [JavaScript の基礎（関数・配列・JSON・非同期処理）](../../javascript/03-basics-async/index.md) |
| 取ってきたデータから値を取り出す | `Object.values(…)`、`filter`、`parseInt('30%')`、`Math.max(...配列)` | このページの講義 |
| kintone に登録する | `POST /k/v1/record.json` | [REST API](../01-rest-api/index.md) |
| kintone を検索する | `GET /k/v1/records.json?app=…&query=…` | [定期実行](../05-scheduled/index.md) |
| kintone の記録をきっかけに次の関数を動かす | Webhook（レコードの追加）→ API Gateway → Lambda | [Lambda・Webhook・Slack 通知](../04-lambda-webhook/index.md) |
| Slack に知らせる | `POST`（Incoming Webhook） | [Lambda・Webhook・Slack 通知](../04-lambda-webhook/index.md) |
| 失敗に備える | `try { … } catch (error) { … }` | [Node.js で一括登録](../02-nodejs/index.md) |

## 演習内容

### 演習: 外部データ連携パイプラインを作る（総合演習）

授業用の天気予報 API（講義の2）の天気予報データを使って、次の2つの Lambda 関数からなるパイプラインを作る（講義の1の図）。

- **記録用の関数**（`[出席番号]-weather-log`）：毎朝7時に天気予報を取得し、「天気ログ」アプリにその日の天気と降水確率を記録する
- **通知用の関数**（`[出席番号]-weather-notify`）：天気ログにレコードが追加されたら（Webhook）、降水確率が `RAIN_POP`（50%）以上のときに、備品貸出管理アプリで**貸出中の屋外用品**（テント・ブルーシートなど）を探し、借りている人と一緒に Slack で知らせる

天気予報 API への接続部分は雛形で用意してあるので、**JSON から天気と降水確率を取り出す部分**、**kintone への登録・検索**、**Webhook の受け取り**、**Slack への通知**、**エラーハンドリング**を書く。[REST API](../01-rest-api/index.md)（登録）、[Lambda・Webhook・Slack 通知](../04-lambda-webhook/index.md)（Webhook・Slack 通知）、[定期実行](../05-scheduled/index.md)（検索・定期実行）の復習を1本にまとめる演習です。

#### 前半：天気を毎朝記録する（記録用の関数）

1. 個人スペースに `[出席番号]_天気ログ` アプリを作成し、下記のフィールドを追加する。API トークン（レコード追加権限）も発行する。
2. 新しい Lambda 関数 `[出席番号]-weather-log` を作成し（実行ロールは `LabRole`）、下の「雛形A」を完成させる。「設定」タブ →「環境変数」に `WEATHER_API_TOKEN`（手順1のトークン）を設定する（[Lambda・Webhook・Slack 通知](../04-lambda-webhook/index.md)の講義③の3）。
3. まず `fetchWeather` の TODO(A) を完成させ、講義の2のやってみようの要領で、地域名・天気・降水確率が CloudWatch Logs に出ることを確かめる。
4. 続けて `handler` の TODO を完成させ、「テスト」で実行し、天気ログアプリにレコードが1件登録されることを確認する。登録されたレコードの4つの項目（日付・地域・天気・降水確率）が、手順3で CloudWatch Logs に出した値と同じになっていることも確かめる。
5. [定期実行](../05-scheduled/index.md)の演習と同じ手順で EventBridge のトリガーを追加し、スケジュール式を `cron(0 22 * * ? *)`（日本時間の毎朝7時）にする。

#### 追加するフィールド（天気ログアプリ）

| フィールド名 | フィールドコード | 型 |
|---|---|---|
| 日付 | `日付` | 日付 |
| 地域 | `地域` | 文字列（1行） |
| 天気 | `天気` | 文字列（1行） |
| 降水確率 | `降水確率` | 数値（単位記号に `%` を設定してよい） |

フィールドコードは、表のとおりフィールド名と同じにします。雛形A・B のコードは、このフィールドコード（`日付`・`降水確率` など）で値を書き込んだり読み取ったりするので、違っていると正しく登録・判定できません。

雛形A（記録用の関数）

```js
// 天気ログアプリ
const SUBDOMAIN = '<サブドメイン>';
const WEATHER_APP_ID = <天気ログアプリのID>;
const WEATHER_API_TOKEN = process.env.WEATHER_API_TOKEN;

// 地域 ID（130010 は東京）。通しで試すときは、雨の地域の ID に変えてよい（講義の2）
const CITY_ID = '130010';

// --- ここから配布済み（変更しなくてよい） ---
// 授業用の天気予報 API（天気予報 API と同じ形の JSON を返す。天気は作り物）
const FORECAST_BASE_URL = 'https://weather-forecast.kappa-as.com/api/forecast/city/';

// 日本時間の今日の日付（'YYYY-MM-DD'）
const todayInJapan = () =>
  new Date(Date.now() + 9 * 60 * 60 * 1000).toISOString().slice(0, 10);
// --- ここまで配布済み ---

const fetchWeather = async () => {
  // ここから配布済み（天気予報 API に接続して JSON を受け取る）
  const response = await fetch(FORECAST_BASE_URL + CITY_ID);
  if (!response.ok) {
    throw new Error(`天気予報の取得に失敗しました（ステータス ${response.status}）`);
  }
  const data = await response.json();
  if (data.error) {
    throw new Error(`地域 ID が正しくありません（${CITY_ID}）`);
  }
  const today = data.forecasts[0]; // 今日の予報
  // ここまで配布済み

  // TODO(A): 今日の天気と、今日の降水確率の最大値（数値）を取り出す（講義の2）
  //          天気は today.telop
  //          降水確率: Object.values(today.chanceOfRain) で ['--%', '10%', '30%', '20%'] のような配列になる。
  //                    '--%'（過ぎた時間帯）を filter で除き、map と parseInt で数値にして、Math.max(...配列) で最大値。
  //                    残りが0個のときは null にする
  const weather = '';
  const pop = null;

  return { area: data.location.city, weather, pop };
};

export const handler = async () => {
  // TODO: 全体を try/catch で囲み、失敗したら console.error でエラー内容をログに出す
  const { area, weather, pop } = await fetchWeather();

  // TODO(1): 天気ログアプリに、日付・地域・天気・降水確率を1件登録する
  //          ヒント: 「Node.js で一括登録」の import.js と同じ要領。1件なので URL は /k/v1/record.json、本文は { app, record }
  //                  日付は todayInJapan() で作る
  //                  降水確率が取れなかったとき（pop が null）は空にする: 降水確率: { value: pop ?? '' }
  //                  登録できたかは response.ok で確かめ、false ならエラーにする（fetch はエラーでも例外を投げない）
};
```

記録用の関数は、記録するところまでで終わりです。雨かどうかの判断は、後半の通知用の関数が行います。

#### 後半：降水確率が高い日に知らせる（通知用の関数）

1. 新しい Lambda 関数 `[出席番号]-weather-notify` を作成し（実行ロールは `LabRole`）、下の「雛形B」を完成させて「Deploy」を押す。「設定」タブ →「環境変数」に、`EQUIPMENT_API_TOKEN`（[定期実行](../05-scheduled/index.md)で発行した、備品貸出管理アプリのレコード閲覧だけのトークン）と `SLACK_WEBHOOK_URL` を設定する。
2. [Lambda・Webhook・Slack 通知](../04-lambda-webhook/index.md)の演習③と同じ手順で、API Gateway のトリガー（「HTTP API」、セキュリティは「オープン」）を追加し、エンドポイントの URL をパスまで含めてコピーする。
3. **天気ログアプリ**に、[Lambda・Webhook・Slack 通知](../04-lambda-webhook/index.md)の講義②の5の手順で Webhook を追加する。Webhook URL は手順2でコピーした URL、通知を送信する条件は「レコードの追加」にする。
4. 天気ログアプリに**手で**レコードを追加して、下の「確かめるケース」の表のとおりに動くかを確かめる。通知が届かないケースでは、CloudWatch Logs で、関数が呼ばれたことと、「通知しなかった（理由）」「失敗した」のどちらで終わったかを確かめる。
   - 貸出中の備品にテントやブルーシートがない場合は、`OUTDOOR_ITEMS` を自分の貸出中の備品名（例：`['サッカーボール']`）に書き換えて、通知が届くことを確かめる。
5. 記録から通知まで、通しで確かめる。
   - 講義の2の `https://weather-forecast.kappa-as.com/api/areas?min=50` で雨の地域を1つ選び、記録用の関数の `CITY_ID` をその地域 ID に変えて「Deploy」→「テスト」で実行する。天気ログに降水確率 50% 以上のレコードが登録され、Webhook で通知用の関数が動いて、Slack に通知が届くことを、2つの関数の CloudWatch Logs で確かめる。
   - 続けて `?max=40` の一覧から地域を1つ選んで同じように実行し、レコードは登録されるが通知は届かないことを確かめる。
6. 確かめ終わったら、記録用の関数の `CITY_ID` を `'130010'` に戻して「Deploy」を押し、試しに登録・追加した天気ログのレコードを削除する。

#### 確かめるケース

通知が「届く」ことだけでなく、「届かないはずのときに届かない」こと、「失敗したときに、失敗したと分かる」ことも確かめます。ケースごとに、結果と CloudWatch Logs のログを記録しておきます。

| 降水確率 | 貸出中の屋外用品 | 期待する結果 |
|---|---|---|
| `80` | 2件 | 2件をまとめて1回通知する |
| `50` | 1件 | 通知する（`RAIN_POP` ちょうどは「雨」） |
| `49` | 1件 | 通知しない（理由をログに残す） |
| `0` | 1件 | 通知しない |
| 空欄 | 1件 | 通知しない |
| `80` | 0件（`OUTDOOR_ITEMS` を、貸出中でない備品の名前にする） | 通知しない |
| `80` | 検索に失敗する（環境変数 `EQUIPMENT_API_TOKEN` の値を1文字変える） | 通知せず、検索の失敗をログに残す |
| `80` | 1件、Slack への送信に失敗する（環境変数 `SLACK_WEBHOOK_URL` の値を1文字変える） | 送信の失敗をログに残す |

環境変数をわざと変えたケースは、確かめ終わったら必ず元の値に戻します。

雛形B（通知用の関数）

```js
const SUBDOMAIN = '<サブドメイン>';
// 備品貸出管理アプリ（「定期実行」で発行した、レコード閲覧だけのトークン）
const EQUIPMENT_APP_ID = <備品貸出管理アプリのID>;
const EQUIPMENT_API_TOKEN = process.env.EQUIPMENT_API_TOKEN;
const SLACK_WEBHOOK_URL = process.env.SLACK_WEBHOOK_URL;

// 屋外で使う備品の名前。自分の団体の備品に合わせて書き換えてよい
const OUTDOOR_ITEMS = ['テント', 'ブルーシート'];
// 降水確率（%）がこの値以上なら「雨や雪の予報」とみなす
const RAIN_POP = 50;

// --- ここから配布済み（「Lambda・Webhook・Slack 通知」の講義③で作った sendSlack と同じ） ---
const sendSlack = async (text) => {
  const response = await fetch(SLACK_WEBHOOK_URL, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ text }),
  });
  if (!response.ok) {
    throw new Error(`Slack への送信に失敗しました（ステータス ${response.status}）`);
  }
};
// --- ここまで配布済み ---

export const handler = async (event) => {
  // TODO: 全体を try/catch で囲み、失敗したら console.error でエラー内容をログに出して
  //       return { statusCode: 500, body: 'error' }; で終える
  //       （通知した・通知しなかった・失敗した、がログで見分けられるようにする）

  // 届いた本文（文字列）を取り出す（「Lambda・Webhook・Slack 通知」の演習②と同じ）
  const bodyText = event.isBase64Encoded
    ? Buffer.from(event.body, 'base64').toString('utf-8')
    : event.body;
  const webhook = JSON.parse(bodyText);

  // レコードの追加以外（編集など）では何もしない
  if (webhook.type !== 'ADD_RECORD') {
    return { statusCode: 200, body: 'skip' };
  }

  // 天気ログに記録された日付と降水確率（Webhook では数値も文字列で届く。空のときは ''）
  const date = webhook.record.日付.value;
  const popText = webhook.record.降水確率.value;

  // TODO(1): popText が空（''）か、数として読めない（Number(popText) が NaN）か、RAIN_POP より小さければ、
  //          理由を console.log してから、Slack に送らずに return { statusCode: 200, body: 'skip' }; で終える
  //          ヒント: 数として読めるかは Number.isNaN(Number(popText)) で確かめる

  // TODO(2): 備品貸出管理アプリから、OUTDOOR_ITEMS のどれかで、ステータスが「貸出中」のレコードを検索する
  //          ヒント: 「定期実行」の演習と同じ要領。クエリは 備品名 in ("テント", "ブルーシート") and ステータス in ("貸出中")
  //                  OUTDOOR_ITEMS から "テント", "ブルーシート" の部分を作るには map と join を使う
  //                  検索できたかは response.ok で確かめ、false ならエラーにする（「0件」と区別する）

  // TODO(3): 見つかった備品が1件以上あれば、sendSlack で Slack に
  //          「2026-12-01 は雨や雪の予報です（降水確率 60%）。貸出中の屋外用品: テント（山田 花子さん）、ブルーシート（…）」のように送る
  //          借りている人の表示名は record.借りる人.value[0]?.name。0件のときは送らない（理由を console.log する）

  return { statusCode: 200, body: 'ok' };
};
```

### 終了前チェック

- [ ] 作成・変更したリソースのリージョンが `us-east-1` になっている
- [ ] 記録用の関数のスケジュールが `cron(0 22 * * ? *)` になっている（テスト用の短い間隔のままにしない）
- [ ] 記録用の関数の `CITY_ID` を `'130010'` に戻して「Deploy」した
- [ ] 後半で、試しに登録・追加した天気ログのレコード（雨の地域のもの、降水確率 `80`・`20` など）を削除した
- [ ] EC2・RDS・NAT Gateway などを作成していない

### 成果物と完了条件

提出のタイミングと方法は、教員の指示に従ってください。

- **成果物の例**（Slack の URL・API トークン・環境変数の画面が写らないように注意する）：次のスクリーンショット
  - 記録用の関数が天気ログアプリに登録したレコード（降水確率が入っているもの）
  - 記録用の関数の EventBridge のスケジュール設定画面
  - 天気ログアプリの Webhook の設定画面（URL が写らないように注意する）
  - 雨の地域の `CITY_ID` で記録用の関数を実行し、自動で Slack に届いた屋外用品の通知（うまくいかなかった場合は、天気ログに手で追加した降水確率 `80` のレコードで届いた通知でもよい）
- **レポート**：教員から指示があれば、[提出物とレポートの書き方](../../report.md)の開発編（JavaScript カスタマイズ編・REST API・AWS連携編）の雛形をもとに書く

**完了条件**: 記録用の関数が EventBridge で毎朝動いて外部 API のデータ（天気・降水確率）を天気ログに記録し、その記録をきっかけに通知用の関数が Webhook で動いて、降水確率が高いときは貸出中の屋外用品が Slack に通知される状態。
