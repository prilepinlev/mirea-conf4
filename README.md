# Конвертер учебного конфигурационного языка в JSON

## 1. Общее описание

Инструмент командной строки для преобразования текста на учебном конфигурационном языке в формат JSON.

**Используемый инструмент синтаксического разбора:** [Lark](https://github.com/lark-parser/lark) — современная библиотека для создания парсеров на Python с поддержкой LALR(1) и Earley алгоритмов.

**Основные возможности:**
- Формальная грамматика языка в нотации EBNF
- Автоматическое построение дерева разбора с помощью Lark
- Выявление синтаксических ошибок с указанием строки и позиции
- Поддержка констант на этапе трансляции
- Вывод результата в формате JSON в стандартный вывод

**Синтаксис языка:**
- Многострочные комментарии: `{ ... }`
- Числа: десятичные (`123`) и шестнадцатеричные (`0xFF`)
- Строки: `"текст"`
- Словари: `begin ... end`
- Объявление констант: `(def имя значение)`
- Использование констант: `$имя$`

---

## 2. Описание всех функций и настроек

### Грамматика языка (Lark EBNF)

```
start: definition* value

definition: "(" "def" NAME value ")"

value: number | string | dict | const_ref

dict: "begin" assignment* "end"
assignment: NAME ":=" value ";"

const_ref: "$" NAME "$"

number: DEC_NUMBER | HEX_NUMBER
string: ESCAPED_STRING

DEC_NUMBER: /[0-9]+/
HEX_NUMBER: /0[xX][0-9a-fA-F]+/
NAME: /[a-zA-Z][a-zA-Z0-9_]*/
ESCAPED_STRING: "\"" /([^"\\]|\\.)*/ "\""
COMMENT: "{" /[^}]*/ "}"
```

### Класс `ConfigTransformer`
Трансформер Lark для преобразования дерева разбора в Python-объекты.

| Метод | Описание |
|-------|----------|
| `start(items)` | Обрабатывает корневое правило грамматики |
| `definition(items)` | Обрабатывает определение константы `(def имя значение)` |
| `dict(*assignments)` | Обрабатывает словарь `begin ... end` |
| `assignment(items)` | Обрабатывает присваивание `имя := значение;` |
| `const_ref(items)` | Обрабатывает ссылку на константу `$имя$` |
| `number(items)` | Преобразует число в `int` |
| `string(items)` | Преобразует строку с обработкой escape-последовательностей |

### Функция `parse(text: str) -> Any`
Основная функция для парсинга текста конфигурации.

**Параметры:**
- `text` — исходный текст на конфигурационном языке

**Возвращает:** структуру данных Python (словарь)

### Функция `main()`
Точка входа программы. Читает файл, переданный через аргумент командной строки, и выводит результат в JSON.

### Обработка ошибок

| Тип ошибки | Описание |
|------------|----------|
| `UnexpectedInput` | Синтаксическая ошибка (неожиданный токен) |
| `LarkError` | Общая ошибка парсера |
| `ValueError` | Семантическая ошибка (неопределённая константа) |

Формат сообщения об ошибке:
```
Синтаксическая ошибка в строке {номер}, позиция {позиция}
  {строка с ошибкой}
  {указатель на позицию}
Ожидалось: {список ожидаемых токенов}
```

---

## 3. Описание команд для сборки проекта и запуска тестов

### Требования

- Python 3.6 или выше
- Библиотека Lark

### Установка зависимостей

```bash
pip install lark
```

### Запуск программы

```bash
python config_to_json.py <путь_к_файлу>
```

### Запуск тестов

Тестирование выполняется на примерах конфигураций:

```bash
# Тест 1: Конфигурация веб-сервера
python config_to_json.py example1_webserver.conf

# Тест 2: Настройки игрового движка
python config_to_json.py example2_game.conf

# Тест 3: Система умного дома
python config_to_json.py example3_smarthome.conf
```

### Сохранение результата в файл

```bash
python config_to_json.py example1_webserver.conf > output.json
```

### Покрытие тестами

| Конструкция | Покрытие тестами |
|-------------|------------------|
| Многострочные комментарии | Все примеры |
| Десятичные числа | Все примеры |
| Шестнадцатеричные числа | example2_game.conf, example3_smarthome.conf |
| Строки | Все примеры |
| Простые словари | Все примеры |
| Вложенные словари | example3_smarthome.conf (3 уровня вложенности) |
| Объявление констант | Все примеры |
| Использование констант | Все примеры |

---

## 4. Примеры использования

### Пример 1: Конфигурация веб-сервера

**Входной файл** `example1_webserver.conf`:
```
{
    Конфигурация веб-сервера
}
(def localhost "127.0.0.1")
(def defaultPort 8080)

begin
    server := begin
        host := $localhost$;
        port := $defaultPort$;
        name := "MyWebServer";
    end;
    
    database := begin
        host := $localhost$;
        port := 5432;
        name := "webapp";
        user := "admin";
    end;
    
    logging := begin
        level := "INFO";
        file := "logs/server.log";
    end;
end
```

**Команда:**
```bash
python config_to_json.py example1_webserver.conf
```

**Результат (JSON):**
```json
{
  "server": {
    "host": "127.0.0.1",
    "port": 8080,
    "name": "MyWebServer"
  },
  "database": {
    "host": "127.0.0.1",
    "port": 5432,
    "name": "webapp",
    "user": "admin"
  },
  "logging": {
    "level": "INFO",
    "file": "logs/server.log"
  }
}
```

---

### Пример 2: Настройки игрового движка

**Входной файл** `example2_game.conf`:
```
{
    Настройки игрового движка
}
(def screenWidth 1920)
(def screenHeight 1080)
(def colorWhite 0xFFFFFF)
(def colorSky 0x87CEEB)

begin
    game := begin
        title := "Space Adventure";
        version := "1.0.0";
    end;
    
    graphics := begin
        width := $screenWidth$;
        height := $screenHeight$;
        fullscreen := 1;
        vsync := 1;
        background := $colorSky$;
    end;
    
    audio := begin
        enabled := 1;
        volume := 80;
        music := 60;
    end;
    
    controls := begin
        moveUp := 0x57;
        moveDown := 0x53;
        moveLeft := 0x41;
        moveRight := 0x44;
    end;
end
```

**Команда:**
```bash
python config_to_json.py example2_game.conf
```

**Результат (JSON):**
```json
{
  "game": {
    "title": "Space Adventure",
    "version": "1.0.0"
  },
  "graphics": {
    "width": 1920,
    "height": 1080,
    "fullscreen": 1,
    "vsync": 1,
    "background": 8900331
  },
  "audio": {
    "enabled": 1,
    "volume": 80,
    "music": 60
  },
  "controls": {
    "moveUp": 87,
    "moveDown": 83,
    "moveLeft": 65,
    "moveRight": 68
  }
}
```

---

### Пример 3: Система умного дома (IoT)

**Входной файл** `example3_smarthome.conf`:
```
{
    Система умного дома (IoT)
}
(def pollInterval 5)
(def tempMin 18)
(def tempMax 25)

begin
    system := begin
        name := "SmartHome";
        timezone := "Europe/Moscow";
    end;
    
    mqtt := begin
        host := "192.168.1.100";
        port := 1883;
    end;
    
    sensors := begin
        temperature := begin
            model := "DHT22";
            address := 0x40;
            interval := $pollInterval$;
        end;
        motion := begin
            model := "HCSR501";
            pin := 17;
        end;
    end;
    
    thermostat := begin
        minTemp := $tempMin$;
        maxTemp := $tempMax$;
        mode := "auto";
    end;
    
    automation := begin
        morningTime := "07:00";
        nightTime := "23:00";
    end;
end
```

**Команда:**
```bash
python config_to_json.py example3_smarthome.conf
```

**Результат (JSON):**
```json
{
  "system": {
    "name": "SmartHome",
    "timezone": "Europe/Moscow"
  },
  "mqtt": {
    "host": "192.168.1.100",
    "port": 1883
  },
  "sensors": {
    "temperature": {
      "model": "DHT22",
      "address": 64,
      "interval": 5
    },
    "motion": {
      "model": "HCSR501",
      "pin": 17
    }
  },
  "thermostat": {
    "minTemp": 18,
    "maxTemp": 25,
    "mode": "auto"
  },
  "automation": {
    "morningTime": "07:00",
    "nightTime": "23:00"
  }
}
```

---

### Пример обработки ошибок

**Ошибка: незакрытая строка**
```
begin
    name := "test;
end
```
```
Ошибка в строке 2, позиция 13: Незакрытая строка
```

**Ошибка: неопределённая константа**
```
begin
    value := $unknown$;
end
```
```
Ошибка в строке 2, позиция 15: Константа 'unknown' не определена
```

**Ошибка: незакрытый словарь**
```
begin
    name := "test";
```
```
Ошибка в строке 3, позиция 1: Незакрытый словарь, ожидалось 'end'
```

---

## Структура проекта

```
├── config_to_json.py         # Основной скрипт
├── example1_webserver.conf   # Пример: веб-сервер
├── example2_game.conf        # Пример: игровой движок
├── example3_smarthome.conf   # Пример: умный дом
└── README.md                 # Документация
```
