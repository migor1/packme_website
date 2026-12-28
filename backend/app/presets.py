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

LanguageCode = Literal["he", "ru", "en", "fr", "es"]
ActivityId = Literal[
    "general_vacation",
    "ski",
    "beach",
    "city_break",
    "business",
    "hiking",
    "road_trip",
    "camping",
    "winter_city",
    "cruise",
    "sports_gym",
    "baby_toddler",
    "pool_day",
    "beach_day",
    "picnic_bbq",
    "sleepover",
    "summer_camp",
    "er_gobag",
    "pet_travel",
]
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
            "fr": "Vacances polyvalentes",
            "es": "Vacaciones generales",
        },
        "description": {
            "he": "רשימת בסיס מסודרת ומאוזנת לחופשות, טיסות וטיולים מכל סוג.",
            "ru": "Сбалансированный базовый список для перелётов и любого отдыха.",
            "en": "A balanced all-purpose starter checklist for flights and leisure trips.",
            "fr": "Une liste de départ équilibrée pour les vols et tous types de séjours.",
            "es": "Una lista base equilibrada para vuelos y viajes de descanso.",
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
            "fr": "Ski & sports d'hiver",
            "es": "Esquí y nieve",
        },
        "description": {
            "he": "מותאם גם לפעם ראשונה בסקי: שכבות תרמיות, אביזרי גלישה, Après-Ski והגנה מקרינת הרים.",
            "ru": "Идеально даже для первой поездки в горы: термобельё, экипировка, Après-Ski и защита от горного солнца.",
            "en": "First-timer friendly: thermal base layers, slope gear, Après-Ski, and high-altitude UV care.",
            "fr": "Idéal même pour un premier séjour : sous-couches thermiques, matériel de piste, après-ski et protection UV.",
            "es": "Ideal incluso para principiantes: ropa térmica, equipo de pista, après-ski y protección solar de montaña.",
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
            _item("ski_goggles", "ski_gear", "משקפי סקי (Goggles) + משקפי שמש", "Горнолыжная маска + солнечные очки", "Ski goggles + polarized sunglasses"),
            _item("ski_helmet", "ski_gear", "קסדת סקי (לסמן ״לא נדרש״ אם שוכרים)", "Шлем (отметьте «Не нужно», если берёте в прокат)", "Ski helmet (skip if renting at resort)", "ניתן לשכור באתר", "Можно взять в прокате", "Easy to rent on-site"),
            _item("ski_hand_warmers", "ski_gear", "שקיות חימום לידיים ורגליים", "Химические грелки для рук и ног", "Disposable hand & toe warmers"),
            _item("ski_backpack", "ski_gear", "תיק גב צמוד לגלישה + בקבוק מים", "Компактный рюкзак на склон + фляга", "Compact slope backpack + water bottle"),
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
            "fr": "Plage & soleil",
            "es": "Playa y resort",
        },
        "description": {
            "he": "ים, בריכה, הגנה מהשמש ובגדי ערב קלילים לחופשת קיץ.",
            "ru": "Море, бассейн, защита от солнца и лёгкая летняя одежда.",
            "en": "Sun, pool, reef-safe UV protection, and breezy resort outfits.",
            "fr": "Mer, piscine, protection solaire et tenues légères d'été.",
            "es": "Mar, piscina, protección solar y ropa ligera de verano.",
        },
        "items": [
            _item("beach_swimwear", "clothing", "בגדי ים (2–3 זוגות)", "Купальники / плавки (2–3 шт.)", "Swimwear (2–3 sets)", "שיהיה תמיד זוג יבש", "Чтобы один всегда успевал высохнуть", "Always have a dry pair"),
            _item("beach_shorts", "clothing", "מכנסיים קצרים / חצאיות קיץ", "Шорты / лёгкие летние вещи", "Shorts & breezy summer wear"),
            _item("beach_tshirts", "clothing", "חולצות קצרות וגופיות", "Футболки и майки", "T-shirts & tank tops"),
            _item("beach_evening", "clothing", "בגדי ערב קלילים למסעדה", "Лёгкая одежда для вечерних прогулок", "Smart-casual evening outfits"),
            _item("beach_flipflops", "clothing", "כפכפים לים + סנדלים נוחים", "Шлёпанцы для пляжа + удобные сандалии", "Flip-flops & comfortable sandals"),
            _item("beach_hat", "clothing", "כובע שמש רחב / מצחייה", "Панама / кепка от солнца", "Sun hat / cap"),
            _item("beach_sunglasses", "flight", "משקפי שמש", "Солнцезащитные очки", "Sunglasses"),
            _item("beach_towel", "beach_gear", "מגבת חוף מיקרופייבר", "Пляжное полотенце из микрофибры", "Quick-dry microfiber beach towel"),
            _item("beach_bag", "beach_gear", "תיק חוף + נרתיק אטום למים לטלפון", "Пляжная сумка + водонепроницаемый чехол", "Beach tote + waterproof phone pouch"),
            _item("beach_snorkel", "beach_gear", "משקפת שחייה / שנורקל", "Очки для плавания / маска с трубкой", "Swim goggles / snorkel set"),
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
            "fr": "Escapade urbaine (City Break)",
            "es": "Escapada urbana (City Break)",
        },
        "description": {
            "he": "אריזה חכמה וקלילה להליכות ארוכות, מוזיאונים, קניות ומסעדות.",
            "ru": "Компактный список для прогулок по городу, музеев, кафе и шопинга.",
            "en": "Light carry-on packing for long walks, cafes, museums & evenings out.",
            "fr": "Bagage cabine léger pour de longues balades, musées, cafés et sorties.",
            "es": "Equipaje ligero de mano para caminatas largas, museos, cafés y cenas.",
        },
        "items": [
            _item("city_shoes", "clothing", "נעלי הליכה נוחות במיוחד (15,000+ צעדים)", "Суперудобные кроссовки для долгих прогулок", "Broken-in walking shoes (15k+ steps/day)"),
            _item("city_layers", "clothing", "חולצות + סריג/ג׳קט קל לשכבות", "Футболки + лёгкая куртка / кардиган", "Mix-and-match tops + light jacket"),
            _item("city_jeans", "clothing", "ג׳ינסים / מכנסיים נוחים", "Джинсы / удобные брюки", "Jeans / versatile trousers"),
            _item("city_evening", "clothing", "סט אלגנטי לערב / מסעדה", "Нарядный комплект для ужина / театра", "Dressy evening outfit"),
            _item("city_umbrella", "flight", "מטריה מתקפלת קומפקטית", "Компактный складной зонт", "Compact travel umbrella"),
            _item("city_crossbody", "flight", "תיק צד בטוח נגד כייסים", "Сумка через плечо (антивор)", "Secure crossbody / sling bag"),
            _item("city_foldable_bag", "flight", "תיק בד מתקפל לקניות", "Складная шопер-сумка для покупок", "Foldable shopping tote"),
            _item("city_water", "food_drinks", "בקבוק מים רב-פעמי", "Многоразовая бутылка для воды", "Reusable water bottle"),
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
            "fr": "Voyage d'affaires",
            "es": "Viaje de negocios",
        },
        "description": {
            "he": "ציוד עבודה, לבוש ייצוגי וכבלי חיבור להצגות ופגישות.",
            "ru": "Техника для работы, деловой гардероб и аксессуары для встреч.",
            "en": "Work tech, sharp wrinkle-free attire, and meeting essentials.",
            "fr": "Matériel pro, tenues soignées et essentiels pour vos réunions.",
            "es": "Tecnología de trabajo, ropa formal sin arrugas y básicos de reunión.",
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
            "fr": "Randonnée & plein air",
            "es": "Senderismo y trekking",
        },
        "description": {
            "he": "נעלי שטח, שכבות נגד גשם, עזרה ראשונה ליבלות וציוד שביל.",
            "ru": "Треккинговые ботинки, мембрана, аптечка от мозолей и снаряжение.",
            "en": "Trail footwear, rain shell, blister care, hydration & navigation.",
            "fr": "Chaussures de rando, veste imperméable, soins ampoules et hydratation.",
            "es": "Botas de montaña, impermeable, botiquín para ampollas e hidratación.",
        },
        "items": [
            _item("hike_boots", "clothing", "נעלי טיולים / טרקים + גרבי מרינו", "Треккинговые ботинки + носки из мериноса", "Hiking boots + merino wool socks"),
            _item("hike_shell", "clothing", "מעיל גשם/רוח מתקפל (Shell)", "Мембранная куртка-дождевик", "Packable waterproof rain shell"),
            _item("hike_quickdry", "clothing", "חולצות ומכנסי טיול מנדפי זיעה", "Быстросохнущие треккинговые футболки и штаны", "Moisture-wicking hiking shirts & pants"),
            _item("hike_hat", "clothing", "כובע רחב שוליים + משקפי שמש", "Шляпа / кепка + солнцезащитные очки", "Trail sun hat + sunglasses"),
            _item("hike_water", "food_drinks", "שלוקר / 2 בקבוקי מים (2–3 ליטר)", "Питьевая система / фляги (2–3 л)", "Hydration bladder / 2–3L water bottles"),
            _item("hike_headlamp", "electronics", "פנס ראש + סוללות ספייר", "Налобный фонарик + запасные батарейки", "Headlamp + spare batteries"),
            _item("hike_poles", "flight", "מקלות הליכה מתקפלים", "Треккинговые палки", "Trekking poles"),
            _item("hike_blister", "toiletries", "ערכת עזרה ראשונה + פלסטר יבלות (Compeed)", "Аптечка + пластыри от мозолей (Compeed)", "First-aid kit + Compeed blister plasters"),
            _item("hike_repellent", "toiletries", "קרם הגנה + תרסיס נגד יתושים/קרציות", "Крем SPF + репеллент от насекомых", "Sunscreen + insect repellent"),
        ],
    },
    "road_trip": {
        "id": "road_trip",
        "icon": "fa-car",
        "accent": "teal",
        "include_core_by_default": True,
        "name": {
            "he": "טיול רכב / רוד-טריפ",
            "ru": "Автопутешествие / Роуд-трип",
            "en": "Road Trip & Car Travel",
            "fr": "Road trip en voiture",
            "es": "Viaje en coche / Road trip",
        },
        "description": {
            "he": "נסיעות ארוכות וטיולי משפחה ברכב — מטען לרכב, צידנית, תעסוקה לילדים וערכת חירום.",
            "ru": "Долгие поездки на машине: автозарядка, термосумка, игры для детей и дорожная аптечка.",
            "en": "Long family drives — car charger, phone mount, snack cooler, kids' car games & road safety.",
            "fr": "Longs trajets en voiture — chargeur auto, glacière, jeux enfants et kit de sécurité.",
            "es": "Viajes largos en coche — cargador, nevera de snacks, juegos para niños y kit de seguridad.",
        },
        "items": [
            _item("rt_license", "flight", "רישיון נהיגה, רישיון רכב וביטוח", "Водительские права, документы на авто и страховка", "Driver's license, car registration & insurance"),
            _item("rt_charger_mount", "electronics", "מטען USB לרכב + מעמד טלפון לדשבורד", "Автозарядка USB + держатель для телефона", "Car USB charger + dashboard phone mount"),
            _item("rt_cooler_snacks", "food_drinks", "צידנית לרכב: מים קרים, פירות וחטיפים לדרך", "Термосумка в машину: вода, фрукты и перекус", "Car cooler: cold water, fruit & road snacks"),
            _item("rt_wipes_tissues", "toiletries", "מגבונים לחים, טישו וגליל נייר סופג", "Влажные салфетки, платки и бумажные полотенца", "Wet wipes, tissues & roll of paper towels"),
            _item("rt_trash_bags", "flight", "שקיות אשפה לרכב ושקיות להקאות/לכלוך", "Пакеты для мусора в машину", "Car trash bags & spill bags"),
            _item("rt_pillows", "clothing", "כריות נסיעה ושמיכה קלה ליושבים מאחור", "Дорожные подушки и лёгкий плед", "Travel pillows & light blanket for passengers"),
            _item("rt_sunglasses", "flight", "משקפי שמש וצלונים לחלונות הרכב", "Солнцезащитные очки и шторки на окна", "Sunglasses & car window sunshades"),
            _item("rt_kid_entertain", "electronics", "משחקי דרך / טאבלט אופליין + אוזניות לנסיעה", "Игры в дорогу / планшет офлайн + наушники", "Car games / offline tablet + headphones"),
            _item("rt_motion_meds", "toiletries", "תרופות לבחילות נסיעה + ערכת עזרה ראשונה", "Средство от укачивания + аптечка", "Motion-sickness meds + car first-aid kit"),
            _item("rt_emergency", "flight", "אפוד זוהר, פנס וכבלים להתנעה", "Светоотражающий жилет, фонарик и провода прикуривания", "Safety vest, flashlight & jumper cables"),
        ],
    },
    "camping": {
        "id": "camping",
        "icon": "fa-tents",
        "accent": "emerald",
        "include_core_by_default": True,
        "name": {
            "he": "קמפינג ולינת שטח",
            "ru": "Кемпинг и палатки",
            "en": "Camping & Glamping",
            "fr": "Camping & bivouac",
            "es": "Camping y glamping",
        },
        "description": {
            "he": "לינה בטבע עם אוהל — שקי שינה, תאורה, גזייה, כלי אוכל, צידנית ושכבות חמות ללילה.",
            "ru": "Ночёвка на природе: палатка, спальники, фонари, горелка, посуда и тёплые вещи на ночь.",
            "en": "Overnight outdoors — tent, sleeping bags, headlamps, camp stove, cooler & warm night layers.",
            "fr": "Nuit en plein air — tente, sacs de couchage, lampes, réchaud, glacière et polaires.",
            "es": "Noche al aire libre — tienda, sacos, linternas, hornillo, nevera y capas de abrigo.",
        },
        "items": [
            _item("cmp_tent", "flight", "אוהל, יתדות, מחצלת ופטיש", "Палатка, колышки, подстилка и молоток", "Tent, stakes, ground tarp & mallet"),
            _item("cmp_sleep", "flight", "שקי שינה, מזרני שטח וכריות קמפינג", "Спальники, коврики и походные подушки", "Sleeping bags, sleeping pads & camp pillows"),
            _item("cmp_lights", "electronics", "פנסי ראש + פנס שטח + סוללות רזרביות", "Налобные фонари + кемпинговая лампа + батарейки", "Headlamps, camp lantern & spare batteries"),
            _item("cmp_stove", "food_drinks", "גזייה, בלון גז ומצית / גפרורים", "Походная горелка, газовый баллон и зажигалка", "Portable camp stove, fuel & lighter"),
            _item("cmp_cookware", "food_drinks", "כוסות, צלחות, סכו״ם, סכין ואולר", "Кружки, тарелки, приборы и складной нож", "Camp mugs, plates, utensils & pocket knife"),
            _item("cmp_cooler_food", "food_drinks", "צידנית עם קרחומים, מזון יבש וג׳ריקן מים", "Термосумка со льдом, продукты и канистра воды", "Cooler with ice packs, dry food & water jugs"),
            _item("cmp_chairs", "flight", "כיסאות שטח מתקפלים ומחצלת", "Складные стулья и плед/коврик", "Folding camp chairs & ground mat"),
            _item("cmp_bug_aid", "toiletries", "דוחה יתושים, ג׳ל לעקיצות וערכת עזרה ראשונה", "Репеллент от комаров, гель после укусов и аптечка", "Insect repellent, bite relief & first-aid kit"),
            _item("cmp_warm_night", "clothing", "פליז / סווטשירט חם וגרביים עבות ללילה", "Тёплая флиска и толстые носки на ночь", "Warm fleece / hoodie & thick socks for night"),
            _item("cmp_cleanup", "toiletries", "שקיות אשפה, סבון מתכלה ומגבונים", "Мешки для мусора, мыло и влажные салфетки", "Trash bags, camp soap & wet wipes"),
        ],
    },
    "winter_city": {
        "id": "winter_city",
        "icon": "fa-snowflake",
        "accent": "sky",
        "include_core_by_default": True,
        "name": {
            "he": "חופשה עירונית בחורף (ללא סקי)",
            "ru": "Зимний город (без лыж)",
            "en": "Winter City (No Ski)",
            "fr": "Ville en hiver (sans ski)",
            "es": "Ciudad en invierno (sin esquí)",
        },
        "description": {
            "he": "טיול חורפי באירופה או ניו-יורק — שכבות תרמיות, מעיל חם, כפפות מגע ומגפיים אטומים.",
            "ru": "Зимняя поездка в город: термобельё, тёплая куртка, перчатки для экрана и непромокаемая обувь.",
            "en": "Cold-weather city breaks — thermal layers, insulated coat, touchscreen gloves & waterproof boots.",
            "fr": "Escapade urbaine hivernale — sous-couches thermiques, manteau chaud, gants tactiles et bottes.",
            "es": "Escapada urbana invernal — capas térmicas, abrigo cálido, guantes táctiles y botas impermeables.",
        },
        "items": [
            _item("wc_thermals", "clothing", "שכבות בסיס תרמיות (חולצות וגטקעס)", "Термобельё (верх и низ)", "Thermal base layers (tops & leggings)"),
            _item("wc_coat", "clothing", "מעיל חורף חם ואטום לגשם ורוח", "Тёплая зимняя куртка / парка", "Insulated waterproof winter coat / parka"),
            _item("wc_accessories", "clothing", "כובע צמר, צעיף וכפפות תומכות מסך מגע", "Шапка, шарф и перчатки для сенсорного экрана", "Warm beanie, scarf & touchscreen gloves"),
            _item("wc_wool_socks", "clothing", "גרבי צמר / גרביים תרמיות להליכה", "Шерстяные / тёплые носки", "Thick wool / thermal walking socks"),
            _item("wc_boots", "clothing", "מגפיים / נעלי הליכה אטומות למים", "Непромокаемые утеплённые ботинки", "Waterproof insulated walking boots"),
            _item("wc_umbrella", "flight", "מטרייה מתקפלת עמידה ברוח", "Компактный ветроустойчивый зонт", "Compact windproof travel umbrella"),
            _item("wc_hand_warmers", "flight", "שקיות חימום לכיסים", "Грелки для рук в карманы", "Pocket hand warmers"),
            _item("wc_skin_care", "toiletries", "קרם ידיים עשיר, שפתון וקרם לחות לקור", "Питательный крем для рук, бальзам для губ и лица", "Rich hand cream, lip balm & cold-weather moisturizer"),
        ],
    },
    "cruise": {
        "id": "cruise",
        "icon": "fa-ship",
        "accent": "indigo",
        "include_core_by_default": True,
        "name": {
            "he": "קרוז / שייט תענוגות",
            "ru": "Круиз / Морское путешествие",
            "en": "Cruise / Boat Vacation",
            "fr": "Croisière / bateau",
            "es": "Crucero / viaje en barco",
        },
        "description": {
            "he": "פריטים מיוחדים לקרוז שאנשים שוכחים — ווים מגנטיים לתא, שרוך לכרטיס ומפצל ללא נחשול.",
            "ru": "Полезные мелочи для круиза: магнитные крючки в каюту, шнурок для карты и USB-хаб без фильтра.",
            "en": "Cruise essentials people forget — magnetic cabin hooks, keycard lanyard & non-surge USB hub.",
            "fr": "Indispensables croisière — crochets magnétiques cabine, tour de cou et hub USB sans parafoudre.",
            "es": "Imprescindibles de crucero — ganchos magnéticos, cordón para tarjeta y cargador USB sin regleta.",
        },
        "items": [
            _item("cr_hooks", "flight", "ווים מגנטיים לקירות התא", "Магнитные крючки для стен каюты", "Magnetic cabin wall hooks", "קירות התא מתכתיים — מעולה לכובעים, תיקים ושרוכים", "Стены каюты металлические — удобно вешать вещи", "Cabin walls are metal — great for hats & lanyards"),
            _item("cr_lanyard", "flight", "שרוך לצוואר / נרתיק לכרטיס האונייה", "Шнурок / держатель для корабельной карты", "Lanyard / holder for ship keycard"),
            _item("cr_usb_hub", "electronics", "מפצל USB רב-יציאות (ללא מגן ברקים)", "USB-зарядка на несколько портов (без сетевого фильтра)", "Non-surge multi-port USB charger", "מפצלים עם מגן נחשול מוחרמים בעלייה לאונייה", "Удлинители с защитой от скачков запрещены на борту", "Surge-protected power strips are banned on ships"),
            _item("cr_seasick", "toiletries", "צמידים / תרופות נגד מחלת ים", "Браслеты / таблетки от морской болезни", "Motion-sickness wristbands / seasickness meds"),
            _item("cr_formal", "clothing", "בגדי ערב חגיגיים ונעלי ערב", "Нарядная одежда и обувь для гала-ужина", "Smart / formal dinner outfit & dress shoes"),
            _item("cr_towel_clips", "beach_gear", "קליפסים למגבות לכיסאות הסיפון", "Прищепки для полотенец на шезлонги", "Windproof deck chair towel clips"),
            _item("cr_water_bottle", "food_drinks", "בקבוק מים תרמי רב-פעמי", "Термобутылка для воды", "Refillable insulated water bottle"),
            _item("cr_port_bag", "flight", "תיק גב קל לסיורי חוף בנמלים", "Лёгкий рюкзак для береговых экскурсий", "Lightweight daypack for port excursions"),
            _item("cr_binoculars", "flight", "משקפת קומפקטית (לנופים ולחופים)", "Компактный бинокль", "Compact binoculars for coastal views"),
        ],
    },
    # --- Everyday Family Outings & Add-ons (No flights / passports by default) ---
    "sports_gym": {
        "id": "sports_gym",
        "group": "everyday",
        "icon": "fa-dumbbell",
        "accent": "orange",
        "include_core_by_default": False,
        "name": {
            "he": "ספורט וחדר כושר",
            "ru": "Спорт и фитнес",
            "en": "Sports & Gym",
            "fr": "Sport & salle de gym",
            "es": "Deporte y gimnasio",
        },
        "description": {
            "he": "לתיק חדר כושר יומי או לאימונים במלון — ביגוד ספורט, נעליים, מגבת, בקבוק ואוזניות.",
            "ru": "Для зала, пробежек или тренировок в отеле: форма, кроссовки, полотенце, бутылка и наушники.",
            "en": "Daily gym bag or hotel workouts — activewear, sneakers, sweat towel, bottle, fuel & earbuds.",
            "fr": "Sac de sport quotidien ou entraînement à l'hôtel — tenue, baskets, serviette, gourde et écouteurs.",
            "es": "Bolsa de gimnasio diaria o entreno en hotel — ropa deportiva, zapatillas, toalla, botella y auriculares.",
        },
        "items": [
            _item("gym_clothes", "sports_gear", "ביגוד ספורט מנדף זיעה (חולצות + מכנסיים / טייץ)", "Спортивная форма (футболки + шорты / леггинсы)", "Moisture-wicking workout shirts + shorts / leggings"),
            _item("gym_shoes", "sports_gear", "נעלי ספורט / ריצה", "Беговые / тренировочные кроссовки", "Running / training sneakers"),
            _item("gym_socks", "sports_gear", "גרבי ספורט מרופדות", "Спортивные носки", "Cushioned athletic sports socks"),
            _item("gym_towel", "sports_gear", "מגבת מיקרופייבר לאימון", "Полотенце из микрофибры для тренировок", "Quick-dry microfiber gym towel"),
            _item("gym_bottle", "food_drinks", "בקבוק מים ספורטיבי / שייקר", "Спортивная бутылка для воды / шейкер", "Refillable sports water bottle / shaker"),
            _item("gym_fuel", "food_drinks", "אלקטרוליטים / חטיף חלבון / ג׳ל אנרגיה", "Электролиты / протеиновый батончик", "Electrolytes / protein bar / energy snacks"),
            _item("gym_earbuds", "electronics", "אוזניות ספורט עמידות בזיעה + קייס טעינה", "Спортивные наушники + зарядный кейс", "Sweat-resistant sport earbuds + charging case"),
            _item("gym_gear", "sports_gear", "גומיות התנגדות / חבל קפיצה / כפפות אימון", "Фитнес-резинки / скакалка / перчатки", "Resistance bands / jump rope / workout gloves"),
            _item("gym_lock_bag", "sports_gear", "מנעול ללוקר + שקית לבגדי אימון לחים", "Замок для шкафчика + мешок для влажной формы", "Gym locker padlock + laundry pouch for sweaty gear"),
            _item("gym_shower", "toiletries", "כפכפי מקלחת, דאודורנט וסבון רחצה", "Шлёпанцы для душа, дезодорант и гель для душа", "Shower flip-flops, deodorant & travel body wash"),
        ],
    },
    "baby_toddler": {
        "id": "baby_toddler",
        "group": "everyday",
        "icon": "fa-baby",
        "accent": "emerald",
        "include_core_by_default": False,
        "name": {
            "he": "תינוק ופעוט (גיל 0–3)",
            "ru": "Малыш и тоддлер (0–3 года)",
            "en": "Baby & Toddler (0–3)",
            "fr": "Bébé & tout-petit (0–3 ans)",
            "es": "Bebé y pequeños (0–3 años)",
        },
        "description": {
            "he": "תיק מלא לתינוקות ופעוטות — חיתולים, האכלה, מוצצים, עגלה/מנשא, שינה ותרופות לתינוק.",
            "ru": "Полный набор для малышей: подгузники, питание, пустышки, коляска/эргорюкзак, сон и аптечка.",
            "en": "Complete baby & toddler kit — diapers, bottles/feeding, pacifiers, carrier, sleep & infant meds.",
            "fr": "Kit complet bébé — couches, biberons/repas, tétines, porte-bébé, dodo et trousse soins.",
            "es": "Kit completo bebé — pañales, biberones/comida, chupetes, portabebé, sueño y botiquín infantil.",
        },
        "items": [
            _item("bt_diapers", "baby_gear", "חיתולים (+ חיתולי לילה / שחייה לפי הצורך)", "Подгузники (+ ночные / для плавания при необходимости)", "Diapers (+ overnight & swim diapers if needed)"),
            _item("bt_wipes_pad", "baby_gear", "מגבונים לחים, משטח החתלה מתקפל ושקיות לחיתולים", "Влажные салфетки, пелёнка и пакеты для подгузников", "Wet wipes, foldable changing pad & disposal bags"),
            _item("bt_rash_cream", "toiletries", "משחת החתלה וקרם גוף עדין לתינוק", "Крем под подгузник и детский увлажняющий крем", "Diaper rash cream & gentle baby lotion"),
            _item("bt_feeding", "food_drinks", "בקבוקים, תמ״ל / מחיות, כוס פטנט וכפית לתינוק", "Бутылочки, смесь / пюре, поильник и ложечка", "Bottles, formula / pouches, sippy cup & baby spoon"),
            _item("bt_pacifiers", "baby_gear", "מוצצים + תפסן למוצץ + מוצץ רזרבי", "Пустышки + держатель + запасная пустышка", "Pacifiers + clip + spare pacifier"),
            _item("bt_stroller", "baby_gear", "עגלת נסיעות / מנשא + צלון וכיסוי גשם", "Коляска / эргорюкзак + козырёк от солнца и дождевик", "Travel stroller / carrier + sun & rain cover"),
            _item("bt_sleep", "baby_gear", "שק שינה / שמיכה ומכונת רעש לבן ניידת", "Спальный мешок / пледик и портативный белый шум", "Sleep sack / swaddle + portable white-noise machine"),
            _item("bt_clothes", "clothing", "בגדי גוף רזרביים, סינרים, חיתולי טטרה וגרביים", "Запасные боди, слюнявчики, муслиновые пелёнки и носки", "Extra onesies, bibs, burp cloths & cozy socks"),
            _item("bt_meds", "toiletries", "מדחום לתינוק, סירופ להורדת חום וטיפות מי מלח", "Термометр, детское жаропонижающее и физраствор", "Infant thermometer, fever syrup & saline drops"),
            _item("bt_toys", "baby_gear", "צעצוע לעגלה, נשכן ובובת נחמה אהובה", "Игрушка на коляску, прорезыватель и любимая игрушка", "Stroller toy, teether & favorite comfort lovey"),
        ],
    },
    "pool_day": {
        "id": "pool_day",
        "group": "everyday",
        "icon": "fa-person-swimming",
        "accent": "sky",
        "include_core_by_default": False,
        "name": {
            "he": "אחה״צ בבריכה",
            "ru": "Поход в бассейн",
            "en": "Pool Afternoon",
            "fr": "Après-midi piscine",
            "es": "Tarde de piscina",
        },
        "description": {
            "he": "יציאה קצרה לבריכה עם הילדים — בגדי ים, מצופים, מגבות ובגדים יבשים.",
            "ru": "Короткий выезд в бассейн с детьми: купальники, нарукавники, полотенца и сменка.",
            "en": "Quick family pool bag — swimsuits, floaties, towels, SPF & dry clothes.",
            "fr": "Sac piscine express en famille — maillots, brassards, serviettes et rechange sec.",
            "es": "Bolsa rápida de piscina en familia — bañadores, manguitos, toallas y ropa seca.",
        },
        "items": [
            _item("pool_swimsuits", "clothing", "בגדי ים + חולצות UV לילדים", "Купальники / плавки + футболки с UV-защитой", "Swimsuits + kids' UV rash guards"),
            _item("pool_swim_diapers", "baby_gear", "חיתולי שחייה (לפעוטות)", "Подгузники для плавания (для малышей)", "Swim diapers (for toddlers)"),
            _item("pool_towels", "beach_gear", "מגבות / חלוקי מגבת", "Полотенца / пончо для детей", "Pool towels / kids' hooded towels"),
            _item("pool_goggles_floaties", "beach_gear", "משקפות שחייה + מצופים / גלגל", "Очки для плавания + нарукавники / круг", "Swim goggles + arm floaties"),
            _item("pool_spf", "toiletries", "קרם הגנה עמיד במים SPF 50", "Водостойкий крем SPF 50", "Water-resistant SPF 50 sunscreen"),
            _item("pool_wet_bag", "beach_gear", "שקית אטומה לבגדי ים רטובים", "Непромокаемый мешок для мокрого", "Wet bag for soggy swimsuits"),
            _item("pool_dry_clothes", "clothing", "סט בגדים יבשים + תחתונים להחלפה", "Сухая сменная одежда + бельё", "Dry change of clothes + underwear"),
            _item("pool_flipflops", "clothing", "כפכפים / סנדלי מים נגד החלקה", "Шлёпанцы / аквашузы", "Non-slip flip-flops / water shoes"),
            _item("pool_snacks_water", "food_drinks", "בקבוקי מים קרים + פירות / חטיפים", "Бутылки с водой + фрукты / перекус", "Cold water bottles + fruit & snacks"),
            _item("pool_hairbrush", "toiletries", "מברשת שיער + גומיות + מגבונים", "Расчёска + резинки + влажные салфетки", "Hairbrush, hair ties & wet wipes"),
        ],
    },
    "beach_day": {
        "id": "beach_day",
        "group": "everyday",
        "icon": "fa-sun",
        "accent": "amber",
        "include_core_by_default": False,
        "name": {
            "he": "יום בים (יציאה יומית)",
            "ru": "День на пляже",
            "en": "Beach Day Outing",
            "fr": "Journée plage",
            "es": "Día de playa",
        },
        "description": {
            "he": "בלי טיסות ובלי דרכונים — הצללה, צעצועי חול, חטיפים ובגדים יבשים לדרך חזרה.",
            "ru": "Без перелётов и паспортов: тент от солнца, игрушки для песка, перекус и сменная одежда.",
            "en": "No flights needed — shade, sand toys, snacks, sun care & dry clothes for the ride home.",
            "fr": "Sans avion ni passeport — parasol, jouets de sable, goûters et rechange sec.",
            "es": "Sin vuelos ni pasaportes — sombrilla, juguetes de arena, snacks y ropa seca.",
        },
        "items": [
            _item("bday_shade", "beach_gear", "אוהל צל / שמשייה + מחצלת חוף", "Пляжный тент / зонт + коврик", "Beach shade tent / umbrella + beach mat"),
            _item("bday_towels", "beach_gear", "מגבות חוף", "Пляжные полотенца", "Beach towels"),
            _item("bday_swimwear", "clothing", "בגדי ים + כובעי שמש + משקפי שמש", "Купальники + панамы + очки", "Swimwear + sun hats + sunglasses"),
            _item("bday_spf", "toiletries", "קרם הגנה SPF 50 + שפתון", "Крем SPF 50 + бальзам для губ", "SPF 50 sunscreen + lip balm"),
            _item("bday_sand_toys", "beach_gear", "דלי, כפות וצעצועי חול לילדים", "Ведёрко, лопатки и игрушки для песка", "Bucket, shovels & sand toys"),
            _item("bday_cooler", "food_drinks", "צידנית קטנה: מים קרים, אבטיח וחטיפים", "Термосумка: вода, фрукты и перекус", "Mini cooler: cold water, fruit & snacks"),
            _item("bday_sand_hack", "toiletries", "מגבונים לחים + טלק (להסרת חול בקלות)", "Влажные салфетки + детская присыпка от песка", "Wet wipes + baby powder (easy sand removal)", "טיפ: טלק מוריד חול דבוק ברגע", "Лайфхак: присыпка мгновенно снимает песок", "Tip: baby powder brushes off wet sand fast"),
            _item("bday_dry_clothes", "clothing", "בגדים יבשים וכפכפים לדרך חזרה", "Сухая одежда и шлёпанцы на обратную дорогу", "Dry clothes & flip-flops for the ride home"),
            _item("bday_phone_pouch", "beach_gear", "שקית אטומה לטלפון + שקית אשפה", "Водонепроницаемый чехол + пакет для мусора", "Waterproof phone pouch + trash bag"),
        ],
    },
    "picnic_bbq": {
        "id": "picnic_bbq",
        "group": "everyday",
        "icon": "fa-basket-shopping",
        "accent": "amber",
        "include_core_by_default": False,
        "name": {
            "he": "פיקניק / פארק / מנגל",
            "ru": "Пикник / Парк / Барбекю",
            "en": "Picnic / Park / BBQ",
            "fr": "Pique-nique / parc / BBQ",
            "es": "Picnic / parque / barbacoa",
        },
        "description": {
            "he": "יציאה קלילה לפארק או לפיקניק משפחתי — מחצלת, צידנית, כלים, משחקים לילדים וצל.",
            "ru": "Выезд в парк или на пикник: плед, термосумка, посуда, салфетки, игры для детей и тент.",
            "en": "Easy family park or picnic outing — mat, cooler, plates & utensils, kid games, SPF & shade.",
            "fr": "Sortie parc ou pique-nique en famille — plaid, glacière, couverts, jeux enfants et parasol.",
            "es": "Salida al parque o picnic en familia — manta, nevera, platos, juegos infantiles y sombra.",
        },
        "items": [
            _item("pic_blanket", "flight", "מחצלת גדולה / שמיכת פיקניק אטומה לרטיבות", "Большой непромокаемый плед / коврик для пикника", "Large waterproof picnic blanket / mat"),
            _item("pic_cooler", "food_drinks", "צידנית עם קרחומים, שתייה קרה ופירות", "Термосумка со льдом, напитками и фруктами", "Cooler with ice packs, cold drinks & fresh fruit"),
            _item("pic_tableware", "food_drinks", "צלחות, כוסות, סכו״ם, קרש חיתוך וסכין חדה", "Тарелки, стаканы, приборы, разделочная доска и нож", "Plates, cups, cutlery, cutting board & sharp knife"),
            _item("pic_napkins_trash", "food_drinks", "נייר סופג, מגבונים ושקיות אשפה חזקות", "Бумажные полотенца, салфетки и плотные пакеты для мусора", "Paper towels, wet wipes & heavy-duty trash bags"),
            _item("pic_sun_bug", "toiletries", "קרם הגנה SPF 50, כובעים ודוחה יתושים", "Крем SPF 50, панамы и репеллент от комаров", "SPF 50 sunscreen, sun hats & bug spray"),
            _item("pic_games", "sports_gear", "כדור, פריזבי, בועות סבון או משחקי קלפים", "Мяч, фрисби, мыльные пузыри или карточные игры", "Ball, frisbee, bubbles or card games for kids"),
            _item("pic_shade", "flight", "צילייה / שמשייה וכיסאות מתקפלים", "Тент от солнца и складные стулья", "Pop-up shade canopy & folding chairs"),
            _item("pic_speaker", "electronics", "רמקול בלוטות׳ נייד + מטען נייד", "Портативная колонка + пауэрбанк", "Portable Bluetooth speaker + power bank"),
        ],
    },
    "sleepover": {
        "id": "sleepover",
        "group": "everyday",
        "icon": "fa-moon",
        "accent": "indigo",
        "include_core_by_default": False,
        "name": {
            "he": "לינה אצל סבא וסבתא / חברים",
            "ru": "Ночёвка у бабушки / друзей",
            "en": "Kids Sleepover / Grandparents",
            "fr": "Nuit chez mamie / soirée pyjama",
            "es": "Noche fuera / casa de abuelos",
        },
        "description": {
            "he": "תיק לילה קומפקטי לילדים — פיג׳מה, בובת שינה, בגדי בוקר ותרופות קבועות.",
            "ru": "Компактная сумка на 1–2 ночи: пижама, любимая игрушка, одежда на утро и лекарства.",
            "en": "Compact overnight bag for kids — pajamas, lovey, tomorrow's outfit & bedtime essentials.",
            "fr": "Sac nuit compact pour les enfants — pyjama, doudou, tenue du lendemain et routine soir.",
            "es": "Mochila de noche para niños — pijama, peluche favorito, ropa de mañana y rutina.",
        },
        "items": [
            _item("slp_pajamas", "clothing", "פיג׳מה נוחה", "Удобная пижама", "Cozy pajamas"),
            _item("slp_next_day", "clothing", "סט בגדים מלא למחר + תחתונים וגרביים", "Полный комплект одежды на завтра + бельё и носки", "Full outfit for tomorrow + underwear & socks"),
            _item("slp_lovey", "baby_gear", "בובת שינה / שמיכה אהובה / מוצץ", "Любимая игрушка для сна / плед / пустышка", "Favorite stuffed animal / lovey / pacifier", "חובה — לא יוצאים בלעדיה!", "Главное — не забыть!", "Don't leave home without it!"),
            _item("slp_toothbrush", "toiletries", "מברשת שיניים, משחה ומברשת שיער", "Зубная щётка, паста и расчёска", "Toothbrush, toothpaste & hairbrush"),
            _item("slp_diapers", "baby_gear", "חיתולי לילה + מגבונים (אם צריך)", "Ночные подгузники + салфетки (если нужно)", "Overnight diapers / pull-ups & wipes (if needed)"),
            _item("slp_meds", "baby_gear", "תרופות קבועות + פתק אלרגיות / מינונים", "Лекарства + записка с дозировкой / аллергиями", "Daily meds + allergy / dosage note"),
            _item("slp_water_bottle", "baby_gear", "בקבוק מים ללילה + מנורת לילה קטנה", "Бутылка воды на ночь + маленький ночник", "Bedside water bottle + mini nightlight"),
            _item("slp_slippers", "clothing", "נעלי בית / גרביים נגד החלקה + ג׳קט", "Тапочки / тёплые носки + кофта", "Slippers / grip socks + light sweater"),
        ],
    },
    "summer_camp": {
        "id": "summer_camp",
        "group": "everyday",
        "icon": "fa-campground",
        "accent": "emerald",
        "include_core_by_default": False,
        "name": {
            "he": "קייטנה / מחנה יום",
            "ru": "Летний лагерь / кружок",
            "en": "Summer Camp / Day Camp",
            "fr": "Colonie / centre de loisirs",
            "es": "Campamento de verano",
        },
        "description": {
            "he": "תיק יומי לקייטנה — כובע, אוכל, מים, קרם הגנה, החלפה וציוד ליום מים.",
            "ru": "Рюкзак в дневной лагерь: кепка, ланчбокс, вода, SPF, запасная футболка и всё подписано.",
            "en": "Daily camp backpack — labeled water bottle, lunchbox, hat, SPF, spare outfit & water-day gear.",
            "fr": "Sac de journée centre de loisirs — gourde étiquetée, repas, casquette, SPF et rechange.",
            "es": "Mochila diaria de campamento — botella con nombre, almuerzo, gorra, SPF y muda.",
        },
        "items": [
            _item("camp_backpack", "flight", "תיק גב נוח (עם שם הילד/ה)", "Удобный рюкзак (подписанный)", "Labeled day backpack"),
            _item("camp_water", "food_drinks", "בקבוק מים רב-פעמי גדול (עם מדבקת שם)", "Большая бутылка для воды (подписанная)", "Large refillable water bottle (labeled)"),
            _item("camp_lunch", "food_drinks", "קופסת אוכל מבודדת + חטיף לשעה 10", "Ланчбокс с едой + перекус", "Insulated lunchbox + mid-morning snack"),
            _item("camp_hat_spf", "toiletries", "כובע שמש + קרם הגנה SPF 50 (מריחה בבוקר + בתיק)", "Кепка от солнца + крем SPF 50", "Sun hat + SPF 50 sunscreen"),
            _item("camp_spare", "clothing", "חולצה, מכנס ותחתונים להחלפה בשקית", "Запасная футболка, шорты и бельё в пакете", "Spare shirt, shorts & underwear in zip bag"),
            _item("camp_water_day", "beach_gear", "בגד ים + מגבת + שקית רטובים (לימי מים)", "Купальник + полотенце + пакет (для водных дней)", "Swimsuit, towel & wet bag (for water days)"),
            _item("camp_shoes", "clothing", "נעלי ספורט סגורות ונוחות", "Удобные закрытые кроссовки", "Closed-toe comfy sneakers"),
            _item("camp_med_form", "flight", "טופס רפואי / אלרגיות + מספר טלפון חירום", "Медсправка / аллергии + телефон родителей", "Allergy / med note + parent emergency contact"),
        ],
    },
    "er_gobag": {
        "id": "er_gobag",
        "group": "everyday",
        "icon": "fa-kit-medical",
        "accent": "rose",
        "include_core_by_default": False,
        "name": {
            "he": "תיק חירום למיון / בית חולים",
            "ru": "Сумка в больницу / приёмный покой",
            "en": "Hospital / ER Go-Bag",
            "fr": "Sac urgences / hôpital",
            "es": "Bolsa de urgencias / hospital",
        },
        "description": {
            "he": "מוכן בשלוף כשצריך לצאת בדחיפות — מסמכים, מטען ארוך, סווטשירט חם ונחמה לילדים.",
            "ru": "Всегда под рукой на экстренный случай: документы, длинная зарядка, тёплая кофта и перекус.",
            "en": "Ready-to-grab emergency bag — IDs, long charger, warm hoodie for cold ER rooms & kid comfort.",
            "fr": "Prêt à saisir en urgence — papiers, long chargeur, pull chaud et doudou pour patienter.",
            "es": "Listo para salir rápido — documentos, cargador largo, sudadera abrigada y calma infantil.",
        },
        "items": [
            _item("er_ids", "flight", "תעודות זהות, כרטיסי קופת חולים / ביטוח", "Удостоверения личности и медстраховка / карты", "IDs & health insurance cards", "חובה בקבלה", "Нужно в приёмном", "Needed at check-in"),
            _item("er_med_list", "toiletries", "רשימת תרופות קבועות, אלרגיות וחיסונים", "Список лекарств, аллергий и прививок", "Current meds, dosages & allergy list"),
            _item("er_charger", "electronics", "מטען טלפון עם כבל ארוך (2 מ׳) + מטען נייד", "Длинная зарядка (2 м) + пауэрбанк", "Long phone charger (2m) + power bank", "השקעים בחדרים לרוב רחוקים מהמיטה", "Розетки часто далеко от кровати", "Wall outlets are often far from beds"),
            _item("er_warm_layers", "clothing", "סווטשירט חם + גרביים עבות + בגד נוח להחלפה", "Тёплая кофта + тёплые носки + удобная сменка", "Warm hoodie, cozy socks & comfy spare clothes", "במיון ובבתי חולים תמיד קר מהמזגן", "В больнице часто холодно из-за кондиционера", "ER waiting rooms are notoriously chilly"),
            _item("er_snacks_water", "food_drinks", "בקבוק מים + חטיפי אנרגיה / קרקרים", "Бутылка воды + батончики / крекеры", "Water bottle + light snacks / crackers"),
            _item("er_hygiene", "toiletries", "מגבונים, אלכוג׳ל, טישו, מברשת שיניים ושפתון", "Салфетки, антисептик, платки, щётка и бальзам", "Wipes, hand sanitizer, tissues, toothbrush & lip balm"),
            _item("er_kid_comfort", "baby_gear", "צעצוע / ספר שקט / אוזניות / שמיכה קטנה לילד", "Игрушка / книжка / наушники / пледик ребёнку", "Quiet toy / book / headphones / small blanket"),
            _item("er_cash_pen", "flight", "כסף קטן למכונות/חניה + עט ופנקס לשאלות לרופא", "Мелочь для автомата/парковки + ручка и блокнот", "Small cash/coins for vending/parking + pen & notepad"),
        ],
    },
    "pet_travel": {
        "id": "pet_travel",
        "group": "everyday",
        "icon": "fa-paw",
        "accent": "amber",
        "include_core_by_default": False,
        "name": {
            "he": "טיול עם כלב / חיית מחמד",
            "ru": "Поездка с питомцем",
            "en": "Traveling with a Pet",
            "fr": "Voyager avec un animal",
            "es": "Viajar con mascota",
        },
        "description": {
            "he": "כל מה שצריך לטיול עם כלב — רצועה, קערות מתקפלות, אוכל, שקיות, פנקס חיסונים ושמיכה.",
            "ru": "Всё для поездки с собакой: поводок, складные миски, корм, пакеты, ветпаспорт и подстилка.",
            "en": "Everything for trips with your dog — leash, collapsible bowls, food, poop bags, vet card & blanket.",
            "fr": "Tout pour partir avec votre chien — laisse, gamelles pliables, croquettes, sacs et carnet santé.",
            "es": "Todo para viajar con tu perro — correa, cuencos plegables, comida, bolsas, cartilla y manta.",
        },
        "items": [
            _item("pet_leash", "flight", "רצועה, רתמה וקולר עם תג שם וטלפון", "Поводок, шлейка и ошейник с адресником", "Leash, harness & collar with updated ID tag"),
            _item("pet_bowls", "food_drinks", "קערות אוכל ומים מתקפלות לטיול", "Складные дорожные миски для воды и еды", "Collapsible travel food & water bowls"),
            _item("pet_food", "food_drinks", "מנות אוכל מדודות, חטיפים ובקבוק מים לכלב", "Порции корма, лакомства и бутылка воды для питомца", "Measured pet food, treats & water bottle"),
            _item("pet_poop_bags", "toiletries", "שקיות לאיסוף צרכים + מתקן תלייה", "Пакеты для уборки + диспенсер на поводок", "Poop bags + clip-on dispenser"),
            _item("pet_bed", "flight", "שמיכה מוכרת / מזרן נסיעה לכלב", "Знакомый плед / дорожная лежанка", "Familiar travel blanket / portable pet bed"),
            _item("pet_records", "toiletries", "פנקס חיסונים + תרופות קבועות / טיפול פרעושים", "Ветпаспорт / прививки и необходимые лекарства", "Vaccination record & regular meds / flea care"),
            _item("pet_towel", "toiletries", "מגבת מיקרופייבר ומגבונים לכפות הרגליים", "Полотенце из микрофибры и салфетки для лап", "Microfiber pet towel & paw wipes"),
            _item("pet_toy", "flight", "צעצוע לעיסה אהוב + חגורת בטיחות לרכב / כלוב נסיעה", "Любимая игрушка + авторемень / переноска", "Favorite chew toy + car seatbelt tether / carrier"),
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
        _item("demo_kids_snacks", "food_drinks", "חטיפים לטיסה + בקבוקי שתייה לילדים", "Перекусы и поильники для детей в дорогу", "Travel snacks & kids' water bottles"),
        _item("demo_kids_tablet", "electronics", "טאבלט עם סרטים אופליין + אוזניות ילדים", "Планшет с мультиками офлайн + детские наушники", "Tablet with offline shows + kids' headphones"),
        _item("demo_kids_wipes", "baby_gear", "מגבונים לחים + חיתולים / שקיות לבגדים מלוכלכים", "Влажные салфетки + пакеты для грязных вещей", "Wet wipes + zip bags for wet/dirty clothes"),
        _item("demo_kids_meds", "baby_gear", "מדחום + תרופות להורדת חום לילדים", "Градусник + детское жаропонижающее", "Thermometer + kids' fever/pain medicine"),
        _item("demo_kids_spare", "clothing", "סט בגדים להחלפה לילדים בתיק היד", "Запасной комплект детской одежды в ручную кладь", "Spare change of clothes for kids in carry-on"),
    ],
}


