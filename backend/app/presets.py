"""
Composable Pre-Defined Packing Preset Modules (Activity + Demographic Layers).

Instead of maintaining an exponential matrix of rigid templates (Ski+Male+Senior,
Ski+Female+Young, etc.), presets are composed dynamically from:
  1. Core Base (essential travel documents, power, basic hygiene)
  2. Activity Layer (classic_43, ski, beach, city_break, business, hiking)
  3. Demographic Layers (gender: any/male/female, age_group: adult/young/senior, with_kids: bool)

Overlapping items are deduplicated by `preset_key`. Every preset item carries
Hebrew, Russian, and English labels plus helpful first-timer tips/notes.
"""

from __future__ import annotations

from typing import Literal

LanguageCode = Literal["he", "ru", "en"]
ActivityId = Literal["general_vacation", "ski", "beach", "city_break", "business", "hiking"]
GenderId = Literal["any", "male", "female"]
AgeGroupId = Literal["adult", "young", "senior"]


def _item(
    key: str,
    category: str,
    he: str,
    ru: str,
    en: str,
    note_he: str = "",
    note_ru: str = "",
    note_en: str = "",
    original_order: int | None = None,
) -> dict:
    return {
        "preset_key": key,
        "category": category,
        "original_order": original_order,
        "text": {"he": he, "ru": ru, "en": en},
        "note": {"he": note_he, "ru": note_ru, "en": note_en},
    }


# --- 1. Exact 43-Item Classic Vacation List (User's Original Master List) ---

CLASSIC_43_ITEMS: list[dict] = [
    _item("classic_1",  "toiletries",  "מגבונים חיטוי/מסכות קורונה", "Антисептические салфетки / маски", "Sanitizing wipes / face masks", original_order=1),
    _item("classic_2",  "clothing",    "חולצות פולו", "Рубашки поло", "Polo shirts", original_order=2),
    _item("classic_3",  "clothing",    "חולצות", "Футболки", "T-shirts", original_order=3),
    _item("classic_4",  "toiletries",  "מברשת שיניים, משחת שיניים, דאודורנט, בוסם, סכן גילוח", "Зубная щётка, паста, дезодорант, парфюм, бритва", "Toothbrush, toothpaste, deodorant, perfume, razor", original_order=4),
    _item("classic_5",  "toiletries",  "תרופות", "Лекарства / аптечка", "Medications", original_order=5),
    _item("classic_6",  "toiletries",  "היגייינה קטן חירום", "Мини-набор гигиены (экстренный)", "Small emergency hygiene kit", original_order=6),
    _item("classic_7",  "clothing",    "מכנסיים קצרים", "Шорты", "Shorts", original_order=7),
    _item("classic_8",  "flight",      "מטריה", "Зонт", "Umbrella", original_order=8),
    _item("classic_9",  "flight",      "תיק קטן לטיולים/ שק למכולת, סופר", "Маленький рюкзак / сумка для покупок", "Daypack / reusable shopping bag", original_order=9),
    _item("classic_10", "clothing",    "מכנסי אלגנט", "Классические брюки", "Dress pants", original_order=10),
    _item("classic_11", "clothing",    "מעיל", "Куртка / пальто", "Coat / jacket", original_order=11),
    _item("classic_12", "clothing",    "ג'ינסים", "Джинсы", "Jeans", original_order=12),
    _item("classic_13", "clothing",    "נעליים/כפכפים/נעלי מלון", "Обувь / шлёпанцы / тапочки для отеля", "Shoes / flip-flops / hotel slippers", original_order=13),
    _item("classic_14", "clothing",    "חולצות אלגנט", "Классические рубашки", "Dress shirts", original_order=14),
    _item("classic_15", "clothing",    "חולצות לבנות וגופיות", "Белые футболки и майки", "White tees & undershirts", original_order=15),
    _item("classic_16", "clothing",    "תחתונים", "Нижнее бельё", "Underwear", original_order=16),
    _item("classic_17", "clothing",    "בגד ים", "Плавки / купальник", "Swimwear", original_order=17),
    _item("classic_18", "flight",      "מגבת חוף", "Пляжное полотенце", "Beach towel", original_order=18),
    _item("classic_19", "flight",      "מתנות", "Подарки", "Gifts", original_order=19),
    _item("classic_20", "electronics", "מכונת תספורת", "Машинка для стрижки / триммер", "Hair clipper / trimmer", original_order=20),
    _item("classic_21", "electronics", "מקל סלפי", "Селфи-палка", "Selfie stick", original_order=21),
    _item("classic_22", "electronics", "2 מטעמים מתח", "2 переходника для розеток", "2 power travel adapters", original_order=22),
    _item("classic_23", "electronics", "2 מטענים לטלפון+מטען לרכב", "2 зарядки для телефона + автозарядка", "2 phone chargers + car charger", original_order=23),
    _item("classic_24", "electronics", "מצלמה + מטען", "Камера + зарядное устройство", "Camera + charger", original_order=24),
    _item("classic_25", "electronics", "רמקול", "Портативная колонка", "Portable speaker", original_order=25),
    _item("classic_26", "electronics", "מטען נייד לטלפון", "Пауэрбанк", "Power bank", original_order=26),
    _item("classic_27", "flight",      "לדרמן קטן", "Небольшой мультитул (Leatherman)", "Small Leatherman multitool", original_order=27),
    _item("classic_28", "flight",      "מדבקה חטלפון לשים כרטיס של חדר", "Кармашек на телефон для ключ-карты отеля", "Phone sticker pocket for hotel key card", original_order=28),
    _item("classic_29", "electronics", "דיסק און קיי", "USB-флешка", "USB flash drive", original_order=29),
    _item("classic_30", "toiletries",  "Durex", "Durex", "Durex", original_order=30),
    _item("classic_31", "flight",      "כרית צוור", "Подушка для шеи", "Neck pillow", original_order=31),
    _item("classic_32", "electronics", "טאבלת", "Планшет", "Tablet", original_order=32),
    _item("classic_33", "flight",      "למטוס: מים, פרינגלס ופרח לדיילת", "В самолёт: вода, Pringles и цветок стюардессе", "For flight: water, Pringles & flower for flight attendant", original_order=33),
    _item("classic_34", "electronics", "אוזניות טובות + אוזניות טלפון", "Хорошие наушники + наушники для телефона", "Good headphones + phone earbuds", original_order=34),
    _item("classic_35", "flight",      "משקפי  שמש", "Солнцезащитные очки", "Sunglasses", original_order=35),
    _item("classic_36", "clothing",    "חגורה", "Ремень", "Belt", original_order=36),
    _item("classic_37", "electronics", "מטען לשעון", "Зарядка для часов", "Watch charger", original_order=37),
    _item("classic_38", "electronics", "טופסן טלפון לרכב", "Держатель телефона в авто", "Car phone mount", original_order=38),
    _item("classic_39", "toiletries",  "קרם הגנה", "Солнцезащитный крем", "Sunscreen", original_order=39),
    _item("classic_40", "clothing",    "כובע ים/ כובע חורף", "Кепка / зимняя шапка", "Sun hat / winter beanie", original_order=40),
    _item("classic_41", "clothing",    "גרביים", "Носки", "Socks", original_order=41),
    _item("classic_42", "clothing",    "ביגוד טרמי", "Термобельё", "Thermal clothing", original_order=42),
    _item("classic_43", "toiletries",  "שפתון לשפתיים", "Бальзам для губ", "Lip balm", original_order=43),
]


