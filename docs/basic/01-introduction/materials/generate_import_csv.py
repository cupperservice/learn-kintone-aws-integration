"""
基本機能編の CSV 読み込み用ファイルを生成するスクリプト（「アプリ作成と CSV の読み込み」「ビュー・グラフ」「データの作り直し」の演習用教材、教員向け）

実行方法:
    python3 generate_import_csv.py                          # 返却予定日は、実行した日を授業日として決める
    python3 generate_import_csv.py --lesson-date 2026-10-20 # 「ビュー・グラフ」を扱う授業日を指定する

以下の4ファイルを書き出す。
- 演習用 CSV（学生に配布）: static/kintone/materials/equipment-import.csv
  UTF-8（BOM 付き）。100件。備品名の誤字を3件わざと含めている（演習② の手順2で直させる）。
- 失敗する CSV（教員のデモ用）: このディレクトリの equipment-import_失敗例.csv
  中身は演習用と同じだが、文字コードを Shift-JIS に、購入日を「2024年4月1日」形式にしている。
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

random.seed(2026)

MATERIALS_DIR = Path(__file__).parent
REPO_ROOT = Path(__file__).resolve().parents[4]

EXERCISE_CSV = REPO_ROOT / "static" / "kintone" / "materials" / "equipment-import.csv"
FAILING_CSV = MATERIALS_DIR / "equipment-import_失敗例.csv"
RETURN_DATES_CSV = REPO_ROOT / "static" / "kintone" / "materials" / "return-dates.csv"
REIMPORT_CSV = REPO_ROOT / "static" / "kintone" / "materials" / "equipment-reimport.csv"

# 返却予定日は、授業日の何日前〜何日後に散らばらせるか
RETURN_DAYS_FROM = -3
RETURN_DAYS_TO = 21

# 「アプリ作成と CSV の読み込み」の演習①の「追加するフィールド」と同じ順番・同じ名前にする
HEADERS = ["備品名", "カテゴリ", "管理番号", "購入日", "状態", "保管場所", "貸出中フラグ"]

ROW_COUNT = 100

# カテゴリ・状態の値は、アプリのドロップダウンの選択肢と一致させる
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

STORAGE_BY_CATEGORY = {
    "スポーツ用品": ["体育館倉庫", "第二体育館用具庫", "部室棟A"],
    "楽器": ["音楽室倉庫", "部室棟B"],
    "備品": ["会議室ロッカー", "部室棟1F倉庫", "部室棟A"],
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
# 付属品の合計金額が5,000円以上（返却時の確認が出る）の備品と、5,000円未満の備品を混ぜている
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

REIMPORT_HEADERS = [
    "レコードの開始行", "備品名", "カテゴリ", "管理番号", "購入日", "状態", "保管場所",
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
        rows.append((name, category, f"EQ-{number:04d}", purchased, status, location, on_loan))
    return rows


def write_csv(path, rows, encoding, format_date):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding=encoding, newline="") as f:
        writer = csv.writer(f)
        writer.writerow(HEADERS)
        for name, category, number, purchased, status, location, on_loan in rows:
            writer.writerow([name, category, number, format_date(purchased), status, location, on_loan])
    print(f"生成しました: {path}")


def write_return_dates_csv(rows, lesson_date):
    # 演習用 CSV の乱数とは別の乱数を使う（演習用 CSV の中身を変えないため）
    rng = random.Random(lesson_date.toordinal())
    RETURN_DATES_CSV.parent.mkdir(parents=True, exist_ok=True)
    with open(RETURN_DATES_CSV, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["管理番号", "返却予定日"])
        for _name, _category, number, _purchased, _status, _location, on_loan in rows:
            if on_loan:
                due = lesson_date + timedelta(days=rng.randint(RETURN_DAYS_FROM, RETURN_DAYS_TO))
                writer.writerow([number, due.isoformat()])
    print(f"生成しました: {RETURN_DATES_CSV}（授業日 {lesson_date.isoformat()} 基準）")


def write_reimport_csv(rows):
    REIMPORT_CSV.parent.mkdir(parents=True, exist_ok=True)
    with open(REIMPORT_CSV, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(REIMPORT_HEADERS)
        for name, category, number, purchased, status, location, _on_loan in rows:
            name = TYPO_FIXES.get(name, name)
            record = ["*", name, category, number, purchased.isoformat(), status, location]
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
    write_csv(EXERCISE_CSV, rows, "utf-8-sig", lambda d: d.isoformat())
    write_csv(FAILING_CSV, rows, "shift_jis", lambda d: f"{d.year}年{d.month}月{d.day}日")
    write_return_dates_csv(rows, args.lesson_date)
    write_reimport_csv(rows)


if __name__ == "__main__":
    main()
