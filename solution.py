import json
import re
from collections import Counter


# Исходный текст
text = """
Во глубине сибирских руд
Храните гордое терпенье
Не пропадет ваш скорбный труд
И дум высокое стремленье
"""

words = re.findall(r"[а-яё]+", text.lower())

# Проверка на пустой ввод перед началом работы
if not words:
    raise ValueError("Входной текст пуст или не содержит русских букв.")

# Считаем буквы в каждом слове
word_letters = [Counter(word) for word in words]

# Все используемые буквы
letters = sorted({
    letter
    for word in word_letters
    for letter in word
})

# Максимальное количество каждой буквы в одном слове
limits = {
    letter: max(word[letter] for word in word_letters)
    for letter in letters
}

# Сортируем буквы по частоте использования
letters.sort(
    key=lambda x: sum(word[x] > 0 for word in word_letters),
    reverse=True
)

best_profit = float("-inf")
best_stock = {}


# Считаем прибыль при заданном наборе букв
def calculate_profit(stock):

    # Защита от деления на ноль
    if not words:
        raise ValueError("Невозможно рассчитать прибыль: список слов пуст.")

    profit = 0

    for word in word_letters:

        missing = sum(
            max(0, count - stock.get(letter, 0))
            for letter, count in word.items()
        )

        if missing == 0:
            profit += 40

        elif missing == 1:
            profit += 38

        else:
            profit -= 10

    # Средняя прибыль за день минус хранение букв
    return profit / len(words) - sum(stock.values())


# Перебираем варианты
def search(index, stock):
    global best_profit, best_stock
    upper_profit = 0
    for word in word_letters:
        missing = sum(
            max(0, count - stock.get(letter, 0))
            for letter, count in word.items()
            if letter in stock
        )
        if missing >= 2:
            upper_profit -= 10
        else:
            upper_profit += 40

    # Учитываем уже выбранные буквы на складе
    upper_profit = (
        upper_profit / len(words) - sum(stock.values())
    )

    # Отсекаем варианты, которые не улучшат результат
    if upper_profit <= best_profit:
        return

    # Все буквы выбраны
    if index == len(letters):

        profit = calculate_profit(stock)

        if profit > best_profit:
            best_profit = profit
            best_stock = stock.copy()

        return

    letter = letters[index]

    # Пробуем все возможные количества буквы
    for count in range(limits[letter] + 1):

        stock[letter] = count
        search(index + 1, stock)

    del stock[letter]


# Запускаем поиск
search(0, {})


# Выводим результат
result = {
    letter: count
    for letter, count in sorted(best_stock.items())
    if count > 0
}

print("Оптимальный набор букв:")
print(result)

print("Ожидаемая прибыль в день:")
print(round(best_profit, 2), "руб.")

# Сохраняем результат в JSON-файл
output = {
    "optimal_stock": result,
    "expected_daily_profit": round(best_profit, 2)
}

with open("result.json", "w", encoding="utf-8") as file:
    json.dump(output, file, ensure_ascii=False, indent=4)

print("Результат сохранён в файл result.json")
