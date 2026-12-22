"""
基本機能編の CSV 読み込み用ファイルを生成するスクリプト（「アプリ作成と CSV の読み込み」「ビュー・グラフ」「データの作り直し」の演習用教材、教員向け）

実行方法:
    python3 generate_import_csv.py                          # 返却予定日は、実行した日を授業日として決める
    python3 generate_import_csv.py --lesson-date 2026-10-20 # 「ビュー・グラフ」を扱う授業日を指定する

以下のファイルを書き出す。
- 演習用 CSV（学生に配布）: static/kintone/materials/equipment-import.csv
  UTF-8（BOM 付き）。100件。部の人が手で書いてきた Excel の台帳を、そのまま CSV にしたもの。
  「アプリ作成と CSV の読み込み」で、すべて文字列（1行）のアプリに読み込み、
  「フィールドの型を見直す」で、表記をそろえて正しい型のフィールドに入れ直す。わざと次の汚れを含めている。
    - 備品名の誤字3件（「アプリ作成と CSV の読み込み」の演習② の手順2で直させる）
    - 備品名・カテゴリ・状態の表記ゆれ（DIRTY_NAME・DIRTY_CATEGORY・DIRTY_STATUS）
    - 購入日は「2024/1/5」形式（0 を付けない）。数件だけ「2024年1月5日」形式（WAREKI_STYLE_DATES）
    - 貸出中は「○」と「貸出中」が混ざる
    - 購入金額は「12000」形式。数件だけ「12000円」形式（YEN_SUFFIX_PRICES）
- 演習用の台帳（学生に配布）: static/kintone/materials/equipment-ledger.xlsx
  演習用 CSV と同じ中身の Excel ファイル。「カテゴリ別集計」シートで、表記ゆれのせいで集計が分かれる様子を見せる。
- 教員デモ用の台帳: このディレクトリの 備品台帳_FINAL.xlsx・備品台帳_FINAL2_これが最新.xlsx・備品台帳_FINAL2_佐藤修正版.xlsx
  演習用の台帳と同じ中身を、3つのファイル名で保存したもの（「どれが最新か分からない」のデモ用）。
- 整えた CSV（学生に配布）: static/kintone/materials/equipment-clean.csv
  「フィールドの型を見直す」で表記をそろえたあとの、期待する値（購入日は 2024-11-18 形式、購入金額は数字だけ。備品名の誤字も直している）。
  「フィールドの型を見直す」でうまくいかなかった学生や、「Node.js で一括登録」の動作確認に使う。
- 保管場所の CSV（「ルックアップ・関連レコード」で学生に配布）: static/kintone/materials/locations.csv
  UTF-8（BOM 付き）。保管場所アプリに読み込む7件。場所名は、演習用 CSV の保管場所と同じ書き方にしている。
  建物・開いている時間は架空の値。鍵の管理者（ユーザー選択）は学生ごとに違うので入れない。
- 品目の CSV（「ルックアップ・関連レコード」で学生に配布）: static/kintone/materials/item-kinds.csv
  UTF-8（BOM 付き）。品目アプリに読み込む30件（品目名,カテゴリ）。ITEMS_BY_CATEGORY から作る。
- 失敗する CSV（教員のデモ用）: このディレクトリの equipment-import_失敗例.csv
  整えた CSV と同じ中身を、文字コードを Shift-JIS に、購入日を「2024年4月1日」形式にしている。
- 返却予定日の CSV（「ビュー・グラフ」で学生に配布）: static/kintone/materials/return-dates.csv
  UTF-8（BOM 付き）。貸出中の備品だけの「管理番号,返却予定日」。CSV 読み込みの「更新」で、
  管理番号を「更新キー」にして読み込ませる。返却予定日は、「ビュー・グラフ」を扱う授業日の3日前〜3週間後に散らばる。
  授業日に合わせるため、授業の前日に --lesson-date を指定して作り直す。
- 再読み込み用 CSV（「データの作り直し」で学生に配布）: static/kintone/materials/equipment-reimport.csv
  UTF-8（BOM 付き）。演習用と同じ100件を、「データの作り直し」を扱う時点のアプリの構造に合わせたもの。
  誤字は直し、貸出中フラグを除き、付属品テーブルの行を加えている。
  テーブルを含むので、先頭列を「レコードの開始行」にし、各レコードの1行目に「*」を書く。
  付属品のない備品にも、数量 0・単価 0 の行を1行入れる（付属品名は空）。

乱数のシードを固定しているので、授業日が同じなら何度実行しても同じ内容になる。
"""
import argparse
import csv
import random
from datetime import date, timedelta
from pathlib import Path