# --- 2. Core Base Module (Included with Composable Activity Presets) ---

CORE_BASE_ITEMS: list[dict] = [
    _item("core_passport", "flight", "דרכון + ביטוח נסיעות + כרטיסי טיסה", "Паспорт + страховка + посадочные талоны", "Passport + travel insurance + boarding passes", "בתיק יד", "В ручную кладь", "Carry-on"),
    _item("core_wallet", "flight", "ארנק, כרטיסי אשראי ומזומן מקומי", "Кошелёк, банковские карты и наличные", "Wallet, credit cards & local cash"),
    _item("core_phone_charger", "electronics", "מטען לטלפון + כבל גיבוי", "Зарядка для телефона + запасной кабель", "Phone charger + spare cable"),
    _item("core_powerbank", "electronics", "מטען נייד (Power Bank)", "Пауэрбанк (Power Bank)", "Portable power bank", "רק בתיק יד בטיסה", "Только в ручную кладь", "Carry-on only"),
    _item("core_adapter", "electronics", "מתאם שקע בינלאומי", "Универсальный переходник для розеток", "Universal travel power adapter"),
    _item("core_headphones", "electronics", "אוזניות", "Наушники", "Headphones / earbuds"),
    _item("core_underwear", "clothing", "תחתונים", "Нижнее бельё", "Underwear", "מספר ימים + 2 ספייר", "По дням + 2 запасных", "Days + 2 spare"),
    _item("core_socks", "clothing", "גרביים", "Носки", "Socks"),
    _item("core_sleepwear", "clothing", "פיג׳מה / בגדי שינה", "Пижама / одежда для сна", "Sleepwear / pajamas"),
    _item("core_toothbrush", "toiletries", "מברשת שיניים + משחת שיניים", "Зубная щётка и паста", "Toothbrush & toothpaste"),
    _item("core_deodorant", "toiletries", "דאודורנט", "Дезодорант", "Deodorant"),
    _item("core_basic_meds", "toiletries", "תרופות בסיסיות (משכך כאבים, פלסטרים)", "Базовая аптечка (обезболивающее, пластыри)", "Basic meds (painkillers, band-aids)"),
    _item("core_daypack", "flight", "תיק גב קטן ליום", "Небольшой дневной рюкзак", "Compact daypack"),
]