# --- 5. French & Spanish Translations for All Preset Items ---

PRESET_EXTRA_TRANSLATIONS: dict[str, tuple[str, str, str, str]] = {
    # (fr_text, es_text, fr_note, es_note)
    "classic_1": ("Lingettes désinfectantes / masques", "Toallitas desinfectantes / mascarillas", "", ""),
    "classic_2": ("Polos", "Camisetas polo", "", ""),
    "classic_3": ("T-shirts", "Camisetas", "", ""),
    "classic_4": ("Brosse à dents, dentifrice, déodorant, parfum, rasoir", "Cepillo y pasta de dientes, desodorante, perfume, afeitadora", "", ""),
    "classic_5": ("Médicaments", "Medicamentos", "", ""),
    "classic_6": ("Mini trousse d'hygiène d'urgence", "Mini kit de higiene de emergencia", "", ""),
    "classic_7": ("Shorts", "Pantalones cortos", "", ""),
    "classic_8": ("Parapluie", "Paraguas", "", ""),
    "classic_9": ("Petit sac à dos / sac réutilisable", "Mochila pequeña / bolsa reutilizable", "", ""),
    "classic_10": ("Pantalons habillés", "Pantalones de vestir", "", ""),
    "classic_11": ("Manteau / veste", "Abrigo / chaqueta", "", ""),
    "classic_12": ("Jeans", "Vaqueros / jeans", "", ""),
    "classic_13": ("Chaussures / tongs / chaussons d'hôtel", "Zapatos / chanclas / pantuflas de hotel", "", ""),
    "classic_14": ("Chemises habillées", "Camisas de vestir", "", ""),
    "classic_15": ("T-shirts blancs et débardeurs", "Camisetas blancas y de tirantes", "", ""),
    "classic_16": ("Sous-vêtements", "Ropa interior", "", ""),
    "classic_17": ("Maillot de bain", "Traje de baño", "", ""),
    "classic_18": ("Serviette de plage", "Toalla de playa", "", ""),
    "classic_19": ("Cadeaux", "Regalos", "", ""),
    "classic_20": ("Tondeuse à cheveux / barbe", "Cortapelos / recortadora", "", ""),
    "classic_21": ("Perche à selfie", "Palo selfie", "", ""),
    "classic_22": ("2 adaptateurs de prise", "2 adaptadores de corriente", "", ""),
    "classic_23": ("2 chargeurs téléphone + chargeur voiture", "2 cargadores de móvil + cargador de coche", "", ""),
    "classic_24": ("Appareil photo + chargeur", "Cámara + cargador", "", ""),
    "classic_25": ("Enceinte portable", "Altavoz portátil", "", ""),
    "classic_26": ("Batterie externe (Power Bank)", "Batería externa (Power Bank)", "", ""),
    "classic_27": ("Petit outil multifonction (Leatherman)", "Multiherramienta pequeña (Leatherman)", "", ""),
    "classic_28": ("Pochette adhésive téléphone pour carte d'hôtel", "Tarjetero adhesivo para tarjeta del hotel", "", ""),
    "classic_29": ("Clé USB", "Memoria USB", "", ""),
    "classic_30": ("Durex", "Durex", "", ""),
    "classic_31": ("Coussin de voyage pour la nuque", "Almohada de cuello para viaje", "", ""),
    "classic_32": ("Tablette", "Tablet", "", ""),
    "classic_33": ("Pour le vol : eau, Pringles et une fleur pour l'équipage", "Para el vuelo: agua, Pringles y una flor para la tripulación", "", ""),
    "classic_34": ("Casque audio + écouteurs téléphone", "Auriculares grandes + auriculares de móvil", "", ""),
    "classic_35": ("Lunettes de soleil", "Gafas de sol", "", ""),
    "classic_36": ("Ceinture", "Cinturón", "", ""),
    "classic_37": ("Chargeur de montre", "Cargador de reloj", "", ""),
    "classic_38": ("Support téléphone voiture", "Soporte de móvil para coche", "", ""),
    "classic_39": ("Crème solaire", "Protector solar", "", ""),
    "classic_40": ("Chapeau de soleil / bonnet d'hiver", "Gorra de sol / gorro de invierno", "", ""),
    "classic_41": ("Chaussettes", "Calcetines", "", ""),
    "classic_42": ("Sous-vêtements thermiques", "Ropa térmica", "", ""),
    "classic_43": ("Baume à lèvres", "Bálsamo labial", "", ""),
    # Core base
    "core_passport": ("Passeport + assurance voyage + cartes d'embarquement", "Pasaporte + seguro de viaje + tarjetas de embarque", "Bagage cabine", "Equipaje de mano"),
    "core_wallet": ("Portefeuille, cartes bancaires et espèces locales", "Cartera, tarjetas y efectivo local", "", ""),
    "core_phone_charger": ("Chargeur de téléphone + câble de secours", "Cargador de móvil + cable de repuesto", "", ""),
    "core_powerbank": ("Batterie externe (Power Bank)", "Batería externa (Power Bank)", "Bagage cabine uniquement", "Solo en equipaje de mano"),
    "core_adapter": ("Adaptateur de prise universel", "Adaptador universal de corriente", "", ""),
    "core_headphones": ("Casque / écouteurs", "Auriculares", "", ""),
    "core_underwear": ("Sous-vêtements", "Ropa interior", "Nombre de jours + 2 de rechange", "Días + 2 de repuesto"),
    "core_socks": ("Chaussettes", "Calcetines", "", ""),
    "core_sleepwear": ("Pyjama / tenue de nuit", "Pijama / ropa para dormir", "", ""),
    "core_toothbrush": ("Brosse à dents + dentifrice", "Cepillo y pasta de dientes", "", ""),
    "core_deodorant": ("Déodorant", "Desodorante", "", ""),
    "core_basic_meds": ("Médicaments de base (antidouleurs, pansements)", "Botiquín básico (analgésicos, tiritas)", "", ""),
    "core_daypack": ("Petit sac à dos de journée", "Mochila compacta de día", "", ""),
    # General vacation
    "gen_tshirts": ("T-shirts / hauts décontractés", "Camisetas / tops informales", "", ""),
    "gen_pants": ("Jeans / pantalons longs", "Vaqueros / pantalones largos", "", ""),
    "gen_shorts": ("Shorts", "Pantalones cortos", "", ""),
    "gen_jacket": ("Veste légère / pull pour le soir", "Chaqueta ligera / capa para la noche", "", ""),
    "gen_evening": ("Tenue habillée pour le soir / restaurant", "Ropa arreglada para cenar", "", ""),
    "gen_shoes": ("Chaussures de marche confortables + tongs", "Zapatillas cómodas + chanclas", "", ""),
    "gen_swimwear": ("Maillot de bain", "Traje de baño", "", ""),
    "gen_sunglasses": ("Lunettes de soleil", "Gafas de sol", "", ""),
    "gen_umbrella": ("Parapluie pliable compact", "Paraguas plegable compacto", "", ""),
    "gen_neck_pillow": ("Coussin de nuque pour l'avion", "Almohada de cuello para el vuelo", "", ""),
    "gen_sunscreen": ("Crème solaire + baume à lèvres", "Protector solar + bálsamo labial", "", ""),
    "gen_wipes": ("Lingettes humides / gel hydroalcoolique", "Toallitas húmedas / gel desinfectante", "", ""),
    "gen_perfume": ("Parfum / eau de toilette", "Perfume / colonia", "", ""),
    # Ski
    "ski_thermal_base": ("Sous-couches thermiques (2–3 hauts + bas)", "Ropa interior térmica (2–3 conjuntos)", "Laine mérinos ou synthétique — éviter le coton", "Merino o sintético — evitar algodón"),
    "ski_fleece": ("Couche intermédiaire (polaire chaude)", "Capa intermedia (forro polar)", "", ""),
    "ski_jacket": ("Veste de ski imperméable et coupe-vent", "Chaqueta de esquí impermeable", "Vérifier la poche forfait sur la manche", "Con bolsillo para forfait en la manga"),
    "ski_pants": ("Pantalon de ski imperméable", "Pantalón de esquí impermeable", "", ""),
    "ski_socks": ("Chaussettes hautes de ski (3–4 paires)", "Calcetines altos de esquí (3–4 pares)", "Une seule paire à la fois pour éviter les ampoules", "Solo un par a la vez para evitar ampollas"),
    "ski_gloves": ("Gants de ski imperméables + sous-gants fins", "Guantes de esquí impermeables + guantes finos", "", ""),
    "ski_neck_gaiter": ("Tour de cou / cagoule", "Braga de cuello / pasamontañas", "", ""),
    "ski_beanie": ("Bonnet chaud pour l'après-ski", "Gorro de invierno para après-ski", "", ""),
    "ski_apres_boots": ("Bottes d'hiver antidérapantes (Après-Ski)", "Botas de nieve antideslizantes (Après-Ski)", "", ""),
    "ski_apres_clothes": ("Tenues chaudes et confortables pour le soir", "Ropa cálida y cómoda para la tarde/noche", "", ""),
    "ski_swimwear": ("Maillot de bain pour le spa / jacuzzi de l'hôtel", "Traje de baño para el spa / jacuzzi del hotel", "", ""),
    "ski_goggles": ("Masque de ski + lunettes de soleil polarisées", "Gafas de ventisca + gafas de sol polarizadas", "", ""),
    "ski_helmet": ("Casque de ski (ignorer si loué en station)", "Casco de esquí (omitir si se alquila)", "Facile à louer sur place", "Fácil de alquilar en la estación"),
    "ski_hand_warmers": ("Chaufferettes jetables mains & pieds", "Calentadores desechables de manos y pies", "", ""),
    "ski_backpack": ("Sac à dos compact pour les pistes + gourde", "Mochila compacta para pistas + botella de agua", "", ""),
    "ski_spf": ("Crème solaire SPF 50 + stick lèvres SPF", "Protector solar SPF 50 + bálsamo labial SPF", "Forte réverbération UV sur la neige en altitude", "Alta radiación UV por reflejo en la nieve"),
    "ski_muscle_gel": ("Gel musculaire / magnésium après-ski", "Gel muscular / magnesio para recuperación", "Indispensable après le premier jour", "Salvavidas tras el primer día de esquí"),
    "ski_action_cam": ("Caméra d'action (GoPro) + batteries de secours", "Cámara de acción (GoPro) + baterías extra", "Le froid décharge vite les batteries", "El frío descarga rápido las baterías"),
    # Beach
    "beach_swimwear": ("Maillots de bain (2–3 ensembles)", "Trajes de baño (2–3 conjuntos)", "Pour toujours en avoir un sec", "Para tener siempre uno seco"),
    "beach_shorts": ("Shorts / tenues d'été légères", "Pantalones cortos / ropa fresca de verano", "", ""),
    "beach_tshirts": ("T-shirts et débardeurs", "Camisetas y tops", "", ""),
    "beach_evening": ("Tenues légères de soirée pour le restaurant", "Ropa fresca arreglada para cenar", "", ""),
    "beach_flipflops": ("Tongs de plage + sandales confortables", "Chanclas de playa + sandalias cómodas", "", ""),
    "beach_hat": ("Chapeau de soleil / casquette", "Sombrero de sol / gorra", "", ""),
    "beach_sunglasses": ("Lunettes de soleil", "Gafas de sol", "", ""),
    "beach_towel": ("Serviette de plage microfibre séchage rapide", "Toalla de playa de microfibra", "", ""),
    "beach_bag": ("Sac de plage + pochette étanche téléphone", "Bolso de playa + funda impermeable para móvil", "", ""),
    "beach_snorkel": ("Lunettes de natation / masque et tuba", "Gafas de natación / kit de snorkel", "", ""),
    "beach_spf": ("Crème solaire SPF 50 + gel après-soleil aloé", "Protector solar SPF 50 + after-sun de aloe", "", ""),
    "beach_mosquito": ("Répulsif anti-moustiques pour le soir", "Repelente de mosquitos", "", ""),
    "beach_speaker": ("Enceinte Bluetooth étanche", "Altavoz Bluetooth resistente al agua", "", ""),
    # City break
    "city_shoes": ("Chaussures de marche très confortables (15k+ pas)", "Zapatillas muy cómodas (15.000+ pasos/día)", "", ""),
    "city_layers": ("Hauts + pull ou veste légère pour superposer", "Camisetas + chaqueta ligera o cárdigan", "", ""),
    "city_jeans": ("Jeans / pantalons polyvalents", "Vaqueros / pantalones cómodos", "", ""),
    "city_evening": ("Tenue élégante pour le soir / restaurant", "Conjunto elegante para cena o teatro", "", ""),
    "city_umbrella": ("Parapluie de voyage compact", "Paraguas compacto de viaje", "", ""),
    "city_crossbody": ("Sac bandoulière sécurisé antivol", "Bandolera segura antirrobo", "", ""),
    "city_foldable_bag": ("Tote bag pliable pour les courses/shopping", "Bolsa plegable de tela para compras", "", ""),
    "city_water": ("Gourde réutilisable", "Botella de agua reutilizable", "", ""),
    "city_esim": ("Forfait eSIM + cartes hors ligne téléchargées", "Plan eSIM + mapas sin conexión descargados", "", ""),
    # Business
    "biz_laptop": ("Ordinateur portable + chargeur", "Portátil + cargador", "", ""),
    "biz_hub": ("Adaptateur USB-C / HDMI pour présentations", "Adaptador USB-C / HDMI para presentaciones", "", ""),
    "biz_mouse": ("Souris sans fil + micro-casque pour visios", "Ratón de viaje + auriculares con micrófono", "", ""),
    "biz_shirts": ("Chemises infroissables", "Camisas sin arrugas", "", ""),
    "biz_blazer": ("Blazer / veste + pantalon habillé", "Americana / blazer + pantalón de vestir", "", ""),
    "biz_shoes": ("Chaussures habillées + ceinture", "Zapatos formales + cinturón", "", ""),
    "biz_gym": ("Tenue de sport pour la salle de l'hôtel", "Ropa deportiva para el gimnasio del hotel", "", ""),
    "biz_lint": ("Mini brosse anti-peluches / stylo détachant", "Mini rodillo quitapelusas / quitamanchas", "", ""),
    "biz_badge": ("Badge pro / carnet / stylo", "Credencial laboral / cuaderno / bolígrafo", "", ""),
    # Hiking
    "hike_boots": ("Chaussures de randonnée + chaussettes mérinos", "Botas de senderismo + calcetines de merino", "", ""),
    "hike_shell": ("Veste imperméable/coupe-vent pliable", "Chubasquero / cortavientos plegable", "", ""),
    "hike_quickdry": ("T-shirts et pantalons de rando respirants", "Camisetas y pantalones transpirables de trekking", "", ""),
    "hike_hat": ("Chapeau de rando + lunettes de soleil", "Sombrero de montaña + gafas de sol", "", ""),
    "hike_water": ("Poche à eau / gourdes (2–3 L)", "Bolsa de hidratación / botellas (2–3 L)", "", ""),
    "hike_headlamp": ("Lampe frontale + piles de rechange", "Linterna frontal + pilas de repuesto", "", ""),
    "hike_poles": ("Bâtons de randonnée pliables", "Bastones de trekking plegables", "", ""),
    "hike_blister": ("Trousse de secours + pansements ampoules (Compeed)", "Botiquín + apósitos para ampollas (Compeed)", "", ""),
    "hike_repellent": ("Crème solaire + spray anti-moustiques/tiques", "Protector solar + repelente de insectos", "", ""),
    # Demographics
    "demo_male_shave": ("Rasoir / tondeuse barbe + gel à raser", "Maquinilla / recortadora + gel de afeitar", "", ""),
    "demo_male_cologne": ("Parfum / après-rasage", "Colonia / aftershave", "", ""),
    "demo_male_belt": ("Ceinture", "Cinturón", "", ""),
    "demo_female_skincare": ("Routine soin visage (nettoyant, crème, sérum)", "Rutina facial (limpiador, crema, sérum)", "", ""),
    "demo_female_makeup": ("Trousse maquillage + démaquillant", "Neceser de maquillaje + desmaquillante", "", ""),
    "demo_female_hair": ("Brosse à cheveux, élastiques/pinces et après-shampoing", "Cepillo, gomas/horquillas y acondicionador", "", ""),
    "demo_female_hygiene": ("Produits d'hygiène féminine", "Productos de higiene femenina", "", ""),
    "demo_female_jewelry": ("Petite trousse à bijoux de voyage", "Estuche pequeño de viaje para joyas", "", ""),
    "demo_young_lock": ("Petit cadenas TSA / auberge", "Candado compacto TSA / taquilla", "", ""),
    "demo_young_splitter": ("Chargeur USB multi-ports (GaN)", "Cargador USB multipuerto (GaN)", "", ""),
    "demo_young_nightout": ("Tenue de soirée / sortie", "Conjunto para salir de noche", "", ""),
    "demo_young_earplugs": ("Bouchons d'oreilles + masque de sommeil", "Tapones para oídos + antifaz para dormir", "", ""),
    "demo_senior_pillbox": ("Pilulier quotidien + ordonnances imprimées (+3 jours)", "Pastillero diario + recetas impresas (+3 días extra)", "À garder impérativement en bagage cabine !", "¡Guardar siempre en equipaje de mano!"),
    "demo_senior_compression": ("Chaussettes de contention pour l'avion", "Calcetines de compresión para el vuelo", "Améliore la circulation sur longs vols", "Mejora la circulación en vuelos largos"),
    "demo_senior_glasses": ("Lunettes de lecture + paire de rechange", "Gafas de lectura + par de repuesto", "", ""),
    "demo_senior_neck_pillow": ("Coussin de nuque ergonomique", "Almohada cervical ergonómica", "", ""),
    "demo_senior_emergency_card": ("Carte d'urgence imprimée (contacts + assurance)", "Tarjeta de emergencia impresa (contactos + seguro)", "", ""),
    "demo_kids_docs": ("Passeports des enfants + documents de voyage", "Pasaportes de los niños + documentos", "", ""),
    "demo_kids_snacks": ("Goûters de voyage + gourdes enfants", "Snacks de viaje + botellas de agua para niños", "", ""),
    "demo_kids_tablet": ("Tablette avec dessins animés hors ligne + casque enfant", "Tablet con pelis sin conexión + auriculares infantiles", "", ""),
    "demo_kids_wipes": ("Lingettes + couches / sacs pour linge sale", "Toallitas húmedas + pañales / bolsas para ropa sucia", "", ""),
    "demo_kids_meds": ("Thermomètre + antipyrétique / médicaments enfants", "Termómetro + antitérmico / medicinas infantiles", "", ""),
    "demo_kids_spare": ("Tenue de rechange enfants en bagage cabine", "Muda completa de repuesto para niños en mano", "", ""),
    # Pool afternoon
    "pool_swimsuits": ("Maillots de bain + t-shirts anti-UV enfants", "Bañadores + camisetas UV para niños", "", ""),
    "pool_swim_diapers": ("Couches de bain (pour tout-petits)", "Pañales de agua (para bebés)", "", ""),
    "pool_towels": ("Serviettes / ponchos de bain enfants", "Toallas / ponchos de piscina", "", ""),
    "pool_goggles_floaties": ("Lunettes de natation + brassards / bouée", "Gafas de natación + manguitos / flotador", "", ""),
    "pool_spf": ("Crème solaire résistante à l'eau SPF 50", "Protector solar resistente al agua SPF 50", "", ""),
    "pool_wet_bag": ("Sac étanche pour maillots mouillés", "Bolsa impermeable para ropa mojada", "", ""),
    "pool_dry_clothes": ("Tenue de rechange sèche + sous-vêtements", "Ropa seca de repuesto + ropa interior", "", ""),
    "pool_flipflops": ("Tongs / chaussures d'eau antidérapantes", "Chanclas / escarpines antideslizantes", "", ""),
    "pool_snacks_water": ("Gourdes d'eau fraîche + fruits et goûters", "Botellas de agua fría + fruta y snacks", "", ""),
    "pool_hairbrush": ("Brosse à cheveux, élastiques et lingettes", "Cepillo, gomas de pelo y toallitas", "", ""),
    # Beach day
    "bday_shade": ("Tente de plage / parasol + natte de plage", "Tienda de sombra / sombrilla + esterilla", "", ""),
    "bday_towels": ("Serviettes de plage", "Toallas de playa", "", ""),
    "bday_swimwear": ("Maillots + chapeaux de soleil + lunettes", "Bañadores + gorras de sol + gafas de sol", "", ""),
    "bday_spf": ("Crème solaire SPF 50 + baume à lèvres", "Protector solar SPF 50 + bálsamo labial", "", ""),
    "bday_sand_toys": ("Seau, pelles et jouets de sable", "Cubo, palas y juguetes de arena", "", ""),
    "bday_cooler": ("Mini glacière : eau fraîche, fruits et encas", "Nevera pequeña: agua fría, fruta y snacks", "", ""),
    "bday_sand_hack": ("Lingettes + talc bébé (astuce anti-sable)", "Toallitas + polvos de talco (quita arena)", "Astuce : le talc retire le sable mouillé en un instant", "Truco: el talco quita la arena húmeda al instante"),
    "bday_dry_clothes": ("Vêtements secs et tongs pour le retour", "Ropa seca y chanclas para la vuelta", "", ""),
    "bday_phone_pouch": ("Pochette étanche téléphone + sac poubelle", "Funda impermeable móvil + bolsa de basura", "", ""),
    # Sleepover
    "slp_pajamas": ("Pyjama confortable", "Pijama cómodo", "", ""),
    "slp_next_day": ("Tenue complète pour demain + sous-vêtements et chaussettes", "Muda completa para mañana + ropa interior y calcetines", "", ""),
    "slp_lovey": ("Doudou / peluche préférée / tétine", "Peluche favorito / mantita / chupete", "Indispensable — à ne surtout pas oublier !", "¡Imprescindible — no salir sin él!"),
    "slp_toothbrush": ("Brosse à dents, dentifrice et brosse à cheveux", "Cepillo de dientes, pasta y cepillo de pelo", "", ""),
    "slp_diapers": ("Couches de nuit + lingettes (si besoin)", "Pañales de noche + toallitas (si necesita)", "", ""),
    "slp_meds": ("Médicaments quotidiens + note allergies / doses", "Medicinas diarias + nota de alergias / dosis", "", ""),
    "slp_water_bottle": ("Gourde d'eau pour la nuit + mini veilleuse", "Botella de agua nocturna + mini luz quitamiedos", "", ""),
    "slp_slippers": ("Chaussons / chaussettes antidérapantes + gilet", "Zapatillas de casa / calcetines + chaqueta ligera", "", ""),
    # Summer camp
    "camp_backpack": ("Sac à dos étiqueté au nom de l'enfant", "Mochila cómoda con el nombre puesto", "", ""),
    "camp_water": ("Grande gourde réutilisable (étiquetée)", "Botella grande reutilizable (con nombre)", "", ""),
    "camp_lunch": ("Boîte repas isotherme + goûter", "Fiambrera térmica + merienda", "", ""),
    "camp_hat_spf": ("Casquette / chapeau + crème solaire SPF 50", "Gorra de sol + protector solar SPF 50", "", ""),
    "camp_spare": ("T-shirt, short et sous-vêtements de rechange en sachet", "Camiseta, pantalón y ropa interior de repuesto en bolsa", "", ""),
    "camp_water_day": ("Maillot + serviette + sac étanche (journées d'eau)", "Bañador + toalla + bolsa mojada (días de agua)", "", ""),
    "camp_shoes": ("Baskets fermées confortables", "Zapatillas deportivas cerradas y cómodas", "", ""),
    "camp_med_form": ("Fiche allergies / médicaments + téléphone d'urgence", "Nota médica / alergias + teléfono de emergencia", "", ""),
    # ER go-bag
    "er_ids": ("Pièces d'identité et cartes d'assurance / mutuelle", "DNI y tarjetas sanitarias / seguro médico", "Indispensable à l'accueil", "Necesario en admisión"),
    "er_med_list": ("Liste des traitements, doses et allergies", "Lista de medicamentos, dosis y alergias", "", ""),
    "er_charger": ("Chargeur long câble (2 m) + batterie externe", "Cargador de cable largo (2 m) + batería externa", "Les prises sont souvent loin du lit", "Los enchufes suelen quedar lejos de la cama"),
    "er_warm_layers": ("Sweat chaud, chaussettes épaisses et tenue confortable", "Sudadera abrigada, calcetines gruesos y muda cómoda", "Les salles d'urgences sont souvent très climatisées", "Las salas de urgencias suelen estar frías"),
    "er_snacks_water": ("Bouteille d'eau + encas légers / biscuits", "Botella de agua + snacks ligeros / galletas", "", ""),
    "er_hygiene": ("Lingettes, gel hydroalcoolique, mouchoirs, brosse à dents et baume", "Toallitas, gel, pañuelos, cepillo dental y bálsamo", "", ""),
    "er_kid_comfort": ("Jouet calme / livre / casque audio / petite couverture", "Juguete tranquilo / libro / auriculares / mantita", "", ""),
    "er_cash_pen": ("Monnaie pour distributeur/parking + stylo et carnet", "Monedas para máquina/parking + boli y libreta", "", ""),
    # Road trip
    "rt_license": ("Permis de conduire, carte grise et assurance", "Permiso de conducir, papeles del coche y seguro", "", ""),
    "rt_charger_mount": ("Chargeur USB voiture + support téléphone tableau de bord", "Cargador USB de coche + soporte móvil para salpicadero", "", ""),
    "rt_cooler_snacks": ("Glacière auto : eau fraîche, fruits et encas", "Nevera de coche: agua fría, fruta y snacks", "", ""),
    "rt_wipes_tissues": ("Lingettes humides, mouchoirs et essuie-tout", "Toallitas húmedas, pañuelos y papel de cocina", "", ""),
    "rt_trash_bags": ("Sacs poubelle voiture et sacs de secours", "Bolsas de basura y bolsas de emergencia para coche", "", ""),
    "rt_pillows": ("Oreillers de voyage et plaid léger", "Almohadas de viaje y manta ligera", "", ""),
    "rt_sunglasses": ("Lunettes de soleil et pare-soleil pour vitres", "Gafas de sol y parasoles para ventanillas", "", ""),
    "rt_kid_entertain": ("Jeux de route / tablette hors ligne + casque", "Juegos de carretera / tablet sin conexión + auriculares", "", ""),
    "rt_motion_meds": ("Anti-mal des transports + trousse de secours", "Pastillas para el mareo + botiquín de coche", "", ""),
    "rt_emergency": ("Gilet jaune, lampe torche et câbles de démarrage", "Chaleco reflectante, linterna y pinzas de batería", "", ""),
    # Camping
    "cmp_tent": ("Tente, sardines, tapis de sol et maillet", "Tienda de campaña, piquetas, lona y mazo", "", ""),
    "cmp_sleep": ("Sacs de couchage, matelas de sol et oreillers", "Sacos de dormir, esterillas y almohadas de camping", "", ""),
    "cmp_lights": ("Lampes frontales, lanterne de camp et piles", "Linternas frontales, farol de camping y pilas", "", ""),
    "cmp_stove": ("Réchaud portable, cartouche de gaz et briquet", "Hornillo portátil, cartucho de gas y mechero", "", ""),
    "cmp_cookware": ("Tasses, assiettes, couverts et couteau suisse", "Tazas, platos, cubiertos y navaja multiusos", "", ""),
    "cmp_cooler_food": ("Glacière avec pains de glace, vivres secs et bidons d'eau", "Nevera con placas de hielo, comida seca y garrafas de agua", "", ""),
    "cmp_chairs": ("Chaises pliantes et natte de camping", "Sillas plegables y esterilla de camping", "", ""),
    "cmp_bug_aid": ("Anti-moustiques, gel apaisant et trousse de secours", "Repelente de mosquitos, gel picaduras y botiquín", "", ""),
    "cmp_warm_night": ("Polaire chaude et chaussettes épaisses pour la nuit", "Forro polar cálido y calcetines gruesos para la noche", "", ""),
    "cmp_cleanup": ("Sacs poubelle, savon biodégradable et lingettes", "Bolsas de basura, jabón biodegradable y toallitas", "", ""),
    # Winter city
    "wc_thermals": ("Sous-couches thermiques (hauts et collants)", "Capas térmicas base (camisetas y mallas)", "", ""),
    "wc_coat": ("Manteau d'hiver chaud et imperméable", "Abrigo de invierno cálido e impermeable", "", ""),
    "wc_accessories": ("Bonnet, écharpe et gants tactiles", "Gorro, bufanda y guantes táctiles", "", ""),
    "wc_wool_socks": ("Chaussettes épaisses en laine / thermiques", "Calcetines gruesos de lana / térmicos", "", ""),
    "wc_boots": ("Bottes de marche chaudes et imperméables", "Botas de paseo impermeables y abrigadas", "", ""),
    "wc_umbrella": ("Parapluie pliable coupe-vent", "Paraguas plegable resistente al viento", "", ""),
    "wc_hand_warmers": ("Chaufferettes de poche pour les mains", "Calentadores de manos de bolsillo", "", ""),
    "wc_skin_care": ("Crème mains riche, baume lèvres et crème hydratante froid", "Crema de manos nutritiva, bálsamo labial e hidratante", "", ""),
    # Cruise
    "cr_hooks": ("Crochets magnétiques pour parois de cabine", "Ganchos magnéticos para paredes del camarote", "Les murs de cabine sont en métal — idéal pour sacs et chapeaux", "Las paredes son metálicas — genial para gorras y cordones"),
    "cr_lanyard": ("Tour de cou / porte-carte du navire", "Cordón / portatarjetas para llave del crucero", "", ""),
    "cr_usb_hub": ("Chargeur USB multi-ports sans parafoudre", "Cargador USB multipuerto sin protector de sobretensión", "Les multiprises parafoudre sont confisquées à bord", "Las regletas con protección de picos están prohibidas a bordo"),
    "cr_seasick": ("Bracelets ou médicaments contre le mal de mer", "Pulseras o pastillas para el mareo en barco", "", ""),
    "cr_formal": ("Tenue habillée / soirée et chaussures de ville", "Ropa elegante de cena y zapatos de vestir", "", ""),
    "cr_towel_clips": ("Pinces coupe-vent pour serviettes de transat", "Pinzas antiviento para toallas de tumbona", "", ""),
    "cr_water_bottle": ("Gourde isotherme réutilisable", "Botella térmica reutilizable", "", ""),
    "cr_port_bag": ("Petit sac à dos léger pour les escales", "Mochila ligera para excursiones en puerto", "", ""),
    "cr_binoculars": ("Jumelles compactes pour les paysages côtiers", "Prismáticos compactos para vistas costeras", "", ""),
    # Sports & Gym
    "gym_clothes": ("Tenues de sport respirantes (hauts + shorts / leggings)", "Ropa deportiva transpirable (camisetas + shorts / mallas)", "", ""),
    "gym_shoes": ("Baskets de course / fitness", "Zapatillas de running / entrenamiento", "", ""),
    "gym_socks": ("Chaussettes de sport rembourrées", "Calcetines deportivos acolchados", "", ""),
    "gym_towel": ("Serviette microfibre séchage rapide", "Toalla de microfibra de secado rápido", "", ""),
    "gym_bottle": ("Gourde de sport / shaker réutilisable", "Botella deportiva reutilizable / shaker", "", ""),
    "gym_fuel": ("Électrolytes / barre protéinée / encas énergie", "Electrolitos / barrita proteica / snack energético", "", ""),
    "gym_earbuds": ("Écouteurs de sport résistants à la sueur + boîtier", "Auriculares deportivos resistentes al sudor + estuche", "", ""),
    "gym_gear": ("Élastiques de résistance / corde à sauter / gants", "Bandas elásticas / comba / guantes de entreno", "", ""),
    "gym_lock_bag": ("Cadenas de casier + pochette pour affaires humides", "Candado de taquilla + bolsa para ropa sudada", "", ""),
    "gym_shower": ("Tongs de douche, déodorant et gel douche voyage", "Chanclas de ducha, desodorante y gel de baño", "", ""),
    # Baby & Toddler
    "bt_diapers": ("Couches (+ couches nuit / piscine si besoin)", "Pañales (+ nocturnos o de agua si hace falta)", "", ""),
    "bt_wipes_pad": ("Lingettes, matelas à langer pliable et sacs couches", "Toallitas, cambiador plegable y bolsas de pañales", "", ""),
    "bt_rash_cream": ("Crème pour le change et lait doux bébé", "Crema para rozaduras y loción suave para bebé", "", ""),
    "bt_feeding": ("Biberons, lait / gourdes compote, tasse et cuillère bébé", "Biberones, fórmula / potitos, vaso y cuchara infantil", "", ""),
    "bt_pacifiers": ("Tétines + attache-tétine + tétine de secours", "Chupetes + sujetachupetes + chupete de repuesto", "", ""),
    "bt_stroller": ("Poussette voyage / porte-bébé + pare-soleil & pluie", "Silla ligera / portabebé + capota solar y lluvia", "", ""),
    "bt_sleep": ("Gigoteuse / couverture et bruit blanc portable", "Saco de dormir / arrullo y ruido blanco portátil", "", ""),
    "bt_clothes": ("Bodies de rechange, bavoirs, langes et chaussettes", "Bodies extra, baberos, muselinas y calcetines", "", ""),
    "bt_meds": ("Thermomètre bébé, antipyrétique et sérum physiologique", "Termómetro infantil, antitérmico y suero fisiológico", "", ""),
    "bt_toys": ("Jouet de poussette, anneau de dentition et doudou", "Juguete de carrito, mordedor y peluche favorito", "", ""),
    # Picnic / Park / BBQ
    "pic_blanket": ("Grande couverture / tapis de pique-nique imperméable", "Manta / esterilla grande impermeable de picnic", "", ""),
    "pic_cooler": ("Glacière avec pains de glace, boissons et fruits frais", "Nevera con placas de hielo, bebidas frías y fruta", "", ""),
    "pic_tableware": ("Assiettes, gobelets, couverts, planche et couteau", "Platos, vasos, cubiertos, tabla y cuchillo afilado", "", ""),
    "pic_napkins_trash": ("Essuie-tout, lingettes et sacs poubelle solides", "Papel de cocina, toallitas y bolsas de basura resistentes", "", ""),
    "pic_sun_bug": ("Crème solaire SPF 50, chapeaux et anti-moustiques", "Protector solar SPF 50, gorras y repelente", "", ""),
    "pic_games": ("Ballon, frisbee, bulles ou jeux de cartes enfants", "Pelota, frisbee, pompas o juegos de cartas", "", ""),
    "pic_shade": ("Abri solaire / parasol et chaises pliantes", "Sombrilla / carpa solar y sillas plegables", "", ""),
    "pic_speaker": ("Enceinte Bluetooth portable + batterie externe", "Altavoz Bluetooth portátil + batería externa", "", ""),
    # Pet travel
    "pet_leash": ("Laisse, harnais et collier avec médaille à jour", "Correa, arnés y collar con placa de contacto", "", ""),
    "pet_bowls": ("Gamelles pliables de voyage (eau & nourriture)", "Cuencos plegables de viaje (agua y comida)", "", ""),
    "pet_food": ("Rations de croquettes, friandises et gourde chien", "Raciones de comida, premios y botella de agua", "", ""),
    "pet_poop_bags": ("Sacs à déjections + distributeur clip", "Bolsas higiénicas + dispensador con clip", "", ""),
    "pet_bed": ("Couverture familière / tapis de voyage animal", "Manta familiar / cama portátil para mascota", "", ""),
    "pet_records": ("Carnet de vaccination + traitements habituels", "Cartilla de vacunación + medicación habitual", "", ""),
    "pet_towel": ("Serviette microfibre et lingettes pour pattes", "Toalla de microfibra y toallitas para patas", "", ""),
    "pet_toy": ("Jouet à mâcher favori + attache ceinture / caisse", "Juguete favorito + cinturón de coche / transportín", "", ""),
}

