/* DonePacking Family Prep Features Module:
 *  1. Auto-Scale Quantities by Nights (+ Midway Laundry + Kid Spill Buffer)
 *  2. Leave Home Check (Before You Lock the Door — Twin to Hotel Room Check)
 *  3. 5-Language Localization Pack for Scale, Leave Home, and Everyday Mini-Templates
 */
(function () {
  const FAMILY_I18N_ADDONS = {
    he: {
      scaleNightsPill: 'לפי לילות',
      scaleModalTitle: 'חישוב כמויות לפי לילות',
      scaleModalDesc: 'חשבו אוטומטית כמויות ביגוד ומתכלים לפי אורך הטיול — ותמיד אפשר לערוך לפני האישור.',
      scaleNightsLabel: 'כמה לילות?',
      scaleNightsUnit: (n) => n === 1 ? 'לילה 1' : `${n} לילות`,
      scaleFromDatesHint: (n) => `זוהה אוטומטית מתאריכי הטיול (${n} לילות)`,
      scaleLaundryLabel: 'יש מכונת כביסה באמצע הטיול',
      scaleLaundrySub: 'מצמצם כמויות ביגוד בערך בחצי',
      scaleKidBufferLabel: 'ספייר לילדים (+2)',
      scaleKidBufferSub: 'מוסיף 2 חולצות, תחתונים וגרביים להחלפה',
      scaleSkipPackedLabel: 'אל תשנה פריטים שכבר נארזו',
      scaleTravelerLabel: 'על מי להחיל',
      scaleAllTripOpt: 'כל הרשימה',
      scalePreviewHeading: (n) => `תצוגה מקדימה (${n} פריטים מתאימים)`,
      scaleEmptyHint: 'לא נמצאו פריטי ביגוד/מתכלים מתאימים לחישוב אוטומטי ברשימה זו (אפשר לערוך כמות ישירות בכל שורה).',
      scaleApplyBtn: (n) => n === 1 ? 'עדכן פריט 1' : `עדכן ${n} פריטים`,
      scaleToastApplied: (n, nights) => `עודכנו כמויות ל-${n} פריטים (${nights} לילות) ✓`,
      scaleRuleDaily: 'יומי',
      scaleRuleTops: 'חולצות',
      scaleRuleBottoms: 'מכנסיים',
      scaleRuleSleep: 'שינה',
      scaleRuleDiapers: 'חיתולים',
      scaleRuleSpare: 'החלפה',
      scaleRuleSwim: 'שחייה',
      scaleWardrobeKeptNote: (n) => n === 1 ? 'פריט 1 מהארון / לוקים נשאר אוטומטית בכמות ×1' : `${n} פריטים מהארון / לוקים נשארים אוטומטית בכמות ×1`,
      scaleInOutfitsHint: (n) => `+${n} בלוקים`,

      leaveHomeRailBtn: 'לפני שיוצאים מהבית',
      sweepTabHome: 'לפני יציאה מהבית',
      sweepTabHotel: 'לפני עזיבת המלון',
      leaveHomeModalTitle: 'בדיקת בית לפני יציאה',
      leaveHomeModalSubtitle: 'סריקה רגועה לפני נעילת הדלת — כדי לנסוע בראש שקט בלי לתהות אם הדוד נשאר דולק',
      leaveHomeProgressLabel: (done, tot) => `${done} / ${tot} בוצעו · נותרו ${Math.max(0, tot - done)}`,
      leaveHomeDoneTitle: 'הבית סגור ומוגן — נסיעה טובה! ✈️',
      leaveHomeDoneDesc: 'החשמל, המקרר, החלונות והדרכונים נבדקו. אפשר לנעול את הדלת בראש שקט.',
      leaveHomeAddPlaceholder: 'הוסיפו תזכורת אישית לבית (למשל: להאכיל דגים, לסגור סוכך)...',
      leaveHomeAddBtn: 'הוסף',
      leaveHomeResetBtn: 'אפס בדיקת בית',
      leaveHomeToastReset: 'בדיקת הבית אופסה לטיול הבא',
      leaveHomeToastAdded: 'תזכורת לבית נוספה ונשמרה גם לטיולים הבאים ✓',
      leaveHomeCustomZone: 'תזכורות הבית שלנו',
      leaveHomeZones: {
        kitchen: {
          name: 'מטבח ומקרר',
          tasks: [
            { id: 'lh_fridge', text: 'פינוי חלב, שאריות ומוצרים שיתקלקלו מהמקרר' },
            { id: 'lh_trash', text: 'הוצאת אשפה ומיחזור (כולל פח חיתולים)' },
            { id: 'lh_stove', text: 'כיבוי כיריים / תנור / קומקום וריקון מדיח' }
          ]
        },
        power: {
          name: 'חשמל, מים ומיזוג',
          tasks: [
            { id: 'lh_ac_boiler', text: 'כיבוי מזגנים, חימום ודוד חשמל' },
            { id: 'lh_unplug', text: 'ניתוק מטענים, מגהץ ומכשירים קטנים מהשקע' },
            { id: 'lh_water', text: 'בדיקת ברזים / סגירת שיבר מים ראשי (בנסיעה ארוכה)' }
          ]
        },
        security: {
          name: 'חלונות, תריסים ובטיחות',
          tasks: [
            { id: 'lh_windows', text: 'סגירה ונעילה של כל החלונות, המרפסות והתריסים' },
            { id: 'lh_alarm', text: 'הפעלת אזעקה / שעון שבת או תאורה חכמה ונעילת הדלת' }
          ]
        },
        homecare: {
          name: 'צמחים, חיות מחמד ודואר',
          tasks: [
            { id: 'lh_plants_pets', text: 'השקיית עציצים ותיאום טיפול בחיית המחמד' },
            { id: 'lh_mail', text: 'עצירת משלוחים / עדכון שכן או משפחה עם מפתח ספייר' }
          ]
        },
        door: {
          name: 'ליד הדלת — 60 שניות אחרונות',
          tasks: [
            { id: 'lh_docs', text: 'דרכונים, תעודות זהות, ארנקים וכרטיסים ביד' },
            { id: 'lh_keys', text: 'מפתחות הבית ומפתחות הרכב בתיק' },
            { id: 'lh_kid_survival', text: 'בובת שינה אהובה, חטיפים ותרופות קרירות בתיק היד' }
          ]
        }
      },

      presetsGroupTrips: 'טיולים וחופשות',
      presetsGroupEveryday: 'יציאות משפחתיות יומיומיות',
      presetsNoFlightPill: 'ללא טיסה'
    },

    ru: {
      scaleNightsPill: 'По ночам',
      scaleModalTitle: 'Расчёт количества по ночам',
      scaleModalDesc: 'Автоматически рассчитайте одежду и расходники по длительности поездки — всё можно подправить до сохранения.',
      scaleNightsLabel: 'Сколько ночей?',
      scaleNightsUnit: (n) => `${n} ноч.`,
      scaleFromDatesHint: (n) => `Определено по датам поездки (${n} ноч.)`,
      scaleLaundryLabel: 'Стиральная машина в середине поездки',
      scaleLaundrySub: 'Сокращает количество одежды примерно вдвое',
      scaleKidBufferLabel: 'Детский запас (+2)',
      scaleKidBufferSub: 'Добавляет +2 футболки, белья и носков на всякий случай',
      scaleSkipPackedLabel: 'Не менять уже собранные вещи',
      scaleTravelerLabel: 'Для кого рассчитать',
      scaleAllTripOpt: 'Весь список',
      scalePreviewHeading: (n) => `Предпросмотр (${n} позиций)`,
      scaleEmptyHint: 'В этом списке не нашлось повседневной одежды или расходников для расчёта (количество можно менять вручную в строке).',
      scaleApplyBtn: (n) => `Обновить (${n})`,
      scaleToastApplied: (n, nights) => `Обновлено позиций: ${n} (на ${nights} ноч.) ✓`,
      scaleRuleDaily: 'На каждый день',
      scaleRuleTops: 'Футболки',
      scaleRuleBottoms: 'Низ',
      scaleRuleSleep: 'Сон',
      scaleRuleDiapers: 'Подгузники',
      scaleRuleSpare: 'Сменка',
      scaleRuleSwim: 'Плавание',
      scaleWardrobeKeptNote: (n) => `Вещи из гардероба / образов (${n}) остаются в количестве ×1`,
      scaleInOutfitsHint: (n) => `+${n} в образах`,

      leaveHomeRailBtn: 'Перед выходом из дома',
      sweepTabHome: 'Перед выходом из дома',
      sweepTabHotel: 'Перед выездом из отеля',
      leaveHomeModalTitle: 'Проверка дома перед выходом',
      leaveHomeModalSubtitle: 'Спокойный обход квартиры перед закрытием двери — чтобы не переживать о выключенном утюге',
      leaveHomeProgressLabel: (done, tot) => `${done} / ${tot} готово · осталось ${Math.max(0, tot - done)}`,
      leaveHomeDoneTitle: 'Дом в порядке — счастливого пути! ✈️',
      leaveHomeDoneDesc: 'Электричество, холодильник, окна и документы проверены. Можно спокойно закрывать дверь.',
      leaveHomeAddPlaceholder: 'Добавить своё напоминание по дому (например: покормить рыбок)...',
      leaveHomeAddBtn: 'Добавить',
      leaveHomeResetBtn: 'Сбросить проверку дома',
      leaveHomeToastReset: 'Проверка дома сброшена для следующей поездки',
      leaveHomeToastAdded: 'Напоминание добавлено и сохранено для будущих поездок ✓',
      leaveHomeCustomZone: 'Наши домашние напоминания',
      leaveHomeZones: {
        kitchen: {
          name: 'Кухня и холодильник',
          tasks: [
            { id: 'lh_fridge', text: 'Убрать из холодильника молоко и скоропортящиеся продукты' },
            { id: 'lh_trash', text: 'Вынести мусор (включая ведро для подгузников)' },
            { id: 'lh_stove', text: 'Проверить плиту, духовку, чайник и посудомойку' }
          ]
        },
        power: {
          name: 'Свет, вода и климат',
          tasks: [
            { id: 'lh_ac_boiler', text: 'Выключить кондиционеры, обогреватели и бойлер' },
            { id: 'lh_unplug', text: 'Вынуть зарядки, утюг и мелкую технику из розеток' },
            { id: 'lh_water', text: 'Проверить краны / перекрыть воду (если надолго)' }
          ]
        },
        security: {
          name: 'Окна и безопасность',
          tasks: [
            { id: 'lh_windows', text: 'Закрыть все окна, балкон и жалюзи' },
            { id: 'lh_alarm', text: 'Включить сигнализацию / умный свет и закрыть дверь на все замки' }
          ]
        },
        homecare: {
          name: 'Растения, питомцы и почта',
          tasks: [
            { id: 'lh_plants_pets', text: 'Полить цветы и подтвердить присмотр за питомцами' },
            { id: 'lh_mail', text: 'Приостановить доставки / оставить запасной ключ близким' }
          ]
        },
        door: {
          name: 'У двери — последние 60 секунд',
          tasks: [
            { id: 'lh_docs', text: 'Паспорта, кошельки и посадочные под рукой' },
            { id: 'lh_keys', text: 'Ключи от дома и машины в сумке' },
            { id: 'lh_kid_survival', text: 'Любимая игрушка, перекус и лекарства в ручной клади' }
          ]
        }
      },

      presetsGroupTrips: 'Путешествия и отпуск',
      presetsGroupEveryday: 'Повседневные выходы с семьёй',
      presetsNoFlightPill: 'Без перелёта'
    },

    en: {
      scaleNightsPill: 'Scale by nights',
      scaleModalTitle: 'Scale quantities by nights',
      scaleModalDesc: 'Auto-calculate daily clothes & consumables for your trip length — tweak any number before applying.',
      scaleNightsLabel: 'How many nights?',
      scaleNightsUnit: (n) => n === 1 ? '1 night' : `${n} nights`,
      scaleFromDatesHint: (n) => `Auto-filled from your trip dates (${n} nights)`,
      scaleLaundryLabel: 'Washing machine available midway',
      scaleLaundrySub: 'Cuts daily clothing quantities roughly in half',
      scaleKidBufferLabel: 'Kid spill buffer (+2)',
      scaleKidBufferSub: 'Adds +2 spare underwear, socks & shirts for accidents',
      scaleSkipPackedLabel: 'Skip items already marked packed',
      scaleTravelerLabel: 'Apply to',
      scaleAllTripOpt: 'Whole trip',
      scalePreviewHeading: (n) => `Preview (${n} matching item${n === 1 ? '' : 's'})`,
      scaleEmptyHint: 'No daily clothing or consumable items matched in this view (you can still adjust any row directly).',
      scaleApplyBtn: (n) => n === 1 ? 'Update 1 item' : `Update ${n} items`,
      scaleToastApplied: (n, nights) => `Scaled ${n} item${n === 1 ? '' : 's'} for ${nights} night${nights === 1 ? '' : 's'} ✓`,
      scaleRuleDaily: 'Daily',
      scaleRuleTops: 'Tops',
      scaleRuleBottoms: 'Bottoms',
      scaleRuleSleep: 'Sleep',
      scaleRuleDiapers: 'Diapers',
      scaleRuleSpare: 'Spare',
      scaleRuleSwim: 'Swim',
      scaleWardrobeKeptNote: (n) => `${n} item${n === 1 ? '' : 's'} from My Closet / Outfits stay${n === 1 ? 's' : ''} at ×1`,
      scaleInOutfitsHint: (n) => `+${n} in Outfits`,

      leaveHomeRailBtn: 'Leaving Home',
      sweepTabHome: 'Leaving Home',
      sweepTabHotel: 'Leaving Hotel',
      leaveHomeModalTitle: 'Leave Home Check',
      leaveHomeModalSubtitle: 'A calm walk-through before locking your front door — no wondering if the AC or stove stayed on',
      leaveHomeProgressLabel: (done, tot) => `${done} / ${tot} checked · ${Math.max(0, tot - done)} left`,
      leaveHomeDoneTitle: 'Home is locked up — have a wonderful trip! ✈️',
      leaveHomeDoneDesc: 'Fridge, appliances, windows, and essentials are all checked. Lock up with peace of mind.',
      leaveHomeAddPlaceholder: 'Add a personal home reminder (e.g., Feed fish, Close awning)...',
      leaveHomeAddBtn: 'Add',
      leaveHomeResetBtn: 'Reset Home Check',
      leaveHomeToastReset: 'Leave Home Check reset for your next trip',
      leaveHomeToastAdded: 'Home reminder saved for this & future trips ✓',
      leaveHomeCustomZone: 'Our Home Reminders',
      leaveHomeZones: {
        kitchen: {
          name: 'Kitchen & Fridge',
          tasks: [
            { id: 'lh_fridge', text: 'Clear milk, leftovers & perishables from the fridge' },
            { id: 'lh_trash', text: 'Take out trash, recycling & diaper pail' },
            { id: 'lh_stove', text: 'Check stove, oven, kettle & empty/run dishwasher' }
          ]
        },
        power: {
          name: 'AC, Water & Power',
          tasks: [
            { id: 'lh_ac_boiler', text: 'Turn off AC / heating & water heater (boiler)' },
            { id: 'lh_unplug', text: 'Unplug chargers, iron & small countertop appliances' },
            { id: 'lh_water', text: 'Check faucets / shut off main water valve (long trips)' }
          ]
        },
        security: {
          name: 'Windows & Security',
          tasks: [
            { id: 'lh_windows', text: 'Close & lock all windows, balcony doors & shutters' },
            { id: 'lh_alarm', text: 'Set alarm / timer lights & double-lock front door' }
          ]
        },
        homecare: {
          name: 'Plants, Pets & Mail',
          tasks: [
            { id: 'lh_plants_pets', text: 'Water plants & confirm pet care / sitter' },
            { id: 'lh_mail', text: 'Pause deliveries / share spare key with neighbor or family' }
          ]
        },
        door: {
          name: 'At the Door — Last 60 Seconds',
          tasks: [
            { id: 'lh_docs', text: 'Passports, IDs, wallets & boarding passes in hand' },
            { id: 'lh_keys', text: 'House keys & car keys safely in your bag' },
            { id: 'lh_kid_survival', text: 'Favorite lovey, snacks & chilled meds in carry-on' }
          ]
        }
      },

      presetsGroupTrips: 'Trips & Vacations',
      presetsGroupEveryday: 'Everyday Family Outings',
      presetsNoFlightPill: 'No flight needed'
    },

    fr: {
      scaleNightsPill: 'Par nuits',
      scaleModalTitle: 'Ajuster les quantités par nuits',
      scaleModalDesc: 'Calculez automatiquement les vêtements et consommables selon la durée — tout reste modifiable avant validation.',
      scaleNightsLabel: 'Combien de nuits ?',
      scaleNightsUnit: (n) => n === 1 ? '1 nuit' : `${n} nuits`,
      scaleFromDatesHint: (n) => `Calculé d'après les dates du voyage (${n} nuits)`,
      scaleLaundryLabel: 'Machine à laver disponible à mi-séjour',
      scaleLaundrySub: 'Divise environ par deux les quantités de vêtements',
      scaleKidBufferLabel: 'Marge enfants (+2)',
      scaleKidBufferSub: 'Ajoute +2 sous-vêtements, chaussettes et t-shirts de secours',
      scaleSkipPackedLabel: 'Ignorer les articles déjà préparés',
      scaleTravelerLabel: 'Appliquer à',
      scaleAllTripOpt: 'Tout le voyage',
      scalePreviewHeading: (n) => `Aperçu (${n} article${n === 1 ? '' : 's'})`,
      scaleEmptyHint: 'Aucun vêtement quotidien ou consommable détecté dans cette vue.',
      scaleApplyBtn: (n) => n === 1 ? 'Mettre à jour 1 article' : `Mettre à jour ${n} articles`,
      scaleToastApplied: (n, nights) => `${n} article${n === 1 ? '' : 's'} ajusté${n === 1 ? '' : 's'} pour ${nights} nuit${nights === 1 ? '' : 's'} ✓`,
      scaleRuleDaily: 'Quotidien',
      scaleRuleTops: 'Hauts',
      scaleRuleBottoms: 'Bas',
      scaleRuleSleep: 'Nuit',
      scaleRuleDiapers: 'Couches',
      scaleRuleSpare: 'Rechange',
      scaleRuleSwim: 'Bain',
      scaleWardrobeKeptNote: (n) => `${n} pièce${n === 1 ? '' : 's'} du dressing / tenues reste${n === 1 ? '' : 'nt'} à ×1`,
      scaleInOutfitsHint: (n) => `+${n} en tenues`,

      leaveHomeRailBtn: 'Avant de quitter la maison',
      sweepTabHome: 'Avant de quitter la maison',
      sweepTabHotel: 'Avant de quitter l’hôtel',
      leaveHomeModalTitle: 'Check maison avant de partir',
      leaveHomeModalSubtitle: 'Un tour calme de la maison avant de fermer la porte — partez l’esprit tranquille',
      leaveHomeProgressLabel: (done, tot) => `${done} / ${tot} vérifiés · reste ${Math.max(0, tot - done)}`,
      leaveHomeDoneTitle: 'Maison fermée et prête — bon voyage ! ✈️',
      leaveHomeDoneDesc: 'Frigo, appareils, fenêtres et essentiels sont vérifiés. Fermez la porte sereinement.',
      leaveHomeAddPlaceholder: 'Ajouter un rappel maison (ex. nourrir les poissons, fermer le store)...',
      leaveHomeAddBtn: 'Ajouter',
      leaveHomeResetBtn: 'Réinitialiser',
      leaveHomeToastReset: 'Check maison réinitialisé pour le prochain départ',
      leaveHomeToastAdded: 'Rappel maison enregistré pour ce voyage et les suivants ✓',
      leaveHomeCustomZone: 'Nos rappels maison',
      leaveHomeZones: {
        kitchen: {
          name: 'Cuisine & réfrigérateur',
          tasks: [
            { id: 'lh_fridge', text: 'Vider le lait, les restes et produits périssables du frigo' },
            { id: 'lh_trash', text: 'Sortir les poubelles et le tri (y compris couches)' },
            { id: 'lh_stove', text: 'Vérifier plaques, four, bouilloire et lave-vaisselle' }
          ]
        },
        power: {
          name: 'Chauffage, eau & électricité',
          tasks: [
            { id: 'lh_ac_boiler', text: 'Couper climatisation / chauffage et chauffe-eau' },
            { id: 'lh_unplug', text: 'Débrancher chargeurs, fer et petits appareils' },
            { id: 'lh_water', text: 'Vérifier les robinets / couper l’arrivée d’eau (long séjour)' }
          ]
        },
        security: {
          name: 'Fenêtres & sécurité',
          tasks: [
            { id: 'lh_windows', text: 'Fermer et verrouiller fenêtres, balcons et volets' },
            { id: 'lh_alarm', text: 'Activer l’alarme / simulateur et fermer à double tour' }
          ]
        },
        homecare: {
          name: 'Plantes, animaux & courrier',
          tasks: [
            { id: 'lh_plants_pets', text: 'Arroser les plantes et confirmer la garde des animaux' },
            { id: 'lh_mail', text: 'Suspendre livraisons / laisser un double des clés à un proche' }
          ]
        },
        door: {
          name: 'Devant la porte — 60 dernières secondes',
          tasks: [
            { id: 'lh_docs', text: 'Passeports, cartes d’identité, portefeuilles et billets en main' },
            { id: 'lh_keys', text: 'Clés de maison et de voiture dans le sac' },
            { id: 'lh_kid_survival', text: 'Doudou, goûters et médicaments au frais en cabine' }
          ]
        }
      },

      presetsGroupTrips: 'Voyages & vacances',
      presetsGroupEveryday: 'Sorties familiales du quotidien',
      presetsNoFlightPill: 'Sans vol'
    },

    es: {
      scaleNightsPill: 'Por noches',
      scaleModalTitle: 'Calcular cantidades por noches',
      scaleModalDesc: 'Calcula ropa y básicos diarios según las noches del viaje — siempre puedes ajustar antes de aplicar.',
      scaleNightsLabel: '¿Cuántas noches?',
      scaleNightsUnit: (n) => n === 1 ? '1 noche' : `${n} noches`,
      scaleFromDatesHint: (n) => `Detectado por las fechas del viaje (${n} noches)`,
      scaleLaundryLabel: 'Hay lavadora a mitad del viaje',
      scaleLaundrySub: 'Reduce la ropa diaria aproximadamente a la mitad',
      scaleKidBufferLabel: 'Extra para niños (+2)',
      scaleKidBufferSub: 'Añade +2 mudas de ropa interior, calcetines y camisetas',
      scaleSkipPackedLabel: 'No cambiar artículos ya empacados',
      scaleTravelerLabel: 'Aplicar a',
      scaleAllTripOpt: 'Todo el viaje',
      scalePreviewHeading: (n) => `Vista previa (${n} artículo${n === 1 ? '' : 's'})`,
      scaleEmptyHint: 'No se encontraron prendas diarias o consumibles en esta vista.',
      scaleApplyBtn: (n) => n === 1 ? 'Actualizar 1 artículo' : `Actualizar ${n} artículos`,
      scaleToastApplied: (n, nights) => `${n} artículo${n === 1 ? '' : 's'} ajustado${n === 1 ? '' : 's'} para ${nights} noche${nights === 1 ? '' : 's'} ✓`,
      scaleRuleDaily: 'Diario',
      scaleRuleTops: 'Camisetas',
      scaleRuleBottoms: 'Pantalones',
      scaleRuleSleep: 'Dormir',
      scaleRuleDiapers: 'Pañales',
      scaleRuleSpare: 'Repuesto',
      scaleRuleSwim: 'Baño',
      scaleWardrobeKeptNote: (n) => `${n} prenda${n === 1 ? '' : 's'} de Mi armario / Looks se mantiene${n === 1 ? '' : 'n'} en ×1`,
      scaleInOutfitsHint: (n) => `+${n} en looks`,

      leaveHomeRailBtn: 'Antes de salir de casa',
      sweepTabHome: 'Antes de salir de casa',
      sweepTabHotel: 'Al dejar el hotel',
      leaveHomeModalTitle: 'Revisión de casa antes de salir',
      leaveHomeModalSubtitle: 'Un repaso tranquilo antes de cerrar la puerta — sin dudar si quedó encendido el aire o el horno',
      leaveHomeProgressLabel: (done, tot) => `${done} / ${tot} revisados · faltan ${Math.max(0, tot - done)}`,
      leaveHomeDoneTitle: '¡Casa lista y segura — buen viaje! ✈️',
      leaveHomeDoneDesc: 'Nevera, aparatos, ventanas y documentos revisados. Cierra la puerta con tranquilidad.',
      leaveHomeAddPlaceholder: 'Añade un recordatorio de casa (ej. dar de comer a los peces, cerrar toldo)...',
      leaveHomeAddBtn: 'Añadir',
      leaveHomeResetBtn: 'Reiniciar revisión',
      leaveHomeToastReset: 'Revisión de casa reiniciada para el próximo viaje',
      leaveHomeToastAdded: 'Recordatorio guardado para este y futuros viajes ✓',
      leaveHomeCustomZone: 'Nuestros recordatorios de casa',
      leaveHomeZones: {
        kitchen: {
          name: 'Cocina y nevera',
          tasks: [
            { id: 'lh_fridge', text: 'Vaciar leche, sobras y comida perecedera de la nevera' },
            { id: 'lh_trash', text: 'Sacar basura y reciclaje (incluido cubo de pañales)' },
            { id: 'lh_stove', text: 'Comprobar fogones, horno, hervidor y lavavajillas' }
          ]
        },
        power: {
          name: 'Clima, agua y electricidad',
          tasks: [
            { id: 'lh_ac_boiler', text: 'Apagar aire acondicionado / calefacción y termo' },
            { id: 'lh_unplug', text: 'Desenchufar cargadores, plancha y pequeños aparatos' },
            { id: 'lh_water', text: 'Revisar grifos / cerrar llave de paso (viajes largos)' }
          ]
        },
        security: {
          name: 'Ventanas y seguridad',
          tasks: [
            { id: 'lh_windows', text: 'Cerrar y asegurar ventanas, balcones y persianas' },
            { id: 'lh_alarm', text: 'Activar alarma / luces programadas y echar la llave' }
          ]
        },
        homecare: {
          name: 'Plantas, mascotas y correo',
          tasks: [
            { id: 'lh_plants_pets', text: 'Regar plantas y confirmar cuidado de mascotas' },
            { id: 'lh_mail', text: 'Pausar entregas / dejar llave de repuesto a vecino o familiar' }
          ]
        },
        door: {
          name: 'En la puerta — últimos 60 segundos',
          tasks: [
            { id: 'lh_docs', text: 'Pasaportes, DNI, carteras y tarjetas de embarque a mano' },
            { id: 'lh_keys', text: 'Llaves de casa y del coche guardadas' },
            { id: 'lh_kid_survival', text: 'Peluche favorito, snacks y medicinas frías en equipaje de mano' }
          ]
        }
      },

      presetsGroupTrips: 'Viajes y vacaciones',
      presetsGroupEveryday: 'Salidas diarias en familia',
      presetsNoFlightPill: 'Sin vuelo'
    }
  };

  const EVERYDAY_LAYER_LABELS = {
    he: { pool_day: 'בריכה', beach_day: 'יום בים', sleepover: 'לינה', summer_camp: 'קייטנה', er_gobag: 'מיון / חירום' },
    ru: { pool_day: 'Бассейн', beach_day: 'Пляж', sleepover: 'Ночёвка', summer_camp: 'Лагерь', er_gobag: 'Больница' },
    en: { pool_day: 'Pool Day', beach_day: 'Beach Day', sleepover: 'Sleepover', summer_camp: 'Day Camp', er_gobag: 'ER Go-Bag' },
    fr: { pool_day: 'Piscine', beach_day: 'Plage', sleepover: 'Pyjama', summer_camp: 'Centre', er_gobag: 'Urgences' },
    es: { pool_day: 'Piscina', beach_day: 'Playa', sleepover: 'Noche fuera', summer_camp: 'Campamento', er_gobag: 'Urgencias' }
  };

  // Merge translations into global I18N right on load
  if (typeof I18N !== 'undefined') {
    Object.keys(FAMILY_I18N_ADDONS).forEach(lang => {
      if (I18N[lang]) {
        Object.assign(I18N[lang], FAMILY_I18N_ADDONS[lang]);
        if (I18N[lang].layerLabels && EVERYDAY_LAYER_LABELS[lang]) {
          Object.assign(I18N[lang].layerLabels, EVERYDAY_LAYER_LABELS[lang]);
        }
      }
    });
  }

  // =========================================================================
  // FEATURE #1: AUTO-SCALE QUANTITIES BY NIGHTS + LAUNDRY + KID BUFFER
  // =========================================================================
  let scaleModalState = {
    nights: 4,
    fromDates: false,
    laundryMidway: false,
    kidBuffer: true,
    skipPacked: true,
    traveler: 'all',
    overrides: {},   // itemId -> manual target qty
    unchecked: {}    // itemId -> true if user unchecked
  };

  function detectTripNights() {
    if (activeTrip && activeTrip.start_date && activeTrip.end_date) {
      const s = new Date(activeTrip.start_date + 'T00:00:00');
      const e = new Date(activeTrip.end_date + 'T00:00:00');
      const diff = Math.round((e - s) / 86400000);
      if (diff >= 1 && diff <= 60) return { nights: diff, fromDates: true };
    }
    return { nights: 4, fromDates: false };
  }

  function classifyScalableRule(item) {
    // 0. Specific photographed garments from My Closet / Outfits are unique physical pieces — always stay x1
    if (item && item.wardrobe_item_id) return null;

    const key = (item.preset_key || '').toLowerCase();
    const raw = `${item.text || ''} ${getLocalizedItemText(item) || ''}`.toLowerCase();

    // 1. Diapers (consumable, ~5/day) — never misclassify wipes, zip bags, rash cream, changing pads, or burp cloths
    if (['demo_kids_wipes', 'bt_wipes_pad', 'bt_rash_cream', 'bt_clothes', 'pool_swim_diapers'].includes(key)) {
      // Allow bt_clothes to fall through to spare clothes check below, but never diapers
      if (key !== 'bt_clothes') return null;
    } else if (
      ['bt_diapers', 'slp_diapers'].includes(key) ||
      (/diaper|חיתול|подгузн|памперс|couche|pañal/.test(raw) &&
        !/swim|wipes|zip bag|cream|rash|pad|tetra|שחיי|מגבונ|שקיו|משחת|טטרה|плаван|салфетк|крем|пакет|bain|lingettes|crème|agua|toallit|crema/.test(raw))
    ) {
      return { rule: 'diapers', labelKey: 'scaleRuleDiapers' };
    }
    // 2. Underwear & socks (daily)
    if (['core_underwear', 'classic_16', 'core_socks', 'classic_41', 'ski_socks'].includes(key) ||
        /\b(underwear|socks?|boxers?|briefs?|panties)\b|תחתונ|גרב|нижнее бель|носк|sous-vêtement|chaussett|ropa interior|calcetin/.test(raw)) {
      return { rule: 'daily', labelKey: 'scaleRuleDaily' };
    }
    // 3. Sleepwear / pajamas
    if (['core_sleepwear', 'slp_pajamas'].includes(key) ||
        /pajama|pyjama|sleepwear|פיג|בגדי שינה|пижам|pijama/.test(raw)) {
      return { rule: 'sleep', labelKey: 'scaleRuleSleep' };
    }
    // 4. Spare kids outfits
    if (['demo_kids_spare', 'camp_spare', 'pool_dry_clothes'].includes(key) ||
        /spare.*(clothes|outfit|shirt)|להחלפה|сменн|rechange|muda/.test(raw)) {
      return { rule: 'spare', labelKey: 'scaleRuleSpare' };
    }
    // 5. Swimwear
    if (['gen_swimwear', 'classic_17', 'beach_swimwear', 'ski_swimwear', 'pool_swimsuits'].includes(key) ||
        /swimwear|swimsuit|בגד[י ]*ים|купальн|плавк|maillot|bañador|traje de baño/.test(raw)) {
      return { rule: 'swim', labelKey: 'scaleRuleSwim' };
    }
    // 6. Shirts / tops / thermals
    if (['gen_tshirts', 'classic_2', 'classic_3', 'classic_14', 'classic_15', 'beach_tshirts', 'biz_shirts', 'hike_quickdry', 'ski_thermal_base', 'classic_42', 'city_layers'].includes(key) ||
        /\b(t-?shirts?|shirts?|tops?|tees?|polo|thermal)\b|חולצ|גופי|תרמי|טרמי|футболк|рубаш|майк|термобель|chemise|camiseta|camisa/.test(raw)) {
      return { rule: 'tops', labelKey: 'scaleRuleTops' };
    }
    // 7. Pants / jeans / shorts — exclude waterproof/ski/snow/rain outerwear pants (worn all trip, stay x1)
    if (key === 'ski_pants') return null;
    if ((['gen_pants', 'gen_shorts', 'classic_7', 'classic_10', 'classic_12', 'beach_shorts', 'city_jeans'].includes(key) ||
        /\b(pants|jeans|shorts|trousers)\b|מכנס|ג׳ינס|ג'ינס|брюк|джинс|шорт|pantalon|vaquero/.test(raw)) &&
        !/\b(ski|snow|waterproof|rain)\b|סקי|שלג|גשם|лыж|дожд|imperméable|neige|nieve|impermeable/.test(raw)) {
      return { rule: 'bottoms', labelKey: 'scaleRuleBottoms' };
    }
    return null;
  }

  function computeSuggestedQty(rule, nights, laundryMidway, kidBuffer) {
    const eff = laundryMidway ? Math.max(1, Math.ceil(nights / 2) + 1) : nights;
    let q = 1;
    switch (rule) {
      case 'daily':
        q = eff + (kidBuffer ? 2 : 0);
        break;
      case 'tops':
        q = eff + (kidBuffer ? 2 : 0);
        break;
      case 'bottoms':
        q = Math.max(1, Math.ceil(eff / 2)) + (kidBuffer ? 1 : 0);
        break;
      case 'sleep':
        q = Math.max(1, Math.ceil(eff / 3)) + (kidBuffer ? 1 : 0);
        break;
      case 'diapers':
        q = nights * 5 + (kidBuffer ? 4 : 2);
        break;
      case 'spare':
        q = Math.max(1, Math.ceil(eff / 2)) + (kidBuffer ? 1 : 0);
        break;
      case 'swim':
        q = nights >= 3 ? 2 : 1;
        break;
      default:
        q = 1;
    }
    return Math.max(1, Math.min(99, q));
  }

  window.openScaleNightsModal = function () {
    if (!activeTrip) return;
    const det = detectTripNights();
    scaleModalState.nights = det.nights;
    scaleModalState.fromDates = det.fromDates;
    scaleModalState.traveler = (activeTravelerFilter && activeTravelerFilter !== 'all') ? activeTravelerFilter : 'all';
    scaleModalState.overrides = {};
    scaleModalState.unchecked = {};

    const travWrap = document.getElementById('scale-traveler-wrap');
    const travSel = document.getElementById('scale-traveler-select');
    const travelers = getTripTravelers();
    if (travWrap && travSel) {
      if (travelers.length > 0) {
        travWrap.classList.remove('hidden');
        travSel.innerHTML =
          `<option value="all">${escapeHtml(t('scaleAllTripOpt'))}</option>` +
          `<option value="__shared__">${escapeHtml(t('travelerShared'))}</option>` +
          travelers.map(m => `<option value="${escapeHtml(m.name)}">${escapeHtml(m.name)}</option>`).join('');
        travSel.value = scaleModalState.traveler;
      } else {
        travWrap.classList.add('hidden');
        scaleModalState.traveler = 'all';
      }
    }

    const lCb = document.getElementById('scale-laundry-cb');
    const kCb = document.getElementById('scale-kidbuf-cb');
    const spCb = document.getElementById('scale-skip-packed-cb');
    if (lCb) lCb.checked = scaleModalState.laundryMidway;
    if (kCb) kCb.checked = scaleModalState.kidBuffer;
    if (spCb) spCb.checked = scaleModalState.skipPacked;

    renderScaleNightsPreview();
    const m = document.getElementById('scale-nights-modal');
    if (m) { m.classList.remove('hidden'); m.classList.add('flex'); }
  };

  window.closeScaleNightsModal = function () {
    const m = document.getElementById('scale-nights-modal');
    if (m) { m.classList.add('hidden'); m.classList.remove('flex'); }
  };

  window.setScaleNights = function (n) {
    scaleModalState.nights = Math.max(1, Math.min(60, parseInt(n, 10) || 1));
    scaleModalState.overrides = {};
    renderScaleNightsPreview();
  };

  window.stepScaleNights = function (delta) {
    setScaleNights(scaleModalState.nights + delta);
  };

  window.onScaleOptionChanged = function () {
    scaleModalState.laundryMidway = !!document.getElementById('scale-laundry-cb')?.checked;
    scaleModalState.kidBuffer = !!document.getElementById('scale-kidbuf-cb')?.checked;
    scaleModalState.skipPacked = !!document.getElementById('scale-skip-packed-cb')?.checked;
    const tSel = document.getElementById('scale-traveler-select');
    if (tSel && !document.getElementById('scale-traveler-wrap')?.classList.contains('hidden')) {
      scaleModalState.traveler = tSel.value || 'all';
    }
    scaleModalState.overrides = {};
    renderScaleNightsPreview();
  };

  window.toggleScaleRowInclude = function (itemId, checked) {
    if (checked) delete scaleModalState.unchecked[itemId];
    else scaleModalState.unchecked[itemId] = true;
    updateScaleApplyBtnCount();
  };

  window.setScaleRowOverride = function (itemId, val) {
    const q = Math.max(1, Math.min(99, parseInt(val, 10) || 1));
    scaleModalState.overrides[itemId] = q;
    delete scaleModalState.unchecked[itemId];
    updateScaleApplyBtnCount();
  };

  function getScaleCandidates() {
    const outbound = getOutboundItems();
    const out = [];
    outbound.forEach(it => {
      if (it.status === 'skipped') return;
      if (scaleModalState.skipPacked && it.status === 'packed') return;
      if (scaleModalState.traveler === '__shared__' && it.traveler) return;
      if (scaleModalState.traveler !== 'all' && scaleModalState.traveler !== '__shared__' && it.traveler !== scaleModalState.traveler) return;
      const cls = classifyScalableRule(it);
      if (!cls) return;
      const suggested = computeSuggestedQty(cls.rule, scaleModalState.nights, scaleModalState.laundryMidway, scaleModalState.kidBuffer);
      const target = scaleModalState.overrides[it.id] !== undefined ? scaleModalState.overrides[it.id] : suggested;
      out.push({ item: it, rule: cls.rule, ruleLabel: t(cls.labelKey), currentQty: Math.max(1, it.qty_required || 1), targetQty: target });
    });
    return out;
  }

  function getScopedWardrobeItems() {
    return getOutboundItems().filter(it => {
      if (!it.wardrobe_item_id || it.status === 'skipped') return false;
      if (scaleModalState.traveler === '__shared__' && it.traveler) return false;
      if (scaleModalState.traveler !== 'all' && scaleModalState.traveler !== '__shared__' && it.traveler !== scaleModalState.traveler) return false;
      return true;
    });
  }

  function updateScaleApplyBtnCount() {
    const cands = getScaleCandidates();
    const selected = cands.filter(c => !scaleModalState.unchecked[c.item.id]);
    const btn = document.getElementById('scale-apply-btn');
    if (btn) {
      btn.textContent = t('scaleApplyBtn', selected.length);
      btn.disabled = selected.length === 0;
    }
  }

  function renderScaleNightsPreview() {
    const numEl = document.getElementById('scale-nights-val');
    if (numEl) numEl.textContent = String(scaleModalState.nights);
    const hintEl = document.getElementById('scale-dates-hint');
    if (hintEl) {
      if (scaleModalState.fromDates) {
        hintEl.textContent = t('scaleFromDatesHint', scaleModalState.nights);
        hintEl.classList.remove('hidden');
      } else {
        hintEl.classList.add('hidden');
      }
    }
    document.querySelectorAll('.scale-quick-chip').forEach(btn => {
      const val = parseInt(btn.dataset.nights || '0', 10);
      btn.className = val === scaleModalState.nights
        ? 'scale-quick-chip px-2.5 py-1 rounded-full text-[11px] font-bold border mc-pill-active transition-colors'
        : 'scale-quick-chip px-2.5 py-1 rounded-full text-[11px] font-semibold border border-[var(--border-hairline)] bg-[var(--bg-canvas)] text-[var(--text-muted)] hover:text-[var(--text-primary)] transition-colors';
    });

    const cands = getScaleCandidates();
    const wardrobeItems = getScopedWardrobeItems();
    const headEl = document.getElementById('scale-preview-heading');
    if (headEl) headEl.textContent = t('scalePreviewHeading', cands.length);
    const listEl = document.getElementById('scale-preview-list');
    if (listEl) {
      const closetNoteHtml = wardrobeItems.length > 0
        ? `<div class="flex items-center gap-2 px-3 py-2 rounded-xl bg-[#EEF6F1] dark:bg-[#22C55E]/10 border border-[#9ECDB2]/70 dark:border-[#22C55E]/25 text-[11px] font-medium text-[#1B432F] dark:text-[#86EFAC]">
             <i class="fa-solid fa-shirt text-[10px] text-[#2F5D46] dark:text-[#4ADE80] shrink-0"></i>
             <span>${escapeHtml(t('scaleWardrobeKeptNote', wardrobeItems.length))}</span>
           </div>`
        : '';

      if (!cands.length) {
        listEl.innerHTML = closetNoteHtml + `<div class="text-xs text-[var(--text-muted)] text-center py-5 px-3">${escapeHtml(t('scaleEmptyHint'))}</div>`;
      } else {
        listEl.innerHTML = closetNoteHtml + cands.map(c => {
          const checked = !scaleModalState.unchecked[c.item.id];
          const changed = c.targetQty !== c.currentQty;
          const travDot = c.item.traveler
            ? `<span class="inline-flex items-center gap-1 text-[10px] text-[var(--text-muted)]"><span class="w-1.5 h-1.5 rounded-full" style="background-color:${getTravelerColor(c.item.traveler)}"></span>${escapeHtml(c.item.traveler)}</span>`
            : '';
          let outfitHintHtml = '';
          if (['tops', 'bottoms', 'swim'].includes(c.rule) && wardrobeItems.length > 0) {
            const relevantCount = c.item.traveler
              ? wardrobeItems.filter(w => w.traveler === c.item.traveler).length
              : wardrobeItems.length;
            if (relevantCount > 0) {
              outfitHintHtml = `<span class="inline-flex items-center gap-1 px-1.5 py-0.2 rounded-full bg-purple-500/10 text-purple-700 dark:text-purple-300 border border-purple-500/20 text-[9.5px] font-semibold"><i class="fa-solid fa-shirt text-[8px]"></i>${escapeHtml(t('scaleInOutfitsHint', relevantCount))}</span>`;
            }
          }
          return `
            <div class="flex items-center justify-between gap-2 px-3 py-2 rounded-xl bg-[var(--bg-canvas)] border border-[var(--border-hairline)]">
              <label class="flex items-center gap-2.5 min-w-0 flex-1 cursor-pointer">
                <input type="checkbox" ${checked ? 'checked' : ''} onchange="toggleScaleRowInclude('${c.item.id}', this.checked)" class="w-4 h-4 rounded accent-[#2F5D46] shrink-0" />
                <div class="min-w-0 flex-1">
                  <div dir="auto" class="text-xs sm:text-sm font-medium text-[var(--text-primary)] truncate">${escapeHtml(getLocalizedItemText(c.item))}</div>
                  <div class="flex flex-wrap items-center gap-2 text-[10px] text-[var(--text-muted)]">
                    <span>${escapeHtml(c.ruleLabel)}</span>
                    ${travDot}
                    ${outfitHintHtml}
                  </div>
                </div>
              </label>
              <div class="flex items-center gap-1.5 shrink-0" dir="ltr">
                <span class="font-mono text-[11px] text-[var(--text-faint)] tabular-nums">×${c.currentQty}</span>
                <i class="fa-solid fa-arrow-right text-[9px] text-[var(--text-faint)]"></i>
                <input type="number" min="1" max="99" value="${c.targetQty}" onchange="setScaleRowOverride('${c.item.id}', this.value)" class="w-14 px-1.5 py-1 rounded-lg bg-[var(--bg-surface)] border ${changed ? 'border-[#2F5D46]/50 dark:border-[#22C55E]/50 text-[#1B432F] dark:text-[#86EFAC]' : 'border-[var(--border-hairline)] text-[var(--text-primary)]'} font-mono text-xs font-bold text-center tabular-nums focus:outline-none" />
              </div>
            </div>
          `;
        }).join('');
      }
    }
    updateScaleApplyBtnCount();
  }

  window.applyScaleNights = async function () {
    if (!activeTrip) return;
    const cands = getScaleCandidates().filter(c => !scaleModalState.unchecked[c.item.id]);
    if (!cands.length) return;
    const btn = document.getElementById('scale-apply-btn');
    if (btn) btn.disabled = true;
    try {
      const updatedTrip = await apiRequest(`/api/trips/${activeTrip.id}/scale-quantities`, {
        method: 'POST',
        body: {
          items: cands.map(c => ({ item_id: c.item.id, qty_required: c.targetQty }))
        }
      });
      activeTrip = updatedTrip;
      items = updatedTrip.items || [];
      laundryBatches = updatedTrip.laundry_batches || [];
      shoppingItems = updatedTrip.shopping_items || [];
      closeScaleNightsModal();
      renderChecklist();
      renderToBuySection();
      showToast(t('scaleToastApplied', cands.length, scaleModalState.nights));
    } catch (err) {
      showToast(t('toastSaveError', err.message));
    } finally {
      if (btn) btn.disabled = false;
    }
  };

  // =========================================================================
  // FEATURE #2: LEAVE HOME CHECK (TWIN TO HOTEL ROOM CHECK)
  // =========================================================================
  let currentSweepMode = 'hotel'; // 'home' | 'hotel'
  const LH_CUSTOM_KEY = 'donepacking_leave_home_custom_tasks_v1';
  const LH_CUSTOM_LEGACY_KEY = 'setandzip_leave_home_custom_tasks_v1';

  function getLeaveHomeStorageKey() {
    return `donepacking_leave_home_checked_${activeTrip ? activeTrip.id : 'default'}`;
  }

  function loadLeaveHomeChecked() {
    try {
      const k = getLeaveHomeStorageKey();
      const raw = localStorage.getItem(k) || localStorage.getItem(k.replace(/^donepacking_/, 'setandzip_'));
      return new Set(raw ? JSON.parse(raw) : []);
    } catch (_) { return new Set(); }
  }

  function saveLeaveHomeChecked(set) {
    try { localStorage.setItem(getLeaveHomeStorageKey(), JSON.stringify(Array.from(set))); } catch (_) {}
  }

  function loadCustomLeaveHomeTasks() {
    try {
      const raw = localStorage.getItem(LH_CUSTOM_KEY) || localStorage.getItem(LH_CUSTOM_LEGACY_KEY);
      const arr = raw ? JSON.parse(raw) : [];
      return Array.isArray(arr) ? arr.filter(x => x && x.id && x.text) : [];
    } catch (_) { return []; }
  }

  function saveCustomLeaveHomeTasks(arr) {
    try { localStorage.setItem(LH_CUSTOM_KEY, JSON.stringify(arr)); } catch (_) {}
  }

  function getAllLeaveHomeZones() {
    const langPack = (I18N[currentLang] && I18N[currentLang].leaveHomeZones) || I18N.en.leaveHomeZones;
    const order = [
      { id: 'kitchen', icon: 'fa-kitchen-set' },
      { id: 'power', icon: 'fa-plug-circle-bolt' },
      { id: 'security', icon: 'fa-shield-halved' },
      { id: 'homecare', icon: 'fa-seedling' },
      { id: 'door', icon: 'fa-key' }
    ];
    const zones = order.map(z => ({
      id: z.id,
      icon: z.icon,
      name: langPack[z.id].name,
      tasks: langPack[z.id].tasks.map(tk => ({ ...tk, custom: false }))
    }));
    const custom = loadCustomLeaveHomeTasks();
    if (custom.length > 0) {
      zones.push({
        id: 'custom',
        icon: 'fa-house-user',
        name: t('leaveHomeCustomZone'),
        tasks: custom.map(tk => ({ ...tk, custom: true }))
      });
    }
    return zones;
  }

  window.updateLeaveHomeRailBadge = function () {
    const badge = document.getElementById('rail-leave-home-badge');
    if (!badge || !activeTrip) return;
    const zones = getAllLeaveHomeZones();
    const total = zones.reduce((acc, z) => acc + z.tasks.length, 0);
    const checked = loadLeaveHomeChecked();
    let done = 0;
    zones.forEach(z => z.tasks.forEach(tk => { if (checked.has(tk.id)) done++; }));
    if (done === 0) {
      badge.classList.add('hidden');
    } else if (done >= total && total > 0) {
      badge.className = 'font-mono text-[10px] font-bold px-1.5 py-0.5 rounded-full bg-[var(--accent-done-bg)] text-[var(--status-packed-text)] border border-[var(--accent-done-border)]';
      badge.textContent = '✓ 100%';
    } else {
      badge.className = 'font-mono text-[10px] font-semibold px-1.5 py-0.5 rounded-full bg-[var(--bg-surface-elevated)] text-[var(--text-muted)]';
      badge.textContent = `${done}/${total}`;
    }
  };

  window.switchSweepModalMode = function (mode) {
    currentSweepMode = mode === 'home' ? 'home' : 'hotel';
    const isHome = currentSweepMode === 'home';

    const tabHome = document.getElementById('sweep-mode-tab-home');
    const tabHotel = document.getElementById('sweep-mode-tab-hotel');
    const activeCls = 'px-3 py-1.5 rounded-lg text-xs font-bold bg-white text-[#1F3A2E] shadow-xs inline-flex items-center gap-1.5 transition-all';
    const inactiveCls = 'px-3 py-1.5 rounded-lg text-xs font-semibold text-white/80 hover:text-white hover:bg-white/10 inline-flex items-center gap-1.5 transition-all';
    if (tabHome) tabHome.className = isHome ? activeCls : inactiveCls;
    if (tabHotel) tabHotel.className = !isHome ? activeCls : inactiveCls;

    const iconEl = document.getElementById('sweep-modal-header-icon');
    const titleEl = document.getElementById('sweep-modal-title-text');
    const subEl = document.getElementById('sweep-modal-subtitle-text');
    if (iconEl) iconEl.className = isHome ? 'fa-solid fa-house-lock' : 'fa-solid fa-door-open';
    if (titleEl) titleEl.textContent = isHome ? t('leaveHomeModalTitle') : t('sweepModalTitle');
    if (subEl) subEl.textContent = isHome ? t('leaveHomeModalSubtitle') : t('sweepModalSubtitle');

    const hotelToolbar = document.getElementById('sweep-hotel-toolbar');
    const hotelBody = document.getElementById('sweep-hotel-body');
    const hotelFooter = document.getElementById('sweep-hotel-footer');
    const homeBody = document.getElementById('sweep-home-body');
    const homeFooter = document.getElementById('sweep-home-footer');
    const clockDesktop = document.getElementById('sweep-clock-btn-desktop');
    const clockMobile = document.getElementById('sweep-clock-btn-mobile');
    const metaRow = document.getElementById('sweep-clock-meta-row');
    const ignoredBadge = document.getElementById('sweep-ignored-badge');

    if (hotelToolbar) hotelToolbar.classList.toggle('hidden', isHome);
    if (hotelBody) hotelBody.classList.toggle('hidden', isHome);
    if (hotelFooter) hotelFooter.classList.toggle('hidden', isHome);
    if (homeBody) homeBody.classList.toggle('hidden', !isHome);
    if (homeFooter) homeFooter.classList.toggle('hidden', !isHome);
    if (clockDesktop) clockDesktop.classList.toggle('hidden', isHome);
    if (clockMobile) clockMobile.classList.toggle('hidden', isHome);
    if (metaRow) metaRow.classList.toggle('hidden', isHome);
    if (ignoredBadge) ignoredBadge.classList.toggle('hidden', isHome);

    if (isHome) {
      renderLeaveHomeCheck();
    } else {
      renderCheckoutSweep();
      renderSweepClockUI();
    }
  };

  window.openLeaveHomeCheckModal = function () {
    if (!activeTrip) return;
    const badge = document.getElementById('sweep-trip-badge');
    if (badge) badge.textContent = activeTrip.title || '';
    const modal = document.getElementById('checkout-sweep-modal');
    if (modal) { modal.classList.remove('hidden'); modal.classList.add('flex'); }
    switchSweepModalMode('home');
  };

  window.toggleLeaveHomeTask = function (taskId) {
    const checked = loadLeaveHomeChecked();
    const nextOn = !checked.has(taskId);
    if (nextOn) checked.add(taskId);
    else checked.delete(taskId);
    saveLeaveHomeChecked(checked);
    if (typeof playStatusSound === 'function') playStatusSound(nextOn ? 'packed' : 'pending');
    renderLeaveHomeCheck();
    updateLeaveHomeRailBadge();
    if (nextOn && typeof window.dpTrackEvent === 'function') {
      const allTasks = getLeaveHomeAllTasks();
      const doneNow = allTasks.filter(tk => checked.has(tk.id)).length;
      if (allTasks.length > 0 && doneNow === allTasks.length) {
        window.dpTrackEvent('checkout_sweep_completed', { mode: 'home' });
      }
    }
  };

  window.handleAddCustomLeaveHomeTask = function (e) {
    e.preventDefault();
    const inp = document.getElementById('leave-home-custom-input');
    const txt = (inp ? inp.value : '').trim();
    if (!txt) return;
    const list = loadCustomLeaveHomeTasks();
    list.push({ id: 'lhc_' + Date.now().toString(36), text: txt });
    saveCustomLeaveHomeTasks(list);
    if (inp) inp.value = '';
    renderLeaveHomeCheck();
    updateLeaveHomeRailBadge();
    showToast(t('leaveHomeToastAdded'));
  };

  window.deleteCustomLeaveHomeTask = function (taskId) {
    const list = loadCustomLeaveHomeTasks().filter(x => x.id !== taskId);
    saveCustomLeaveHomeTasks(list);
    const checked = loadLeaveHomeChecked();
    checked.delete(taskId);
    saveLeaveHomeChecked(checked);
    renderLeaveHomeCheck();
    updateLeaveHomeRailBadge();
  };

  window.resetLeaveHomeCheck = function () {
    saveLeaveHomeChecked(new Set());
    renderLeaveHomeCheck();
    updateLeaveHomeRailBadge();
    showToast(t('leaveHomeToastReset'));
  };

  window.renderLeaveHomeCheck = function () {
    const zones = getAllLeaveHomeZones();
    const checked = loadLeaveHomeChecked();
    let total = 0;
    let done = 0;
    zones.forEach(z => z.tasks.forEach(tk => {
      total++;
      if (checked.has(tk.id)) done++;
    }));
    const pct = total > 0 ? Math.round((done / total) * 100) : 0;

    const pctEl = document.getElementById('sweep-progress-pct');
    const lblEl = document.getElementById('sweep-progress-label');
    const fillEl = document.getElementById('sweep-progress-fill');
    if (pctEl) pctEl.textContent = `${pct}%`;
    if (lblEl) lblEl.textContent = t('leaveHomeProgressLabel', done, total);
    if (fillEl) fillEl.style.width = `${pct}%`;

    const doneBanner = document.getElementById('leave-home-complete-banner');
    if (doneBanner) doneBanner.classList.toggle('hidden', !(total > 0 && done === total));

    const container = document.getElementById('leave-home-zones-container');
    if (!container) return;
    container.innerHTML = zones.map(z => {
      const zDone = z.tasks.filter(tk => checked.has(tk.id)).length;
      const isZDone = z.tasks.length > 0 && zDone === z.tasks.length;
      return `
        <section class="mc-card ${isZDone ? 'mc-card--done' : ''} overflow-hidden transition-colors">
          <div class="px-4 py-2.5 ${isZDone ? 'mc-card-header--done' : 'bg-[var(--bg-surface-elevated)]'} border-b border-[var(--border-hairline)] flex items-center justify-between gap-2">
            <div class="flex items-center gap-2 min-w-0">
              ${isZDone
                ? `<span class="w-5 h-5 rounded-full bg-[#2F5D46] dark:bg-[#22C55E] text-white dark:text-[#0E1014] inline-flex items-center justify-center shrink-0"><i class="fa-solid fa-check text-[10px]"></i></span>`
                : `<i class="fa-solid ${z.icon} text-xs text-[#B8522E] dark:text-[#22C55E] shrink-0"></i>`
              }
              <h4 class="nordic-serif text-sm font-semibold ${isZDone ? 'text-[#1B432F] dark:text-[#DCFCE7]' : 'text-[var(--text-primary)]'} truncate">${escapeHtml(z.name)}</h4>
            </div>
            <span class="font-mono text-[11px] font-bold px-2 py-0.5 rounded-full tabular-nums ${isZDone ? 'bg-[#DCECE2] dark:bg-[#22C55E]/20 text-[#1B432F] dark:text-[#86EFAC] border border-[#9ECDB2] dark:border-[#22C55E]/40' : 'bg-black/[0.05] dark:bg-white/[0.06] text-[var(--text-muted)]'}">${zDone}/${z.tasks.length}</span>
          </div>
          <div class="divide-y divide-[var(--border-hairline)]">
            ${z.tasks.map(tk => {
              const isChecked = checked.has(tk.id);
              return `
                <div class="px-4 py-2.5 flex items-center justify-between gap-2.5 hover:bg-[var(--bg-surface-hover)] transition-colors">
                  <button type="button" onclick="toggleLeaveHomeTask('${tk.id}')" class="flex items-center gap-3 flex-1 min-w-0 text-start">
                    <span class="check-pop w-5 h-5 rounded-[6px] border flex items-center justify-center shrink-0 ${isChecked ? 'bg-[var(--accent-done)] border-[var(--accent-done)] text-white dark:text-[#0E1014] rounded-full' : 'border-[var(--border-strong)] dark:border-white/30 bg-transparent'}">
                      ${isChecked ? '<i class="fa-solid fa-check text-[10px]"></i>' : ''}
                    </span>
                    <span dir="auto" class="text-sm font-medium ${isChecked ? 'line-through text-[var(--text-muted)]' : 'text-[var(--text-primary)]'}">${escapeHtml(tk.text)}</span>
                  </button>
                  ${tk.custom ? `<button type="button" onclick="deleteCustomLeaveHomeTask('${tk.id}')" class="w-7 h-7 rounded-lg text-[var(--text-faint)] hover:text-rose-500 hover:bg-rose-500/10 flex items-center justify-center shrink-0"><i class="fa-solid fa-xmark text-xs"></i></button>` : ''}
                </div>
              `;
            }).join('')}
          </div>
        </section>
      `;
    }).join('');
  };

  // Keep rail badge synced whenever checklist renders or language switches
  if (typeof renderChecklist === 'function') {
    const _origRenderChecklist = renderChecklist;
    window.renderChecklist = function () {
      _origRenderChecklist();
      updateLeaveHomeRailBadge();
    };
  }
  if (typeof openCheckoutSweepModal === 'function') {
    const _origOpenSweep = openCheckoutSweepModal;
    window.openCheckoutSweepModal = function (initialZone = 'all', focusBatchId = null) {
      const packedItems = getSweepItems();
      if (packedItems.length === 0 && laundryBatches.length === 0) {
        // Open directly in Hotel Checkout mode with a friendly 1-sentence explainer + zone preview
        activeSweepZoneFilter = initialZone || 'all';
        sweepWasComplete = false;
        if (typeof toggleSweepAddPanel === 'function') toggleSweepAddPanel(false);
        if (typeof toggleSweepCustomZonePanel === 'function') toggleSweepCustomZonePanel(false);
        if (typeof toggleSweepLaundryPanel === 'function') toggleSweepLaundryPanel(false);
        if (typeof populateSweepAddControls === 'function') populateSweepAddControls();
        const modal = document.getElementById('checkout-sweep-modal');
        if (modal) { modal.classList.remove('hidden'); modal.classList.add('flex'); }
        switchSweepModalMode('hotel');
        return;
      }
      _origOpenSweep(initialZone, focusBatchId);
      switchSweepModalMode('hotel');
    };
  }
  if (typeof applyLanguageToDOM === 'function') {
    const _origApplyLang = applyLanguageToDOM;
    window.applyLanguageToDOM = function () {
      _origApplyLang();
      const modal = document.getElementById('checkout-sweep-modal');
      if (modal && !modal.classList.contains('hidden') && currentSweepMode === 'home') {
        switchSweepModalMode('home');
      }
    };
  }

  /* ==========================================================================
     4. ISR / EU DEFAULT DATE INPUTS (dd/mm/yyyy + Native Calendar Popup)
     Overrides browser OS-locale mm/dd/yyyy masks on <input type="date"> and
     <input type="datetime-local"> while preserving ISO .value API compatibility.
     ========================================================================== */
  const _inputValDesc = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value');

  function isoToEuDate(iso) {
    if (!iso || typeof iso !== 'string') return '';
    const m = iso.trim().match(/^(\d{4})-(\d{2})-(\d{2})/);
    return m ? `${m[3]}/${m[2]}/${m[1]}` : '';
  }

  function euDateToIso(str) {
    if (!str || typeof str !== 'string') return null;
    const s = str.trim();
    if (!s) return '';
    let dd, mm, yyyy;
    const eu = s.match(/^(\d{1,2})[\/.\-](\d{1,2})[\/.\-](\d{4})$/);
    const iso = s.match(/^(\d{4})-(\d{2})-(\d{2})$/);
    if (eu) {
      dd = parseInt(eu[1], 10);
      mm = parseInt(eu[2], 10);
      yyyy = parseInt(eu[3], 10);
    } else if (iso) {
      yyyy = parseInt(iso[1], 10);
      mm = parseInt(iso[2], 10);
      dd = parseInt(iso[3], 10);
    } else {
      return null;
    }
    if (yyyy < 1900 || yyyy > 2100 || mm < 1 || mm > 12 || dd < 1 || dd > 31) return null;
    const dt = new Date(yyyy, mm - 1, dd);
    if (dt.getFullYear() !== yyyy || dt.getMonth() !== mm - 1 || dt.getDate() !== dd) return null;
    return `${String(yyyy).padStart(4, '0')}-${String(mm).padStart(2, '0')}-${String(dd).padStart(2, '0')}`;
  }

  function formatTypingEuDate(raw, isDeleting) {
    const digits = raw.replace(/\D/g, '').slice(0, 8);
    if (digits.length <= 2) {
      return (!isDeleting && digits.length === 2) ? `${digits}/` : digits;
    }
    if (digits.length <= 4) {
      const base = `${digits.slice(0, 2)}/${digits.slice(2)}`;
      return (!isDeleting && digits.length === 4) ? `${base}/` : base;
    }
    return `${digits.slice(0, 2)}/${digits.slice(2, 4)}/${digits.slice(4)}`;
  }

  function formatTyping24hTime(raw, isDeleting) {
    const digits = raw.replace(/\D/g, '').slice(0, 4);
    if (digits.length <= 2) {
      return (!isDeleting && digits.length === 2) ? `${digits}:` : digits;
    }
    return `${digits.slice(0, 2)}:${digits.slice(2)}`;
  }

  function parse24hTime(str) {
    if (!str || typeof str !== 'string') return null;
    const s = str.trim();
    if (!s) return '';
    const m = s.match(/^(\d{1,2}):(\d{2})$/);
    if (!m) return null;
    const hh = parseInt(m[1], 10);
    const mi = parseInt(m[2], 10);
    if (hh < 0 || hh > 23 || mi < 0 || mi > 59) return null;
    return `${String(hh).padStart(2, '0')}:${String(mi).padStart(2, '0')}`;
  }

  function openNativeDatePicker(pickerEl) {
    if (!pickerEl) return;
    if (typeof pickerEl.showPicker === 'function') {
      try { pickerEl.showPicker(); return; } catch (_) {}
    }
    pickerEl.focus();
    pickerEl.click();
  }

  function enhanceSingleDateInput(nativeInput) {
    if (!nativeInput || nativeInput.dataset.euDateEnhanced === '1') return;
    nativeInput.dataset.euDateEnhanced = '1';

    const origClasses = nativeInput.className;
    const wrapper = document.createElement('div');
    wrapper.className = 'relative flex items-center w-full';
    wrapper.dir = 'ltr';

    const textInput = document.createElement('input');
    textInput.type = 'text';
    textInput.dir = 'ltr';
    textInput.inputMode = 'numeric';
    textInput.autocomplete = 'off';
    textInput.maxLength = 10;
    textInput.placeholder = 'dd/mm/yyyy';
    textInput.className = `${origClasses} tabular-nums`;
    textInput.style.paddingRight = '2.25rem';
    textInput.setAttribute('aria-label', nativeInput.getAttribute('aria-label') || 'dd/mm/yyyy');

    const pickerBtn = document.createElement('div');
    pickerBtn.className = 'absolute right-1 top-1/2 -translate-y-1/2 w-7 h-7 rounded-lg flex items-center justify-center text-[var(--text-muted)] hover:text-[var(--text-primary)] hover:bg-[var(--bg-surface-hover)] transition-colors cursor-pointer';
    pickerBtn.title = 'dd/mm/yyyy';
    pickerBtn.innerHTML = '<i class="fa-regular fa-calendar text-xs pointer-events-none"></i>';

    // Insert wrapper before nativeInput and move nativeInput cleanly into pickerBtn
    nativeInput.parentNode.insertBefore(wrapper, nativeInput);
    wrapper.appendChild(textInput);
    wrapper.appendChild(pickerBtn);

    nativeInput.className = '';
    nativeInput.tabIndex = -1;
    nativeInput.setAttribute('aria-hidden', 'true');
    nativeInput.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;opacity:0;cursor:pointer;margin:0;padding:0;border:0;';
    pickerBtn.appendChild(nativeInput);

    const setRaw = (v) => _inputValDesc.set.call(nativeInput, v || '');
    const getRaw = () => _inputValDesc.get.call(nativeInput) || '';

    const syncDisplayFromNative = () => {
      textInput.value = isoToEuDate(getRaw());
      textInput.classList.remove('border-rose-400', 'dark:border-rose-500');
    };

    Object.defineProperty(nativeInput, 'value', {
      configurable: true,
      get() { return getRaw(); },
      set(v) {
        setRaw(v);
        syncDisplayFromNative();
      }
    });

    // Clicking the calendar icon opens native picker immediately on desktop & mobile
    nativeInput.addEventListener('click', (e) => {
      if (typeof nativeInput.showPicker === 'function') {
        try { e.preventDefault(); nativeInput.showPicker(); } catch (_) {}
      }
    });
    nativeInput.addEventListener('change', () => {
      syncDisplayFromNative();
    });
    nativeInput.addEventListener('input', () => {
      syncDisplayFromNative();
    });

    // Forward label clicks to the visible dd/mm/yyyy text input
    const label = nativeInput.id ? document.querySelector(`label[for="${nativeInput.id}"]`) : null;
    if (label) {
      label.addEventListener('click', (e) => {
        e.preventDefault();
        textInput.focus();
      });
    }

    textInput.addEventListener('input', (e) => {
      const isDel = e.inputType && e.inputType.startsWith('delete');
      const cur = textInput.value;
      const formatted = formatTypingEuDate(cur, isDel);
      if (formatted !== cur) textInput.value = formatted;

      const parsed = euDateToIso(textInput.value);
      if (parsed === '') {
        setRaw('');
        textInput.classList.remove('border-rose-400', 'dark:border-rose-500');
        nativeInput.dispatchEvent(new Event('input', { bubbles: true }));
        nativeInput.dispatchEvent(new Event('change', { bubbles: true }));
      } else if (parsed) {
        setRaw(parsed);
        textInput.classList.remove('border-rose-400', 'dark:border-rose-500');
        nativeInput.dispatchEvent(new Event('input', { bubbles: true }));
        nativeInput.dispatchEvent(new Event('change', { bubbles: true }));
      }
    });

    textInput.addEventListener('blur', () => {
      const val = textInput.value.trim();
      if (!val) {
        setRaw('');
        textInput.classList.remove('border-rose-400', 'dark:border-rose-500');
        return;
      }
      const parsed = euDateToIso(val);
      if (parsed) {
        setRaw(parsed);
        textInput.value = isoToEuDate(parsed);
        textInput.classList.remove('border-rose-400', 'dark:border-rose-500');
        nativeInput.dispatchEvent(new Event('change', { bubbles: true }));
      } else {
        // Invalid or incomplete date: restore previous valid value cleanly
        textInput.value = isoToEuDate(getRaw());
        textInput.classList.add('border-rose-400', 'dark:border-rose-500');
        setTimeout(() => textInput.classList.remove('border-rose-400', 'dark:border-rose-500'), 1400);
      }
    });

    // Initialize display with any pre-filled value
    syncDisplayFromNative();
  }

  function enhanceDateTimeInput(nativeDtInput) {
    if (!nativeDtInput || nativeDtInput.dataset.euDateEnhanced === '1') return;
    nativeDtInput.dataset.euDateEnhanced = '1';

    const origClasses = nativeDtInput.className;
    const row = document.createElement('div');
    row.className = 'flex items-center gap-1.5 w-full';
    row.dir = 'ltr';

    const dateWrap = document.createElement('div');
    dateWrap.className = 'relative flex items-center flex-1 min-w-0';

    const dateText = document.createElement('input');
    dateText.type = 'text';
    dateText.dir = 'ltr';
    dateText.inputMode = 'numeric';
    dateText.autocomplete = 'off';
    dateText.maxLength = 10;
    dateText.placeholder = 'dd/mm/yyyy';
    dateText.className = `${origClasses} tabular-nums`;
    dateText.style.paddingRight = '1.95rem';

    const pickerBtn = document.createElement('div');
    pickerBtn.className = 'absolute right-1 top-1/2 -translate-y-1/2 w-6 h-6 rounded-md flex items-center justify-center text-[var(--text-muted)] hover:text-[var(--text-primary)] hover:bg-[var(--bg-surface-hover)] transition-colors cursor-pointer';
    pickerBtn.title = 'dd/mm/yyyy';
    pickerBtn.innerHTML = '<i class="fa-regular fa-calendar text-[11px] pointer-events-none"></i>';

    const auxPicker = document.createElement('input');
    auxPicker.type = 'date';
    auxPicker.tabIndex = -1;
    auxPicker.setAttribute('aria-hidden', 'true');
    auxPicker.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;opacity:0;cursor:pointer;margin:0;padding:0;border:0;';
    pickerBtn.appendChild(auxPicker);

    dateWrap.appendChild(dateText);
    dateWrap.appendChild(pickerBtn);

    const timeText = document.createElement('input');
    timeText.type = 'text';
    timeText.dir = 'ltr';
    timeText.inputMode = 'numeric';
    timeText.autocomplete = 'off';
    timeText.maxLength = 5;
    timeText.placeholder = '18:00';
    timeText.className = `${origClasses.replace(/\bw-full\b/g, '')} w-[66px] shrink-0 text-center tabular-nums`;
    timeText.setAttribute('aria-label', 'HH:MM (24h)');

    nativeDtInput.parentNode.insertBefore(row, nativeDtInput);
    row.appendChild(dateWrap);
    row.appendChild(timeText);
    nativeDtInput.className = 'hidden';
    nativeDtInput.tabIndex = -1;
    nativeDtInput.setAttribute('aria-hidden', 'true');
    row.appendChild(nativeDtInput);

    const setRaw = (v) => _inputValDesc.set.call(nativeDtInput, v || '');
    const getRaw = () => _inputValDesc.get.call(nativeDtInput) || '';

    const syncPartsFromNative = () => {
      const raw = getRaw();
      const m = raw.match(/^(\d{4}-\d{2}-\d{2})T(\d{2}:\d{2})/);
      if (m) {
        auxPicker.value = m[1];
        dateText.value = isoToEuDate(m[1]);
        timeText.value = m[2];
      } else {
        auxPicker.value = '';
        dateText.value = '';
        timeText.value = '';
      }
    };

    const syncNativeFromParts = () => {
      const iso = euDateToIso(dateText.value);
      if (!iso) {
        setRaw('');
        return;
      }
      const tm = parse24hTime(timeText.value) || '18:00';
      if (!timeText.value.trim()) timeText.value = tm;
      auxPicker.value = iso;
      setRaw(`${iso}T${tm}`);
    };

    Object.defineProperty(nativeDtInput, 'value', {
      configurable: true,
      get() { return getRaw(); },
      set(v) {
        setRaw(v);
        syncPartsFromNative();
      }
    });

    const label = nativeDtInput.id ? document.querySelector(`label[for="${nativeDtInput.id}"]`) : null;
    if (label) {
      label.addEventListener('click', (e) => {
        e.preventDefault();
        dateText.focus();
      });
    }

    auxPicker.addEventListener('click', (e) => {
      if (typeof auxPicker.showPicker === 'function') {
        try { e.preventDefault(); auxPicker.showPicker(); } catch (_) {}
      }
    });
    auxPicker.addEventListener('change', () => {
      dateText.value = isoToEuDate(auxPicker.value);
      syncNativeFromParts();
    });

    dateText.addEventListener('input', (e) => {
      const isDel = e.inputType && e.inputType.startsWith('delete');
      const formatted = formatTypingEuDate(dateText.value, isDel);
      if (formatted !== dateText.value) dateText.value = formatted;
      if (dateText.value.trim() === '') {
        auxPicker.value = '';
        setRaw('');
      } else if (euDateToIso(dateText.value)) {
        syncNativeFromParts();
      }
    });
    dateText.addEventListener('blur', () => {
      const val = dateText.value.trim();
      if (!val) {
        auxPicker.value = '';
        timeText.value = '';
        setRaw('');
        return;
      }
      const iso = euDateToIso(val);
      if (iso) {
        dateText.value = isoToEuDate(iso);
        syncNativeFromParts();
      } else {
        syncPartsFromNative();
      }
    });

    timeText.addEventListener('input', (e) => {
      const isDel = e.inputType && e.inputType.startsWith('delete');
      const formatted = formatTyping24hTime(timeText.value, isDel);
      if (formatted !== timeText.value) timeText.value = formatted;
      if (parse24hTime(timeText.value)) syncNativeFromParts();
    });
    timeText.addEventListener('blur', () => {
      const val = timeText.value.trim();
      if (!val) {
        if (euDateToIso(dateText.value)) {
          timeText.value = '18:00';
          syncNativeFromParts();
        }
        return;
      }
      const parsed = parse24hTime(val);
      if (parsed) {
        timeText.value = parsed;
        syncNativeFromParts();
      } else {
        const cur = getRaw().match(/T(\d{2}:\d{2})/);
        timeText.value = cur ? cur[1] : (euDateToIso(dateText.value) ? '18:00' : '');
      }
    });

    syncPartsFromNative();
  }

  function initEuDateInputs() {
    ['trip-start-input', 'trip-end-input', 'co-pop-date'].forEach(id => {
      const el = document.getElementById(id);
      if (el) enhanceSingleDateInput(el);
    });
    const dtEl = document.getElementById('laundry-expected-at');
    if (dtEl) enhanceDateTimeInput(dtEl);
  }

  window.formatEuDate = function (d) {
    try {
      return new Intl.DateTimeFormat('en-GB', { day: '2-digit', month: '2-digit', year: 'numeric' }).format(d || new Date());
    } catch (_) {
      const x = d || new Date();
      return `${String(x.getDate()).padStart(2, '0')}/${String(x.getMonth() + 1).padStart(2, '0')}/${x.getFullYear()}`;
    }
  };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initEuDateInputs);
  } else {
    initEuDateInputs();
  }

  /* ==========================================================================
     5. OPTION B PRESET PICKER: 3-TAB GROUP SWITCHER + WRAPPED PILLS (DESKTOP)
        + COMPACT GROUPED SELECT (MOBILE <640px) + GLOBAL SEARCH + SMART DEFAULTS
     ========================================================================== */
  const PICKER_UI_I18N = {
    he: {
      tabTrips: 'טיולים',
      tabEveryday: 'יום-יום',
      tabMasters: 'הרשימות שלי',
      emptyMasters: 'עדיין לא שמרתם רשימת מאסטר אישית. ניתן ליצור אחת בטאב ״הרשימות שלי״ לשימוש חוזר בכל טיול.',
      searchingAll: 'מחפש בכל הרשימות...',
      allAlreadyAdded: '✓ כל הפריטים ברשימה זו כבר בטיול',
      mobileLabel: 'בחרו רשימה:',
      shortNames: {
        core: 'פריטי חובה', kids: 'ילדים ומשפחה', general_vacation: 'חופשה כללית',
        ski: 'סקי ושלג', beach: 'חוף ובריכה', city_break: 'חופשה עירונית',
        business: 'עסקים', hiking: 'טיולים וטרק', road_trip: 'טיול רכב',
        camping: 'קמפינג', winter_city: 'עיר בחורף', cruise: 'קרוז / שייט',
        sports_gym: 'ספורט וכושר', baby_toddler: 'תינוק (0–3)', pool_day: 'בריכה',
        beach_day: 'יום בים', picnic_bbq: 'פיקניק / מנגל', sleepover: 'לינה בחוץ',
        summer_camp: 'קייטנה', er_gobag: 'תיק מיון', pet_travel: 'עם כלב'
      }
    },
    en: {
      tabTrips: 'Trips',
      tabEveryday: 'Everyday',
      tabMasters: 'My Lists',
      emptyMasters: 'No saved Master Lists yet. Create one in the "My Lists" tab to reuse your favorite items on any trip.',
      searchingAll: 'Searching all lists...',
      allAlreadyAdded: '✓ All items already on trip',
      mobileLabel: 'Choose list:',
      shortNames: {
        core: 'Core Essentials', kids: 'Kids & Family', general_vacation: 'All-Around',
        ski: 'Ski & Snow', beach: 'Beach & Resort', city_break: 'City Break',
        business: 'Business', hiking: 'Hiking & Trek', road_trip: 'Road Trip',
        camping: 'Camping', winter_city: 'Winter City', cruise: 'Cruise',
        sports_gym: 'Sports & Gym', baby_toddler: 'Baby (0–3)', pool_day: 'Pool Day',
        beach_day: 'Beach Day', picnic_bbq: 'Picnic / BBQ', sleepover: 'Sleepover',
        summer_camp: 'Summer Camp', er_gobag: 'ER Go-Bag', pet_travel: 'Pet Travel'
      }
    },
    ru: {
      tabTrips: 'Поездки',
      tabEveryday: 'На каждый день',
      tabMasters: 'Мои списки',
      emptyMasters: 'Пока нет сохранённых списков. Создайте шаблон во вкладке «Мои списки», чтобы добавлять вещи в 1 клик.',
      searchingAll: 'Поиск по всем спискам...',
      allAlreadyAdded: '✓ Все вещи уже в поездке',
      mobileLabel: 'Выберите список:',
      shortNames: {
        core: 'Базовые', kids: 'Дети и семья', general_vacation: 'Отпуск',
        ski: 'Лыжи и снег', beach: 'Пляж и море', city_break: 'Сити-брейк',
        business: 'Командировка', hiking: 'Поход', road_trip: 'Автотрип',
        camping: 'Кемпинг', winter_city: 'Зимний город', cruise: 'Круиз',
        sports_gym: 'Спорт и зал', baby_toddler: 'Малыш (0–3)', pool_day: 'Бассейн',
        beach_day: 'На пляж', picnic_bbq: 'Пикник / BBQ', sleepover: 'Ночёвка',
        summer_camp: 'Лагерь', er_gobag: 'В больницу', pet_travel: 'С питомцем'
      }
    },
    fr: {
      tabTrips: 'Voyages',
      tabEveryday: 'Quotidien',
      tabMasters: 'Mes listes',
      emptyMasters: 'Aucune liste modèle enregistrée. Créez-en une dans « Mes listes » pour réutiliser vos favoris.',
      searchingAll: 'Recherche dans toutes les listes...',
      allAlreadyAdded: '✓ Tous les articles sont déjà ajoutés',
      mobileLabel: 'Choisir une liste :',
      shortNames: {
        core: 'Essentiels', kids: 'Enfants & famille', general_vacation: 'Vacances',
        ski: 'Ski & neige', beach: 'Plage & resort', city_break: 'City-break',
        business: 'Voyage pro', hiking: 'Randonnée', road_trip: 'Road trip',
        camping: 'Camping', winter_city: 'Ville hiver', cruise: 'Croisière',
        sports_gym: 'Sport & gym', baby_toddler: 'Bébé (0–3)', pool_day: 'Piscine',
        beach_day: 'Journée plage', picnic_bbq: 'Pique-nique', sleepover: 'Soirée pyjama',
        summer_camp: 'Colonie', er_gobag: 'Sac urgences', pet_travel: 'Avec animal'
      }
    },
    es: {
      tabTrips: 'Viajes',
      tabEveryday: 'Día a día',
      tabMasters: 'Mis listas',
      emptyMasters: 'Aún no tienes listas maestras. Crea una en «Mis listas» para reutilizar tus favoritos en cada viaje.',
      searchingAll: 'Buscando en todas las listas...',
      allAlreadyAdded: '✓ Todos los artículos ya están en el viaje',
      mobileLabel: 'Elegir lista:',
      shortNames: {
        core: 'Básicos', kids: 'Niños y familia', general_vacation: 'Vacaciones',
        ski: 'Esquí y nieve', beach: 'Playa y resort', city_break: 'Escapada',
        business: 'Negocios', hiking: 'Senderismo', road_trip: 'En coche',
        camping: 'Camping', winter_city: 'Invierno', cruise: 'Crucero',
        sports_gym: 'Deporte y gym', baby_toddler: 'Bebé (0–3)', pool_day: 'Piscina',
        beach_day: 'Día de playa', picnic_bbq: 'Picnic / BBQ', sleepover: 'Noche fuera',
        summer_camp: 'Campamento', er_gobag: 'Urgencias', pet_travel: 'Con mascota'
      }
    }
  };

  let activePresetPickerGroup = 'trip'; // 'trip' | 'everyday' | 'masters'

  function getPickerUiPack() {
    const lang = (typeof currentLang !== 'undefined' && PICKER_UI_I18N[currentLang]) ? currentLang : 'en';
    return PICKER_UI_I18N[lang];
  }

  function getShortPresetName(src) {
    if (!src) return '';
    if (String(src.id || '').startsWith('master:')) return src.name;
    const pack = getPickerUiPack();
    return (pack.shortNames && pack.shortNames[src.id]) || src.name;
  }

  function getPickerGroupForSource(srcId) {
    if (!srcId) return 'trip';
    if (srcId.startsWith('master:')) return 'masters';
    const grp = (presetLibraryGroups || []).find(g => g.id === srcId);
    return (grp && grp.group === 'everyday') ? 'everyday' : 'trip';
  }

  function countRemainingForSource(srcId) {
    if (srcId.startsWith('master:')) {
      const mlId = srcId.slice(7);
      const ml = (masterLists || []).find(m => m.id === mlId);
      const loaded = (activeMasterList && activeMasterList.id === mlId)
        ? activeMasterList.items
        : (ml && ml._cachedItems);
      if (!Array.isArray(loaded)) return null; // unknown until loaded
      return loaded.filter(it => !isAlreadyInCurrentTrip(it.preset_key, getLocalizedItemText(it))).length;
    }
    const itemsList = getPresetPickerSourceItems(srcId);
    return itemsList.filter(it => !isAlreadyInCurrentTrip(it.preset_key, it.text)).length;
  }

  function getGroupedPickerPills() {
    const trips = [];
    const everyday = [];
    const masters = [];
    (presetLibraryGroups || []).forEach(g => {
      const entry = {
        id: g.id,
        icon: g.icon,
        name: getShortPresetName(g),
        remaining: countRemainingForSource(g.id),
      };
      if (g.group === 'everyday') everyday.push(entry);
      else trips.push(entry);
    });
    (masterLists || []).forEach(ml => {
      const id = `master:${ml.id}`;
      masters.push({
        id,
        icon: 'fa-folder-open',
        name: getLocalizedMasterTitle(ml),
        remaining: countRemainingForSource(id),
      });
    });
    return { trips, everyday, masters };
  }

  function pickFirstWithRemaining(list) {
    if (!list || !list.length) return null;
    const withRem = list.find(p => p.remaining === null || p.remaining > 0);
    return (withRem || list[0]).id;
  }

  window.selectPresetPickerGroup = function (groupKey) {
    activePresetPickerGroup = groupKey;
    const { trips, everyday, masters } = getGroupedPickerPills();
    const list = groupKey === 'everyday' ? everyday : groupKey === 'masters' ? masters : trips;
    // Clear search when user deliberately switches group tab so they see that group's items
    const searchEl = document.getElementById('preset-picker-search');
    if (searchEl && searchEl.value.trim()) searchEl.value = '';
    if (!list.some(p => p.id === activePresetPickerSource)) {
      activePresetPickerSource = pickFirstWithRemaining(list) || (groupKey === 'masters' ? 'master:__empty__' : 'core');
    }
    renderPresetPickerSources();
    renderPresetPickerList();
  };

  window.selectPresetPickerSource = function (srcId) {
    activePresetPickerSource = srcId;
    activePresetPickerGroup = getPickerGroupForSource(srcId);
    const searchEl = document.getElementById('preset-picker-search');
    if (searchEl && searchEl.value.trim()) searchEl.value = '';
    renderPresetPickerSources();
    renderPresetPickerList();
  };

  window.openPresetPickerPane = async function () {
    await ensurePresetLibraryLoaded();
    let candidate = guessSmartPresetSource();
    if (activeCategoryChip && activeCategoryChip !== 'all') {
      const catName = (getCategoryMeta(activeCategoryChip).name || '').toLowerCase();
      if (/sport|gym|fitness|ספורט|כושר|спорт|фитнес|deporte/.test(catName)) candidate = 'sports_gym';
      else if (/food|drink|snack|אוכל|שתיי|еда|напит|comida|nourriture/.test(catName)) candidate = 'picnic_bbq';
    }

    // Smart default: if candidate list is already 100% added to the trip, jump to first list with items left
    const { trips, everyday, masters } = getGroupedPickerPills();
    const candRem = countRemainingForSource(candidate);
    if (candRem === 0) {
      const allOrdered = [...trips, ...everyday, ...masters];
      const nextBest = allOrdered.find(p => p.remaining === null || p.remaining > 0);
      if (nextBest) candidate = nextBest.id;
    }

    activePresetPickerSource = candidate;
    activePresetPickerGroup = getPickerGroupForSource(candidate);

    const wrap = document.getElementById('preset-picker-override-cat-wrap');
    const lbl = document.getElementById('preset-picker-override-cat-label');
    const cb = document.getElementById('preset-picker-override-cat');
    if (wrap && lbl && cb) {
      if (activeCategoryChip && activeCategoryChip !== 'all') {
        lbl.textContent = t('presetPickerAddIntoCat', getCategoryMeta(activeCategoryChip).name);
        cb.checked = true;
        wrap.classList.remove('hidden');
        wrap.classList.add('inline-flex');
      } else {
        cb.checked = false;
        wrap.classList.add('hidden');
        wrap.classList.remove('inline-flex');
      }
    }
    renderPresetPickerSources();
    renderPresetPickerList();
  };

  window.renderPresetPickerSources = function () {
    const el = document.getElementById('preset-picker-sources');
    if (!el) return;
    const ui = getPickerUiPack();
    const { trips, everyday, masters } = getGroupedPickerPills();
    const q = (document.getElementById('preset-picker-search')?.value || '').trim();

    const activeList = activePresetPickerGroup === 'everyday'
      ? everyday
      : activePresetPickerGroup === 'masters'
        ? masters
        : trips;

    const mkTab = (key, icon, label, count) => {
      const isAct = activePresetPickerGroup === key && !q;
      return `
        <button type="button" onclick="selectPresetPickerGroup('${key}')" class="px-2.5 py-1 rounded-md text-[11px] font-semibold transition-colors inline-flex items-center gap-1.5 whitespace-nowrap ${isAct ? 'bg-[var(--bg-surface-hover)] text-[var(--text-primary)] shadow-[inset_0_0_0_1px_var(--border-hairline)]' : 'text-[var(--text-muted)] hover:text-[var(--text-primary)]'}">
          <i class="fa-solid ${icon} text-[10px] ${isAct ? 'text-[#B8522E] dark:text-[#22C55E]' : 'opacity-70'}"></i>
          <span>${escapeHtml(label)}</span>
          <span class="font-mono text-[10px] opacity-70 tabular-nums">(${count})</span>
        </button>
      `;
    };

    const mkPill = (sp) => {
      const act = !q && activePresetPickerSource === sp.id;
      const isFullyAdded = sp.remaining === 0;
      const countBadge = sp.remaining === null
        ? ''
        : isFullyAdded
          ? `<i class="fa-solid fa-check text-[9px] ${act ? 'opacity-90' : 'text-[#2F5D46] dark:text-[#4ADE80]'}"></i>`
          : `<span class="font-mono text-[10px] ${act ? 'opacity-85' : 'text-[var(--text-faint)]'} tabular-nums">${sp.remaining}</span>`;
      const toneCls = act
        ? 'mc-pill-active'
        : isFullyAdded
          ? 'bg-[var(--bg-surface)] text-[var(--text-muted)] border-[var(--border-hairline)] opacity-60 hover:opacity-100 hover:border-[var(--border-strong)]'
          : 'bg-[var(--bg-surface)] text-[var(--text-muted)] border-[var(--border-hairline)] hover:text-[var(--text-primary)] hover:border-[var(--border-strong)]';
      return `<button type="button" onclick="selectPresetPickerSource('${escapeHtml(sp.id).replace(/'/g, "\\'")}')" class="px-2.5 py-1 rounded-full text-[11px] font-semibold border whitespace-nowrap transition-all inline-flex items-center gap-1.5 ${toneCls}"><i class="fa-solid ${escapeHtml(sp.icon || 'fa-list')} text-[10px]"></i><span dir="auto">${escapeHtml(sp.name)}</span>${countBadge}</button>`;
    };

    const mkOpt = (sp) => {
      const suffix = sp.remaining === null ? '' : (sp.remaining === 0 ? ' ✓' : ` (${sp.remaining})`);
      const sel = activePresetPickerSource === sp.id ? ' selected' : '';
      return `<option value="${escapeHtml(sp.id)}"${sel}>${escapeHtml(sp.name)}${suffix}</option>`;
    };

    const desktopHtml = `
      <div class="hidden sm:block space-y-2">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div class="inline-flex items-center bg-[var(--bg-surface)] p-0.5 rounded-lg border border-[var(--border-hairline)] gap-0.5">
            ${mkTab('trip', 'fa-plane-departure', ui.tabTrips, trips.length)}
            ${mkTab('everyday', 'fa-sun', ui.tabEveryday, everyday.length)}
            ${mkTab('masters', 'fa-folder-open', ui.tabMasters, masters.length)}
          </div>
          ${q ? `<span class="text-[11px] font-medium text-[#B8522E] dark:text-[#4ADE80] inline-flex items-center gap-1"><i class="fa-solid fa-magnifying-glass text-[9px]"></i><span>${escapeHtml(ui.searchingAll)}</span></span>` : ''}
        </div>
        ${!q ? `<div class="flex flex-wrap items-center gap-1.5">${activeList.map(mkPill).join('')}</div>` : ''}
      </div>
    `;

    const mobileHtml = `
      <div class="sm:hidden">
        <label for="preset-picker-mobile-select" class="sr-only">${escapeHtml(ui.mobileLabel)}</label>
        <select id="preset-picker-mobile-select" onchange="selectPresetPickerSource(this.value)" class="w-full px-3 py-2 rounded-lg bg-[var(--bg-surface)] border border-[var(--border-hairline)] text-xs font-semibold text-[var(--text-primary)] focus:outline-none focus:border-[var(--border-strong)] [&>option]:bg-white [&>option]:text-[#1F2421] dark:[&>option]:bg-[#15181F] dark:[&>option]:text-[#F8FAFC]">
          <optgroup label="${escapeHtml(ui.tabTrips)} (${trips.length})">${trips.map(mkOpt).join('')}</optgroup>
          <optgroup label="${escapeHtml(ui.tabEveryday)} (${everyday.length})">${everyday.map(mkOpt).join('')}</optgroup>
          ${masters.length ? `<optgroup label="${escapeHtml(ui.tabMasters)} (${masters.length})">${masters.map(mkOpt).join('')}</optgroup>` : ''}
        </select>
      </div>
    `;

    el.innerHTML = mobileHtml + desktopHtml;
  };

  window.getPresetPickerCurrentPool = function () {
    const q = (document.getElementById('preset-picker-search')?.value || '').trim().toLowerCase();
    if (q) {
      // Global search across ALL 3 tabs (Trips + Everyday + My Lists) with source badge
      const pool = [];
      const seen = new Set();
      (presetLibraryGroups || []).forEach(g => {
        const srcName = getShortPresetName(g);
        getPresetPickerSourceItems(g.id).forEach(it => {
          if (!seen.has(it.uid) && it.search_blob.includes(q)) {
            seen.add(it.uid);
            pool.push({ ...it, sourceName: srcName });
          }
        });
      });
      (masterLists || []).forEach(ml => {
        const srcId = `master:${ml.id}`;
        const srcName = getLocalizedMasterTitle(ml);
        getPresetPickerSourceItems(srcId).forEach(it => {
          const dedupKey = it.preset_key ? `pk:${it.preset_key}` : it.uid;
          if (!seen.has(dedupKey) && !seen.has(it.uid) && it.search_blob.includes(q)) {
            seen.add(it.uid);
            pool.push({ ...it, sourceName: srcName });
          }
        });
      });
      return pool;
    }
    if (activePresetPickerGroup === 'masters' && (!masterLists || masterLists.length === 0)) {
      return [];
    }
    return getPresetPickerSourceItems(activePresetPickerSource);
  };

  window.togglePresetPickerItem = function (uid) {
    if (presetPickerSelectedMap.has(uid)) {
      presetPickerSelectedMap.delete(uid);
    } else {
      let found = getPresetPickerCurrentPool().find(x => x.uid === uid)
        || getPresetPickerSourceItems(activePresetPickerSource).find(x => x.uid === uid);
      if (!found) {
        for (const g of (presetLibraryGroups || [])) {
          found = getPresetPickerSourceItems(g.id).find(x => x.uid === uid);
          if (found) break;
        }
      }
      if (!found) {
        for (const ml of (masterLists || [])) {
          found = getPresetPickerSourceItems(`master:${ml.id}`).find(x => x.uid === uid);
          if (found) break;
        }
      }
      if (found) presetPickerSelectedMap.set(uid, found);
    }
    renderPresetPickerList();
  };

  window.renderPresetPickerList = function () {
    renderPresetPickerSources();
    const listEl = document.getElementById('preset-picker-list');
    if (!listEl) return;
    const ui = getPickerUiPack();
    const q = (document.getElementById('preset-picker-search')?.value || '').trim();
    const pool = getPresetPickerCurrentPool();

    if (!q && activePresetPickerGroup === 'masters' && (!masterLists || masterLists.length === 0)) {
      listEl.innerHTML = `<div class="sm:col-span-2 text-xs text-[var(--text-muted)] text-center py-5 px-4">${escapeHtml(ui.emptyMasters)}</div>`;
      updatePresetPickerFooter();
      return;
    }

    if (!pool.length) {
      listEl.innerHTML = `<div class="sm:col-span-2 text-xs text-[var(--text-muted)] text-center py-5">${escapeHtml(t('presetPickerNoMatch'))}</div>`;
    } else {
      listEl.innerHTML = pool.map(it => {
        const exists = isAlreadyInCurrentTrip(it.preset_key, it.text);
        const selected = !exists && presetPickerSelectedMap.has(it.uid);
        const catName = getCategoryMeta(it.category).name;
        const srcBadge = (q && it.sourceName)
          ? `<span class="inline-flex items-center px-1.5 py-0.2 rounded bg-[var(--bg-surface-elevated)] border border-[var(--border-hairline)] text-[9.5px] font-semibold text-[var(--text-muted)] shrink-0">${escapeHtml(it.sourceName)}</span>`
          : '';
        return `
          <button type="button" ${exists ? 'disabled' : ''} onclick="togglePresetPickerItem('${escapeHtml(it.uid).replace(/'/g, "\\'")}')" class="text-start px-2.5 py-2 rounded-lg border transition-colors flex items-start gap-2.5 ${exists ? 'opacity-50 bg-[var(--bg-surface)] border-[var(--border-hairline)] cursor-not-allowed' : selected ? 'bg-[var(--accent-done-bg)] border-[var(--accent-done-border)]' : 'bg-[var(--bg-surface)] border-[var(--border-hairline)] hover:border-[var(--border-strong)]'}">
            <span class="mt-0.5 w-4 h-4 rounded flex items-center justify-center shrink-0 border ${exists ? 'bg-[var(--bg-surface-elevated)] border-[var(--border-hairline)] text-[var(--text-faint)]' : selected ? 'bg-[var(--accent-done)] border-[var(--accent-done)] text-white dark:text-[#0E1014]' : 'border-[#A8A298] dark:border-white/35'}">
              ${(exists || selected) ? '<i class="fa-solid fa-check text-[9px]"></i>' : ''}
            </span>
            <span class="min-w-0 flex-1">
              <span class="flex items-start justify-between gap-1.5">
                <span dir="auto" class="block text-xs font-semibold text-[var(--text-primary)] leading-snug break-words">${escapeHtml(it.text)}</span>
                ${srcBadge}
              </span>
              <span class="block text-[10px] text-[var(--text-muted)] mt-0.5">${exists ? escapeHtml(t('presetPickerAlreadyInTrip')) : escapeHtml(catName)}${(!exists && it.note) ? ` · <span dir="auto">${escapeHtml(it.note)}</span>` : ''}</span>
            </span>
          </button>
        `;
      }).join('');
    }
    updatePresetPickerFooter();
  };

  window.updatePresetPickerFooter = function () {
    const ui = getPickerUiPack();
    const sumEl = document.getElementById('preset-picker-selected-summary');
    const btnEl = document.getElementById('preset-picker-add-btn');
    const selAllEl = document.getElementById('preset-picker-select-all-btn');
    const count = presetPickerSelectedMap.size;
    const pool = getPresetPickerCurrentPool();
    const addableTotal = pool.filter(it => !isAlreadyInCurrentTrip(it.preset_key, it.text)).length;
    const remainingSelectable = pool.filter(
      it => !isAlreadyInCurrentTrip(it.preset_key, it.text) && !presetPickerSelectedMap.has(it.uid)
    ).length;

    if (sumEl) {
      if (count === 0 && pool.length > 0 && addableTotal === 0) {
        sumEl.textContent = ui.allAlreadyAdded;
        sumEl.className = 'text-xs font-medium text-[#2F5D46] dark:text-[#4ADE80]';
      } else {
        sumEl.textContent = t('presetPickerSelectedCount', count);
        sumEl.className = 'text-xs text-[var(--text-muted)]';
      }
    }
    if (btnEl) {
      btnEl.textContent = t('presetPickerAddBtn', count);
      btnEl.disabled = count === 0;
    }
    if (selAllEl) {
      if (remainingSelectable === 0) {
        selAllEl.classList.add('hidden');
      } else {
        selAllEl.classList.remove('hidden');
        selAllEl.textContent = t('presetPickerSelectAllBtn', remainingSelectable);
        selAllEl.disabled = false;
      }
    }
  };

  /* ==========================================================================
     6. STAGE 2 UX: LIVE AUTO-SYNC, OFFLINE STATUS BANNER, & ACCOUNT CONTROLS
        (Export My Data JSON, Sign Out All Devices, Delete Account Modal)
     ========================================================================== */
  const STAGE2_I18N = {
    he: {
      offlineBanner: 'אין חיבור לאינטרנט — צפייה בלבד, השינויים יסתנכרנו כשהחיבור יחזור',
      onlineRestored: 'החיבור חזר — הרשימה עודכנה ✓',
      exportData: 'ייצוא הנתונים שלי (JSON)',
      exportStarted: 'קובץ הנתונים הורד ✓',
      exportFailed: 'שגיאה בייצוא הנתונים',
      logoutAll: 'התנתקות מכל המכשירים',
      logoutAllConfirm: 'לנתק את החשבון שלך מכל המכשירים והדפדפנים הפעילים?',
      logoutAllDone: 'נותקת מכל המכשירים ✓',
      deleteAccount: 'מחיקת חשבון',
      deleteTitle: 'מחיקת חשבון לצמיתות',
      deleteWarn: 'פעולה זו תמחק לצמיתות את כל הטיולים, רשימות המאסטר, הקניות והקישורים המשותפים שלך. לא ניתן לשחזר את המידע.',
      deletePwdLabel: 'הזינו את הסיסמה הנוכחית לאישור',
      deletePwdPlaceholder: 'סיסמה נוכחית',
      deleteConfirmBtn: 'מחק חשבון לצמיתות',
      cancelBtn: 'ביטול',
      deleteDone: 'החשבון נמחק לצמיתות',
      pwdRequired: 'יש להזין את הסיסמה הנוכחית',
    },
    en: {
      offlineBanner: 'You are offline — viewing cached data; changes will sync when back online',
      onlineRestored: 'Back online — list refreshed ✓',
      exportData: 'Export my data (JSON)',
      exportStarted: 'Your data export downloaded ✓',
      exportFailed: 'Could not export data',
      logoutAll: 'Sign out all devices',
      logoutAllConfirm: 'Sign out your account on every active phone and browser?',
      logoutAllDone: 'Signed out of all devices ✓',
      deleteAccount: 'Delete account',
      deleteTitle: 'Permanently delete account',
      deleteWarn: 'This permanently deletes all your trips, master lists, shopping lists, and shared links. This action cannot be undone.',
      deletePwdLabel: 'Enter your current password to confirm',
      deletePwdPlaceholder: 'Current password',
      deleteConfirmBtn: 'Delete account permanently',
      cancelBtn: 'Cancel',
      deleteDone: 'Your account has been deleted',
      pwdRequired: 'Please enter your current password',
    },
    ru: {
      offlineBanner: 'Вы офлайн — показана сохранённая копия; данные обновятся при появлении сети',
      onlineRestored: 'Связь восстановлена — список обновлён ✓',
      exportData: 'Экспорт моих данных (JSON)',
      exportStarted: 'Файл с данными скачан ✓',
      exportFailed: 'Не удалось экспортировать данные',
      logoutAll: 'Выйти со всех устройств',
      logoutAllConfirm: 'Завершить сеансы на всех активных телефонах и браузерах?',
      logoutAllDone: 'Выполнен выход со всех устройств ✓',
      deleteAccount: 'Удалить аккаунт',
      deleteTitle: 'Удалить аккаунт навсегда',
      deleteWarn: 'Будут безвозвратно удалены все поездки, шаблоны, списки покупок и общие ссылки. Отменить это действие нельзя.',
      deletePwdLabel: 'Введите текущий пароль для подтверждения',
      deletePwdPlaceholder: 'Текущий пароль',
      deleteConfirmBtn: 'Удалить аккаунт навсегда',
      cancelBtn: 'Отмена',
      deleteDone: 'Аккаунт удалён',
      pwdRequired: 'Введите текущий пароль',
    },
    fr: {
      offlineBanner: 'Mode hors ligne — les changements seront synchronisés dès le retour du réseau',
      onlineRestored: 'Connexion rétablie — liste actualisée ✓',
      exportData: 'Exporter mes données (JSON)',
      exportStarted: 'Export téléchargé ✓',
      exportFailed: 'Impossible d’exporter vos données',
      logoutAll: 'Déconnecter tous les appareils',
      logoutAllConfirm: 'Déconnecter votre compte sur tous les téléphones et navigateurs actifs ?',
      logoutAllDone: 'Déconnecté de tous les appareils ✓',
      deleteAccount: 'Supprimer le compte',
      deleteTitle: 'Supprimer définitivement le compte',
      deleteWarn: 'Cette action supprime définitivement tous vos voyages, modèles, listes d’achats et liens partagés. Elle est irréversible.',
      deletePwdLabel: 'Saisissez votre mot de passe actuel pour confirmer',
      deletePwdPlaceholder: 'Mot de passe actuel',
      deleteConfirmBtn: 'Supprimer définitivement',
      cancelBtn: 'Annuler',
      deleteDone: 'Votre compte a été supprimé',
      pwdRequired: 'Veuillez saisir votre mot de passe actuel',
    },
    es: {
      offlineBanner: 'Sin conexión — viendo datos guardados; se sincronizará al reconectar',
      onlineRestored: 'De nuevo en línea — lista actualizada ✓',
      exportData: 'Exportar mis datos (JSON)',
      exportStarted: 'Archivo exportado ✓',
      exportFailed: 'No se pudieron exportar los datos',
      logoutAll: 'Cerrar sesión en todos los dispositivos',
      logoutAllConfirm: '¿Cerrar tu sesión en todos los teléfonos y navegadores activos?',
      logoutAllDone: 'Sesión cerrada en todos los dispositivos ✓',
      deleteAccount: 'Eliminar cuenta',
      deleteTitle: 'Eliminar cuenta permanentemente',
      deleteWarn: 'Esto eliminará permanentemente todos tus viajes, listas maestras, compras y enlaces compartidos. No se puede deshacer.',
      deletePwdLabel: 'Introduce tu contraseña actual para confirmar',
      deletePwdPlaceholder: 'Contraseña actual',
      deleteConfirmBtn: 'Eliminar cuenta permanentemente',
      cancelBtn: 'Cancelar',
      deleteDone: 'Tu cuenta ha sido eliminada',
      pwdRequired: 'Introduce tu contraseña actual',
    },
  };

  function s2t(key) {
    const lang = (typeof currentLang !== 'undefined' && STAGE2_I18N[currentLang]) ? currentLang : 'en';
    return STAGE2_I18N[lang][key] || STAGE2_I18N.en[key] || key;
  }

  /* --- 6A. Online / Offline Status Banner --- */
  function ensureOfflineBannerEl() {
    let banner = document.getElementById('donepacking-offline-banner');
    if (banner) return banner;
    banner = document.createElement('div');
    banner.id = 'donepacking-offline-banner';
    banner.className = 'hidden sticky top-0 z-[60] w-full bg-amber-500/15 backdrop-blur-md border-b border-amber-500/35 text-[#92400E] dark:text-[#FCD34D] text-xs font-semibold px-4 py-2 text-center';
    banner.innerHTML = `<span class="inline-flex items-center gap-2"><i class="fa-solid fa-wifi text-[11px] opacity-80"></i><span id="donepacking-offline-banner-text"></span></span>`;
    document.body.prepend(banner);
    return banner;
  }

  function updateAppOfflineBanner() {
    const banner = ensureOfflineBannerEl();
    const txt = document.getElementById('donepacking-offline-banner-text');
    if (txt) txt.textContent = s2t('offlineBanner');
    const isOffline = (typeof navigator !== 'undefined' && navigator.onLine === false);
    banner.classList.toggle('hidden', !isOffline);
  }

  /* --- 6B. Gentle Active Trip Live Auto-Sync (visibilitychange + 25s poll) --- */
  let _activeTripSyncInFlight = false;
  let _lastActiveTripSyncFp = '';

  function isUserActivelyEditingUI() {
    // Pause auto-refresh while typing or while any modal/drawer/panel is open
    const ae = document.activeElement;
    if (ae && ['INPUT', 'TEXTAREA', 'SELECT'].includes(ae.tagName)) return true;
    const openModal = document.querySelector('[id$="-modal"]:not(.hidden), #add-item-panel:not(.hidden), #account-menu-popover:not(.hidden)');
    if (openModal) return true;
    return false;
  }

  async function syncActiveTripSilently(forceToast = false) {
    if (_activeTripSyncInFlight) return;
    if (typeof currentUser === 'undefined' || !currentUser || typeof activeTrip === 'undefined' || !activeTrip) return;
    if (document.hidden || (typeof navigator !== 'undefined' && navigator.onLine === false)) return;
    if (!forceToast && isUserActivelyEditingUI()) return;
    if (typeof currentSection !== 'undefined' && currentSection !== 'checklist' && currentSection !== 'tobuy') return;

    const targetTripId = activeTrip.id;
    _activeTripSyncInFlight = true;
    try {
      const detail = await apiRequest(`/api/trips/${targetTripId}`);
      if (!activeTrip || activeTrip.id !== targetTripId) return;
      const fp = JSON.stringify({
        updated_at: detail.updated_at,
        items: (detail.items || []).map(i => [i.id, i.status, i.qty_packed, i.qty_required, i.note, i.errand_tag, i.bag_type, i.bag_id, i.traveler, i.is_essential, i.updated_at]),
        shopping: (detail.shopping_items || []).map(s => [s.id, s.status, s.quantity, s.spec_note, s.store, s.updated_at]),
        laundry: (detail.laundry_batches || []).map(l => [l.id, l.status, l.returned_count, l.updated_at]),
      });
      if (!_lastActiveTripSyncFp) {
        _lastActiveTripSyncFp = fp;
      } else if (fp !== _lastActiveTripSyncFp) {
        _lastActiveTripSyncFp = fp;
        activeTrip = detail;
        items = detail.items || [];
        laundryBatches = detail.laundry_batches || [];
        shoppingItems = detail.shopping_items || [];
        // Keep top trip selector percentage in sync
        if (Array.isArray(trips)) {
          const idx = trips.findIndex(tr => tr.id === targetTripId);
          if (idx !== -1 && detail.progress) trips[idx].progress = detail.progress;
        }
        if (typeof renderTripSelector === 'function') renderTripSelector();
        if (typeof currentSection === 'undefined' || currentSection === 'checklist') {
          if (typeof renderChecklist === 'function') renderChecklist();
        }
        if (typeof renderToBuySection === 'function') renderToBuySection();
      }
      if (forceToast && typeof showToast === 'function') {
        showToast(s2t('onlineRestored'));
      }
    } catch (_) {
      // Silent background poll — never disturb user on transient network errors
    } finally {
      _activeTripSyncInFlight = false;
    }
  }

  /* --- 6C. Account Menu Additions: Export Data, Sign Out All Devices, Delete Account --- */
  window.handleExportMyData = async function () {
    if (typeof closeAccountMenu === 'function') closeAccountMenu();
    try {
      const res = await fetch('/api/users/me/export', { credentials: 'same-origin' });
      if (!res.ok) throw new Error('export failed');
      const blob = await res.blob();
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = 'donepacking-my-data.json';
      document.body.appendChild(a);
      a.click();
      a.remove();
      setTimeout(() => URL.revokeObjectURL(url), 1500);
      if (typeof showToast === 'function') showToast(s2t('exportStarted'));
    } catch (_) {
      if (typeof showToast === 'function') showToast(s2t('exportFailed'));
    }
  };

  window.handleLogoutAllDevices = async function () {
    if (typeof closeAccountMenu === 'function') closeAccountMenu();
    if (!window.confirm(s2t('logoutAllConfirm'))) return;
    try {
      await apiRequest('/api/auth/logout-all', { method: 'POST' });
    } catch (_) {}
    if (typeof trips !== 'undefined') trips = [];
    if (typeof activeTrip !== 'undefined') activeTrip = null;
    if (typeof items !== 'undefined') items = [];
    if (typeof laundryBatches !== 'undefined') laundryBatches = [];
    if (typeof shoppingItems !== 'undefined') shoppingItems = [];
    if (typeof masterLists !== 'undefined') masterLists = [];
    if (typeof activeMasterList !== 'undefined') activeMasterList = null;
    if (typeof adminPortalPath !== 'undefined') adminPortalPath = null;
    if (typeof showAuthScreen === 'function') showAuthScreen();
    if (typeof showToast === 'function') showToast(s2t('logoutAllDone'));
  };

  function ensureDeleteAccountModal() {
    let modal = document.getElementById('delete-account-modal');
    if (modal) return modal;
    modal = document.createElement('div');
    modal.id = 'delete-account-modal';
    modal.className = 'hidden fixed inset-0 z-[70] bg-black/50 backdrop-blur-[2px] items-center justify-center p-4';
    modal.addEventListener('click', (e) => { if (e.target === modal) window.closeDeleteAccountModal(); });
    modal.innerHTML = `
      <div class="mc-card w-full max-w-md shadow-2xl overflow-hidden">
        <div class="px-5 py-4 border-b border-[var(--border-hairline)] flex items-center justify-between gap-2 bg-rose-500/[0.06]">
          <h3 class="nordic-serif text-base font-bold text-rose-700 dark:text-rose-400 flex items-center gap-2">
            <i class="fa-solid fa-triangle-exclamation text-sm"></i>
            <span id="del-acc-title"></span>
          </h3>
          <button type="button" onclick="closeDeleteAccountModal()" class="w-7 h-7 rounded-lg flex items-center justify-center text-[var(--text-muted)] hover:text-[var(--text-primary)] hover:bg-[var(--bg-surface-hover)]">
            <i class="fa-solid fa-xmark text-xs"></i>
          </button>
        </div>
        <form onsubmit="submitDeleteAccount(event)" class="p-5 space-y-4">
          <p id="del-acc-warn" class="text-xs leading-relaxed text-[var(--text-muted)]"></p>
          <div>
            <label for="del-acc-password" id="del-acc-pwd-label" class="block text-xs font-semibold text-[var(--text-primary)] mb-1.5"></label>
            <input id="del-acc-password" type="password" autocomplete="current-password" required class="w-full px-3 py-2 rounded-lg bg-[var(--bg-canvas)] border border-[var(--border-hairline)] text-sm text-[var(--text-primary)] focus:outline-none focus:border-rose-500" />
          </div>
          <div id="del-acc-error" class="hidden text-xs font-medium text-rose-600 dark:text-rose-400 bg-rose-500/10 border border-rose-500/25 rounded-lg px-3 py-2"></div>
          <div class="flex items-center justify-end gap-2 pt-1">
            <button type="button" onclick="closeDeleteAccountModal()" id="del-acc-cancel" class="px-3.5 py-2 rounded-lg border border-[var(--border-hairline)] text-xs font-semibold text-[var(--text-muted)] hover:text-[var(--text-primary)]"></button>
            <button type="submit" id="del-acc-submit" class="px-4 py-2 rounded-lg bg-rose-600 hover:bg-rose-700 text-white text-xs font-bold transition-colors"></button>
          </div>
        </form>
      </div>
    `;
    document.body.appendChild(modal);
    return modal;
  }

  function updateStage2Labels() {
    updateAppOfflineBanner();
    const setTxt = (id, key) => { const el = document.getElementById(id); if (el) el.textContent = s2t(key); };
    setTxt('acct-export-label', 'exportData');
    setTxt('acct-logout-all-label', 'logoutAll');
    setTxt('acct-delete-label', 'deleteAccount');
    setTxt('del-acc-title', 'deleteTitle');
    setTxt('del-acc-warn', 'deleteWarn');
    setTxt('del-acc-pwd-label', 'deletePwdLabel');
    setTxt('del-acc-cancel', 'cancelBtn');
    setTxt('del-acc-submit', 'deleteConfirmBtn');
    const pwdEl = document.getElementById('del-acc-password');
    if (pwdEl) pwdEl.placeholder = s2t('deletePwdPlaceholder');
    if (typeof enhanceDepartureChecksRailCard === 'function') enhanceDepartureChecksRailCard();
  }

  window.openDeleteAccountModal = function () {
    if (typeof closeAccountMenu === 'function') closeAccountMenu();
    const modal = ensureDeleteAccountModal();
    updateStage2Labels();
    const pwdEl = document.getElementById('del-acc-password');
    const errEl = document.getElementById('del-acc-error');
    if (pwdEl) pwdEl.value = '';
    if (errEl) { errEl.textContent = ''; errEl.classList.add('hidden'); }
    modal.classList.remove('hidden');
    modal.classList.add('flex');
    if (pwdEl) setTimeout(() => pwdEl.focus(), 40);
  };

  window.closeDeleteAccountModal = function () {
    const modal = document.getElementById('delete-account-modal');
    if (!modal) return;
    modal.classList.add('hidden');
    modal.classList.remove('flex');
  };

  window.submitDeleteAccount = async function (e) {
    e.preventDefault();
    const pwd = (document.getElementById('del-acc-password')?.value || '').trim();
    const errEl = document.getElementById('del-acc-error');
    const submitBtn = document.getElementById('del-acc-submit');
    if (!pwd) {
      if (errEl) { errEl.textContent = s2t('pwdRequired'); errEl.classList.remove('hidden'); }
      return;
    }
    if (submitBtn) submitBtn.disabled = true;
    if (errEl) errEl.classList.add('hidden');
    try {
      await apiRequest('/api/users/me', {
        method: 'DELETE',
        body: { current_password: pwd },
      });
      window.closeDeleteAccountModal();
      if (typeof trips !== 'undefined') trips = [];
      if (typeof activeTrip !== 'undefined') activeTrip = null;
      if (typeof items !== 'undefined') items = [];
      if (typeof laundryBatches !== 'undefined') laundryBatches = [];
      if (typeof shoppingItems !== 'undefined') shoppingItems = [];
      if (typeof masterLists !== 'undefined') masterLists = [];
      if (typeof activeMasterList !== 'undefined') activeMasterList = null;
      if (typeof adminPortalPath !== 'undefined') adminPortalPath = null;
      if (typeof showAuthScreen === 'function') showAuthScreen();
      if (typeof showToast === 'function') showToast(s2t('deleteDone'));
    } catch (err) {
      if (errEl) {
        errEl.textContent = (err && err.message) ? err.message : 'Error';
        errEl.classList.remove('hidden');
      }
    } finally {
      if (submitBtn) submitBtn.disabled = false;
    }
  };

  function injectAccountMenuStage2Controls() {
    const pop = document.getElementById('account-menu-popover');
    if (!pop || document.getElementById('acct-export-btn')) return;

    // Insert Export Data right above the Sign Out divider
    const divider = pop.querySelector('.border-t');
    const exportBtn = document.createElement('button');
    exportBtn.id = 'acct-export-btn';
    exportBtn.type = 'button';
    exportBtn.setAttribute('onclick', 'handleExportMyData()');
    exportBtn.className = 'w-full px-2.5 py-2 rounded-lg text-start text-[var(--text-body)] hover:bg-[var(--bg-surface-hover)] flex items-center gap-2 transition-colors';
    exportBtn.innerHTML = `<i class="fa-solid fa-download text-xs text-[var(--text-muted)] w-4"></i><span id="acct-export-label"></span>`;

    const logoutAllBtn = document.createElement('button');
    logoutAllBtn.id = 'acct-logout-all-btn';
    logoutAllBtn.type = 'button';
    logoutAllBtn.setAttribute('onclick', 'handleLogoutAllDevices()');
    logoutAllBtn.className = 'w-full px-2.5 py-2 rounded-lg text-start text-[var(--text-body)] hover:bg-[var(--bg-surface-hover)] flex items-center gap-2 transition-colors';
    logoutAllBtn.innerHTML = `<i class="fa-solid fa-shield-halved text-xs text-[var(--text-muted)] w-4"></i><span id="acct-logout-all-label"></span>`;

    const delAccBtn = document.createElement('button');
    delAccBtn.id = 'acct-delete-btn';
    delAccBtn.type = 'button';
    delAccBtn.setAttribute('onclick', 'openDeleteAccountModal()');
    delAccBtn.className = 'w-full px-2.5 py-2 rounded-lg text-start text-rose-600/85 dark:text-rose-400/85 hover:bg-rose-500/10 flex items-center gap-2 transition-colors text-[11px]';
    delAccBtn.innerHTML = `<i class="fa-regular fa-trash-can text-xs w-4"></i><span id="acct-delete-label"></span>`;

    if (divider) {
      pop.insertBefore(exportBtn, divider);
      pop.insertBefore(logoutAllBtn, divider);
      pop.appendChild(delAccBtn);
    } else {
      pop.appendChild(exportBtn);
      pop.appendChild(logoutAllBtn);
      pop.appendChild(delAccBtn);
    }
    updateStage2Labels();
  }

  function initStage2Enhancements() {
    injectAccountMenuStage2Controls();
    updateStage2Labels();

    // Hook applyLanguageToDOM so Stage 2 labels translate immediately on language change
    if (typeof window.applyLanguageToDOM === 'function' && !window.applyLanguageToDOM._s2Wrapped) {
      const origApplyLang = window.applyLanguageToDOM;
      window.applyLanguageToDOM = function (...args) {
        const out = origApplyLang.apply(this, args);
        updateStage2Labels();
        return out;
      };
      window.applyLanguageToDOM._s2Wrapped = true;
    }

    // Reset fingerprint whenever user switches active trips
    if (typeof window.selectTrip === 'function' && !window.selectTrip._s2Wrapped) {
      const origSelectTrip = window.selectTrip;
      window.selectTrip = async function (...args) {
        _lastActiveTripSyncFp = '';
        return origSelectTrip.apply(this, args);
      };
      window.selectTrip._s2Wrapped = true;
    }

    window.addEventListener('offline', updateAppOfflineBanner);
    window.addEventListener('online', () => {
      updateAppOfflineBanner();
      syncActiveTripSilently(true);
    });
    document.addEventListener('visibilitychange', () => {
      if (!document.hidden) syncActiveTripSilently(false);
    });
    setInterval(() => {
      syncActiveTripSilently(false);
    }, 25000);
  }

  /* ==========================================================================
     7. SELF-EXPLANATORY DEPARTURE CHECKS RAIL CARD + EMPTY-STATE EXPLAINER
        Reorders Leaving Home (start) -> Leaving Hotel/Rental (return) with clear
        2-line labels/subtitles & lets first-time users preview Hotel Room Check.
     ========================================================================== */
  const DEPARTURE_CHECKS_I18N = {
    he: {
      cardTitle: 'בדיקות לפני יציאה',
      homeTitle: 'לפני שיוצאים מהבית',
      homeSub: 'דוד, מזגן, חלונות, זבל ומפתחות',
      hotelTitle: 'לפני עזיבת המלון / הדירה',
      hotelSubEmpty: 'סריקת חדר בחזרה — שקעים, כספת ואמבטיה',
      hotelSubCount: (n) => `${n} פריטים ארוזים לבדיקה בצ׳ק-אאוט`,
      emptyGuideTitle: 'איך עובדת בדיקת החדר לפני צ׳ק-אאוט?',
      emptyGuideBody: 'כל פריט שתסמנו כ״נארז״ ברשימת הטיול יופיע כאן אוטומטית לפי אזור בחדר (שקעים ומטענים, ליד המיטה, אמבטיה, ארון, מקרר וכספת) — כדי שבבוקר העזיבה שום מטען, דרכון או בובה לא יישארו מאחור.',
      emptyGuideCta: 'חזרה לרשימת האריזה',
    },
    en: {
      cardTitle: 'DEPARTURE CHECKS',
      homeTitle: 'Leaving Home',
      homeSub: 'AC/boiler, windows, trash & keys',
      hotelTitle: 'Leaving Hotel / Rental',
      hotelSubEmpty: 'Return-trip sweep — outlets, safe & bath',
      hotelSubCount: (n) => `${n} packed ${n === 1 ? 'item' : 'items'} ready for room check`,
      emptyGuideTitle: 'How Hotel Checkout Check works',
      emptyGuideBody: 'Items you mark as Packed in your trip list automatically appear here grouped by room zone (Outlets & Chargers, Nightstand, Bathroom, Closet, Fridge, and Safe) — so no charger, passport, or favorite toy gets left behind at checkout.',
      emptyGuideCta: 'Back to packing list',
    },
    ru: {
      cardTitle: 'ПРОВЕРКИ ПЕРЕД ВЫЕЗДОМ',
      homeTitle: 'Перед выходом из дома',
      homeSub: 'Свет, окна, мусор, вода и ключи',
      hotelTitle: 'Перед выездом из отеля',
      hotelSubEmpty: 'Обход номера — розетки, сейф, ванная',
      hotelSubCount: (n) => `${n} собранных вещей для проверки`,
      emptyGuideTitle: 'Как работает проверка номера перед выездом?',
      emptyGuideBody: 'Вещи, отмеченные как «Собрано», автоматически появятся здесь по зонам номера (розетки, тумбочка, ванная, шкаф, холодильник и сейф) — чтобы при выезде не забыть зарядки, паспорта или любимую игрушку.',
      emptyGuideCta: 'Вернуться к списку вещей',
    },
    fr: {
      cardTitle: 'VÉRIFS AVANT DÉPART',
      homeTitle: 'Avant de quitter la maison',
      homeSub: 'Volets, clim, poubelles & clés',
      hotelTitle: 'Avant de quitter l’hôtel',
      hotelSubEmpty: 'Tour de chambre — prises, coffre, SdB',
      hotelSubCount: (n) => `${n} article${n === 1 ? '' : 's'} à vérifier au check-out`,
      emptyGuideTitle: 'Comment fonctionne la vérification de chambre ?',
      emptyGuideBody: 'Les articles marqués comme Prêts apparaissent ici automatiquement par zone (prises, table de nuit, salle de bain, armoire, frigo et coffre) afin de ne rien oublier au moment du départ.',
      emptyGuideCta: 'Retour à la liste',
    },
    es: {
      cardTitle: 'CONTROLES DE SALIDA',
      homeTitle: 'Antes de salir de casa',
      homeSub: 'Luces, ventanas, basura y llaves',
      hotelTitle: 'Al dejar el hotel / piso',
      hotelSubEmpty: 'Revisión al volver — enchufes, caja y baño',
      hotelSubCount: (n) => `${n} artículo${n === 1 ? '' : 's'} listo${n === 1 ? '' : 's'} para revisar`,
      emptyGuideTitle: '¿Cómo funciona la revisión de la habitación?',
      emptyGuideBody: 'Los artículos marcados como Empacados aparecerán aquí automáticamente agrupados por zona (enchufes, mesita, baño, armario, nevera y caja fuerte) para no olvidar cargadores ni pasaportes al hacer el check-out.',
      emptyGuideCta: 'Volver a la lista',
    },
  };

  function dct(key, ...args) {
    const lang = (typeof currentLang !== 'undefined' && DEPARTURE_CHECKS_I18N[currentLang]) ? currentLang : 'en';
    const v = DEPARTURE_CHECKS_I18N[lang][key] !== undefined ? DEPARTURE_CHECKS_I18N[lang][key] : DEPARTURE_CHECKS_I18N.en[key];
    return typeof v === 'function' ? v(...args) : v;
  }

  function enhanceDepartureChecksRailCard() {
    const card = document.getElementById('rail-attention-card');
    const homeBtn = document.getElementById('rail-leave-home-cta');
    const hotelBtn = document.getElementById('rail-sweep-cta');
    const titleEl = document.getElementById('rail-attention-title');
    const iconEl = document.getElementById('rail-attention-icon');
    const rowsEl = document.getElementById('rail-attention-rows');
    if (!card || !homeBtn || !hotelBtn) return;

    // 1. Place Leaving Home FIRST (chronologically before trip), Leaving Hotel SECOND (on return)
    const btnWrap = hotelBtn.parentElement;
    if (btnWrap && homeBtn.parentElement === btnWrap && btnWrap.firstElementChild !== homeBtn) {
      btnWrap.insertBefore(homeBtn, hotelBtn);
      btnWrap.className = 'space-y-2';
    }

    // 2. Compute live counts & hotel urgency
    const packedCount = (typeof getSweepItems === 'function') ? getSweepItems().length : 0;
    const laundryCount = (typeof laundryBatches !== 'undefined' && Array.isArray(laundryBatches)) ? laundryBatches.length : 0;
    const openLaundry = (typeof laundryBatches !== 'undefined' && Array.isArray(laundryBatches))
      ? laundryBatches.filter(b => b.status === 'out' || b.status === 'returned').length
      : 0;
    const coState = (typeof computeCheckoutState === 'function') ? computeCheckoutState() : { variant: 'unset', diffMins: null, isStalePast: false };
    const hotelUrgent = openLaundry > 0 || (coState.diffMins !== null && coState.diffMins <= 240 && !coState.isStalePast && coState.variant !== 'ready' && coState.variant !== 'unset');

    // Update neutral card header from "ROOM CHECK" -> "DEPARTURE CHECKS"
    const isNeutralState = !card.style.borderColor;
    if (isNeutralState && titleEl) {
      titleEl.textContent = dct('cardTitle');
      if (iconEl) iconEl.className = 'fa-solid fa-clipboard-check text-xs';
    }

    // Hide redundant plain text line when there are no urgent alert rows (each button now explains itself!)
    if (rowsEl) {
      const hasActionBtns = rowsEl.querySelector('button') !== null;
      rowsEl.classList.toggle('hidden', !hasActionBtns);
    }

    // 3. Render 2-line Leaving Home button
    const zones = getAllLeaveHomeZones();
    const lhTotal = zones.reduce((acc, z) => acc + z.tasks.length, 0);
    const lhChecked = loadLeaveHomeChecked();
    let lhDone = 0;
    zones.forEach(z => z.tasks.forEach(tk => { if (lhChecked.has(tk.id)) lhDone++; }));
    const lhBadgeHtml = lhDone === 0
      ? ''
      : (lhDone >= lhTotal && lhTotal > 0)
        ? `<span class="font-mono text-[10px] font-bold px-1.5 py-0.5 rounded-full bg-[var(--accent-done-bg)] text-[var(--status-packed-text)] border border-[var(--accent-done-border)] shrink-0">✓ 100%</span>`
        : `<span class="font-mono text-[10px] font-semibold px-1.5 py-0.5 rounded-full bg-[var(--bg-surface-elevated)] text-[var(--text-muted)] tabular-nums shrink-0">${lhDone}/${lhTotal}</span>`;

    homeBtn.className = 'w-full px-3 py-2.5 rounded-xl bg-[var(--bg-canvas)] hover:bg-[var(--bg-surface-hover)] border border-[var(--border-hairline)] hover:border-[var(--border-strong)] flex items-start justify-between gap-2.5 text-start transition-colors group';
    homeBtn.innerHTML = `
      <span class="flex items-start gap-2.5 min-w-0 flex-1">
        <span class="w-7 h-7 rounded-lg bg-[#EEF6F1] dark:bg-[#22C55E]/15 text-[#2F5D46] dark:text-[#4ADE80] flex items-center justify-center shrink-0 mt-0.5">
          <i class="fa-solid fa-house-lock text-[11px]"></i>
        </span>
        <span class="min-w-0 flex-1">
          <span class="block text-xs font-bold text-[var(--text-primary)] leading-snug">${escapeHtml(dct('homeTitle'))}</span>
          <span class="block text-[11px] text-[var(--text-muted)] leading-snug mt-0.5">${escapeHtml(dct('homeSub'))}</span>
        </span>
      </span>
      <span class="flex items-center gap-1.5 shrink-0 mt-1">
        <span id="rail-leave-home-badge" class="${lhBadgeHtml ? '' : 'hidden'}">${lhBadgeHtml}</span>
        <i class="fa-solid fa-arrow-right rtl:rotate-180 text-[10px] text-[var(--text-faint)] group-hover:text-[var(--text-primary)] transition-colors"></i>
      </span>
    `;

    // 4. Render 2-line Leaving Hotel / Rental button (NEVER disabled so new users can explore!)
    const checkedSweep = (typeof loadSweepCheckedSet === 'function') ? loadSweepCheckedSet() : new Set();
    const packedItemsList = (typeof getSweepItems === 'function') ? getSweepItems() : [];
    const sweptCount = packedItemsList.filter(i => checkedSweep.has(i.id)).length;
    const verifiedLaundry = (typeof laundryBatches !== 'undefined' && Array.isArray(laundryBatches))
      ? laundryBatches.filter(b => b.status === 'verified_packed').length
      : 0;
    const totalHotelTasks = packedCount + laundryCount;
    const doneHotelTasks = sweptCount + verifiedLaundry;
    const hotelBadgeHtml = totalHotelTasks === 0
      ? ''
      : (doneHotelTasks >= totalHotelTasks)
        ? `<span class="font-mono text-[10px] font-bold px-1.5 py-0.5 rounded-full bg-[var(--accent-done-bg)] text-[var(--status-packed-text)] border border-[var(--accent-done-border)] shrink-0">✓ 100%</span>`
        : doneHotelTasks > 0
          ? `<span class="font-mono text-[10px] font-semibold px-1.5 py-0.5 rounded-full bg-[var(--bg-surface-elevated)] text-[var(--text-muted)] tabular-nums shrink-0">${doneHotelTasks}/${totalHotelTasks}</span>`
          : '';

    hotelBtn.disabled = false;
    hotelBtn.className = hotelUrgent
      ? 'w-full px-3 py-2.5 rounded-xl bg-[#FBF3EF]/80 dark:bg-[#B8522E]/15 hover:bg-[#FBF3EF] dark:hover:bg-[#B8522E]/25 border border-[#B8522E]/40 dark:border-[#F59E0B]/45 flex items-start justify-between gap-2.5 text-start transition-colors group'
      : 'w-full px-3 py-2.5 rounded-xl bg-[var(--bg-canvas)] hover:bg-[var(--bg-surface-hover)] border border-[var(--border-hairline)] hover:border-[var(--border-strong)] flex items-start justify-between gap-2.5 text-start transition-colors group';
    const hotelSubText = packedCount > 0 ? dct('hotelSubCount', packedCount) : dct('hotelSubEmpty');
    hotelBtn.innerHTML = `
      <span class="flex items-start gap-2.5 min-w-0 flex-1">
        <span class="w-7 h-7 rounded-lg bg-[#FBF3EF] dark:bg-[#B8522E]/20 text-[#B8522E] dark:text-[#FDBA74] flex items-center justify-center shrink-0 mt-0.5">
          <i class="fa-solid fa-door-open text-[11px]"></i>
        </span>
        <span class="min-w-0 flex-1">
          <span id="rail-sweep-cta-label" class="block text-xs font-bold text-[var(--text-primary)] leading-snug">${escapeHtml(dct('hotelTitle'))}</span>
          <span class="block text-[11px] text-[var(--text-muted)] leading-snug mt-0.5">${escapeHtml(hotelSubText)}</span>
        </span>
      </span>
      <span class="flex items-center gap-1.5 shrink-0 mt-1">
        ${hotelBadgeHtml}
        <i class="fa-solid fa-arrow-right rtl:rotate-180 text-[10px] text-[var(--text-faint)] group-hover:text-[var(--text-primary)] transition-colors"></i>
      </span>
    `;
  }

  function injectEmptyHotelSweepExplainer() {
    const packedCount = (typeof getSweepItems === 'function') ? getSweepItems().length : 0;
    const laundryCount = (typeof laundryBatches !== 'undefined' && Array.isArray(laundryBatches)) ? laundryBatches.length : 0;
    if (packedCount > 0 || laundryCount > 0) return;
    const container = document.getElementById('sweep-zones-container');
    if (!container || document.getElementById('sweep-empty-explainer')) return;
    const guide = document.createElement('div');
    guide.id = 'sweep-empty-explainer';
    guide.className = 'rounded-2xl bg-[#FBF3EF] dark:bg-[#1A1E27] border border-[#E6C7B8] dark:border-[#F59E0B]/35 p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3';
    guide.innerHTML = `
      <div class="flex items-start gap-3 min-w-0">
        <span class="w-9 h-9 rounded-xl bg-white dark:bg-[#B8522E]/20 text-[#B8522E] dark:text-[#FDBA74] border border-[#E6C7B8] dark:border-transparent flex items-center justify-center shrink-0">
          <i class="fa-solid fa-door-open text-sm"></i>
        </span>
        <div class="min-w-0">
          <h4 class="nordic-serif text-sm font-bold text-[var(--text-primary)]">${escapeHtml(dct('emptyGuideTitle'))}</h4>
          <p class="text-xs text-[var(--text-muted)] leading-relaxed mt-1">${escapeHtml(dct('emptyGuideBody'))}</p>
        </div>
      </div>
      <button type="button" onclick="closeCheckoutSweepModal()" class="px-3.5 py-2 rounded-xl bg-[#B8522E] hover:bg-[#9E4424] text-white text-xs font-bold whitespace-nowrap shrink-0 self-start sm:self-center inline-flex items-center gap-1.5 transition-colors">
        <span>${escapeHtml(dct('emptyGuideCta'))}</span>
        <i class="fa-solid fa-arrow-right rtl:rotate-180 text-[10px]"></i>
      </button>
    `;
    container.prepend(guide);
  }

  // Wrap renderOverdueLaundryBanner, renderCheckoutSweep, updateLeaveHomeRailBadge, and applyLanguageToDOM
  if (typeof window.renderOverdueLaundryBanner === 'function' && !window.renderOverdueLaundryBanner._dcWrapped) {
    const _origBanner = window.renderOverdueLaundryBanner;
    window.renderOverdueLaundryBanner = function (...args) {
      const out = _origBanner.apply(this, args);
      enhanceDepartureChecksRailCard();
      return out;
    };
    window.renderOverdueLaundryBanner._dcWrapped = true;
  }
  if (typeof window.renderCheckoutSweep === 'function' && !window.renderCheckoutSweep._dcWrapped) {
    const _origSweepRender = window.renderCheckoutSweep;
    window.renderCheckoutSweep = function (...args) {
      const out = _origSweepRender.apply(this, args);
      injectEmptyHotelSweepExplainer();
      enhanceDepartureChecksRailCard();
      return out;
    };
    window.renderCheckoutSweep._dcWrapped = true;
  }
  const _origUpdateLhBadge = window.updateLeaveHomeRailBadge;
  window.updateLeaveHomeRailBadge = function (...args) {
    if (typeof _origUpdateLhBadge === 'function') _origUpdateLhBadge.apply(this, args);
    enhanceDepartureChecksRailCard();
  };

  /* ==========================================================================
     8. LOGIN PAGE 42-SECOND PRODUCT TOUR BUTTON + 5-LANGUAGE SUBTITLE LIGHTBOX
        Sits cleanly in the existing empty end slot of the login hero brand row
        (zero added page height), lazy-loads MP4 only on click, and displays
        crisp RTL/LTR WebVTT subtitles across HE / EN / RU / FR / ES.
     ========================================================================== */
  const TOUR_I18N = {
    he: {
      triggerBtn: 'צפו בהדגמה',
      modalTitle: 'הדגמת DonePacking — סיור מהיר',
      langLabel: 'שפה:',
      ccLabel: 'כתוביות',
      muteTitle: 'השתק / הפעל שמע',
      ctaBtn: 'מתחילים לארוז',
      loadingCue: 'לחצו על הפעלה כדי לצפות בהדגמה...',
    },
    en: {
      triggerBtn: 'Watch Demo',
      modalTitle: 'DonePacking — Quick Video Tour',
      langLabel: 'Language:',
      ccLabel: 'CC',
      muteTitle: 'Mute / Unmute audio',
      ctaBtn: 'Start packing',
      loadingCue: 'Press play to watch the demo...',
    },
    ru: {
      triggerBtn: 'Смотреть демо',
      modalTitle: 'Демо DonePacking — краткий обзор',
      langLabel: 'Язык:',
      ccLabel: 'Субтитры',
      muteTitle: 'Выкл / Вкл звук',
      ctaBtn: 'Начать сбор',
      loadingCue: 'Нажмите «Воспроизвести», чтобы посмотреть демо...',
    },
    fr: {
      triggerBtn: 'Voir la démo',
      modalTitle: 'Démo DonePacking — aperçu rapide',
      langLabel: 'Langue :',
      ccLabel: 'Sous-titres',
      muteTitle: 'Couper / Activer le son',
      ctaBtn: 'Commencer',
      loadingCue: 'Appuyez sur lecture pour lancer la démo...',
    },
    es: {
      triggerBtn: 'Ver demo',
      modalTitle: 'Demo de DonePacking — recorrido rápido',
      langLabel: 'Idioma:',
      ccLabel: 'Subtítulos',
      muteTitle: 'Silenciar / Activar audio',
      ctaBtn: 'Empezar',
      loadingCue: 'Pulsa reproducir para ver la demo...',
    },
  };

  const TOUR_LANGS = [
    { code: 'he', label: 'עברית', dir: 'rtl' },
    { code: 'en', label: 'EN', dir: 'ltr' },
    { code: 'ru', label: 'RU', dir: 'ltr' },
    { code: 'fr', label: 'FR', dir: 'ltr' },
    { code: 'es', label: 'ES', dir: 'ltr' },
  ];

  let _tourConfig = {
    videoUrl: null,
    posterUrl: null,
    lang: 'en',
    captionsOn: true,
    audioMuted: false,
  };

  function tourT(key) {
    const lang = (typeof currentLang !== 'undefined' && TOUR_I18N[currentLang]) ? currentLang : 'en';
    return TOUR_I18N[lang][key] || TOUR_I18N.en[key] || key;
  }

  function getTourMediaBase() {
    if (!_tourConfig.videoUrl) return '/media';
    const idx = _tourConfig.videoUrl.lastIndexOf('/');
    return idx > 0 ? _tourConfig.videoUrl.slice(0, idx) : '/media';
  }

  function updateTourLabels() {
    const btnLbl = document.getElementById('login-tour-btn-label');
    if (btnLbl) btnLbl.textContent = tourT('triggerBtn');
    const titleEl = document.getElementById('intro-tour-title');
    if (titleEl) titleEl.textContent = tourT('modalTitle');
    const langLbl = document.getElementById('intro-tour-lang-label');
    if (langLbl) langLbl.textContent = tourT('langLabel');
    const ccLbl = document.getElementById('intro-tour-cc-text');
    if (ccLbl) ccLbl.textContent = tourT('ccLabel');
    const muteBtn = document.getElementById('intro-tour-mute-btn');
    if (muteBtn) muteBtn.title = tourT('muteTitle');
    const ctaBtn = document.getElementById('intro-tour-cta-btn');
    if (ctaBtn) ctaBtn.textContent = tourT('ctaBtn');
  }

  function injectLoginTourTrigger() {
    if (document.getElementById('login-tour-trigger-btn')) {
      updateTourLabels();
      return;
    }
    const authScreen = document.getElementById('auth-screen');
    if (!authScreen) return;
    // Target the existing hero brand header bar (flex items-center justify-between gap-3) -> zero extra vertical height!
    const brandBar = authScreen.querySelector('.flex.items-center.justify-between.gap-3');
    if (!brandBar) return;

    const btn = document.createElement('button');
    btn.id = 'login-tour-trigger-btn';
    btn.type = 'button';
    btn.setAttribute('onclick', 'openIntroTourModal()');
    btn.className = 'hidden items-center gap-2 px-4 py-2 rounded-full bg-[#2F5D46] hover:bg-[#244A37] dark:bg-[#22C55E] dark:hover:bg-[#16A34A] text-white dark:text-[#0E1014] shadow-[0_2px_8px_rgba(0,0,0,0.12)] hover:shadow-[0_3px_10px_rgba(0,0,0,0.16)] text-[13px] font-bold tracking-tight transition-all shrink-0 cursor-pointer group hover:-translate-y-[1px]';
    btn.innerHTML = `
      <span class="flex h-5 w-5 items-center justify-center rounded-full bg-white/20 dark:bg-black/15 shrink-0">
        <i class="fa-solid fa-play text-[9.5px] translate-x-[0.5px]"></i>
      </span>
      <span id="login-tour-btn-label"></span>
    `;
    brandBar.appendChild(btn);
    updateTourLabels();
    if (_tourConfig.videoUrl) {
      btn.classList.remove('hidden');
      btn.classList.add('inline-flex');
    }
  }

  function renderTourSubtitleBar(text) {
    const bar = document.getElementById('intro-tour-subtitle-bar');
    const txt = document.getElementById('intro-tour-subtitle-text');
    if (!bar || !txt) return;
    if (!_tourConfig.captionsOn) {
      bar.classList.add('hidden');
      return;
    }
    bar.classList.remove('hidden');
    const langCode = _tourConfig.lang || 'en';
    const meta = TOUR_LANGS.find(l => l.code === langCode) || { dir: 'ltr' };
    const isRtl = meta.dir === 'rtl';
    bar.dir = meta.dir;
    bar.className = `px-4 sm:px-6 py-3 bg-[#1C1F26] text-[#F8FAFC] border-t border-white/10 min-h-[54px] flex items-center ${isRtl ? 'justify-start text-right' : 'justify-center text-center'}`;
    txt.dir = meta.dir;
    txt.lang = langCode;
    txt.className = `text-sm sm:text-[15px] font-medium leading-snug ${isRtl ? 'w-full text-right' : 'max-w-2xl text-center'}`;
    txt.textContent = text || tourT('loadingCue');
    txt.classList.toggle('opacity-65', !text);
  }

  function formatTourTime(sec) {
    if (!Number.isFinite(sec) || sec < 0) return '0:00';
    const total = Math.floor(sec);
    const m = Math.floor(total / 60);
    const s = total % 60;
    return `${m}:${String(s).padStart(2, '0')}`;
  }

  function updateTourTransportUI() {
    const video = document.getElementById('intro-tour-video');
    const playIcon = document.getElementById('intro-tour-play-icon');
    const timeEl = document.getElementById('intro-tour-time');
    const rangeEl = document.getElementById('intro-tour-scrubber');
    const fsIcon = document.getElementById('intro-tour-fs-icon');
    if (!video) return;
    const playing = !video.paused && !video.ended;
    if (playIcon) {
      playIcon.className = playing
        ? 'fa-solid fa-pause text-xs'
        : 'fa-solid fa-play text-xs translate-x-[0.5px]';
    }
    const cur = Number.isFinite(video.currentTime) ? video.currentTime : 0;
    const dur = Number.isFinite(video.duration) && video.duration > 0 ? video.duration : 0;
    if (timeEl) {
      timeEl.textContent = `${formatTourTime(cur)} / ${formatTourTime(dur)}`;
    }
    if (rangeEl && !rangeEl._dragging) {
      const pct = dur > 0 ? Math.min(100, Math.max(0, (cur / dur) * 100)) : 0;
      rangeEl.value = String(pct.toFixed(2));
      rangeEl.style.background = `linear-gradient(to right, #22C55E 0%, #22C55E ${pct}%, rgba(255,255,255,0.22) ${pct}%, rgba(255,255,255,0.22) 100%)`;
    }
    if (fsIcon) {
      const isFs = Boolean(document.fullscreenElement || document.webkitFullscreenElement);
      fsIcon.className = isFs ? 'fa-solid fa-compress text-xs' : 'fa-solid fa-expand text-xs';
    }
  }

  function updateTourControlPills() {
    TOUR_LANGS.forEach(l => {
      const el = document.getElementById(`intro-tour-lang-${l.code}`);
      if (!el) return;
      const act = _tourConfig.lang === l.code;
      el.className = act
        ? 'inline-flex items-center justify-center h-6 px-2 rounded-md text-[11px] font-bold leading-none bg-[#B8522E] text-white transition-colors'
        : 'inline-flex items-center justify-center h-6 px-2 rounded-md text-[11px] font-semibold leading-none text-[var(--text-muted)] hover:text-[var(--text-primary)] hover:bg-[var(--bg-surface-hover)] transition-colors';
    });
    const ccBtn = document.getElementById('intro-tour-cc-btn');
    if (ccBtn) {
      ccBtn.setAttribute('aria-pressed', _tourConfig.captionsOn ? 'true' : 'false');
      ccBtn.className = _tourConfig.captionsOn
        ? 'inline-flex items-center gap-1 h-7 px-2.5 rounded-lg text-[11px] font-bold leading-none bg-[#2F5D46] text-white transition-colors'
        : 'inline-flex items-center gap-1 h-7 px-2.5 rounded-lg text-[11px] font-semibold leading-none bg-[var(--bg-surface)] border border-[var(--border-hairline)] text-[var(--text-muted)] hover:text-[var(--text-primary)] transition-colors';
    }
    const muteBtn = document.getElementById('intro-tour-mute-btn');
    const muteIcon = document.getElementById('intro-tour-mute-icon');
    if (muteBtn && muteIcon) {
      muteBtn.setAttribute('aria-pressed', _tourConfig.audioMuted ? 'true' : 'false');
      muteBtn.title = tourT('muteTitle');
      muteIcon.className = _tourConfig.audioMuted
        ? 'fa-solid fa-volume-xmark text-xs text-rose-400'
        : 'fa-solid fa-volume-high text-xs text-white';
    }
  }

  function syncActiveTrackCue() {
    const video = document.getElementById('intro-tour-video');
    if (!video || !video.textTracks) return;
    const isFullscreen = Boolean(document.fullscreenElement || document.webkitFullscreenElement);
    const chosen = _tourConfig.lang || 'en';
    let activeCueText = '';
    for (let i = 0; i < video.textTracks.length; i++) {
      const tr = video.textTracks[i];
      if (_tourConfig.captionsOn && tr.language === chosen) {
        tr.mode = isFullscreen ? 'showing' : 'hidden';
        if (tr.activeCues && tr.activeCues.length > 0) {
          activeCueText = Array.from(tr.activeCues).map(c => c.text).join(' ');
        }
      } else {
        tr.mode = 'disabled';
      }
    }
    renderTourSubtitleBar(activeCueText);
  }

  const TOUR_MEDIA_VER = '5';
  let _tourAudioSeq = 0;

  function withMediaVer(url) {
    if (!url) return url;
    return url.includes('?') ? `${url}&v=${TOUR_MEDIA_VER}` : `${url}?v=${TOUR_MEDIA_VER}`;
  }

  function loadTourAudioForLang(langCode, resumeIfPlaying = true) {
    const video = document.getElementById('intro-tour-video');
    const audio = document.getElementById('intro-tour-audio');
    if (!video || !audio) return;
    const src = withMediaVer(`${getTourMediaBase()}/tour-audio-${langCode}.mp3`);
    if (audio.dataset.loadedSrc === src) {
      audio.muted = _tourConfig.audioMuted;
      audio.volume = 1;
      return;
    }
    const mySeq = ++_tourAudioSeq;
    const wasPlaying = resumeIfPlaying && !video.paused && !video.ended;
    const targetTime = video.currentTime || 0;
    try { audio.pause(); } catch (_) {}
    audio.dataset.loadedSrc = src;
    audio.src = src;
    audio.muted = _tourConfig.audioMuted;
    audio.volume = 1;
    audio.playbackRate = video.playbackRate || 1;
    const onReady = () => {
      if (mySeq !== _tourAudioSeq) return;
      const modal = document.getElementById('intro-tour-modal');
      if (!modal || modal.classList.contains('hidden')) return;
      try {
        const desired = Number.isFinite(video.currentTime) ? video.currentTime : targetTime;
        if (Math.abs((audio.currentTime || 0) - desired) > 0.15) {
          audio.currentTime = desired;
        }
      } catch (_) {}
      audio.muted = _tourConfig.audioMuted;
      if (wasPlaying && !video.paused && !video.ended) {
        const p = audio.play();
        if (p && typeof p.catch === 'function') p.catch(() => {});
      }
    };
    audio.addEventListener('loadedmetadata', onReady, { once: true });
    audio.load();
  }

  window.setIntroTourLang = function (langCode) {
    if (!TOUR_LANGS.some(l => l.code === langCode)) return;
    _tourConfig.lang = langCode;
    updateTourControlPills();
    syncActiveTrackCue();
    loadTourAudioForLang(langCode, true);
  };

  window.toggleIntroTourCaptions = function () {
    _tourConfig.captionsOn = !_tourConfig.captionsOn;
    updateTourControlPills();
    syncActiveTrackCue();
  };

  window.toggleIntroTourPlay = function () {
    const video = document.getElementById('intro-tour-video');
    if (!video) return;
    if (video.paused || video.ended) {
      if (video.ended) video.currentTime = 0;
      const p = video.play();
      if (p && typeof p.catch === 'function') p.catch(() => {});
    } else {
      video.pause();
    }
    updateTourTransportUI();
  };

  window.toggleIntroTourFullscreen = function () {
    const stage = document.getElementById('intro-tour-stage') || document.getElementById('intro-tour-video');
    if (!stage) return;
    if (document.fullscreenElement || document.webkitFullscreenElement) {
      const exit = document.exitFullscreen || document.webkitExitFullscreen;
      if (exit) exit.call(document).catch?.(() => {});
    } else {
      const req = stage.requestFullscreen || stage.webkitRequestFullscreen;
      if (req) req.call(stage).catch?.(() => {});
    }
  };

  window.toggleIntroTourMute = function () {
    const audio = document.getElementById('intro-tour-audio');
    const nextMuted = !_tourConfig.audioMuted;
    _tourConfig.audioMuted = nextMuted;
    if (audio) audio.muted = nextMuted;
    // Automatically ensure captions stay visible whenever user mutes audio!
    if (nextMuted && !_tourConfig.captionsOn) {
      _tourConfig.captionsOn = true;
    }
    updateTourControlPills();
    syncActiveTrackCue();
  };

  function bindVideoAudioSync(video, audio) {
    if (!video || !audio || video.dataset.audioSynced === '1') return;
    video.dataset.audioSynced = '1';
    video.muted = true; // MP4 holds only silent dummy track; all narration comes from synced <audio>

    video.addEventListener('play', () => {
      loadTourAudioForLang(_tourConfig.lang, false);
      try {
        if (Math.abs((audio.currentTime || 0) - video.currentTime) > 0.2) {
          audio.currentTime = video.currentTime;
        }
      } catch (_) {}
      audio.volume = 1;
      audio.muted = _tourConfig.audioMuted;
      audio.playbackRate = video.playbackRate || 1;
      const p = audio.play();
      if (p && typeof p.catch === 'function') p.catch(() => {});
      updateTourTransportUI();
    });

    video.addEventListener('pause', () => {
      try { audio.pause(); } catch (_) {}
      updateTourTransportUI();
    });

    video.addEventListener('ended', () => {
      try { audio.pause(); } catch (_) {}
      updateTourTransportUI();
      if (typeof window.dpTrackEvent === 'function') {
        window.dpTrackEvent('demo_completed', { lang: _tourConfig.lang || 'en' });
      }
    });

    video.addEventListener('waiting', () => {
      try { audio.pause(); } catch (_) {}
    });

    video.addEventListener('playing', () => {
      try {
        if (Math.abs((audio.currentTime || 0) - video.currentTime) > 0.2) {
          audio.currentTime = video.currentTime;
        }
        if (audio.paused) {
          const p = audio.play();
          if (p && typeof p.catch === 'function') p.catch(() => {});
        }
      } catch (_) {}
      updateTourTransportUI();
    });

    const alignTime = () => {
      try {
        if (Math.abs((audio.currentTime || 0) - video.currentTime) > 0.15) {
          audio.currentTime = video.currentTime;
        }
      } catch (_) {}
    };
    video.addEventListener('seeking', alignTime);
    video.addEventListener('seeked', () => {
      alignTime();
      if (!video.paused && !video.ended && audio.paused) {
        const p = audio.play();
        if (p && typeof p.catch === 'function') p.catch(() => {});
      }
      updateTourTransportUI();
    });

    video.addEventListener('loadedmetadata', updateTourTransportUI);
    video.addEventListener('durationchange', updateTourTransportUI);
    video.addEventListener('timeupdate', () => {
      if (!video.paused && !audio.paused && Math.abs((audio.currentTime || 0) - video.currentTime) > 0.28) {
        try { audio.currentTime = video.currentTime; } catch (_) {}
      }
      updateTourTransportUI();
    });

    video.addEventListener('ratechange', () => {
      audio.playbackRate = video.playbackRate || 1;
    });
  }

  function ensureIntroTourModal() {
    let modal = document.getElementById('intro-tour-modal');
    if (modal) return modal;

    modal = document.createElement('div');
    modal.id = 'intro-tour-modal';
    modal.className = 'hidden fixed inset-0 z-[80] bg-black/70 backdrop-blur-sm items-center justify-center p-3 sm:p-6';
    modal.addEventListener('click', (e) => { if (e.target === modal) window.closeIntroTourModal(); });
    modal.innerHTML = `
      <div class="mc-card w-full max-w-4xl shadow-2xl overflow-hidden flex flex-col max-h-[94vh]">
        <div class="px-4 sm:px-5 py-3 border-b border-[var(--border-hairline)] flex flex-wrap items-center justify-between gap-2 bg-[var(--bg-surface-elevated)]">
          <div class="flex items-center gap-2 min-w-0">
            <img src="/icons/icon.svg" alt="" class="w-5 h-5 rounded shrink-0" />
            <h3 id="intro-tour-title" class="nordic-serif text-sm sm:text-base font-bold text-[var(--text-primary)] truncate"></h3>
          </div>
          <div class="flex flex-wrap items-center gap-1.5 shrink-0">
            <div class="inline-flex items-center gap-1 bg-[var(--bg-surface)] border border-[var(--border-hairline)] rounded-lg px-2 py-0.5">
              <span id="intro-tour-lang-label" class="inline-flex items-center h-6 text-[11px] font-semibold leading-none text-[var(--text-muted)] me-0.5 hidden sm:inline-flex"></span>
              ${TOUR_LANGS.map(l => `<button type="button" id="intro-tour-lang-${l.code}" onclick="setIntroTourLang('${l.code}')">${l.label}</button>`).join('')}
            </div>
            <button type="button" id="intro-tour-cc-btn" onclick="toggleIntroTourCaptions()">
              <i class="fa-regular fa-closed-captioning text-xs"></i>
              <span id="intro-tour-cc-text"></span>
            </button>
            <button type="button" onclick="closeIntroTourModal()" aria-label="Close" class="w-7 h-7 rounded-lg flex items-center justify-center text-[var(--text-muted)] hover:text-[var(--text-primary)] hover:bg-[var(--bg-surface-hover)]">
              <i class="fa-solid fa-xmark text-sm"></i>
            </button>
          </div>
        </div>

        <div id="intro-tour-stage" class="bg-[#111318] relative group select-none">
          <video id="intro-tour-video" onclick="toggleIntroTourPlay()" class="w-full aspect-video max-h-[64vh] block bg-[#FAF8F4] cursor-pointer" muted playsinline preload="none" crossorigin="anonymous"></video>
          <audio id="intro-tour-audio" preload="none" crossorigin="anonymous"></audio>

          <!-- Sleek Single Unified Bottom Control Bar (no duplicate native audio controls!) -->
          <div dir="ltr" class="px-3.5 sm:px-4 py-2 bg-[#14171D]/95 border-t border-white/10 flex items-center gap-3 text-white">
            <button type="button" id="intro-tour-play-btn" onclick="toggleIntroTourPlay()" aria-label="Play or pause" class="w-7 h-7 rounded-lg bg-white/10 hover:bg-white/20 flex items-center justify-center shrink-0 transition-colors">
              <i id="intro-tour-play-icon" class="fa-solid fa-play text-xs translate-x-[0.5px]"></i>
            </button>
            <span id="intro-tour-time" class="font-mono text-[11px] font-medium text-white/85 tabular-nums shrink-0 min-w-[74px]">0:00 / 1:14</span>
            <input id="intro-tour-scrubber" type="range" min="0" max="100" step="0.1" value="0" aria-label="Seek video" class="flex-1 h-1.5 rounded-full appearance-none cursor-pointer accent-[#22C55E]" style="background:rgba(255,255,255,0.22);" />
            <button type="button" id="intro-tour-mute-btn" onclick="toggleIntroTourMute()" aria-label="Mute or unmute" class="w-7 h-7 rounded-lg bg-white/10 hover:bg-white/20 flex items-center justify-center shrink-0 transition-colors">
              <i id="intro-tour-mute-icon" class="fa-solid fa-volume-high text-xs text-white"></i>
            </button>
            <button type="button" id="intro-tour-fs-btn" onclick="toggleIntroTourFullscreen()" aria-label="Toggle fullscreen" class="w-7 h-7 rounded-lg bg-white/10 hover:bg-white/20 flex items-center justify-center shrink-0 transition-colors">
              <i id="intro-tour-fs-icon" class="fa-solid fa-expand text-xs"></i>
            </button>
          </div>
        </div>

        <div id="intro-tour-subtitle-bar" class="px-4 sm:px-6 py-3 bg-[#1C1F26] text-[#F8FAFC] border-t border-white/10 min-h-[54px] flex items-center justify-center text-center">
          <p id="intro-tour-subtitle-text" class="text-sm sm:text-[15px] font-medium leading-snug max-w-2xl"></p>
        </div>

        <div class="px-4 sm:px-5 py-2.5 bg-[var(--bg-surface)] border-t border-[var(--border-hairline)] flex items-center justify-end gap-2">
          <button type="button" id="intro-tour-cta-btn" onclick="closeIntroTourModal()" class="px-4 py-1.5 rounded-lg bg-[#B8522E] hover:bg-[#9E4424] text-white text-xs font-bold transition-colors"></button>
        </div>
      </div>
    `;
    document.body.appendChild(modal);

    const scrubber = document.getElementById('intro-tour-scrubber');
    if (scrubber) {
      const seekFromRange = () => {
        const video = document.getElementById('intro-tour-video');
        const audio = document.getElementById('intro-tour-audio');
        if (!video || !Number.isFinite(video.duration) || video.duration <= 0) return;
        const pct = Math.min(100, Math.max(0, parseFloat(scrubber.value) || 0));
        const target = (pct / 100) * video.duration;
        video.currentTime = target;
        if (audio) { try { audio.currentTime = target; } catch (_) {} }
        scrubber.style.background = `linear-gradient(to right, #22C55E 0%, #22C55E ${pct}%, rgba(255,255,255,0.22) ${pct}%, rgba(255,255,255,0.22) 100%)`;
        const timeEl = document.getElementById('intro-tour-time');
        if (timeEl) timeEl.textContent = `${formatTourTime(target)} / ${formatTourTime(video.duration)}`;
      };
      scrubber.addEventListener('pointerdown', () => { scrubber._dragging = true; });
      scrubber.addEventListener('pointerup', () => { scrubber._dragging = false; });
      scrubber.addEventListener('input', seekFromRange);
      scrubber.addEventListener('change', () => { scrubber._dragging = false; seekFromRange(); });
    }

    document.addEventListener('fullscreenchange', () => { syncActiveTrackCue(); updateTourTransportUI(); });
    document.addEventListener('webkitfullscreenchange', () => { syncActiveTrackCue(); updateTourTransportUI(); });
    document.addEventListener('keydown', (e) => {
      const m = document.getElementById('intro-tour-modal');
      if (!m || m.classList.contains('hidden')) return;
      if (e.key === 'Escape') {
        window.closeIntroTourModal();
      } else if (e.key === ' ' && !['INPUT', 'TEXTAREA', 'BUTTON'].includes(document.activeElement?.tagName)) {
        e.preventDefault();
        window.toggleIntroTourPlay();
      } else if ((e.key === 'm' || e.key === 'M') && !['INPUT', 'TEXTAREA'].includes(document.activeElement?.tagName)) {
        window.toggleIntroTourMute();
      }
    });
    return modal;
  }

  function hydrateTourVideoSources() {
    const video = document.getElementById('intro-tour-video');
    const audio = document.getElementById('intro-tour-audio');
    if (!video || !_tourConfig.videoUrl || video.dataset.hydrated === _tourConfig.videoUrl) return;
    video.dataset.hydrated = _tourConfig.videoUrl;
    if (_tourConfig.posterUrl) video.setAttribute('poster', withMediaVer(_tourConfig.posterUrl));
    const mediaBase = getTourMediaBase();
    video.innerHTML = `
      <source src="${escapeHtml(withMediaVer(_tourConfig.videoUrl))}" type="video/mp4" />
      ${TOUR_LANGS.map(l => `<track kind="subtitles" srclang="${l.code}" label="${l.label}" src="${escapeHtml(withMediaVer(`${mediaBase}/tour-${l.code}.vtt`))}" />`).join('')}
    `;
    bindVideoAudioSync(video, audio);
    const wireTracks = () => {
      for (let i = 0; i < video.textTracks.length; i++) {
        const tr = video.textTracks[i];
        tr.oncuechange = syncActiveTrackCue;
      }
      syncActiveTrackCue();
      updateTourTransportUI();
    };
    video.addEventListener('loadedmetadata', wireTracks, { once: true });
    video.load();
    wireTracks();
  }

  window.openIntroTourModal = function () {
    if (!_tourConfig.videoUrl) return;
    const modal = ensureIntroTourModal();
    updateTourLabels();
    const preferred = (typeof currentLang !== 'undefined' && TOUR_LANGS.some(l => l.code === currentLang)) ? currentLang : 'en';
    _tourConfig.lang = preferred;
    _tourConfig.captionsOn = true;
    hydrateTourVideoSources();
    updateTourControlPills();
    syncActiveTrackCue();
    loadTourAudioForLang(preferred, false);

    modal.classList.remove('hidden');
    modal.classList.add('flex');

    const video = document.getElementById('intro-tour-video');
    const audio = document.getElementById('intro-tour-audio');
    if (video) {
      try {
        video.muted = true;
        video.currentTime = 0;
        if (audio) {
          audio.muted = _tourConfig.audioMuted;
          audio.volume = 1;
          audio.currentTime = 0;
        }
        const p = video.play();
        if (p && typeof p.catch === 'function') p.catch(() => {});
        updateTourTransportUI();
        if (typeof window.dpTrackEvent === 'function') {
          window.dpTrackEvent('demo_played', { lang: preferred });
        }
      } catch (_) {}
    }
  };

  window.closeIntroTourModal = function () {
    _tourAudioSeq++;
    const modal = document.getElementById('intro-tour-modal');
    const video = document.getElementById('intro-tour-video');
    const audio = document.getElementById('intro-tour-audio');
    if (document.fullscreenElement || document.webkitFullscreenElement) {
      try { (document.exitFullscreen || document.webkitExitFullscreen).call(document); } catch (_) {}
    }
    if (video) {
      try { video.pause(); video.currentTime = 0; } catch (_) {}
    }
    if (audio) {
      try { audio.pause(); audio.currentTime = 0; } catch (_) {}
    }
    updateTourTransportUI();
    if (modal) {
      modal.classList.add('hidden');
      modal.classList.remove('flex');
    }
  };

  async function initIntroTourConfig() {
    injectLoginTourTrigger();
    try {
      const res = await fetch('/api/auth/me', { credentials: 'same-origin' });
      if (!res.ok) return;
      const data = await res.json();
      if (data && data.intro_video_url) {
        _tourConfig.videoUrl = data.intro_video_url;
        _tourConfig.posterUrl = data.intro_video_poster_url || null;
        const btn = document.getElementById('login-tour-trigger-btn');
        if (btn) {
          btn.classList.remove('hidden');
          btn.classList.add('inline-flex');
        }
      }
    } catch (_) {}
  }

  // Keep tour button, audio, & captions synced whenever user switches language on the login screen
  if (typeof window.applyLanguageToDOM === 'function' && !window.applyLanguageToDOM._tourWrapped) {
    const _origLangTour = window.applyLanguageToDOM;
    window.applyLanguageToDOM = function (...args) {
      const out = _origLangTour.apply(this, args);
      updateTourLabels();
      const modal = document.getElementById('intro-tour-modal');
      if (modal && !modal.classList.contains('hidden')) {
        const preferred = (typeof currentLang !== 'undefined' && TOUR_LANGS.some(l => l.code === currentLang)) ? currentLang : 'en';
        window.setIntroTourLang(preferred);
      }
      return out;
    };
    window.applyLanguageToDOM._tourWrapped = true;
  }

  // =========================================================================
  // PRIVACY-SAFE LIGHTWEIGHT EVENT INSTRUMENTATION (non-blocking, zero PII)
  // =========================================================================
  function getAnonymousSessionId() {
    try {
      let sid = sessionStorage.getItem('dp_anon_sid');
      if (!sid) {
        sid = (typeof crypto !== 'undefined' && crypto.randomUUID)
          ? crypto.randomUUID()
          : (Date.now().toString(36) + Math.random().toString(36).slice(2, 10));
        sessionStorage.setItem('dp_anon_sid', sid);
      }
      return sid;
    } catch (_) {
      return 'sess';
    }
  }

  window.dpTrackEvent = function (eventName, props = {}) {
    try {
      const payload = JSON.stringify({
        event_name: eventName,
        session_id: getAnonymousSessionId(),
        props: props || {},
      });
      fetch('/api/events', {
        method: 'POST',
        credentials: 'same-origin',
        keepalive: true,
        headers: { 'Content-Type': 'application/json', 'X-Requested-With': 'fetch' },
        body: payload,
      }).catch(() => {});
    } catch (_) {}
  };

  function trackSessionVisitOnce() {
    try {
      if (sessionStorage.getItem('dp_visit_logged_v1') === '1') return;
      sessionStorage.setItem('dp_visit_logged_v1', '1');
    } catch (_) {}
    const isMob = window.innerWidth < 768 || (window.matchMedia && window.matchMedia('(pointer: coarse)').matches);
    const langVal = (typeof currentLang !== 'undefined' && currentLang) ? currentLang : (localStorage.getItem('packme_lang') || 'he');
    const isDark = document.documentElement.classList.contains('dark');
    window.dpTrackEvent('app_visited', {
      device: isMob ? 'mobile' : 'desktop',
      lang: langVal,
      theme: isDark ? 'dark' : 'light',
    });
  }

  if (typeof window.finishCheckoutSweep === 'function' && !window.finishCheckoutSweep._opsTracked) {
    const _origFinishSweep = window.finishCheckoutSweep;
    window.finishCheckoutSweep = function (...args) {
      window.dpTrackEvent('checkout_sweep_completed', { mode: 'hotel' });
      return _origFinishSweep.apply(this, args);
    };
    window.finishCheckoutSweep._opsTracked = true;
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => {
      initStage2Enhancements();
      enhanceDepartureChecksRailCard();
      initIntroTourConfig();
      setTimeout(trackSessionVisitOnce, 600);
    });
  } else {
    initStage2Enhancements();
    enhanceDepartureChecksRailCard();
    initIntroTourConfig();
    setTimeout(trackSessionVisitOnce, 600);
  }
})();
