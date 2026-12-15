"""
備品台帳.xlsx を生成するスクリプト（「アプリ作成と CSV の読み込み」のデモ用教材、教員向け）

実行方法:
    python3 generate_equipment_ledger.py

同じ内容のファイルを、中身を変えずに3つのファイル名で
このディレクトリ配下に書き出す（編集競合あるあるデモ用）。
"""
import random
from datetime import date, timedelta
from pathlib import Path

from openpyxl import Workbook

random.seed(42)

OUTPUT_DIR = Path(__file__).parent
OUTPUT_FILENAMES = [
    "備品台帳_FINAL.xlsx",
    "備品台帳_FINAL2_これが最新.xlsx",
    "備品台帳_FINAL2_佐藤修正版.xlsx",
]

LEDGER_SHEET_NAME = "備品台帳"
SUMMARY_SHEET_NAME = "カテゴリ別集計"

HEADERS = ["備品名", "カテゴリ", "管理番号", "購入日", "状態", "保管場所", "貸出中フラグ"]

# カテゴリごとの備品名候補（出現頻度の重み付けのため重複あり）。
# 「サッカーボール」「サッカー用ボール」で意図的に表記ゆれを仕込んでいる。
ITEMS_BY_CATEGORY = {
    "スポーツ用品": [
        "サッカーボール", "サッカーボール", "サッカーボール", "サッカーボール",
        "サッカー用ボール", "サッカー用ボール", "サッカー用ボール",
        "バスケットボール", "バレーボール", "卓球ラケット", "テニスラケット",
        "野球バット", "グローブ", "ゼッケン", "スパイクシューズ",
        "ストップウォッチ", "縄跳び", "ラケットバッグ", "ゴムマット",
    ],
    "楽器": [
        "トランペット", "クラリネット", "フルート", "アルトサックス",
        "ホルン", "チューバ", "スネアドラム", "バスドラム", "シンバル",
        "指揮棒", "譜面台", "キーボード", "ハーモニカ",
    ],
    "備品": [
        "折りたたみ椅子", "長机", "ホワイトボード", "プロジェクター",
        "延長コード", "拡声器", "テント", "ブルーシート", "工具セット",
        "はしご", "台車", "段ボール箱", "養生テープ",
    ],
}

STATUSES = ["良好", "良好", "良好", "要修理", "紛失"]

STORAGE_LOCATIONS = [
    "部室棟A", "部室棟B", "体育館倉庫", "音楽室倉庫",
    "第二体育館用具庫", "部室棟1F倉庫", "会議室ロッカー",
]

ROW_COUNT = 150


def build_rows():
    categories = list(ITEMS_BY_CATEGORY.keys())
    rows = []
    for management_no in range(1, ROW_COUNT + 1):
        category = random.choice(categories)
        item_name = random.choice(ITEMS_BY_CATEGORY[category])
        purchase_date = date(2021, 4, 1) + timedelta(days=random.randint(0, 365 * 4))
        status = random.choice(STATUSES)
        location = random.choice(STORAGE_LOCATIONS)
        on_loan = random.random() < 0.3
        rows.append(
            [
                item_name,
                category,
                f"EQ-{management_no:04d}",
                purchase_date,
                status,
                location,
                on_loan,
            ]
        )
    return rows


def build_workbook():
    wb = Workbook()
    ledger = wb.active
    ledger.title = LEDGER_SHEET_NAME
    ledger.append(HEADERS)
    for row in build_rows():
        ledger.append(row)

    summary = wb.create_sheet(SUMMARY_SHEET_NAME)
    summary.append(["カテゴリ", "備品名（表記ゆれに注意）", "件数（COUNTIF）"])

    ledger_ref = f"'{LEDGER_SHEET_NAME}'!A:A"
    row_idx = 2
    for category, items in ITEMS_BY_CATEGORY.items():
        for item_name in sorted(set(items)):
            summary.cell(row=row_idx, column=1, value=category)
            summary.cell(row=row_idx, column=2, value=item_name)
            summary.cell(
                row=row_idx, column=3, value=f"=COUNTIF({ledger_ref},B{row_idx})"
            )
            row_idx += 1

    summary.cell(
        row=row_idx + 1,
        column=1,
        value=(
            "※「サッカーボール」と「サッカー用ボール」は本来同じ備品だが、"
            "表記が違うため件数が分かれてしまっている（表記ゆれの実例）"
        ),
    )
    return wb


def main():
    wb = build_workbook()
    for filename in OUTPUT_FILENAMES:
        wb.save(OUTPUT_DIR / filename)
        print(f"生成しました: {OUTPUT_DIR / filename}")


if __name__ == "__main__":
    main()
