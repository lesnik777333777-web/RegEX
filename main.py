import csv
import re
from pprint import pprint

# Чтение исходного файла
with open("phonebook_raw.csv", encoding="utf-8") as f:
    rows = csv.reader(f, delimiter=",")
    contacts_list = list(rows)

# Заголовок (первая строка)
header = contacts_list[0]
data_rows = contacts_list[1:]  # остальные строки

# 1. Нормализация ФИО (первые три поля)
def normalize_names(row):
    # Берём первые три элемента, объединяем через пробел и разбиваем по пробелам
    full_name_parts = ' '.join(row[:3]).split()
    # Заполняем поля lastname, firstname, surname
    lastname = full_name_parts[0] if len(full_name_parts) > 0 else ''
    firstname = full_name_parts[1] if len(full_name_parts) > 1 else ''
    surname = full_name_parts[2] if len(full_name_parts) > 2 else ''
    # Возвращаем обновлённую строку (первые три поля заменены)
    row[0] = lastname
    row[1] = firstname
    row[2] = surname
    return row

# 2. Нормализация телефонов
def normalize_phone(phone_str):
    if not phone_str:
        return ''
    # Ищем номер и добавочный
    # Паттерн: возможный код (+7 или 8), затем 10 цифр с разделителями, и опционально добавочный
    pattern = r'(\+7|8)?\s*\(?(\d{3})\)?[\s-]*(\d{3})[\s-]*(\d{2})[\s-]*(\d{2})(\s*\(?доб\.?\s*(\d+)\)?)?'
    match = re.search(pattern, phone_str)
    if match:
        code = match.group(1) if match.group(1) else '8'  # если нет кода, считаем 8
        # Если код 8, заменяем на +7
        if code == '8':
            code = '+7'
        elif code == '+7':
            pass
        else:
            # если что-то другое, приводим к +7 (но обычно только 8 или +7)
            code = '+7'
        part2 = match.group(2)
        part3 = match.group(3)
        part4 = match.group(4)
        part5 = match.group(5)
        ext = match.group(7) if match.group(7) else ''
        if ext:
            formatted = f'{code}({part2}){part3}-{part4}-{part5} доб.{ext}'
        else:
            formatted = f'{code}({part2}){part3}-{part4}-{part5}'
        return formatted
    # Если не удалось распарсить, возвращаем исходную строку (или пустую)
    return phone_str

# Обрабатываем все строки данных
processed_rows = []
for row in data_rows:
    row = normalize_names(row)
    # Телефон находится в индексе 5 (шестой столбец)
    if len(row) > 5:
        row[5] = normalize_phone(row[5])
    processed_rows.append(row)

# 3. Объединение дублей по (фамилия, имя)
contacts_dict = {}
for row in processed_rows:
    key = (row[0], row[1])  # lastname, firstname
    if key not in contacts_dict:
        contacts_dict[key] = row
    else:
        # Объединяем: если какое-то поле пустое, а в новой записи не пустое, заменяем
        existing = contacts_dict[key]
        for i in range(len(row)):
            if i == 0 or i == 1:  # Фамилию и имя не трогаем, они одинаковы
                continue
            if not existing[i] and row[i]:
                existing[i] = row[i]
        # При необходимости можно объединить телефон и email (если они разные, но по условию они должны быть одинаковыми)

# Преобразуем словарь обратно в список, начиная с заголовка
final_contacts = [header] + list(contacts_dict.values())

# Сохраняем результат
with open("phonebook.csv", "w", encoding="utf-8") as f:
    datawriter = csv.writer(f, delimiter=',')
    datawriter.writerows(final_contacts)

# Для проверки выведем результат
pprint(final_contacts)