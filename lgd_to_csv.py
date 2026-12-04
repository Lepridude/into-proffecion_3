#!/usr/bin/env python3
"""Convert the LZO-compressed transactions_diy.lgd dataset to CSV."""

import argparse
import csv
import struct
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import NamedTemporaryFile

import lzokay


SIGNATURE = b"BGDATA\x02\x00\x02\x00\x01\x00\x00\x00\x00\x00"
END_OF_LZO = b"\x11\x00\x00"
BLOCK_SIZE = 128 * 1024
FIELDS = ("TrDte", "BCode", "ClientID", "Item", "ItemGroup", "Quantity", "Amount")
ROW = struct.Struct("<qqqqdddI")
EPOCH = datetime(1899, 12, 30)


def read_payload(path: Path) -> bytearray:
    payload = bytearray()
    with path.open("rb") as source:
        if source.read(len(SIGNATURE)) != SIGNATURE:
            raise ValueError("Ожидается LZO-версия учебного файла transactions_diy.lgd.")

        while header := source.read(4):
            marker, = struct.unpack("<I", header)
            # Full blocks store the packed length with its high bit set.
            full_block = marker >= 1 << 31
            if full_block:
                packed_size = (marker & 0x7fffffff) - 4
                if source.read(2) != b"\x04\x00":
                    raise ValueError("Неизвестный заголовок блока LGD.")
                raw_size = BLOCK_SIZE
            else:
                packed_length, raw_size = struct.unpack("<HH", header)
                packed_size = packed_length - 2

            if not 0 < packed_size <= BLOCK_SIZE or not 0 < raw_size <= BLOCK_SIZE:
                raise ValueError("Некорректный размер блока LGD.")
            packed = source.read(packed_size)
            if len(packed) != packed_size:
                raise ValueError("Блок LGD обрезан.")
            payload.extend(lzokay.decompress(packed + END_OF_LZO, raw_size))
            if not full_block:
                if source.read(1):
                    raise ValueError("Неожиданные данные после последнего блока LGD.")
                break
    return payload


def iter_transactions(payload: bytearray):
    schema_size, field_count = struct.unpack_from("<II", payload)
    if schema_size >= len(payload) or field_count != len(FIELDS) or any(
        name.encode("utf-16-le") not in payload[8:schema_size] for name in FIELDS
    ):
        raise ValueError("Схема LGD отличается от учебного набора транзакций.")

    row_count, = struct.unpack_from("<Q", payload, schema_size + 5)
    offset = schema_size + 13
    previous_strings = [None] * 4
    dates = {}
    for _ in range(row_count):
        row_size, = struct.unpack_from("<I", payload, offset)
        offset += 4
        end = offset + row_size
        if row_size < ROW.size or end > len(payload):
            raise ValueError("Некорректный размер строки LGD.")
        *string_offsets, quantity, amount, date_value, flags = ROW.unpack_from(payload, offset)
        if flags != 128:
            raise ValueError("Неизвестный формат строки в учебном LGD.")
        for index, field_offset in enumerate(string_offsets):
            # -1 carries forward the previous value for this column.
            if field_offset == -1 and previous_strings[index] is not None:
                continue
            if not ROW.size <= field_offset <= row_size - 4:
                raise ValueError("Некорректная ссылка на строковое поле LGD.")
            length, = struct.unpack_from("<I", payload, offset + field_offset)
            start = offset + field_offset + 4
            stop = start + length * 2
            if stop > end:
                raise ValueError("Строковое поле выходит за пределы записи LGD.")
            previous_strings[index] = payload[start:stop].decode("utf-16-le")
        if date_value not in dates:
            stamp = EPOCH + timedelta(days=date_value)
            dates[date_value] = stamp.isoformat(sep=" ") if date_value % 1 else stamp.date().isoformat()
        yield dates[date_value], *previous_strings, quantity, amount
        offset = end

    if offset != len(payload):
        raise ValueError("Число записей не совпадает с заголовком LGD.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("lgd", type=Path)
    parser.add_argument("csv", type=Path)
    args = parser.parse_args()
    if args.lgd.resolve() == args.csv.resolve():
        parser.error("Укажите отдельный выходной файл CSV.")

    temp_path = None
    try:
        payload = read_payload(args.lgd)
        with NamedTemporaryFile(mode="w", encoding="utf-8", newline="", dir=args.csv.parent,
                                delete=False) as temp:
            temp_path = Path(temp.name)
            writer = csv.writer(temp)
            writer.writerow(FIELDS)
            writer.writerows(iter_transactions(payload))
        temp_path.replace(args.csv)
    except (OSError, ValueError, struct.error, lzokay.LzokayError) as error:
        parser.exit(1, f"Ошибка конвертации: {error}\n")
    finally:
        if temp_path is not None:
            temp_path.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
