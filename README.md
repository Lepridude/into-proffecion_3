# Практическая работа №3 — Аналитика данных и low-code технология

**Студент:** Архангельский Данила Андреевич  
**Группа:** ИСТ-05  
**Репозиторий:** https://github.com/Lepridude/into-proffecion_3

## Состав проекта

- [`loginom/АрхангельскийДанила.lgp`](loginom/АрхангельскийДанила.lgp) — пакет Loginom с тремя модулями. Зависимости описаны в [`loginom/README.md`](loginom/README.md).
- `report.md` — полный текст отчёта.
- `INSTRUCTION.md` — последовательность сборки трёх модулей в Loginom.
- `reflection3.md` — оформленная рефлексия по практическому занятию.
- `reference_results.md` — происхождение данных, контрольные значения и формулы.
- `analysis.py` — расчёты вопросов 1–5 и сравнение выгрузок ABC-XYZ.
- `lgd_to_csv.py` — конвертация учебного `transactions_diy.lgd` без установки Loginom.
- `requirements.txt` — зависимости Python.
- `data/README.md` — требования к входным CSV.

## Результаты

Результаты получены по публичной копии полного набора из 1 008 688 строк. Вопросы 1–4 рассчитаны в Python, вопрос 5 проверен в Loginom с Silver Kit 3.2.0.

- 401 клиент с расходами не более 100 руб. за период;
- средние суммарные расходы одновизитного клиента — 3 535,45 руб. (округлённый ответ — 3 535 руб.);
- 275 клиентов с более чем 50 уникальными календарными датами покупок;
- 248 товаров с простой средней ценой не выше 10 руб.;
- 7 543 товара из 21 767 общих сменили сегмент ABC-XYZ по результату Loginom.

В независимом расчёте Python получено 7 544 изменения при делителе `n−1` и 7 634 при делителе `n`. [Выгрузка на экране Loginom](loginom/abcxyz-native.png) · [Происхождение данных и детали расчёта](reference_results.md)

## Запуск без Loginom

Скачайте учебный `transactions_diy.lgd` или воспользуйтесь [публичной контрольной копией](https://github.com/Kratosyan7/siibd-mirea/blob/main/%D0%A0%D0%A2%204/transactions_diy.lgd) и положите файл в каталог `data/`.

```bash
python3 -m pip install -r requirements.txt
python3 lgd_to_csv.py data/transactions_diy.lgd data/transactions.csv
python3 analysis.py data/transactions.csv --abcxyz-python
```

Если CSV транзакций уже есть, пропустите конвертацию. Для сравнения двух готовых выгрузок Loginom используйте:

```bash
python3 analysis.py data/transactions.csv \
  --segments-all data/abcxyz_all.csv \
  --segments-6m data/abcxyz_6m.csv
```

Поддерживаются русские имена полей и английские имена исходного набора `trDte`, `clientID`, `item`, `quantity`, `amount`.

## Проверка скрипта

Запуск регрессионных тестов:

```bash
python3 -m pip install -r requirements.txt
python3 -m unittest discover -s tests -v
```

Тесты проверяют расчёты клиентских метрик, учёт визитов по уникальным календарным датам, исключение нулевого количества при расчёте цены и сравнение полной пары ABC-XYZ только для общих товаров. Некорректные выгрузки с пустыми значениями или дублирующимися товарами отклоняются.

Для запуска `.lgp` в Loginom нужны `/data/transactions_diy.lgd` и `/libs/silver_kit/loginom_silver_kit.lgp` версии 3.2.x. Пакет проверен на демостенде Loginom после перенастройки путей к файлу данных и библиотеке. [Инструкция для Loginom](INSTRUCTION.md)