from openpyxl import Workbook

random.seed(2026)

MATERIALS_DIR = Path(__file__).parent
REPO_ROOT = Path(__file__).resolve().parents[4]

EXERCISE_CSV = REPO_ROOT / "static" / "kintone" / "materials" / "equipment-import.csv"
FAILING_CSV = MATERIALS_DIR / "equipment-import_失敗例.csv"
RETURN_DATES_CSV = REPO_ROOT / "static" / "kintone" / "materials" / "return-dates.csv"
REIMPORT_CSV = REPO_ROOT / "static" / "kintone" / "materials" / "equipment-reimport.csv"
LOCATIONS_CSV = REPO_ROOT / "static" / "kintone" / "materials" / "locations.csv"
ITEM_KINDS_CSV = REPO_ROOT / "static" / "kintone" / "materials" / "item-kinds.csv"
LEDGER_XLSX = REPO_ROOT / "static" / "kintone" / "materials" / "equipment-ledger.xlsx"
CLEAN_CSV = REPO_ROOT / "static" / "kintone" / "materials" / "equipment-clean.csv"
DEMO_LEDGER_FILENAMES = [
    "備品台帳_FINAL.xlsx",
    "備品台帳_FINAL2_これが最新.xlsx",
    "備品台帳_FINAL2_佐藤修正版.xlsx",
]

# 返却予定日は、授業日の何日前〜何日後に散らばらせるか
RETURN_DAYS_FROM = -3
RETURN_DAYS_TO = 21

# 「アプリ作成と CSV の読み込み」の演習①の「追加するフィールド」と同じ順番・同じ名前にする
HEADERS = ["備品名", "カテゴリ", "管理番号", "購入日", "購入金額", "状態", "保管場所", "貸出中フラグ"]

ROW_COUNT = 100

# カテゴリ・状態の正しい値（「フィールドの型を見直す」で作るドロップダウンの選択肢と一致させる）
ITEMS_BY_CATEGORY = {
    "スポーツ用品": [
        "サッカーボール", "バスケットボール", "バレーボール", "卓球ラケット",
        "テニスラケット", "野球バット", "グローブ", "ゼッケン",
        "ストップウォッチ", "縄跳び", "ゴムマット",
    ],
    "楽器": [
        "トランペット", "クラリネット", "フルート", "アルトサックス",
        "ホルン", "スネアドラム", "シンバル", "譜面台", "キーボード",
    ],
    "備品": [
        "折りたたみ椅子", "長机", "ホワイトボード", "プロジェクター",
        "延長コード", "拡声器", "テント", "ブルーシート", "工具セット", "台車",
    ],
}

# 品目ごとの購入金額（円）。架空の値。「計算フィールド」のランク（S・A・B・C）が、どれも何件かずつ出るようにしている
#   備品の総額（購入金額＋付属品の合計金額）: S 100,000以上 / A 30,000以上 / B 10,000以上 / C それ未満
PRICE_BY_ITEM = {
    "サッカーボール": 4000, "バスケットボール": 5000, "バレーボール": 4500, "卓球ラケット": 6000,
    "テニスラケット": 15000, "野球バット": 12000, "グローブ": 18000, "ゼッケン": 3000,
    "ストップウォッチ": 2500, "縄跳び": 800, "ゴムマット": 25000,
    "トランペット": 120000, "クラリネット": 110000, "フルート": 90000, "アルトサックス": 180000,
    "ホルン": 250000, "スネアドラム": 60000, "シンバル": 40000, "譜面台": 3500, "キーボード": 50000,
    "折りたたみ椅子": 3000, "長机": 15000, "ホワイトボード": 30000, "プロジェクター": 80000,
    "延長コード": 1500, "拡声器": 12000, "テント": 45000, "ブルーシート": 2000,
    "工具セット": 8000, "台車": 9800,
}

STORAGE_BY_CATEGORY = {
    "スポーツ用品": ["体育館倉庫", "第二体育館用具庫", "部室棟A"],
    "楽器": ["音楽室倉庫", "部室棟B"],
    "備品": ["会議室ロッカー", "部室棟1F倉庫", "部室棟A"],
}