# --- 3. Activity Preset Modules ---

ACTIVITY_MODULES: dict[str, dict] = {
    "general_vacation": {
        "id": "general_vacation",
        "icon": "fa-suitcase-rolling",
        "accent": "teal",
        "include_core_by_default": True,
        "name": {
            "he": "חופשה כללית (רב-שימושית)",
            "ru": "Универсальный отпуск",
            "en": "All-Around Vacation",
        },
        "description": {
            "he": "רשימת בסיס מסודרת ומאוזנת לחופשות, טיסות וטיולים מכל סוג.",
            "ru": "Сбалансированный базовый список для перелётов и любого отдыха.",
            "en": "A balanced all-purpose starter checklist for flights and leisure trips.",
        },
        "items": [
            _item("gen_tshirts", "clothing", "חולצות קצרות / יום-יום", "Футболки и повседневные топы", "Casual t-shirts / tops"),
            _item("gen_pants", "clothing", "מכנסיים ארוכים / ג׳ינס", "Джинсы / длинные брюки", "Jeans / long trousers"),
            _item("gen_shorts", "clothing", "מכנסיים קצרים", "Шорты", "Shorts"),
            _item("gen_jacket", "clothing", "ג׳קט / שכבה חמה לערב", "Куртка / лёгкая кофта на вечер", "Light jacket / evening layer"),
            _item("gen_evening", "clothing", "סט אלגנטי למסעדה / ערב", "Одежда на выход / ужин", "Smart-casual evening outfit"),
            _item("gen_shoes", "clothing", "נעליים נוחות להליכה + כפכפים", "Удобная обувь для прогулок + шлёпанцы", "Comfortable walking shoes + flip-flops"),
            _item("gen_swimwear", "clothing", "בגד ים", "Купальник / плавки", "Swimwear"),
            _item("gen_sunglasses", "flight", "משקפי שמש", "Солнцезащитные очки", "Sunglasses"),
            _item("gen_umbrella", "flight", "מטריה מתקפלת", "Складной зонт", "Compact umbrella"),
            _item("gen_neck_pillow", "flight", "כרית צוואר לטיסה", "Подушка для шеи в самолёт", "Travel neck pillow"),
            _item("gen_sunscreen", "toiletries", "קרם הגנה + שפתון לחות", "Солнцезащитный крем + бальзам для губ", "Sunscreen + lip balm"),
            _item("gen_wipes", "toiletries", "מגבונים לחים / ג׳ל חיטוי", "Влажные салфетки / антисептик", "Wet wipes / hand sanitizer"),
            _item("gen_perfume", "toiletries", "בושם / דאודורנט", "Парфюм / дезодорант", "Perfume / cologne"),
        ],
    },
    "ski": {
        "id": "ski",
        "icon": "fa-person-skiing",
        "accent": "sky",
        "include_core_by_default": True,
        "name": {
            "he": "חופשת סקי ושלג",
            "ru": "Горнолыжный отдых",
            "en": "Ski & Snow Vacation",
        },
        "description": {
            "he": "מותאם גם לפעם ראשונה בסקי: שכבות תרמיות, אביזרי גלישה, Après-Ski והגנה מקרינת הרים.",
            "ru": "Идеально даже для первой поездки в горы: термобельё, экипировка, Après-Ski и защита от горного солнца.",
            "en": "First-timer friendly: thermal base layers, slope gear, Après-Ski, and high-altitude UV care.",
        },
        "items": [
            _item("ski_thermal_base", "clothing", "ביגוד תרמי (2–3 סטים של חולצה + מכנס)", "Термобельё (2–3 комплекта верх + низ)", "Thermal base layers (2–3 tops & bottoms)", "צמר מרינו או סינתטי — לא כותנה", "Меринос или синтетика — без хлопка", "Merino or synthetic — avoid cotton"),
            _item("ski_fleece", "clothing", "שכבת ביניים (פליז / מיד-לייר מחמם)", "Средний слой (флисовая кофта)", "Mid-layer fleece / insulated pullover"),
            _item("ski_jacket", "clothing", "מעיל סקי אטום למים ורוח", "Горнолыжная куртка (мембрана)", "Waterproof ski jacket", "עם כיס סקי-פס בשרוול", "С карманом для ски-пасса на рукаве", "Check sleeve ski-pass pocket"),
            _item("ski_pants", "clothing", "מכנסי סקי", "Горнолыжные штаны", "Waterproof ski pants"),
            _item("ski_socks", "clothing", "גרבי סקי גבוהות (3–4 זוגות)", "Горнолыжные высокие носки (3–4 пары)", "Tall ski socks (3–4 pairs)", "גרב אחת בלבד בנעל, לא כפולה", "Надевать по одной паре, не две", "Wear 1 pair at a time to avoid blisters"),
            _item("ski_gloves", "clothing", "כפפות סקי אטומות למים + כפפות פנימיות", "Горнолыжные перчатки / варежки + тонкие лайнеры", "Waterproof ski gloves + thin liner gloves"),
            _item("ski_neck_gaiter", "clothing", "חם-צוואר / בלקלאווה", "Бафф / балаклава", "Neck gaiter / balaclava"),
            _item("ski_beanie", "clothing", "כובע חורף ל-Après-Ski", "Тёплая шапка для Après-Ski", "Warm beanie for Après-Ski"),
            _item("ski_apres_boots", "clothing", "נעלי חורף נגד החלקה (Après-Ski)", "Зимняя нескользящая обувь для прогулок", "Grip winter boots (Après-Ski)"),
            _item("ski_apres_clothes", "clothing", "בגדי ערב נוחים וחמים למלון/מסעדה", "Тёплая одежда для вечера (Après-Ski)", "Warm casual evening outfits"),
            _item("ski_swimwear", "clothing", "בגד ים לספא / ג׳קוזי במלון", "Плавки / купальник для спа и сауны", "Swimwear for hotel spa / hot tub"),
            _item("ski_goggles", "flight", "משקפי סקי (Goggles) + משקפי שמש", "Горнолыжная маска + солнечные очки", "Ski goggles + polarized sunglasses"),
            _item("ski_helmet", "flight", "קסדת סקי (לסמן ״לא נדרש״ אם שוכרים)", "Шлем (отметьте «Не нужно», если берёте в прокат)", "Ski helmet (skip if renting at resort)", "ניתן לשכור באתר", "Можно взять в прокате", "Easy to rent on-site"),
            _item("ski_hand_warmers", "flight", "שקיות חימום לידיים ורגליים", "Химические грелки для рук и ног", "Disposable hand & toe warmers"),
            _item("ski_backpack", "flight", "תיק גב צמוד לגלישה + בקבוק מים", "Компактный рюкзак на склон + фляга", "Compact slope backpack + water bottle"),
            _item("ski_spf", "toiletries", "קרם הגנה SPF 50 + שפתון SPF", "Солнцезащитный крем SPF 50 + бальзам для губ SPF", "SPF 50 sunscreen + SPF lip balm", "קרינת UV גבוהה במיוחד בשלג ובגובה", "В горах сильное УФ-отражение от снега", "High-altitude snow UV reflection"),
            _item("ski_muscle_gel", "toiletries", "משחת שרירים / מגנזיום (לכאבי רגליים)", "Гель для мышц / магний после катания", "Muscle recovery rub / magnesium", "מציל אחרי יום גלישה ראשון", "Спасает после первого дня катания", "Lifesaver after Day 1"),
            _item("ski_action_cam", "electronics", "מצלמת אקשן (GoPro) + סוללות ספייר", "Экшн-камера + запасные батареи", "Action camera + spare batteries", "קור מרוקן סוללות מהר", "На морозе батареи быстро садятся", "Cold drains batteries quickly"),
        ],
    },
    "beach": {
        "id": "beach",
        "icon": "fa-umbrella-beach",
        "accent": "amber",
        "include_core_by_default": True,
        "name": {
            "he": "חופשת בטן-גב וחוף",
            "ru": "Пляжный отдых / море",
            "en": "Beach & Resort Vacation",
        },
        "description": {
            "he": "ים, בריכה, הגנה מהשמש ובגדי ערב קלילים לחופשת קיץ.",
            "ru": "Море, бассейн, защита от солнца и лёгкая летняя одежда.",
            "en": "Sun, pool, reef-safe UV protection, and breezy resort outfits.",
        },
        "items": [
            _item("beach_swimwear", "clothing", "בגדי ים (2–3 זוגות)", "Купальники / плавки (2–3 шт.)", "Swimwear (2–3 sets)", "שיהיה תמיד זוג יבש", "Чтобы один всегда успевал высохнуть", "Always have a dry pair"),
            _item("beach_shorts", "clothing", "מכנסיים קצרים / חצאיות קיץ", "Шорты / лёгкие летние вещи", "Shorts & breezy summer wear"),
            _item("beach_tshirts", "clothing", "חולצות קצרות וגופיות", "Футболки и майки", "T-shirts & tank tops"),
            _item("beach_evening", "clothing", "בגדי ערב קלילים למסעדה", "Лёгкая одежда для вечерних прогулок", "Smart-casual evening outfits"),
            _item("beach_flipflops", "clothing", "כפכפים לים + סנדלים נוחים", "Шлёпанцы для пляжа + удобные сандалии", "Flip-flops & comfortable sandals"),
            _item("beach_hat", "clothing", "כובע שמש רחב / מצחייה", "Панама / кепка от солнца", "Sun hat / cap"),
            _item("beach_sunglasses", "flight", "משקפי שמש", "Солнцезащитные очки", "Sunglasses"),
            _item("beach_towel", "flight", "מגבת חוף מיקרופייבר", "Пляжное полотенце из микрофибры", "Quick-dry microfiber beach towel"),
            _item("beach_bag", "flight", "תיק חוף + נרתיק אטום למים לטלפון", "Пляжная сумка + водонепроницаемый чехол", "Beach tote + waterproof phone pouch"),
            _item("beach_snorkel", "flight", "משקפת שחייה / שנורקל", "Очки для плавания / маска с трубкой", "Swim goggles / snorkel set"),
            _item("beach_spf", "toiletries", "קרם הגנה SPF 50 + אלוורה לאחר שיזוף", "Крем от солнца SPF 50 + гель после загара", "SPF 50 sunscreen + after-sun aloe"),
            _item("beach_mosquito", "toiletries", "דוחה יתושים לערב", "Средство от комаров", "Mosquito repellent"),
            _item("beach_speaker", "electronics", "רמקול בלוטות׳ עמיד למים", "Водонепроницаемая Bluetooth-колонка", "Waterproof Bluetooth speaker"),
        ],
    },
    "city_break": {
        "id": "city_break",
        "icon": "fa-city",
        "accent": "indigo",
        "include_core_by_default": True,
        "name": {
            "he": "חופשה עירונית (City Break)",
            "ru": "Городской уикенд (City Break)",
            "en": "City Break & Weekend",
        },
        "description": {
            "he": "אריזה חכמה וקלילה להליכות ארוכות, מוזיאונים, קניות ומסעדות.",
            "ru": "Компактный список для прогулок по городу, музеев, кафе и шопинга.",
            "en": "Light carry-on packing for long walks, cafes, museums & evenings out.",
        },
        "items": [
            _item("city_shoes", "clothing", "נעלי הליכה נוחות במיוחד (15,000+ צעדים)", "Суперудобные кроссовки для долгих прогулок", "Broken-in walking shoes (15k+ steps/day)"),
            _item("city_layers", "clothing", "חולצות + סריג/ג׳קט קל לשכבות", "Футболки + лёгкая куртка / кардиган", "Mix-and-match tops + light jacket"),
            _item("city_jeans", "clothing", "ג׳ינסים / מכנסיים נוחים", "Джинсы / удобные брюки", "Jeans / versatile trousers"),
            _item("city_evening", "clothing", "סט אלגנטי לערב / מסעדה", "Нарядный комплект для ужина / театра", "Dressy evening outfit"),
            _item("city_umbrella", "flight", "מטריה מתקפלת קומפקטית", "Компактный складной зонт", "Compact travel umbrella"),
            _item("city_crossbody", "flight", "תיק צד בטוח נגד כייסים", "Сумка через плечо (антивор)", "Secure crossbody / sling bag"),
            _item("city_foldable_bag", "flight", "תיק בד מתקפל לקניות", "Складная шопер-сумка для покупок", "Foldable shopping tote"),
            _item("city_water", "flight", "בקבוק מים רב-פעמי", "Многоразовая бутылка для воды", "Reusable water bottle"),
            _item("city_esim", "electronics", "חבילת גלישה / eSIM + מפות אופליין", "eSIM / роуминг + офлайн-карты", "eSIM data plan + offline maps downloaded"),
        ],
    },
    "business": {
        "id": "business",
        "icon": "fa-briefcase",
        "accent": "slate",
        "include_core_by_default": True,
        "name": {
            "he": "נסיעת עסקים",
            "ru": "Командировка / бизнес-поездка",
            "en": "Business Travel",
        },
        "description": {
            "he": "ציוד עבודה, לבוש ייצוגי וכבלי חיבור להצגות ופגישות.",
            "ru": "Техника для работы, деловой гардероб и аксессуары для встреч.",
            "en": "Work tech, sharp wrinkle-free attire, and meeting essentials.",
        },
        "items": [
            _item("biz_laptop", "electronics", "מחשב נייד + מטען", "Ноутбук + зарядное устройство", "Laptop + charger"),
            _item("biz_hub", "electronics", "מתאם USB-C / HDMI להקרנה", "USB-C / HDMI адаптер для презентаций", "USB-C / HDMI presentation dongle"),
            _item("biz_mouse", "electronics", "עכבר אלחוטי + אוזניות עם מיקרופון לשיחות", "Мышка + гарнитура для видеозвонков", "Travel mouse + call headset"),
            _item("biz_shirts", "clothing", "חולצות מכופתרות אל-קמט", "Рубашки / блузки (немнущиеся)", "Wrinkle-free button-down shirts"),
            _item("biz_blazer", "clothing", "ג׳קט / בלייזר + מכנסי אלגנט", "Пиджак / блейзер + деловые брюки", "Blazer + tailored trousers"),
            _item("biz_shoes", "clothing", "נעליים אלגנטיות + חגורה", "Деловая обувь + ремень", "Dress shoes + belt"),
            _item("biz_gym", "clothing", "בגדי ספורט לחדר כושר במלון", "Спортивная форма для зала в отеле", "Hotel gym workout clothes"),
            _item("biz_lint", "flight", "רולר להסרת סיבים / מגבון כתמים", "Ролик для одежды / пятновыводитель", "Mini lint roller / stain pen"),
            _item("biz_badge", "flight", "תג עובד / כרטיסי ביקור / מחברת", "Бейдж / визитки / блокнот", "Work badge / notebook / pen"),
        ],
    },
    "hiking": {
        "id": "hiking",
        "icon": "fa-mountain-sun",
        "accent": "emerald",
        "include_core_by_default": True,
        "name": {
            "he": "טיול שטח וטרקים",
            "ru": "Поход и треккинг",
            "en": "Hiking & Outdoor Trek",
        },
        "description": {
            "he": "נעלי שטח, שכבות נגד גשם, עזרה ראשונה ליבלות וציוד שביל.",
            "ru": "Треккинговые ботинки, мембрана, аптечка от мозолей и снаряжение.",
            "en": "Trail footwear, rain shell, blister care, hydration & navigation.",
        },
        "items": [
            _item("hike_boots", "clothing", "נעלי טיולים / טרקים + גרבי מרינו", "Треккинговые ботинки + носки из мериноса", "Hiking boots + merino wool socks"),
            _item("hike_shell", "clothing", "מעיל גשם/רוח מתקפל (Shell)", "Мембранная куртка-дождевик", "Packable waterproof rain shell"),
            _item("hike_quickdry", "clothing", "חולצות ומכנסי טיול מנדפי זיעה", "Быстросохнущие треккинговые футболки и штаны", "Moisture-wicking hiking shirts & pants"),
            _item("hike_hat", "clothing", "כובע רחב שוליים + משקפי שמש", "Шляпа / кепка + солнцезащитные очки", "Trail sun hat + sunglasses"),
            _item("hike_water", "flight", "שלוקר / 2 בקבוקי מים (2–3 ליטר)", "Питьевая система / фляги (2–3 л)", "Hydration bladder / 2–3L water bottles"),
            _item("hike_headlamp", "electronics", "פנס ראש + סוללות ספייר", "Налобный фонарик + запасные батарейки", "Headlamp + spare batteries"),
            _item("hike_poles", "flight", "מקלות הליכה מתקפלים", "Треккинговые палки", "Trekking poles"),
            _item("hike_blister", "toiletries", "ערכת עזרה ראשונה + פלסטר יבלות (Compeed)", "Аптечка + пластыри от мозолей (Compeed)", "First-aid kit + Compeed blister plasters"),
            _item("hike_repellent", "toiletries", "קרם הגנה + תרסיס נגד יתושים/קרציות", "Крем SPF + репеллент от насекомых", "Sunscreen + insect repellent"),
        ],
    },
}


