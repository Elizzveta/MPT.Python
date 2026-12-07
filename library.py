import os

FILE = "books.txt"

def load_books():
    books = []
    if not os.path.exists(FILE):
        return books
    with open(FILE, "r", encoding="utf-8") as f:
        for line in f.readlines():
            line = line.strip()
            if not line:
                continue
            parts = line.split(";")
            if len(parts) != 6:
                continue
            books.append({
                "id": int(parts[0]),
                "title": parts[1],
                "author": parts[2],
                "year": int(parts[3]),
                "total": int(parts[4]),
                "issued": int(parts[5]),
            })
    return books


def save_books(books):
    lines = []
    for b in books:
        lines.append(";".join([
            str(b["id"]),
            b["title"],
            b["author"],
            str(b["year"]),
            str(b["total"]),
            str(b["issued"]),
        ]))
    # writelines не добавляет \n — добавляем сами
    lines = [line + "\n" for line in lines]
    with open(FILE, "w", encoding="utf-8") as f:
        f.writelines(lines)


def free_count(book):
    return book["total"] - book["issued"]


def find_by_id(books, book_id):
    for b in books:
        if b["id"] == book_id:
            return b
    return None


def next_id(books):
    if not books:
        return 1
    return max(b["id"] for b in books) + 1


def print_book(b):
    print(f'  id={b["id"]:>3} | {b["title"]} — {b["author"]} ({b["year"]}) '
          f'| всего={b["total"]}, выдано={b["issued"]}, свободно={free_count(b)}')


def show_all(books):
    if not books:
        print("Каталог пуст.")
        return
    print(f"Всего записей: {len(books)}")
    for b in books:
        print_book(b)


def add_book(books):
    title = input("Название: ").strip()
    author = input("Автор: ").strip()
    try:
        year = int(input("Год: ").strip())
        total = int(input("Всего экземпляров: ").strip())
    except ValueError:
        print("Ошибка: год и количество должны быть числами.")
        return
    if total < 0:
        print("Ошибка: количество не может быть отрицательным.")
        return
    book = {
        "id": next_id(books),
        "title": title,
        "author": author,
        "year": year,
        "total": total,
        "issued": 0,
    }
    books.append(book)
    save_books(books)
    print(f"Добавлено, id={book['id']}")


def search(books):
    q = input("Фрагмент названия или автора: ").strip().lower()
    if not q:
        print("Пустой запрос.")
        return
    found = [b for b in books
             if q in b["title"].lower() or q in b["author"].lower()]
    if not found:
        print("Ничего не найдено.")
        return
    for b in found:
        print_book(b)


def edit_book(books):
    try:
        book_id = int(input("id книги для изменения: ").strip())
    except ValueError:
        print("Ошибка: id должен быть числом.")
        return
    book = find_by_id(books, book_id)
    if book is None:
        print("Книга не найдена.")
        return
    print("Текущие значения:")
    print_book(book)
    print("Оставьте поле пустым, чтобы не менять.")

    title = input(f"Название [{book['title']}]: ").strip()
    if title:
        book["title"] = title

    author = input(f"Автор [{book['author']}]: ").strip()
    if author:
        book["author"] = author

    year = input(f"Год [{book['year']}]: ").strip()
    if year:
        try:
            book["year"] = int(year)
        except ValueError:
            print("Год не изменён (не число).")

    total = input(f"Всего [{book['total']}]: ").strip()
    if total:
        try:
            new_total = int(total)
            if new_total < book["issued"]:
                print("Нельзя: всего меньше, чем уже выдано.")
            elif new_total < 0:
                print("Нельзя: отрицательное значение.")
            else:
                book["total"] = new_total
        except ValueError:
            print("Количество не изменено (не число).")

    save_books(books)
    print("Сохранено.")


def delete_book(books):
    try:
        book_id = int(input("id книги для удаления: ").strip())
    except ValueError:
        print("Ошибка: id должен быть числом.")
        return
    book = find_by_id(books, book_id)
    if book is None:
        print("Книга не найдена.")
        return
    print_book(book)
    if input("Удалить? (y/n): ").strip().lower() != "y":
        print("Отменено.")
        return
    books.remove(book)
    save_books(books)
    print("Удалено.")


def issue_book(books):
    try:
        book_id = int(input("id книги: ").strip())
        count = int(input("Сколько выдать: ").strip())
    except ValueError:
        print("Ошибка: нужны числа.")
        return
    if count <= 0:
        print("Количество должно быть положительным.")
        return
    book = find_by_id(books, book_id)
    if book is None:
        print("Книга не найдена.")
        return
    if free_count(book) < count:
        print(f"Недостаточно свободных: свободно {free_count(book)}.")
        return
    book["issued"] += count
    save_books(books)
    print(f"Выдано {count}. Свободно теперь: {free_count(book)}")


def return_book(books):
    try:
        book_id = int(input("id книги: ").strip())
        count = int(input("Сколько вернуть: ").strip())
    except ValueError:
        print("Ошибка: нужны числа.")
        return
    if count <= 0:
        print("Количество должно быть положительным.")
        return
    book = find_by_id(books, book_id)
    if book is None:
        print("Книга не найдена.")
        return
    if count > book["issued"]:
        print(f"Нельзя вернуть больше, чем выдано ({book['issued']}).")
        return
    book["issued"] -= count
    save_books(books)
    print(f"Принято {count}. Выдано теперь: {book['issued']}")


def stats(books):
    titles = len(books)
    total = sum(b["total"] for b in books)
    issued = sum(b["issued"] for b in books)
    free = sum(free_count(b) for b in books)
    print("--- Статистика ---")
    print(f"Наименований: {titles}")
    print(f"Всего экземпляров: {total}")
    print(f"Выдано: {issued}")
    print(f"Свободно: {free}")


def print_menu():
    print()
    print("_____ Библиотека _____")
    print("1. Показать все книги")
    print("2. Добавить книгу")
    print("3. Найти по фрагменту названия или автора")
    print("4. Изменить книгу")
    print("5. Удалить книгу")
    print("6. Выдать экземпляры")
    print("7. Принять возврат")
    print("8. Статистика")
    print("0. Выход")


def main():
    books = load_books()
    print(f"Рабочая папка: {os.getcwd()}")
    print(f"Загружено записей: {len(books)}")

    while True:
        print_menu()
        choice = input("Выбор: ").strip()
        if choice == "1":
            show_all(books)
        elif choice == "2":
            add_book(books)
        elif choice == "3":
            search(books)
        elif choice == "4":
            edit_book(books)
        elif choice == "5":
            delete_book(books)
        elif choice == "6":
            issue_book(books)
        elif choice == "7":
            return_book(books)
        elif choice == "8":
            stats(books)
        elif choice == "0":
            save_books(books)
            print("Сохранено. Выход.")
            break
        else:
            print("Нет такого пункта.")


if __name__ == "__main__":
    main()