# 保管場所アプリのレコード: 場所名 → (建物, 開いている時間)。場所名は STORAGE_BY_CATEGORY と同じ書き方にする
LOCATIONS = {
    "体育館倉庫": ("体育館", "平日 8:30〜19:00"),
    "第二体育館用具庫": ("第二体育館", "平日 8:30〜19:00"),
    "部室棟A": ("部室棟", "毎日 7:00〜21:00"),
    "部室棟B": ("部室棟", "毎日 7:00〜21:00"),
    "部室棟1F倉庫": ("部室棟", "平日 9:00〜17:00"),
    "音楽室倉庫": ("本館3階", "平日 8:30〜18:00"),
    "会議室ロッカー": ("本館2階", "平日 9:00〜17:00"),
}

# 良好が多めになるよう重み付けする
STATUSES = ["良好"] * 7 + ["要修理"] * 2 + ["紛失"]

# 備品名の誤字（演習② の手順2で直させる）: 管理番号 → (カテゴリ, 誤字の備品名)
#   EQ-0007「サッカーボーリ」→ サッカーボール
#   EQ-0042「クラリネッド」  → クラリネット
#   EQ-0088「延長コート」    → 延長コード
TYPOS = {
    7: ("スポーツ用品", "サッカーボーリ"),
    42: ("楽器", "クラリネッド"),
    88: ("備品", "延長コート"),
}

# 再読み込み用 CSV では、学生が「アプリ作成と CSV の読み込み」で直したあとの備品名にする
TYPO_FIXES = {
    "サッカーボーリ": "サッカーボール",
    "クラリネッド": "クラリネット",
    "延長コート": "延長コード",
}

# 「テーブル」の演習の「追加するフィールド」の付属品テーブル: 備品名 → [(付属品名, 数量, 単価)]
ACCESSORIES_BY_ITEM = {
    "テント": [("ペグ", 8, 300), ("ロープ", 4, 500), ("収納袋", 1, 1500)],  # 5,900円
    "プロジェクター": [("電源ケーブル", 1, 1500), ("HDMIケーブル", 1, 2000), ("リモコン", 1, 3000)],  # 6,500円
    "スネアドラム": [("スティック", 2, 1500), ("スタンド", 1, 6000)],  # 9,000円
    "キーボード": [("スタンド", 1, 4000), ("電源アダプタ", 1, 2500)],  # 6,500円
    "サッカーボール": [("空気入れ", 1, 1500), ("ボールネット", 1, 800)],  # 2,300円
    "ホワイトボード": [("マーカー", 4, 150), ("イレーザー", 1, 400)],  # 1,000円
    "拡声器": [("電池", 6, 200), ("ストラップ", 1, 500)],  # 1,700円
    "ストップウォッチ": [("電池", 2, 200)],  # 400円
}

# 台帳の汚れ（「フィールドの型を見直す」で直させる）。
# 管理番号 → 汚れた値。どの行を汚すかは決め打ちにして、表記をそろえる手順と数が毎回同じになるようにする。
# 行は build_rows() のあとで、元のカテゴリ・状態に合うものを DIRTY_SEED の乱数で選ぶ。
DIRTY_SEED = 7
DIRTY_CATEGORY = {
    # 正しい値 → [(汚れた値, 件数)]
    "スポーツ用品": [("スポーツ", 6), ("スポーツ用具", 3)],
    "楽器": [("楽器類", 4)],
    "備品": [("その他備品", 3)],
}
# 備品名の表記ゆれ（誤字の行とは重ねない）。ほかの汚れの行選びを変えないよう、別の乱数（DIRTY_SEED + 1）で選ぶ
DIRTY_NAME = {
    "サッカーボール": [("サッカー用ボール", 2)],
    "バスケットボール": [("バスケボール", 2)],
    "折りたたみ椅子": [("折り畳み椅子", 2)],
}
DIRTY_STATUS = {
    "良好": [("良い", 6)],
    "紛失": [("なくした", 2)],
}
# 「2024年1月5日」形式で書かれている行の数
WAREKI_STYLE_DATES = 5
# 貸出中の行のうち、「貸出中」と書かれている行の数（残りは「○」）
ON_LOAN_WRITTEN_OUT = 5
# 購入金額が「12000円」のように「円」付きで書かれている行の数。ほかの汚れの行選びを変えないよう、別の乱数（DIRTY_SEED + 2）で選ぶ
YEN_SUFFIX_PRICES = 8

REIMPORT_HEADERS = [
    "レコードの開始行", "備品名", "カテゴリ", "管理番号", "購入日", "購入金額", "状態", "保管場所",
    "付属品名", "数量", "単価",
]


