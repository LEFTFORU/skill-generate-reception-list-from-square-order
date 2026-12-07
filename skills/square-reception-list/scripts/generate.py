"""Generate a two-column reception CSV from Square order exports."""

import argparse
import csv
import io
import re
from collections import Counter
from decimal import Decimal
from pathlib import Path


def generate(inputs, output, name_source):
    rows, seen = [], {}
    duplicates = 0
    for path in inputs:
        raw = path.read_bytes()
        encoding = "utf-16" if raw.startswith((b"\xff\xfe", b"\xfe\xff")) else "utf-8-sig"
        content = raw.decode(encoding)
        if not content.strip():
            raise ValueError(f"{path.name}: 空ファイルです")
        delimiter = "\t" if "\t" in content.splitlines()[0] else ","
        reader = csv.DictReader(io.StringIO(content), delimiter=delimiter)
        required = {"レシート番号", "商品数", "注文が返金された金額", "商品バリエーション"}
        required.add("注文名" if name_source == "order" else "商品カスタマイズ")
        if not required.issubset(reader.fieldnames or []):
            raise ValueError(f"{path.name}: 必要なSquare列がありません")
        for line, row in enumerate(reader, 2):
            location = f"{path.name}:{line}"
            if None in row or any(value is None for value in row.values()):
                raise ValueError(f"{location}: 列数が一致しません")
            receipt = row["レシート番号"].strip()
            if not receipt:
                raise ValueError(f"{location}: レシート番号が空です")
            if receipt in seen:
                if seen[receipt] != row:
                    raise ValueError(f"{location}: 同じレシート番号に異なる内容があります")
                duplicates += 1
                continue
            seen[receipt] = row
            if Decimal(row["注文が返金された金額"].strip() or "0") != 0:
                raise ValueError(f"{location}: 返金の扱いを確認してください")
            if Decimal(row["商品数"]) != 1:
                raise ValueError(f"{location}: 商品数が1ではありません。参加者を確認してください")
            if name_source == "order":
                name = row["注文名"].strip()
            else:
                match = re.fullmatch(
                    r"\s*1\s*x\s*受付名（ハンドルネーム可）\s*[:：]\s*([^\r\n]+)\s*",
                    row["商品カスタマイズ"],
                )
                name = match.group(1).strip() if match else ""
            ticket = row["商品バリエーション"].strip()
            if not name or not ticket:
                raise ValueError(f"{location}: 名前またはチケット種別を確認してください")
            rows.append([name, ticket])
    if not rows:
        raise ValueError("参加者がありません")
    expected = [["名前", "チケット種別"], *rows]
    with output.open("x", encoding="utf-8-sig", newline="") as stream:
        csv.writer(stream).writerows(expected)
    with output.open(encoding="utf-8-sig", newline="") as stream:
        if list(csv.reader(stream)) != expected:
            raise ValueError("出力の読み戻し検証に失敗しました")
    print(f"出力: {output}\n人数: {len(rows)}\n種別: {dict(Counter(r[1] for r in rows))}\n重複除外: {duplicates}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inputs", nargs="+", type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument("--name-source", choices=["reception", "order"], default="reception")
    args = parser.parse_args()
    try:
        generate(args.inputs, args.output, args.name_source)
    except (ValueError, OSError, csv.Error, ArithmeticError) as error:
        parser.exit(1, f"生成中止: {error}\n")