# --- 4. Demographic / Traveler Profile Layers (Composable Add-ons) ---

DEMOGRAPHIC_MODULES: dict[str, list[dict]] = {
    "gender:male": [
        _item("demo_male_shave", "toiletries", "סכין גילוח / מכונת תספורת וגילוח + קצף", "Бритва / триммер + пена для бритья", "Razor / beard trimmer + shaving gel"),
        _item("demo_male_cologne", "toiletries", "בושם / אפטרשייב", "Парфюм / лосьон после бритья", "Cologne / aftershave"),
        _item("demo_male_belt", "clothing", "חגורה", "Ремень", "Belt"),
    ],
    "gender:female": [
        _item("demo_female_skincare", "toiletries", "שגרת טיפוח פנים (ניקוי, לחות, סרום)", "Уход за лицом (очищение, крем, сыворотка)", "Skincare routine (cleanser, moisturizer, serum)"),
        _item("demo_female_makeup", "toiletries", "תיק איפור + מסיר איפור", "Косметичка + средство для снятия макияжа", "Makeup pouch + makeup remover"),
        _item("demo_female_hair", "toiletries", "מברשת שיער, גומיות/קליפסים ומרכך", "Расчёска, резинки/заколки и кондиционер", "Hairbrush, hair ties/clips & conditioner"),
        _item("demo_female_hygiene", "toiletries", "מוצרי היגיינה נשית", "Средства женской гигиены", "Feminine hygiene essentials"),
        _item("demo_female_jewelry", "flight", "נרתיק תכשיטים קטן", "Дорожный органайзер для украшений", "Travel jewelry pouch"),
    ],
    "age:young": [
        _item("demo_young_lock", "flight", "מנעול קטן (ללוקר/מזוודה)", "Небольшой замок (для чемодана / локера)", "Compact TSA / hostel padlock"),
        _item("demo_young_splitter", "electronics", "מפצל USB רב-שקעי לטעינת כל המכשירים", "Многопортовая USB-зарядка (GaN)", "Multi-port USB GaN charger"),
        _item("demo_young_nightout", "clothing", "סט יציאה לערב / בר", "Одежда для вечернего выхода", "Going-out evening outfit"),
        _item("demo_young_earplugs", "flight", "אטמי אוזניים + כיסוי עיניים לטיסה/לינה", "Беруши + маска для сна", "Earplugs & sleep mask"),
    ],
    "age:senior": [
        _item("demo_senior_pillbox", "toiletries", "מארגן תרופות יומי + מרשמים מודפסים (+3 ימים ספייר)", "Таблетница + копии рецептов (+3 дня запаса)", "Daily pill organizer + printed prescriptions (+3 extra days)", "לשמור אך ורק בתיק היד!", "Хранить строго в ручной клади!", "Keep strictly in carry-on!"),
        _item("demo_senior_compression", "clothing", "גרבי לחץ לטיסה (Compression Socks)", "Компрессионные гольфы для перелёта", "Flight compression socks", "משפר זרימת דם בטיסות ארוכות", "Для комфорта при длительном перелёте", "Improves circulation on flights"),
        _item("demo_senior_glasses", "flight", "משקפי קריאה + זוג רזרבי + נרתיק", "Очки для чтения + запасная пара", "Reading glasses + spare pair"),
        _item("demo_senior_neck_pillow", "flight", "כרית צוואר ארגונומית לטיסה", "Эргономичная подушка для шеи", "Ergonomic travel neck pillow"),
        _item("demo_senior_emergency_card", "flight", "כרטיס חירום מודפס (אנשי קשר + פוליסת ביטוח)", "Карточка экстренных контактов и страховки", "Printed emergency contacts & insurance card"),
    ],
    "kids:true": [
        _item("demo_kids_docs", "flight", "דרכוני ילדים + אישור הורים אם נדרש", "Детские паспорта + документы", "Kids' passports & travel documents"),
        _item("demo_kids_snacks", "flight", "חטיפים לטיסה + בקבוקי שתייה לילדים", "Перекусы и поильники для детей в дорогу", "Travel snacks & kids' water bottles"),
        _item("demo_kids_tablet", "electronics", "טאבלט עם סרטים אופליין + אוזניות ילדים", "Планшет с мультиками офлайн + детские наушники", "Tablet with offline shows + kids' headphones"),
        _item("demo_kids_wipes", "toiletries", "מגבונים לחים + חיתולים / שקיות לבגדים מלוכלכים", "Влажные салфетки + пакеты для грязных вещей", "Wet wipes + zip bags for wet/dirty clothes"),
        _item("demo_kids_meds", "toiletries", "מדחום + תרופות להורדת חום לילדים", "Градусник + детское жаропонижающее", "Thermometer + kids' fever/pain medicine"),
        _item("demo_kids_spare", "clothing", "סט בגדים להחלפה לילדים בתיק היד", "Запасной комплект детской одежды в ручную кладь", "Spare change of clothes for kids in carry-on"),
    ],
}