def build_rows():
    categories = list(ITEMS_BY_CATEGORY.keys())
    rows = []
    for number in range(1, ROW_COUNT + 1):
        category = random.choice(categories)
        name = random.choice(ITEMS_BY_CATEGORY[category])
        if number in TYPOS:
            category, name = TYPOS[number]
        purchased = date(2019, 4, 1) + timedelta(days=random.randint(0, 365 * 6))
        status = random.choice(STATUSES)
        location = random.choice(STORAGE_BY_CATEGORY[category])
        # 紛失している備品は貸出中にしない
        on_loan = "貸出中" if status != "紛失" and random.random() < 0.3 else ""
        # 購入金額は乱数を使わずに品目で決める（ほかの値の乱数の並びを変えないため）
        price = PRICE_BY_ITEM[TYPO_FIXES.get(name, name)]
        rows.append((name, category, f"EQ-{number:04d}", purchased, price, status, location, on_loan))
    return rows


def make_dirty(rows):
    """整えた行から、汚れた台帳の行（すべて文字列）を作る"""
    rng = random.Random(DIRTY_SEED)
    dirty = [list(row) for row in rows]
    used = set()

    def pick(column, value, count):
        candidates = [i for i, row in enumerate(rows) if row[column] == value and (i, column) not in used]
        chosen = rng.sample(candidates, count)
        for i in chosen:
            used.add((i, column))
        return chosen

    for clean, variants in DIRTY_CATEGORY.items():
        for variant, count in variants:
            for i in pick(1, clean, count):
                dirty[i][1] = variant
    for clean, variants in DIRTY_STATUS.items():
        for variant, count in variants:
            for i in pick(5, clean, count):
                dirty[i][5] = variant

    wareki = set(rng.sample(range(len(rows)), WAREKI_STYLE_DATES))
    for i, row in enumerate(rows):
        d = row[3]
        dirty[i][3] = f"{d.year}年{d.month}月{d.day}日" if i in wareki else f"{d.year}/{d.month}/{d.day}"

    on_loan_rows = [i for i, row in enumerate(rows) if row[7]]
    written_out = set(rng.sample(on_loan_rows, ON_LOAN_WRITTEN_OUT))
    for i in on_loan_rows:
        dirty[i][7] = "貸出中" if i in written_out else "○"

    name_rng = random.Random(DIRTY_SEED + 1)
    for clean, variants in DIRTY_NAME.items():
        for variant, count in variants:
            candidates = [i for i, row in enumerate(rows) if row[0] == clean]
            assert len(candidates) >= count, f"{clean} の行が足りない"
            for i in name_rng.sample(candidates, count):
                dirty[i][0] = variant

    price_rng = random.Random(DIRTY_SEED + 2)
    for i in price_rng.sample(range(len(rows)), YEN_SUFFIX_PRICES):
        dirty[i][4] = f"{rows[i][4]}円"
    return [tuple(row) for row in dirty]


def write_dirty_csv(path, dirty_rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(HEADERS)
        writer.writerows(dirty_rows)
    print(f"生成しました: {path}")


def build_ledger_workbook(dirty_rows):
    wb = Workbook()
    ledger = wb.active
    ledger.title = "備品台帳"
    ledger.append(HEADERS)
    for row in dirty_rows:
        ledger.append(list(row))

    # カテゴリ別集計: 表記ゆれのせいで、同じカテゴリの件数が分かれてしまう
    summary = wb.create_sheet("カテゴリ別集計")
    summary.append(["カテゴリ（台帳に書かれている値）", "件数（COUNTIF）"])
    seen = []
    for row in dirty_rows:
        if row[1] not in seen:
            seen.append(row[1])
    for r, value in enumerate(seen, start=2):
        summary.cell(row=r, column=1, value=value)
        summary.cell(row=r, column=2, value=f"=COUNTIF(備品台帳!B:B,A{r})")
    summary.cell(
        row=len(seen) + 3,
        column=1,
        value="※「スポーツ」「スポーツ用具」は「スポーツ用品」のつもりで書かれているが、表記が違うため件数が分かれている",
    )
    return wb


def write_ledgers(dirty_rows):
    wb = build_ledger_workbook(dirty_rows)
    LEDGER_XLSX.parent.mkdir(parents=True, exist_ok=True)
    wb.save(LEDGER_XLSX)
    print(f"生成しました: {LEDGER_XLSX}")
    for filename in DEMO_LEDGER_FILENAMES:
        wb.save(MATERIALS_DIR / filename)
        print(f"生成しました: {MATERIALS_DIR / filename}")


def write_locations_csv():
    used = {loc for locs in STORAGE_BY_CATEGORY.values() for loc in locs}
    assert used == set(LOCATIONS), "保管場所の場所名が STORAGE_BY_CATEGORY と合っていない"
    LOCATIONS_CSV.parent.mkdir(parents=True, exist_ok=True)
    with open(LOCATIONS_CSV, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["場所名", "建物", "開いている時間"])
        for name, (building, hours) in LOCATIONS.items():
            writer.writerow([name, building, hours])
    print(f"生成しました: {LOCATIONS_CSV}")


def write_item_kinds_csv():
    ITEM_KINDS_CSV.parent.mkdir(parents=True, exist_ok=True)
    with open(ITEM_KINDS_CSV, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["品目名", "カテゴリ"])
        for category, items in ITEMS_BY_CATEGORY.items():
            for item in items:
                writer.writerow([item, category])
    print(f"生成しました: {ITEM_KINDS_CSV}")


def write_csv(path, rows, encoding, format_date):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding=encoding, newline="") as f:
        writer = csv.writer(f)
        writer.writerow(HEADERS)
        for name, category, number, purchased, price, status, location, on_loan in rows:
            writer.writerow([name, category, number, format_date(purchased), price, status, location, on_loan])
    print(f"生成しました: {path}")


