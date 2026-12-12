# Фактическое состояние исходного архива

Источник: С++(2).zip, SHA-256 `9cc111345a30a1742c7f68f38949594d77313a39be0d146ed6bd76c7e2b409be`.

Проверены main.cpp, core/error.hpp, build/tools/driver.py, bootstrap.py и перечень файлов. main.cpp выбирает WinAPI/GTK по макросу; core содержит error.hpp. Сборщик обнаруживает core/**/*.cpp, тесты *_test.cpp рекурсивно. Bootstrap создаёт venv без pip, ищет Scripts и bin. В архиве есть pdf_report.py. Документация v0.7 размещена в docs/01_NOTES–05_EVIDENCE. Архив содержит локальный venv, EXE, журналы и кэши; они не нужны в патче.

Добавление MD меняет инвентарь SHA-256. Эталон не обновлён автоматически. После просмотра изменений выполнить main.bat baseline, затем check.bat all. Windows не запускалась в этой итерации.