# Build reverse lookup for translating any preset_key in any language
ALL_PRESET_ITEMS_BY_KEY: dict[str, dict] = {}
for _bucket in [CLASSIC_43_ITEMS, CORE_BASE_ITEMS, *[m["items"] for m in ACTIVITY_MODULES.values()], *DEMOGRAPHIC_MODULES.values()]:
    for _entry in _bucket:
        ALL_PRESET_ITEMS_BY_KEY.setdefault(_entry["preset_key"], _entry)


def list_preset_catalog(lang: LanguageCode = "he") -> dict:
    activities = []
    for mod in ACTIVITY_MODULES.values():
        activities.append({
            "id": mod["id"],
            "icon": mod["icon"],
            "accent": mod["accent"],
            "name": mod["name"].get(lang, mod["name"]["he"]),
            "description": mod["description"].get(lang, mod["description"]["he"]),
            "base_item_count": len(mod["items"]),
            "include_core_by_default": mod["include_core_by_default"],
        })
    return {
        "activities": activities,
        "genders": ["any", "male", "female"],
        "age_groups": ["adult", "young", "senior"],
    }


def list_preset_library(lang: LanguageCode = "he") -> list[dict]:
    """Return grouped pre-defined item lists (Core, Kids & Family, Ski, Beach, City, Hiking, Business, General)
    for fast item-picking inside '+ Add Item'. Never includes private owner classic_* keys."""
    def _ser(entry: dict) -> dict:
        return {
            "preset_key": entry["preset_key"],
            "category": entry["category"],
            "text": entry["text"].get(lang, entry["text"]["he"]),
            "note": entry["note"].get(lang, entry["note"]["he"]),
            "search_blob": " ".join(
                str(v) for v in list(entry["text"].values()) + list(entry["note"].values()) if v
            ).lower(),
        }

    groups: list[dict] = []

    # 1. Core Essentials
    core_titles = {"he": "פריטי חובה בסיסיים", "ru": "Базовые вещи", "en": "Core Essentials"}
    groups.append({
        "id": "core",
        "icon": "fa-star",
        "name": core_titles.get(lang, core_titles["en"]),
        "items": [_ser(it) for it in CORE_BASE_ITEMS],
    })

    # 2. Kids & Family
    kids_titles = {"he": "ילדים ומשפחה", "ru": "Дети и семья", "en": "Kids & Family"}
    groups.append({
        "id": "kids",
        "icon": "fa-children",
        "name": kids_titles.get(lang, kids_titles["en"]),
        "items": [_ser(it) for it in DEMOGRAPHIC_MODULES.get("kids:true", [])],
    })

    # 3. Activity Modules (Ski, Beach, City Break, Hiking, Business, General Vacation)
    for mod in ACTIVITY_MODULES.values():
        groups.append({
            "id": mod["id"],
            "icon": mod["icon"],
            "name": mod["name"].get(lang, mod["name"]["en"]),
            "items": [_ser(it) for it in mod["items"]],
        })

    return groups


