"""Desktop editor translations and independent local preferences."""
import json
import os
import tempfile
from pathlib import Path

LANGUAGES = {'uk': 'Українська', 'en': 'English', 'de': 'Deutsch',
             'pt-PT': 'Português (Portugal)', 'es': 'Español',
             'fr': 'Français', 'it': 'Italiano'}
CATALOG = {code: {} for code in LANGUAGES}
for line in Path(__file__).with_name('translations.tsv').read_text(encoding='utf-8').splitlines():
    row = line.split('|')
    if len(row) != len(LANGUAGES):
        raise ValueError(f'Invalid translation row: {row[0]}')
    for code, value in zip(LANGUAGES, row):
        CATALOG[code][row[0]] = value


def translate(language, message, **values):
    return CATALOG.get(language, CATALOG['uk']).get(message, message).format(**values) if values else CATALOG.get(language, CATALOG['uk']).get(message, message)


def preference_path():
    if os.name == 'nt':
        base = Path(os.environ.get('APPDATA') or Path.home() / 'AppData' / 'Roaming')
    else:
        base = Path(os.environ.get('XDG_CONFIG_HOME') or Path.home() / '.config')
    return base / 'BreezeThemeEditor' / 'settings.json'


def load_language(path):
    try:
        code = json.loads(Path(path).read_text(encoding='utf-8')).get('language')
        return code if code in LANGUAGES else 'uk'
    except (OSError, ValueError, AttributeError, TypeError):
        return 'uk'


def save_language(path, code):
    if code not in LANGUAGES:
        raise ValueError(code)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = None
    try:
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', dir=path.parent, delete=False) as f:
            temp = Path(f.name)
            json.dump({'language': code}, f, ensure_ascii=False)
        os.replace(temp, path)
    finally:
        if temp is not None and temp.exists():
            temp.unlink()

for _code, _messages in CATALOG.items():
    for _suffix in ('Q(f)', '|Z|(f)'):
        _messages['LC Meter · '+_suffix] = _messages['LC Meter']+' · '+_suffix
CATALOG['uk'].update({
    'Measurements':'Головне меню','Antenna SWR — menu':'КСХ антени · меню',
    'Antenna Tune':'Налаштування антени','Antenna analysis':'Аналіз антени',
    'Multi Band SWR':'КСХ у кількох діапазонах','Band range':'Частотні межі',
    'Select bands':'Вибір діапазонів','Scale':'Масштаб','Memory Trace':'Збережена крива',
    'Frequency Response — menu':'Частотна характеристика · меню',
    'Frequency Response — plot':'Частотна характеристика · графік',
    'Cable tools':'Кабельні інструменти','Cable Analysis':'Аналіз кабелю',
    'Cable Loss':'Втрати в кабелі','Cable TDR':'Рефлектометр TDR',
    'LC Meter':'Вимірювач LC','Calibration':'Калібрування',
    'Calibration steps':'Кроки калібрування','Load calibration':'Завантаження калібрування',
    'Settings':'Налаштування','Sweep':'Сканування','Theme':'Вибір теми',
    'Frequency keypad':'Введення частоти','Reset':'Скидання','USB connected':'Підключення USB',
    'About':'Про прилад','Good':'Добрий','Mid':'Середній','Bad':'Поганий',
    'Length':'Довжина','Details':'Подробиці','Empty':'Порожньо','Memory':'Збережена крива',
    'Перевищено обмеження H4':'Файл H4 має містити до 64 КіБ, до 127 байтів на рядок і жодного нульового байта.'
})