def write_return_dates_csv(rows, lesson_date):
    # 演習用 CSV の乱数とは別の乱数を使う（演習用 CSV の中身を変えないため）
    rng = random.Random(lesson_date.toordinal())
    RETURN_DATES_CSV.parent.mkdir(parents=True, exist_ok=True)
    with open(RETURN_DATES_CSV, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["管理番号", "返却予定日"])
        for _name, _category, number, _purchased, _price, _status, _location, on_loan in rows:
            if on_loan:
                due = lesson_date + timedelta(days=rng.randint(RETURN_DAYS_FROM, RETURN_DAYS_TO))
                writer.writerow([number, due.isoformat()])
    print(f"生成しました: {RETURN_DATES_CSV}（授業日 {lesson_date.isoformat()} 基準）")


def write_reimport_csv(rows):
    REIMPORT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with open(REIMPORT_CSV, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(REIMPORT_HEADERS)
        for name, category, number, purchased, price, status, location, _on_loan in rows:
            name = TYPO_FIXES.get(name, name)
            record = ["*", name, category, number, purchased.isoformat(), price, status, location]
            accessories = ACCESSORIES_BY_ITEM.get(name)
            if not accessories:
                # テーブルの列がすべて空だと行のないレコードとして読み込まれ、
                # 小計がなく計算フィールドが #ERROR! になる。数量・単価を 0 にして、空の1行を作る
                writer.writerow(record + ["", 0, 0])
                continue
            # テーブルの2行目以降は、先頭列とテーブルの外のフィールドを空にする
            for i, (accessory, quantity, price) in enumerate(accessories):
                head = record if i == 0 else [""] * len(record)
                writer.writerow(head + [accessory, quantity, price])
    print(f"生成しました: {REIMPORT_CSV}")


def main():
    parser = argparse.ArgumentParser(description="基本機能編の CSV 読み込み用ファイルを生成する")
    parser.add_argument(
        "--lesson-date",
        type=date.fromisoformat,
        default=date.today(),
        help="「ビュー・グラフ」を扱う授業日（YYYY-MM-DD）。返却予定日はこの日を基準に決める。省略すると今日",
    )
    args = parser.parse_args()

    rows = build_rows()
    dirty_rows = make_dirty(rows)
    write_dirty_csv(EXERCISE_CSV, dirty_rows)
    write_ledgers(dirty_rows)
    # 整えた CSV では誤字も直す（備品名が品目アプリの品目名と一致するように）
    clean_rows = [(TYPO_FIXES.get(row[0], row[0]),) + tuple(row[1:]) for row in rows]
    write_csv(CLEAN_CSV, clean_rows, "utf-8-sig", lambda d: d.isoformat())
    write_csv(FAILING_CSV, clean_rows, "shift_jis", lambda d: f"{d.year}年{d.month}月{d.day}日")
    write_return_dates_csv(rows, args.lesson_date)
    write_reimport_csv(rows)
    write_locations_csv()
    write_item_kinds_csv()


if __name__ == "__main__":
    main()