# Build reverse lookup for translating any preset_key in any language
ALL_PRESET_ITEMS_BY_KEY: dict[str, dict] = {}
for _bucket in [CLASSIC_43_ITEMS, CORE_BASE_ITEMS, *[m["items"] for m in ACTIVITY_MODULES.values()], *DEMOGRAPHIC_MODULES.values()]:
    for _entry in _bucket:
        _extra = PRESET_EXTRA_TRANSLATIONS.get(_entry["preset_key"])
        if _extra:
            _entry["text"]["fr"] = _extra[0]
            _entry["text"]["es"] = _extra[1]
            _entry["note"]["fr"] = _extra[2]
            _entry["note"]["es"] = _extra[3]
        ALL_PRESET_ITEMS_BY_KEY.setdefault(_entry["preset_key"], _entry)


def list_preset_catalog(lang: LanguageCode = "he") -> dict:
    activities = []
    for mod in ACTIVITY_MODULES.values():
        activities.append({
            "id": mod["id"],
            "group": mod.get("group", "trip"),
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
    core_titles = {
        "he": "פריטי חובה בסיסיים",
        "ru": "Базовые вещи",
        "en": "Core Essentials",
        "fr": "Essentiels de base",
        "es": "Básicos imprescindibles",
    }
    groups.append({
        "id": "core",
        "group": "trip",
        "icon": "fa-star",
        "name": core_titles.get(lang, core_titles["en"]),
        "items": [_ser(it) for it in CORE_BASE_ITEMS],
    })

    # 2. Kids & Family
    kids_titles = {
        "he": "ילדים ומשפחה",
        "ru": "Дети и семья",
        "en": "Kids & Family",
        "fr": "Enfants & famille",
        "es": "Niños y familia",
    }
    groups.append({
        "id": "kids",
        "group": "trip",
        "icon": "fa-children",
        "name": kids_titles.get(lang, kids_titles["en"]),
        "items": [_ser(it) for it in DEMOGRAPHIC_MODULES.get("kids:true", [])],
    })

    # 3. Activity Modules (Travel + Everyday Outings & Add-ons)
    for mod in ACTIVITY_MODULES.values():
        groups.append({
            "id": mod["id"],
            "group": mod.get("group", "trip"),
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