def compose_preset_items(
    activity: ActivityId = "ski",
    gender: GenderId = "any",
    age_group: AgeGroupId = "adult",
    with_kids: bool = False,
    include_core: bool | None = None,
    lang: LanguageCode = "he",
    excluded_keys: list[str] | None = None,
) -> list[dict]:
    """Merge Core + Activity + Demographic modules and deduplicate by preset_key."""
    act_mod = ACTIVITY_MODULES.get(activity) or ACTIVITY_MODULES["general_vacation"]
    use_core = act_mod["include_core_by_default"] if include_core is None else include_core
    excluded = set(excluded_keys or [])

    merged: list[dict] = []
    seen_keys: set[str] = set()

    def _append_unique(source: list[dict], layer: str) -> None:
        for entry in source:
            k = entry["preset_key"]
            if k in seen_keys or k in excluded:
                continue
            seen_keys.add(k)
            merged.append({
                "preset_key": k,
                "original_order": entry.get("original_order"),
                "category": entry["category"],
                "layer": layer,
                "text": entry["text"].get(lang, entry["text"]["he"]),
                "note": entry["note"].get(lang, entry["note"]["he"]),
            })

    if use_core:
        _append_unique(CORE_BASE_ITEMS, "core")
    _append_unique(act_mod["items"], act_mod["id"])

    if gender in ("male", "female"):
        _append_unique(DEMOGRAPHIC_MODULES[f"gender:{gender}"], gender)
    if age_group in ("young", "senior"):
        _append_unique(DEMOGRAPHIC_MODULES[f"age:{age_group}"], age_group)
    if with_kids:
        _append_unique(DEMOGRAPHIC_MODULES["kids:true"], "kids")

    for idx, item in enumerate(merged, start=1):
        item["original_order"] = idx

    return merged
