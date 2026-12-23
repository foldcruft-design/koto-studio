package com.koto.studio.packages

/**
 * Identifies Python 3.12 standard library modules so the package manager never
 * mistakenly searches PyPI for built-in or Tk-dependent stdlib modules like `turtle`.
 */
data class StdlibModuleInfo(
    val name: String,
    val description: String,
    val requiresTkGui: Boolean = false,
    val hasTurtleCanvasShim: Boolean = false
)

object StdlibClassifier {
    private val MODULES: Map<String, StdlibModuleInfo> = listOf(
        StdlibModuleInfo("turtle", "Графика черепашки. В обычном Python зависит от Tk/GUI и НЕ устанавливается через PyPI. В Koto Studio встроен облегчённый Turtle Canvas (forward, backward, left, right, penup, pendown, color, pensize, circle, goto, циклы, fill).", requiresTkGui = true, hasTurtleCanvasShim = true),
        StdlibModuleInfo("tkinter", "Стандартная GUI-библиотека Python на базе Tcl/Tk. Недоступна на Android без X11/Tk и не устанавливается с PyPI.", requiresTkGui = true),
        StdlibModuleInfo("math", "Математические функции и константы (sqrt, sin, cos, pi)."),
        StdlibModuleInfo("json", "Чтение и запись формата JSON."),
        StdlibModuleInfo("re", "Регулярные выражения."),
        StdlibModuleInfo("datetime", "Работа с датами, временем и интервалами."),
        StdlibModuleInfo("random", "Генерация псевдослучайных чисел."),
        StdlibModuleInfo("os", "Файловая система, пути и переменные окружения."),
        StdlibModuleInfo("sys", "Параметры интерпретатора Python, argv и потоки."),
        StdlibModuleInfo("pathlib", "Объектно-ориентированная работа с путями."),
        StdlibModuleInfo("collections", "Контейнеры deque, Counter, defaultdict, namedtuple."),
        StdlibModuleInfo("itertools", "Эффективные итераторы и комбинаторика."),
        StdlibModuleInfo("functools", "Утилиты высшего порядка (lru_cache, partial, reduce)."),
        StdlibModuleInfo("typing", "Аннотации типов."),
        StdlibModuleInfo("dataclasses", "Декоратор @dataclass для структур данных."),
        StdlibModuleInfo("csv", "Чтение и запись CSV-таблиц."),
        StdlibModuleInfo("sqlite3", "Встроенная база данных SQLite."),
        StdlibModuleInfo("urllib", "Базовые HTTP-запросы и разбор URL."),
        StdlibModuleInfo("hashlib", "Хэш-функции SHA-256, MD5 и др."),
        StdlibModuleInfo("base64", "Кодирование и декодирование Base64."),
        StdlibModuleInfo("time", "Измерение времени и задержки sleep."),
        StdlibModuleInfo("statistics", "Статистические расчёты (mean, median, stdev)."),
        StdlibModuleInfo("decimal", "Точная десятичная арифметика."),
        StdlibModuleInfo("fractions", "Рациональные дроби."),
        StdlibModuleInfo("enum", "Перечисления Enum."),
        StdlibModuleInfo("abc", "Абстрактные базовые классы."),
        StdlibModuleInfo("unittest", "Модульное тестирование."),
        StdlibModuleInfo("logging", "Журналирование событий."),
        StdlibModuleInfo("threading", "Потоки выполнения."),
        StdlibModuleInfo("asyncio", "Асинхронный ввод-вывод."),
        StdlibModuleInfo("http", "HTTP-клиент и константы протокола."),
        StdlibModuleInfo("socket", "Низкоуровневые сетевые сокеты."),
        StdlibModuleInfo("zipfile", "Работа с ZIP-архивами."),
        StdlibModuleInfo("io", "Потоковые буферы StringIO/BytesIO."),
        StdlibModuleInfo("copy", "Поверхностное и глубокое копирование."),
        StdlibModuleInfo("string", "Константы и шаблоны строк."),
        StdlibModuleInfo("textwrap", "Перенос и форматирование текста."),
        StdlibModuleInfo("struct", "Упаковка бинарных структур."),
        StdlibModuleInfo("argparse", "Разбор аргументов командной строки."),
        StdlibModuleInfo("shutil", "Копирование и перемещение файлов."),
        StdlibModuleInfo("tempfile", "Временные файлы и каталоги."),
        StdlibModuleInfo("glob", "Поиск файлов по маске."),
        StdlibModuleInfo("difflib", "Сравнение строк и unified diff."),
        StdlibModuleInfo("heapq", "Очередь с приоритетами (куча)."),
        StdlibModuleInfo("bisect", "Бинарный поиск в отсортированных списках."),
        StdlibModuleInfo("pprint", "Красивая печать структур данных."),
        StdlibModuleInfo("secrets", "Криптографически стойкие токены.")
    ).associateBy { it.name }

    fun classify(rawName: String): StdlibModuleInfo? {
        val key = rawName.trim().lowercase().replace('-', '_')
        return MODULES[key]
    }

    fun allModules(): List<StdlibModuleInfo> = MODULES.values.sortedBy { it.name }
}
