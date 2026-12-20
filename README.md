# NexusCore Clipboard (Python)

Модульное приложение на Python 3.11+ по архитектуре NexusCore.
Фича: чтение изображения из буфера обмена и его сохранение через плагин.

## Структура (3 папки)
- `core/` — модели, Result, Protocol-контракты
- `modules/` — infra / services / plugins
- `app/` — DI-контейнер и точка сборки

## Запуск
```powershell
$env:PYTHONPATH="."
python app/main.py