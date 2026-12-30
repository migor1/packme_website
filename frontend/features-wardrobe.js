/* ============================================================================
   DonePacking — Private Visual Wardrobe (My Closet) & Daily Outfit Planner
   Unified Violet Identity + Onboarding + Family-Aware Deduplicated Packing Sync
   ============================================================================ */
(function () {
  const WARDROBE_I18N = {
    he: {
      navOutfitsFull: 'לוקים וארון',
      navOutfitsShort: 'לוקים',
      navNewPill: 'חדש',
      sidebarTitle: 'לוקים וארון',
      sidebarSubtitle: 'תכנון לפי ימים · אריזה בלי כפילויות',
      hintBannerText: 'מעדיפים לתכנן עם תמונות מה ללבוש בכל יום? התחילו בלוקים וארון',
      newTripOutfitsCb: 'לפתוח גם תכנון לוקים לפי ימי הטיול',
      subTabOutfits: 'לוקים לטיול',
      subTabCloset: 'הארון שלי',
      addOutfitBtn: '+ הוספת לוק',
      addGarmentBtn: '+ בגד לארון',
      addDayBtn: '+ הוספת יום',
      setDatesHint: 'הגדרת תאריכים',
      syncBanner: (u, p, empty) => {
        if (p === 0 && empty > 0) {
          return empty === 1
            ? 'יש משבצת לוק ריקה אחת בטיול — בחרו בגדים מהארון או הוסיפו בגד חדש.'
            : `יש ${empty} משבצות לוקים ריקות בטיול — בחרו בגדים מהארון או הוסיפו בגד חדש.`;
        }
        const uStr = u === 1 ? 'פריט ייחודי אחד' : `${u} פריטים ייחודיים`;
        const pStr = p === 1 ? 'בלוק מתוכנן אחד' : `ב-${p} לוקים מתוכננים`;
        const pPlain = p === 1 ? 'בלוק אחד' : `ב-${p} לוקים`;
        const synced = u === 1 ? 'מסונכרן' : 'מסונכרנים';
        return empty > 0
          ? `${uStr} ${pStr} (ועוד ${empty === 1 ? '1 ריק' : `${empty} ריקים`}) — ${synced} פעם אחת למזוודה`
          : `${uStr} ${pPlain} — ${synced} ללא כפילויות לרשימת האריזה`;
      },
      viewPackingLink: 'לרשימת האריזה',
      onboardHeadline: 'צלמו פעם אחת. הרכיבו לוקים לפי ימים. ארזו כל פריט פעם אחת.',
      onboardSubtitle: 'שמרו בגדים בארון הפרטי שלכם, השתמשו בהם שוב לכל טיול ומחקו פריטים ישנים בלחיצה.',
      onboardMockDay: 'יום 1 · ערב / מסעדה',
      onboardMockTop: 'חולצת פשתן',
      onboardMockBottom: 'חצאית סאטן',
      onboardMockShoes: 'סנדלי עור',
      onboardMockBadge: 'נארז פעם אחת בלבד ✓',
      onboardPrimaryBtn: 'העלו את הפריט הראשון',
      onboardSampleBtn: 'ראו איך זה נראה',
      onboardAddFirstOutfitBtn: '+ צרו את הלוק הראשון לטיול',
      sampleBannerTitle: 'תצוגה לדוגמה — לא נשמר בארון האמיתי שלכם',
      sampleBannerDesc: 'ראו איך אותם סנדלים וחצאית משמשים במספר לוקים, אך מופיעים פעם אחת בלבד במזוודה.',
      sampleExitBtn: 'סגירת דוגמה',
      dayLabel: (n) => `יום ${n}`,
      addOccasionBtn: '+ הוספת לוק',
      quickAddPrefix: 'הוספה מהירה:',
      customOccasionBtn: '+ מותאם...',
      dayCountPlanned: (p, e) => e > 0 ? `${p} ${p === 1 ? 'מתוכנן' : 'מתוכננים'} · ${e} ריק` : (p === 1 ? '1 מתוכנן' : `${p} מתוכננים`),
      dayCountEmptyOnly: (e) => e === 1 ? '1 ריק' : `${e} ריקים`,
      pickFromClosetBtn: '+ בחרו מהארון',
      emptyOutfitSlot: 'עדיין לא נבחרו בגדים ללוק זה',
      occasionPresets: ['בוקר / ארוחת בוקר', 'בריכה / ים', 'טיול / יום', 'ערב / מסעדה', 'ארוחה עסקית', 'יום טיסה', 'ספורט / הליכה'],
      occasionLabel: 'שם הלוק / אירוע',
      dayFieldLabel: 'יום בטיול',
      travelerFieldLabel: 'למי הלוק? (אופציונלי)',
      garmentTravelerLabel: 'למי הבגד? (אופציונלי)',
      sharedOpt: 'ללא שיוך / אישי',
      allMembersFilter: 'כולם',
      unassignedFilter: 'ללא שיוך',
      includeUnassignedChip: '+ ללא שיוך',
      showAllClosetAction: 'הצגת כל הארון',
      notesLabel: 'הערה (אופציונלי)',
      notesPlaceholder: 'למשל: מסעדה חגיגית, להביא ג׳קט קל לערב...',
      saveBtn: 'שמירה',
      cancelBtn: 'ביטול',
      createOutfitTitle: 'הוספת לוק חדש לטיול',
      editOutfitTitle: 'עריכת לוק',
      deleteBtn: 'מחיקה',
      deleteOutfitTitle: 'מחיקת לוק',
      deleteOutfitDesc: (occ, cnt) => cnt > 0
        ? `למחוק את הלוק "${occ}" (${cnt === 1 ? 'פריט אחד' : `${cnt} פריטים`})? הפריטים יישארו שמורים בארון הפרטי.`
        : `למחוק את המשבצת הריקה "${occ}" מהטיול?`,
      deleteOutfitConfirm: 'למחוק את הלוק הזה?',
      deleteOutfitPrunePrompt: 'להסיר מרשימת האריזה גם בגדים שלא משמשים בלוקים אחרים (ועדיין לא נארזו)?',
      removedNotUsedToast: (name) => `"${name}" לא מופיע יותר באף לוק בטיול.`,
      removeFromPackingAction: 'להסיר גם מהאריזה?',
      removedFromPackingToast: 'הוסר גם מרשימת האריזה ✓',
      removedFromOutfitUndo: (name, occ) => `הוסר "${name}" מ-${occ}`,
      undoAction: 'ביטול',
      addItemSlotBtn: '+ הוספת פריט',
      snapPhotoOrGalleryBtn: 'תמונה',
      skipBreaksOutfitsToast: (name, n, list) => `שימו לב: "${name}" משויך ל-${n} לוקים (${list}) וסומן כלא נדרש`,
      tileSkippedBadge: 'לא נארז',
      tileMissingBadge: 'הוסר מהמזוודה',
      tileRestoreBtn: 'החזרה למזוודה',
      tileRestoredToast: (name) => `"${name}" הוחזר לרשימת האריזה ✓`,
      popoverTitle: 'משמש בלוקים:',
      popoverOpenBtn: 'פתיחה בלוקים וארון',
      usedInOne: (lbl) => `לוק: ${lbl}`,
      usedInMany: (n) => `בשימוש ב-${n} לוקים`,
      closetTitle: 'הארון הפרטי שלי',
      closetSubtitle: 'מצלמים פעם אחת ומשתמשים שוב בכל טיול. התמונות נדחסות אוטומטית ונשמרות בפרטיות מלאה.',
      quotaLabel: (n, max) => `${n} / ${max} פריטים`,
      searchClosetPlaceholder: 'חפשו בגד או תגית (שחור, ערב, שמלה)...',
      unusedFilterBtn: 'לא שומשו 6+ חודשים',
      bulkSelectBtn: 'בחירה / ניקוי',
      bulkCancelBtn: 'סיום בחירה',
      bulkSelectedCount: (n) => `${n} נבחרו`,
      bulkPackBtn: 'הוספה לטיול',
      bulkDeleteBtn: 'מחיקת נבחרים',
      bulkDeleteTitle: 'מחיקת פריטים מהארון',
      bulkDeleteDesc: (n, uses) => uses > 0
        ? `למחוק לצמיתות ${n} פריטים ואת התמונות שלהם? חלק מהפריטים משובצים כרגע ב-${uses === 1 ? 'לוק אחד' : `${uses} לוקים`} ויוסרו גם מהם.`
        : `למחוק לצמיתות ${n} פריטים ואת התמונות שלהם מהארון? היסטוריית טיולים קודמים לא תיפגע.`,
      bulkDeleteConfirm: (n) => `למחוק לצמיתות ${n} פריטים ואת התמונות שלהם מהארון? (טיולים קודמים לא ייפגעו)`,
      bulkDeletedToast: (n) => `${n} פריטים נמחקו מהארון ✓`,
      packedToTripToast: (n) => `${n} פריטים סונכרנו לרשימת האריזה ✓`,
      emptyClosetFilter: 'אין פריטים התואמים לסינון הנוכחי.',
      addGarmentTitle: 'הוספת בגד לארון',
      editGarmentTitle: 'עריכת בגד',
      garmentPhotoLabel: 'תמונת הבגד (מצלמה או גלריה)',
      choosePhotoBtn: 'צלמו / בחרו תמונה',
      changePhotoBtn: 'החלפת תמונה',
      takePhotoBtn: 'צלמו עכשיו',
      fromGalleryBtn: 'מהגלריה',
      snapToClosetBtn: 'צלמו לארון',
      snapToOutfitBtn: 'צלמו ללוק',
      autoNamedHint: 'שם אוטומטי — אפשר לערוך ידנית',
      autoCatSingular: { top: 'חולצה', bottom: 'מכנסיים / חצאית', dress: 'שמלה', shoes: 'נעליים', outerwear: 'ג׳קט', swimwear: 'בגד ים', accessory: 'אקססורי' },
      compressingMsg: 'מכווץ תמונה ומסיר נתוני מיקום...',
      compressedHint: (kb, tkb) => `דחוס בפרטיות: ${kb}KB + תצוגה ${tkb}KB (ללא GPS) ✓`,
      garmentNameLabel: 'שם הבגד',
      garmentNamePlaceholder: 'למשל: חצאית סאטן שחורה, סניקרס לבנות...',
      garmentCatLabel: 'סוג בגד',
      garmentTagsLabel: 'תגיות (מופרדות בפסיק)',
      garmentTagsPlaceholder: 'ערב, קיץ, שחור, קז׳ואל',
      savingBtn: 'שומר...',
      garmentSavedToast: 'נשמר בארון הפרטי ✓',
      garmentDeletedToast: 'הבגד נמחק מהארון ✓',
      deleteGarmentTitle: 'מחיקת בגד מהארון',
      deleteGarmentDesc: (name, uses) => uses > 0
        ? `הבגד "${name}" נמצא כרגע ב-${uses === 1 ? 'לוק אחד' : `${uses} לוקים`}. מחיקה תסיר אותו לצמיתות מהארון ומהלוקים האלה.`
        : `למחוק לצמיתות את "${name}" והתמונה שלו מהארון? היסטוריית טיולים קודמים לא תיפגע.`,
      deleteGarmentConfirm: (name) => `למחוק את "${name}" והתמונה שלו מהארון?`,
      packOneBtn: 'לאריזה',
      inTripPill: 'בטיול ✓',
      lastUsedLabel: (d) => `שומש: ${d}`,
      neverUsedLabel: 'טרם שומש בטיול',
      pickerTitle: 'בחירת בגדים ללוק',
      pickerTabExisting: 'מהארון שלי',
      pickerTabQuickNew: '+ צלמו / העלו בגד חדש',
      pickerApplyBtn: (n) => n > 0 ? `שיבוץ ${n} פריטים ללוק` : 'בחרו פריטים',
      pickerAssignedToast: (n) => `${n} פריטים שובצו ללוק וסונכרנו לאריזה ✓`,
      cats: {
        all: 'הכל', top: 'חולצות וטופים', bottom: 'מכנסיים וחצאיות', dress: 'שמלות ואוברולים',
        shoes: 'נעליים', outerwear: 'ג׳קטים ומעילים', swimwear: 'בגדי ים', accessory: 'תיקים ואקססוריז',
      },
    },
    en: {
      navOutfitsFull: 'Outfits',
      navOutfitsShort: 'Outfits',
      navNewPill: 'NEW',
      sidebarTitle: 'Outfits & Closet',
      sidebarSubtitle: 'Plan looks by day · auto-pack once',
      hintBannerText: 'Prefer planning what to wear each day with photos? Try Outfits',
      newTripOutfitsCb: 'Set up daily outfits for this trip',
      subTabOutfits: 'Trip Outfits',
      subTabCloset: 'My Closet',
      addOutfitBtn: '+ Add Outfit',
      addGarmentBtn: '+ Add Item',
      addDayBtn: '+ Add Day',
      setDatesHint: 'Set trip dates',
      syncBanner: (u, p, empty) => {
        if (p === 0 && empty > 0) {
          return empty === 1
            ? '1 empty outfit slot ready — pick items from your closet to start planning.'
            : `${empty} empty outfit slots ready — pick items from your closet to start planning.`;
        }
        return empty > 0
          ? `${u} unique ${u === 1 ? 'item' : 'items'} across ${p} planned ${p === 1 ? 'outfit' : 'outfits'} (+${empty} empty) — auto-packed once`
          : `${u} unique ${u === 1 ? 'item' : 'items'} across ${p} ${p === 1 ? 'outfit' : 'outfits'} — auto-deduplicated in your Packing List`;
      },
      viewPackingLink: 'Open Packing List',
      onboardHeadline: 'Photo once. Plan daily looks. Pack each item once.',
      onboardSubtitle: 'Save clothes to your private closet, reuse them across trips, and delete old pieces anytime.',
      onboardMockDay: 'Day 1 · Evening / Restaurant',
      onboardMockTop: 'White Linen Shirt',
      onboardMockBottom: 'Black Satin Skirt',
      onboardMockShoes: 'Tan Flat Sandals',
      onboardMockBadge: 'Auto-packed once ✓',
      onboardPrimaryBtn: 'Upload First Item',
      onboardSampleBtn: 'Preview Sample Looks',
      onboardAddFirstOutfitBtn: '+ Create First Outfit',
      sampleBannerTitle: 'Sample Preview — nothing is saved to your real closet',
      sampleBannerDesc: 'Notice how Black Satin Skirt & Tan Sandals appear in multiple outfits, yet pack only once in your bag.',
      sampleExitBtn: 'Exit Preview',
      dayLabel: (n) => `Day ${n}`,
      addOccasionBtn: '+ Add Outfit',
      quickAddPrefix: 'Quick add:',
      customOccasionBtn: '+ Custom...',
      dayCountPlanned: (p, e) => e > 0 ? `${p} planned · ${e} empty` : `${p} planned`,
      dayCountEmptyOnly: (e) => `${e} empty`,
      pickFromClosetBtn: '+ Pick from Closet',
      emptyOutfitSlot: 'No garments assigned yet',
      occasionPresets: ['Morning / Breakfast', 'Pool / Beach', 'Sightseeing / Casual', 'Evening / Restaurant', 'Business Dinner', 'Travel Day', 'Active / Walk'],
      occasionLabel: 'Outfit / Occasion',
      dayFieldLabel: 'Trip Day',
      travelerFieldLabel: 'Who is it for? (optional)',
      garmentTravelerLabel: 'Who is this item for? (optional)',
      sharedOpt: 'Personal / Unassigned',
      allMembersFilter: 'All members',
      unassignedFilter: 'Unassigned',
      includeUnassignedChip: '+ Unassigned',
      showAllClosetAction: 'Show all closet items',
      notesLabel: 'Notes (optional)',
      notesPlaceholder: 'e.g. Nice restaurant — bring a light wrap for evening...',
      saveBtn: 'Save',
      cancelBtn: 'Cancel',
      createOutfitTitle: 'Add Trip Outfit',
      editOutfitTitle: 'Edit Outfit',
      deleteBtn: 'Delete',
      deleteOutfitTitle: 'Delete Outfit',
      deleteOutfitDesc: (occ, cnt) => cnt > 0
        ? `Delete "${occ}" (${cnt} ${cnt === 1 ? 'item' : 'items'})? Your clothes stay safe in My Closet.`
        : `Delete the empty "${occ}" slot from this trip?`,
      deleteOutfitConfirm: 'Delete this outfit?',
      deleteOutfitPrunePrompt: 'Also remove unpacked items from your packing list if no other outfit uses them?',
      removedNotUsedToast: (name) => `"${name}" is no longer used in any outfit on this trip.`,
      removeFromPackingAction: 'Remove from packing list?',
      removedFromPackingToast: 'Removed from packing list ✓',
      removedFromOutfitUndo: (name, occ) => `Removed "${name}" from ${occ}`,
      undoAction: 'Undo',
      addItemSlotBtn: '+ Add item',
      snapPhotoOrGalleryBtn: 'Add Photo',
      skipBreaksOutfitsToast: (name, n, list) => `Heads up: "${name}" is used in ${n} outfit${n === 1 ? '' : 's'} (${list}) and was marked Skipped`,
      tileSkippedBadge: 'Skipped',
      tileMissingBadge: 'Not in bag',
      tileRestoreBtn: 'Restore',
      tileRestoredToast: (name) => `Restored "${name}" to your packing list ✓`,
      popoverTitle: 'Used in outfits:',
      popoverOpenBtn: 'Open in Outfits',
      usedInOne: (lbl) => `Outfit: ${lbl}`,
      usedInMany: (n) => `Used in ${n} outfits`,
      closetTitle: 'My Private Closet',
      closetSubtitle: 'Photo once, reuse on every trip. Images are auto-optimized and kept completely private.',
      quotaLabel: (n, max) => `${n} / ${max} items`,
      searchClosetPlaceholder: 'Search garments or tags (black, evening, dress)...',
      unusedFilterBtn: 'Unused 6+ months',
      bulkSelectBtn: 'Select / Clean up',
      bulkCancelBtn: 'Done',
      bulkSelectedCount: (n) => `${n} selected`,
      bulkPackBtn: 'Pack to Trip',
      bulkDeleteBtn: 'Delete Selected',
      bulkDeleteTitle: 'Delete Selected Items',
      bulkDeleteDesc: (n, uses) => uses > 0
        ? `Permanently delete ${n} ${n === 1 ? 'item' : 'items'} and their photos? They are currently used in ${uses} ${uses === 1 ? 'outfit' : 'outfits'} and will be removed from those outfits too.`
        : `Permanently delete ${n} ${n === 1 ? 'item' : 'items'} and their photos from My Closet? Past trip history stays safe.`,
      bulkDeleteConfirm: (n) => `Permanently delete ${n} items and their photos from My Closet? (Past trip history stays safe.)`,
      bulkDeletedToast: (n) => `Deleted ${n} items from My Closet ✓`,
      packedToTripToast: (n) => `Synced ${n} ${n === 1 ? 'item' : 'items'} to Packing List ✓`,
      emptyClosetFilter: 'No garments match this filter.',
      addGarmentTitle: 'Add to My Closet',
      editGarmentTitle: 'Edit Garment',
      garmentPhotoLabel: 'Garment Photo (Camera or Gallery)',
      choosePhotoBtn: 'Snap / Choose Photo',
      changePhotoBtn: 'Replace Photo',
      takePhotoBtn: 'Take Photo',
      fromGalleryBtn: 'From Gallery',
      snapToClosetBtn: 'Take Photo',
      snapToOutfitBtn: 'Take Photo',
      autoNamedHint: 'Auto-named — tap to edit',
      autoCatSingular: { top: 'Top', bottom: 'Bottom', dress: 'Dress', shoes: 'Shoes', outerwear: 'Outerwear', swimwear: 'Swimwear', accessory: 'Accessory' },
      compressingMsg: 'Optimizing photo & stripping GPS location...',
      compressedHint: (kb, tkb) => `Optimized privately: ${kb}KB + ${tkb}KB thumb (GPS stripped) ✓`,
      garmentNameLabel: 'Garment Name',
      garmentNamePlaceholder: 'e.g. Black satin skirt, White leather sneakers...',
      garmentCatLabel: 'Category',
      garmentTagsLabel: 'Tags (comma-separated)',
      garmentTagsPlaceholder: 'evening, summer, black, casual',
      savingBtn: 'Saving...',
      garmentSavedToast: 'Saved to My Closet ✓',
      garmentDeletedToast: 'Deleted from My Closet ✓',
      deleteGarmentTitle: 'Delete Garment',
      deleteGarmentDesc: (name, uses) => uses > 0
        ? `"${name}" is currently used in ${uses} ${uses === 1 ? 'outfit' : 'outfits'}. Deleting it will permanently remove it from My Closet and those outfits.`
        : `Permanently delete "${name}" and its photo from My Closet? Past trip history stays safe.`,
      deleteGarmentConfirm: (name) => `Delete "${name}" and its photo from My Closet?`,
      packOneBtn: 'Pack',
      inTripPill: 'In trip ✓',
      lastUsedLabel: (d) => `Used ${d}`,
      neverUsedLabel: 'Not used yet',
      pickerTitle: 'Pick Garments for Outfit',
      pickerTabExisting: 'From My Closet',
      pickerTabQuickNew: '+ Snap / Upload New',
      pickerApplyBtn: (n) => n > 0 ? `Add ${n} to Outfit` : 'Select garments',
      pickerAssignedToast: (n) => `Added ${n} to outfit & synced to Packing List ✓`,
      cats: {
        all: 'All', top: 'Tops', bottom: 'Bottoms', dress: 'Dresses',
        shoes: 'Shoes', outerwear: 'Outerwear', swimwear: 'Swimwear', accessory: 'Bags & Acc.',
      },
    },
    ru: {
      navOutfitsFull: 'Образы',
      navOutfitsShort: 'Образы',
      navNewPill: 'NEW',
      sidebarTitle: 'Образы и гардероб',
      sidebarSubtitle: 'Образы по дням · без дублей в чемодане',
      hintBannerText: 'Хотите планировать образы с фото по дням? Попробуйте Образы',
      newTripOutfitsCb: 'Сразу настроить образы по дням поездки',
      subTabOutfits: 'Образы поездки',
      subTabCloset: 'Мой гардероб',
      addOutfitBtn: '+ Добавить образ',
      addGarmentBtn: '+ Добавить вещь',
      addDayBtn: '+ Добавить день',
      setDatesHint: 'Указать даты',
      syncBanner: (u, p, empty) => {
        if (p === 0 && empty > 0) {
          return empty === 1
            ? 'Есть 1 пустой слот образа — выберите вещи из гардероба или добавьте новую.'
            : `Есть ${empty} пустых слотов образов — выберите вещи из гардероба или добавьте новую.`;
        }
        return empty > 0
          ? `${u} уникальных вещей в ${p} образах (+${empty} пустых) — без дублей в списке`
          : `${u} уникальных вещей в ${p} образах — автоматически без дублей в списке`;
      },
      viewPackingLink: 'К списку вещей',
      onboardHeadline: 'Сфотографируйте один раз. Планируйте по дням. Берите без дублей.',
      onboardSubtitle: 'Сохраняйте вещи в личный гардероб, используйте в любых поездках и удаляйте лишнее в один клик.',
      onboardMockDay: 'День 1 · Вечер / ресторан',
      onboardMockTop: 'Льняная рубашка',
      onboardMockBottom: 'Атласная юбка',
      onboardMockShoes: 'Кожаные сандалии',
      onboardMockBadge: 'Добавится 1 раз ✓',
      onboardPrimaryBtn: 'Загрузить первую вещь',
      onboardSampleBtn: 'Посмотреть пример',
      onboardAddFirstOutfitBtn: '+ Создать первый образ',
      sampleBannerTitle: 'Режим примера — ничего не сохраняется в ваш гардероб',
      sampleBannerDesc: 'Юбка и сандалии используются в нескольких образах, но в чемодане указаны 1 раз.',
      sampleExitBtn: 'Закрыть пример',
      dayLabel: (n) => `День ${n}`,
      addOccasionBtn: '+ Добавить образ',
      quickAddPrefix: 'Быстро добавить:',
      customOccasionBtn: '+ Свой...',
      dayCountPlanned: (p, e) => e > 0 ? `${p} готово · ${e} пуст.` : `${p} готово`,
      dayCountEmptyOnly: (e) => `${e} пуст.`,
      pickFromClosetBtn: '+ Выбрать из гардероба',
      emptyOutfitSlot: 'Вещи пока не выбраны',
      occasionPresets: ['Утро / завтрак', 'Бассейн / пляж', 'Прогулка / город', 'Вечер / ресторан', 'Деловой ужин', 'Дорога / перелёт', 'Спорт'],
      occasionLabel: 'Образ / повод',
      dayFieldLabel: 'День поездки',
      travelerFieldLabel: 'Для кого? (необязательно)',
      garmentTravelerLabel: 'Чья это вещь? (необязательно)',
      sharedOpt: 'Личное',
      allMembersFilter: 'Все',
      unassignedFilter: 'Без привязки',
      includeUnassignedChip: '+ без привязки',
      showAllClosetAction: 'Показать весь гардероб',
      notesLabel: 'Заметка (необязательно)',
      notesPlaceholder: 'Напр.: нарядный ужин, взять кардиган...',
      saveBtn: 'Сохранить',
      cancelBtn: 'Отмена',
      createOutfitTitle: 'Новый образ в поездку',
      editOutfitTitle: 'Редактировать образ',
      deleteBtn: 'Удалить',
      deleteOutfitTitle: 'Удалить образ',
      deleteOutfitDesc: (occ, cnt) => cnt > 0
        ? `Удалить образ «${occ}» (${cnt} вещ.)? Вещи останутся в вашем гардеробе.`
        : `Удалить пустой слот «${occ}» из поездки?`,
      deleteOutfitConfirm: 'Удалить этот образ?',
      deleteOutfitPrunePrompt: 'Удалить из списка вещей то, что больше не используется в других образах?',
      removedNotUsedToast: (name) => `«${name}» больше не используется в образах этой поездки.`,
      removeFromPackingAction: 'Убрать из чемодана?',
      removedFromPackingToast: 'Убрано из списка вещей ✓',
      removedFromOutfitUndo: (name, occ) => `Убрано «${name}» из «${occ}»`,
      undoAction: 'Отменить',
      addItemSlotBtn: '+ Добавить вещь',
      snapPhotoOrGalleryBtn: 'Фото',
      skipBreaksOutfitsToast: (name, n, list) => `Внимание: «${name}» используется в ${n} обр. (${list}) и отмечено как не нужное`,
      tileSkippedBadge: 'Пропущено',
      tileMissingBadge: 'Нет в списке',
      tileRestoreBtn: 'Вернуть',
      tileRestoredToast: (name) => `«${name}» возвращено в список ✓`,
      popoverTitle: 'Используется в образах:',
      popoverOpenBtn: 'Открыть в Образах',
      usedInOne: (lbl) => `Образ: ${lbl}`,
      usedInMany: (n) => `В ${n} образах`,
      closetTitle: 'Мой приватный гардероб',
      closetSubtitle: 'Сфотографируйте один раз и используйте в любых поездках. Фото оптимизируются автоматически и хранятся полностью приватно.',
      quotaLabel: (n, max) => `${n} / ${max} вещей`,
      searchClosetPlaceholder: 'Поиск по названию или тегам (чёрное, вечер)...',
      unusedFilterBtn: 'Не носил 6+ мес.',
      bulkSelectBtn: 'Выбрать / Очистить',
      bulkCancelBtn: 'Готово',
      bulkSelectedCount: (n) => `Выбрано: ${n}`,
      bulkPackBtn: 'В поездку',
      bulkDeleteBtn: 'Удалить выбранное',
      bulkDeleteTitle: 'Удалить выбранные вещи',
      bulkDeleteDesc: (n, uses) => uses > 0
        ? `Удалить навсегда ${n} вещ. и их фото? Они сейчас используются в ${uses} обр. и будут убраны из них.`
        : `Удалить навсегда ${n} вещ. и их фото из гардероба? Прошлые поездки сохранятся.`,
      bulkDeleteConfirm: (n) => `Удалить ${n} вещей и их фото навсегда? (Прошлые поездки сохранятся.)`,
      bulkDeletedToast: (n) => `Удалено из гардероба: ${n} ✓`,
      packedToTripToast: (n) => `Добавлено в список вещей: ${n} ✓`,
      emptyClosetFilter: 'По фильтру ничего не найдено.',
      addGarmentTitle: 'Добавить в гардероб',
      editGarmentTitle: 'Редактировать вещь',
      garmentPhotoLabel: 'Фото вещи (камера или галерея)',
      choosePhotoBtn: 'Снять / выбрать фото',
      changePhotoBtn: 'Заменить фото',
      takePhotoBtn: 'Снять фото',
      fromGalleryBtn: 'Из галереи',
      snapToClosetBtn: 'Снять фото',
      snapToOutfitBtn: 'Снять в образ',
      autoNamedHint: 'Авто-название — можно изменить',
      autoCatSingular: { top: 'Верх', bottom: 'Низ', dress: 'Платье', shoes: 'Обувь', outerwear: 'Куртка', swimwear: 'Купальник', accessory: 'Аксессуар' },
      compressingMsg: 'Оптимизация фото и удаление GPS...',
      compressedHint: (kb, tkb) => `Сжато: ${kb}КБ + превью ${tkb}КБ (без GPS) ✓`,
      garmentNameLabel: 'Название',
      garmentNamePlaceholder: 'Напр.: Чёрная атласная юбка, белые кеды...',
      garmentCatLabel: 'Категория',
      garmentTagsLabel: 'Теги (через запятую)',
      garmentTagsPlaceholder: 'вечер, лето, чёрный, кэжуал',
      savingBtn: 'Сохранение...',
      garmentSavedToast: 'Сохранено в гардероб ✓',
      garmentDeletedToast: 'Удалено из гардероба ✓',
      deleteGarmentTitle: 'Удалить вещь из гардероба',
      deleteGarmentDesc: (name, uses) => uses > 0
        ? `Вещь «${name}» сейчас используется в ${uses} обр. Удаление уберёт её из гардероба и из этих образов.`
        : `Удалить «${name}» и её фото из гардероба навсегда? История прошлых поездок сохранится.`,
      deleteGarmentConfirm: (name) => `Удалить «${name}» и фото из гардероба?`,
      packOneBtn: 'В список',
      inTripPill: 'В поездке ✓',
      lastUsedLabel: (d) => `Исп.: ${d}`,
      neverUsedLabel: 'Ещё не брали',
      pickerTitle: 'Выбор вещей для образа',
      pickerTabExisting: 'Из гардероба',
      pickerTabQuickNew: '+ Новая вещь с фото',
      pickerApplyBtn: (n) => n > 0 ? `Добавить (${n})` : 'Выберите вещи',
      pickerAssignedToast: (n) => `Добавлено в образ и список: ${n} ✓`,
      cats: {
        all: 'Все', top: 'Верх', bottom: 'Низ', dress: 'Платья',
        shoes: 'Обувь', outerwear: 'Верхняя одежда', swimwear: 'Пляж', accessory: 'Сумки и аксес.',
      },
    },
    fr: {
      navOutfitsFull: 'Tenues',
      navOutfitsShort: 'Tenues',
      navNewPill: 'NEW',
      sidebarTitle: 'Tenues & Dressing',
      sidebarSubtitle: 'Looks par jour · sans doublons',
      hintBannerText: 'Envie de planifier vos tenues en photo jour par jour ? Essayez Tenues',
      newTripOutfitsCb: 'Configurer les tenues quotidiennes pour ce voyage',
      subTabOutfits: 'Tenues du voyage',
      subTabCloset: 'Mon dressing',
      addOutfitBtn: '+ Ajouter tenue',
      addGarmentBtn: '+ Ajouter pièce',
      addDayBtn: '+ Ajouter un jour',
      setDatesHint: 'Définir dates',
      syncBanner: (u, p, empty) => {
        if (p === 0 && empty > 0) {
          return empty === 1
            ? '1 créneau de tenue vide prêt — choisissez des vêtements dans votre dressing ou ajoutez-en un.'
            : `${empty} créneaux de tenues vides prêts — choisissez des vêtements dans votre dressing ou ajoutez-en un.`;
        }
        return empty > 0
          ? `${u} pièce(s) unique(s) sur ${p} tenue(s) (+${empty} vide) — sans doublon dans votre valise`
          : `${u} pièce(s) unique(s) sur ${p} tenue(s) — synchronisée(s) sans doublon dans votre liste`;
      },
      viewPackingLink: 'Voir la valise',
      onboardHeadline: 'Photographiez une fois. Planifiez par jour. Emportez sans doublon.',
      onboardSubtitle: 'Enregistrez vos vêtements dans votre dressing privé, réutilisez-les à chaque voyage et supprimez facilement.',
      onboardMockDay: 'Jour 1 · Soirée / Restaurant',
      onboardMockTop: 'Chemise en lin',
      onboardMockBottom: 'Jupe satin noire',
      onboardMockShoes: 'Sandales camel',
      onboardMockBadge: 'En valise 1 seule fois ✓',
      onboardPrimaryBtn: 'Ajouter ma 1re pièce',
      onboardSampleBtn: 'Voir un exemple',
      onboardAddFirstOutfitBtn: '+ Créer une première tenue',
      sampleBannerTitle: 'Aperçu d’exemple — rien n’est enregistré dans votre dressing',
      sampleBannerDesc: 'La jupe et les sandales servent dans plusieurs tenues, mais ne s’ajoutent qu’une fois à la valise.',
      sampleExitBtn: 'Quitter l’exemple',
      dayLabel: (n) => `Jour ${n}`,
      addOccasionBtn: '+ Ajouter tenue',
      quickAddPrefix: 'Ajout rapide :',
      customOccasionBtn: '+ Personnalisé...',
      dayCountPlanned: (p, e) => e > 0 ? `${p} prête(s) · ${e} vide` : `${p} prête(s)`,
      dayCountEmptyOnly: (e) => `${e} vide`,
      pickFromClosetBtn: '+ Choisir au dressing',
      emptyOutfitSlot: 'Aucune pièce sélectionnée',
      occasionPresets: ['Matin / Petit-déj', 'Piscine / Plage', 'Visite / Jour', 'Soirée / Restaurant', 'Dîner d’affaires', 'Trajet', 'Sport'],
      occasionLabel: 'Tenue / Occasion',
      dayFieldLabel: 'Jour du voyage',
      travelerFieldLabel: 'Pour qui ? (facultatif)',
      garmentTravelerLabel: 'À qui est cette pièce ? (facultatif)',
      sharedOpt: 'Personnel',
      allMembersFilter: 'Tous',
      unassignedFilter: 'Non assigné',
      includeUnassignedChip: '+ non assignés',
      showAllClosetAction: 'Afficher tout le dressing',
      notesLabel: 'Note (facultatif)',
      notesPlaceholder: 'Ex. : restaurant chic, prévoir une veste légère...',
      saveBtn: 'Enregistrer',
      cancelBtn: 'Annuler',
      createOutfitTitle: 'Ajouter une tenue',
      editOutfitTitle: 'Modifier la tenue',
      deleteBtn: 'Supprimer',
      deleteOutfitTitle: 'Supprimer la tenue',
      deleteOutfitDesc: (occ, cnt) => cnt > 0
        ? `Supprimer la tenue « ${occ} » (${cnt} pièce(s)) ? Vos vêtements restent dans votre dressing.`
        : `Supprimer le créneau vide « ${occ} » de ce voyage ?`,
      deleteOutfitConfirm: 'Supprimer cette tenue ?',
      deleteOutfitPrunePrompt: 'Retirer aussi de la valise les pièces non utilisées ailleurs ?',
      removedNotUsedToast: (name) => `« ${name} » n’est plus utilisé dans aucune tenue.`,
      removeFromPackingAction: 'Retirer de la valise ?',
      removedFromPackingToast: 'Retiré de la liste ✓',
      removedFromOutfitUndo: (name, occ) => `« ${name} » retiré de ${occ}`,
      undoAction: 'Annuler',
      addItemSlotBtn: '+ Ajouter',
      snapPhotoOrGalleryBtn: 'Photo',
      skipBreaksOutfitsToast: (name, n, list) => `Attention : « ${name} » est utilisé dans ${n} tenue(s) (${list})`,
      tileSkippedBadge: 'Ignoré',
      tileMissingBadge: 'Hors valise',
      tileRestoreBtn: 'Restaurer',
      tileRestoredToast: (name) => `« ${name} » restauré dans la valise ✓`,
      popoverTitle: 'Utilisé dans :',
      popoverOpenBtn: 'Ouvrir dans Tenues',
      usedInOne: (lbl) => `Tenue : ${lbl}`,
      usedInMany: (n) => `Dans ${n} tenues`,
      closetTitle: 'Mon dressing privé',
      closetSubtitle: 'Photographiez une fois, réutilisez pour chaque voyage. Les photos sont optimisées automatiquement et restent entièrement privées.',
      quotaLabel: (n, max) => `${n} / ${max} pièces`,
      searchClosetPlaceholder: 'Rechercher une pièce ou un tag (noir, soirée)...',
      unusedFilterBtn: 'Inutilisé 6+ mois',
      bulkSelectBtn: 'Sélection / Tri',
      bulkCancelBtn: 'Terminé',
      bulkSelectedCount: (n) => `${n} sélectionné(s)`,
      bulkPackBtn: 'Mettre en valise',
      bulkDeleteBtn: 'Supprimer',
      bulkDeleteTitle: 'Supprimer la sélection',
      bulkDeleteDesc: (n, uses) => uses > 0
        ? `Supprimer définitivement ${n} pièce(s) et leurs photos ? Elles sont utilisées dans ${uses} tenue(s) et en seront retirées.`
        : `Supprimer définitivement ${n} pièce(s) et leurs photos ? L’historique des voyages précédents est conservé.`,
      bulkDeleteConfirm: (n) => `Supprimer définitivement ${n} pièce(s) et leurs photos ?`,
      bulkDeletedToast: (n) => `${n} pièce(s) supprimée(s) ✓`,
      packedToTripToast: (n) => `${n} pièce(s) ajoutée(s) à la valise ✓`,
      emptyClosetFilter: 'Aucune pièce ne correspond à ce filtre.',
      addGarmentTitle: 'Ajouter au dressing',
      editGarmentTitle: 'Modifier la pièce',
      garmentPhotoLabel: 'Photo (appareil ou galerie)',
      choosePhotoBtn: 'Prendre / choisir photo',
      changePhotoBtn: 'Changer la photo',
      takePhotoBtn: 'Prendre photo',
      fromGalleryBtn: 'Galerie',
      snapToClosetBtn: 'Prendre photo',
      snapToOutfitBtn: 'Prendre photo',
      autoNamedHint: 'Nom auto — modifiable',
      autoCatSingular: { top: 'Haut', bottom: 'Bas', dress: 'Robe', shoes: 'Chaussures', outerwear: 'Veste', swimwear: 'Maillot', accessory: 'Accessoire' },
      compressingMsg: 'Optimisation de la photo & suppression GPS...',
      compressedHint: (kb, tkb) => `Compressé : ${kb}Ko + miniature ${tkb}Ko (sans GPS) ✓`,
      garmentNameLabel: 'Nom de la pièce',
      garmentNamePlaceholder: 'Ex. : Jupe satin noire, baskets blanches...',
      garmentCatLabel: 'Catégorie',
      garmentTagsLabel: 'Tags (séparés par virgule)',
      garmentTagsPlaceholder: 'soirée, été, noir, casual',
      savingBtn: 'Enregistrement...',
      garmentSavedToast: 'Enregistré dans le dressing ✓',
      garmentDeletedToast: 'Supprimé du dressing ✓',
      deleteGarmentTitle: 'Supprimer du dressing',
      deleteGarmentDesc: (name, uses) => uses > 0
        ? `« ${name} » est actuellement utilisé dans ${uses} tenue(s). Sa suppression le retirera définitivement du dressing et de ces tenues.`
        : `Supprimer définitivement « ${name} » et sa photo ? L’historique des voyages précédents est conservé.`,
      deleteGarmentConfirm: (name) => `Supprimer « ${name} » et sa photo ?`,
      packOneBtn: 'Valise',
      inTripPill: 'En valise ✓',
      lastUsedLabel: (d) => `Utilisé : ${d}`,
      neverUsedLabel: 'Jamais utilisé',
      pickerTitle: 'Choisir des pièces',
      pickerTabExisting: 'Mon dressing',
      pickerTabQuickNew: '+ Nouvelle pièce',
      pickerApplyBtn: (n) => n > 0 ? `Ajouter (${n})` : 'Sélectionner',
      pickerAssignedToast: (n) => `${n} pièce(s) ajoutée(s) & synchronisée(s) ✓`,
      cats: {
        all: 'Tout', top: 'Hauts', bottom: 'Bas', dress: 'Robes',
        shoes: 'Chaussures', outerwear: 'Vestes', swimwear: 'Bain', accessory: 'Sacs & acc.',
      },
    },
    es: {
      navOutfitsFull: 'Looks',
      navOutfitsShort: 'Looks',
      navNewPill: 'NEW',
      sidebarTitle: 'Looks y Armario',
      sidebarSubtitle: 'Planea por día · sin duplicados',
      hintBannerText: '¿Prefieres planear qué vestir cada día con fotos? Prueba Looks',
      newTripOutfitsCb: 'Configurar looks diarios para este viaje',
      subTabOutfits: 'Looks del viaje',
      subTabCloset: 'Mi armario',
      addOutfitBtn: '+ Añadir look',
      addGarmentBtn: '+ Añadir prenda',
      addDayBtn: '+ Añadir día',
      setDatesHint: 'Añadir fechas',
      syncBanner: (u, p, empty) => {
        if (p === 0 && empty > 0) {
          return empty === 1
            ? '1 espacio de look vacío listo — elige prendas de tu armario o añade una nueva.'
            : `${empty} espacios de looks vacíos listos — elige prendas de tu armario o añade una nueva.`;
        }
        return empty > 0
          ? `${u} prenda(s) única(s) en ${p} look(s) (+${empty} vacío) — sin duplicados en tu maleta`
          : `${u} prenda(s) única(s) en ${p} look(s) — sincronizadas sin duplicados en tu equipaje`;
      },
      viewPackingLink: 'Ver lista de equipaje',
      onboardHeadline: 'Fotografía una vez. Planea por día. Empaca sin duplicados.',
      onboardSubtitle: 'Guarda prendas en tu armario privado, reutilízalas en cada viaje y borra lo antiguo cuando quieras.',
      onboardMockDay: 'Día 1 · Noche / Restaurante',
      onboardMockTop: 'Camisa de lino',
      onboardMockBottom: 'Falda satinada',
      onboardMockShoes: 'Sandalias camel',
      onboardMockBadge: 'Empacado 1 vez ✓',
      onboardPrimaryBtn: 'Subir primera prenda',
      onboardSampleBtn: 'Ver looks de ejemplo',
      onboardAddFirstOutfitBtn: '+ Crear primer look',
      sampleBannerTitle: 'Vista de ejemplo — nada se guarda en tu armario real',
      sampleBannerDesc: 'La falda y las sandalias se repiten en varios looks, pero solo aparecen una vez en la maleta.',
      sampleExitBtn: 'Salir del ejemplo',
      dayLabel: (n) => `Día ${n}`,
      addOccasionBtn: '+ Añadir look',
      quickAddPrefix: 'Añadir rápido:',
      customOccasionBtn: '+ Personalizado...',
      dayCountPlanned: (p, e) => e > 0 ? `${p} listo(s) · ${e} vacío` : `${p} listo(s)`,
      dayCountEmptyOnly: (e) => `${e} vacío`,
      pickFromClosetBtn: '+ Elegir del armario',
      emptyOutfitSlot: 'Sin prendas asignadas aún',
      occasionPresets: ['Mañana / Desayuno', 'Piscina / Playa', 'Paseo / Día', 'Noche / Restaurante', 'Cena de negocios', 'Día de viaje', 'Deporte'],
      occasionLabel: 'Look / Ocasión',
      dayFieldLabel: 'Día del viaje',
      travelerFieldLabel: '¿Para quién? (opcional)',
      garmentTravelerLabel: '¿De quién es esta prenda? (opcional)',
      sharedOpt: 'Personal',
      allMembersFilter: 'Todos',
      unassignedFilter: 'Sin asignar',
      includeUnassignedChip: '+ sin asignar',
      showAllClosetAction: 'Mostrar todo el armario',
      notesLabel: 'Nota (opcional)',
      notesPlaceholder: 'Ej.: cena elegante, llevar chaqueta ligera...',
      saveBtn: 'Guardar',
      cancelBtn: 'Cancelar',
      createOutfitTitle: 'Añadir look al viaje',
      editOutfitTitle: 'Editar look',
      deleteBtn: 'Eliminar',
      deleteOutfitTitle: 'Eliminar look',
      deleteOutfitDesc: (occ, cnt) => cnt > 0
        ? `¿Eliminar «${occ}» (${cnt} prenda(s))? Tus prendas siguen guardadas en Mi armario.`
        : `¿Eliminar el espacio vacío «${occ}» de este viaje?`,
      deleteOutfitConfirm: '¿Eliminar este look?',
      deleteOutfitPrunePrompt: '¿Quitar también de la maleta las prendas sin empacar que no estén en otros looks?',
      removedNotUsedToast: (name) => `«${name}» ya no está en ningún look del viaje.`,
      removeFromPackingAction: '¿Quitar de la maleta?',
      removedFromPackingToast: 'Eliminado de la lista ✓',
      removedFromOutfitUndo: (name, occ) => `Se quitó «${name}» de ${occ}`,
      undoAction: 'Deshacer',
      addItemSlotBtn: '+ Añadir prenda',
      snapPhotoOrGalleryBtn: 'Foto',
      skipBreaksOutfitsToast: (name, n, list) => `Aviso: «${name}» está en ${n} look(s) (${list}) y se marcó como no necesario`,
      tileSkippedBadge: 'Omitido',
      tileMissingBadge: 'Sin empacar',
      tileRestoreBtn: 'Restaurar',
      tileRestoredToast: (name) => `«${name}» restaurado a la maleta ✓`,
      popoverTitle: 'Usado en looks:',
      popoverOpenBtn: 'Abrir en Looks',
      usedInOne: (lbl) => `Look: ${lbl}`,
      usedInMany: (n) => `En ${n} looks`,
      closetTitle: 'Mi armario privado',
      closetSubtitle: 'Fotografía una vez y reutiliza en cada viaje. Las fotos se optimizan automáticamente y se mantienen totalmente privadas.',
      quotaLabel: (n, max) => `${n} / ${max} prendas`,
      searchClosetPlaceholder: 'Buscar prenda o etiqueta (negro, noche)...',
      unusedFilterBtn: 'Sin uso 6+ meses',
      bulkSelectBtn: 'Seleccionar / Limpiar',
      bulkCancelBtn: 'Listo',
      bulkSelectedCount: (n) => `${n} seleccionada(s)`,
      bulkPackBtn: 'Añadir al viaje',
      bulkDeleteBtn: 'Eliminar',
      bulkDeleteTitle: 'Eliminar prendas',
      bulkDeleteDesc: (n, uses) => uses > 0
        ? `¿Eliminar permanentemente ${n} prenda(s) y sus fotos? Están en ${uses} look(s) y también se quitarán de ellos.`
        : `¿Eliminar permanentemente ${n} prenda(s) y sus fotos? El historial de viajes anteriores se conserva.`,
      bulkDeleteConfirm: (n) => `¿Eliminar permanentemente ${n} prenda(s) y sus fotos?`,
      bulkDeletedToast: (n) => `${n} prenda(s) eliminada(s) ✓`,
      packedToTripToast: (n) => `${n} prenda(s) sincronizada(s) con tu maleta ✓`,
      emptyClosetFilter: 'Ninguna prenda coincide con este filtro.',
      addGarmentTitle: 'Añadir al armario',
      editGarmentTitle: 'Editar prenda',
      garmentPhotoLabel: 'Foto (cámara o galería)',
      choosePhotoBtn: 'Tomar / elegir foto',
      changePhotoBtn: 'Cambiar foto',
      takePhotoBtn: 'Tomar foto',
      fromGalleryBtn: 'Galería',
      snapToClosetBtn: 'Tomar foto',
      snapToOutfitBtn: 'Tomar foto',
      autoNamedHint: 'Nombre auto — editable',
      autoCatSingular: { top: 'Prenda superior', bottom: 'Prenda inferior', dress: 'Vestido', shoes: 'Calzado', outerwear: 'Abrigo', swimwear: 'Traje de baño', accessory: 'Accesorio' },
      compressingMsg: 'Optimizando foto y quitando GPS...',
      compressedHint: (kb, tkb) => `Comprimido: ${kb}KB + miniatura ${tkb}KB (sin GPS) ✓`,
      garmentNameLabel: 'Nombre de la prenda',
      garmentNamePlaceholder: 'Ej.: Falda satinada negra, zapatillas blancas...',
      garmentCatLabel: 'Categoría',
      garmentTagsLabel: 'Etiquetas (separadas por coma)',
      garmentTagsPlaceholder: 'noche, verano, negro, casual',
      savingBtn: 'Guardando...',
      garmentSavedToast: 'Guardado en mi armario ✓',
      garmentDeletedToast: 'Eliminado del armario ✓',
      deleteGarmentTitle: 'Eliminar prenda',
      deleteGarmentDesc: (name, uses) => uses > 0
        ? `«${name}» está actualmente en ${uses} look(s). Al eliminarla se borrará de tu armario y de esos looks.`
        : `¿Eliminar permanentemente «${name}» y su foto? El historial de viajes anteriores se conserva.`,
      deleteGarmentConfirm: (name) => `¿Eliminar «${name}» y su foto?`,
      packOneBtn: 'Empacar',
      inTripPill: 'En viaje ✓',
      lastUsedLabel: (d) => `Usado: ${d}`,
      neverUsedLabel: 'Sin usar aún',
      pickerTitle: 'Elegir prendas para el look',
      pickerTabExisting: 'Mi armario',
      pickerTabQuickNew: '+ Nueva prenda',
      pickerApplyBtn: (n) => n > 0 ? `Añadir (${n})` : 'Seleccionar',
      pickerAssignedToast: (n) => `${n} prenda(s) añadida(s) y sincronizada(s) ✓`,
      cats: {
        all: 'Todo', top: 'Partes de arriba', bottom: 'Partes de abajo', dress: 'Vestidos',
        shoes: 'Calzado', outerwear: 'Abrigos', swimwear: 'Baño', accessory: 'Bolsos y acc.',
      },
    },
  };

  const CAT_ICONS = {
    top: 'fa-shirt',
    bottom: 'fa-socks',
    dress: 'fa-person-dress',
    shoes: 'fa-shoe-prints',
    outerwear: 'fa-vest',
    swimwear: 'fa-water-ladder',
    accessory: 'fa-bag-shopping',
  };

  const QUICK_OCCASION_ICONS = [
    'fa-mug-saucer',
    'fa-umbrella-beach',
    'fa-person-walking',
    'fa-utensils',
    'fa-briefcase',
  ];

  const DISMISS_HINT_KEY = 'dp_dismiss_outfits_hint_v1';

  const state = {
    subTab: 'outfits', // 'outfits' | 'closet'
    wardrobe: [],
    wardrobeTotal: 0,
    wardrobeMax: 120,
    outfits: [],
    extraDays: 0,
    closetCategory: 'all',
    closetTraveler: 'all',
    closetSearch: '',
    closetUnusedOnly: false,
    outfitTraveler: 'all',
    bulkMode: false,
    bulkSelected: new Set(),
    samplePreviewMode: false,
    showEmptyDaySlots: false,
    // Modals state
    garmentEditId: null,
    pendingPhotoBlobs: null,
    outfitEditId: null,
    pickerOutfitId: null,
    pickerSelected: new Set(),
    pickerCat: 'all',
    pickerTraveler: 'all',
    pickerIncludeUnassigned: true,
    pickerSearch: '',
    pickerTab: 'existing',
    quickPhotoBlobs: null,
    directCameraTarget: null,
    quickCreatingOutfit: false,
    loadedForTripId: null,
    outfitsLoadedOnce: false,
  };

  // =========================================================================
  // UNIFIED VIOLET COLOR TOKENS (Light Mode + Dark Mode)
  // =========================================================================
  function injectOutfitVioletStyles() {
    if (document.getElementById('dp-outfit-violet-tokens')) return;
    const style = document.createElement('style');
    style.id = 'dp-outfit-violet-tokens';
    style.textContent = `
      :root {
        --outfit-primary: #7C3AED;
        --outfit-primary-hover: #6D28D9;
        --outfit-soft-bg: #F5F3FF;
        --outfit-border: #DDD6FE;
        --outfit-text: #5B21B6;
      }
      .dark {
        --outfit-primary: #8B5CF6;
        --outfit-primary-hover: #7C3AED;
        --outfit-soft-bg: rgba(139, 92, 246, 0.14);
        --outfit-border: rgba(167, 139, 250, 0.35);
        --outfit-text: #C4B5FD;
      }
      .dp-v-btn {
        background-color: var(--outfit-primary);
        color: #FFFFFF;
      }
      .dp-v-btn:hover {
        background-color: var(--outfit-primary-hover);
      }
      .dp-v-soft {
        background-color: var(--outfit-soft-bg);
        border: 1px solid var(--outfit-border);
        color: var(--outfit-text);
      }
      .dp-v-pill {
        background-color: var(--outfit-soft-bg);
        border: 1px solid var(--outfit-border);
        color: var(--outfit-text);
      }
      .dp-v-pill-active {
        background-color: var(--outfit-primary) !important;
        border-color: var(--outfit-primary) !important;
        color: #FFFFFF !important;
      }
      .dp-v-text { color: var(--outfit-text); }
      .dp-v-icon { color: var(--outfit-primary); }
      .dp-v-outline-btn {
        background-color: transparent;
        border: 1px solid var(--outfit-border);
        color: var(--outfit-text);
      }
      .dp-v-outline-btn:hover {
        background-color: var(--outfit-soft-bg);
      }
      .dp-line-clamp-2 {
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
        overflow: hidden;
      }
      .dark .dp-garment-img {
        filter: brightness(0.92) contrast(0.98);
      }
      .dark .dp-garment-frame {
        background-color: #1E232D !important;
      }
      @media (max-width: 639px) {
        nav.mc-nav-shell {
          scrollbar-width: none;
          -ms-overflow-style: none;
        }
        nav.mc-nav-shell::-webkit-scrollbar { display: none; }
        nav.mc-nav-shell > .mc-nav-item {
          padding-left: 0.45rem !important;
          padding-right: 0.45rem !important;
          font-size: 11px !important;
          gap: 0.25rem !important;
        }
      }
    `;
    document.head.appendChild(style);
  }

  function isMobileCameraCapable() {
    try {
      return (
        (typeof window !== 'undefined' && window.matchMedia && window.matchMedia('(pointer: coarse)').matches) ||
        /Android|iPhone|iPad|iPod/i.test(navigator.userAgent || '')
      );
    } catch (_) {
      return false;
    }
  }

  function wt(key, ...args) {
    const lang = (typeof currentLang !== 'undefined' && WARDROBE_I18N[currentLang]) ? currentLang : 'en';
    const pack = WARDROBE_I18N[lang] || WARDROBE_I18N.en;
    const v = pack[key] !== undefined ? pack[key] : WARDROBE_I18N.en[key];
    return typeof v === 'function' ? v(...args) : v;
  }

  function catLabel(cat) {
    const map = wt('cats') || WARDROBE_I18N.en.cats;
    return map[cat] || cat;
  }

  function buildAutoGarmentName(category) {
    const map = wt('autoCatSingular') || WARDROBE_I18N.en.autoCatSingular;
    const base = map[category] || catLabel(category) || 'Item';
    const now = new Date();
    const dd = String(now.getDate()).padStart(2, '0');
    const mm = String(now.getMonth() + 1).padStart(2, '0');
    return `${base} · ${dd}/${mm}`;
  }

  function applyAutoNameIfEligible(nameInput, category, hintEl) {
    if (!nameInput) return;
    const val = nameInput.value.trim();
    if (!val || nameInput.dataset.autoGenerated === '1') {
      nameInput.value = buildAutoGarmentName(category);
      nameInput.dataset.autoGenerated = '1';
      if (hintEl) {
        hintEl.textContent = wt('autoNamedHint');
        hintEl.classList.remove('hidden');
      }
    }
  }

  function getAllKnownFamilyMembers() {
    const seen = new Set();
    const list = [];
    const add = (raw) => {
      const name = String(raw || '').trim();
      if (!name || seen.has(name)) return;
      seen.add(name);
      list.push(name);
    };
    if (typeof getTripTravelers === 'function') {
      (getTripTravelers() || []).forEach(tr => add(tr && tr.name));
    }
    (state.wardrobe || []).forEach(w => add(w && w.traveler));
    (state.outfits || []).forEach(o => add(o && o.traveler));
    return list;
  }

  // Unified 100% garment-derived family ownership rule:
  // - Empty outfit slots (0 garments) have NO member pill and appear under All / Unassigned (never stale tags!).
  // - Populated outfits inherit owners from their garments (with checklist item traveler priority so Active Trip & Outfits always match).
  function getOutfitEffectiveOwners(outfit, checklistMap) {
    const garments = (outfit && Array.isArray(outfit.items)) ? outfit.items : [];
    if (garments.length === 0) return [];
    const map = checklistMap || getChecklistItemMapByWardrobeId();
    const seen = new Set();
    const owners = [];
    const add = (raw) => {
      const name = String(raw || '').trim();
      if (!name || seen.has(name)) return;
      seen.add(name);
      owners.push(name);
    };
    garments.forEach(g => {
      if (!g) return;
      const ci = map[g.id];
      const effTrav = (ci && ci.traveler) || g.traveler;
      if (effTrav) add(effTrav);
    });
    if (owners.length === 0 && outfit && outfit.traveler) add(outfit.traveler);
    return owners;
  }

  function travelerDotColor(name) {
    return (typeof getTravelerColor === 'function' && name) ? getTravelerColor(name) : '#7C3AED';
  }

  function esc(s) {
    return (typeof escapeHtml === 'function')
      ? escapeHtml(s)
      : String(s ?? '').replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  function getChecklistItemMapByWardrobeId() {
    const map = {};
    (typeof items !== 'undefined' && Array.isArray(items) ? items : []).forEach(it => {
      if (it && it.wardrobe_item_id) map[it.wardrobe_item_id] = it;
    });
    return map;
  }

  // =========================================================================
  // CLIENT-SIDE CANVAS WEBP COMPRESSION + EXIF GPS STRIPPING
  // =========================================================================
  function loadFileAsImage(file) {
    return new Promise((resolve, reject) => {
      const url = URL.createObjectURL(file);
      const img = new Image();
      img.onload = () => { URL.revokeObjectURL(url); resolve(img); };
      img.onerror = (err) => { URL.revokeObjectURL(url); reject(err); };
      img.src = url;
    });
  }

  function canvasToBlob(canvas, type, quality) {
    return new Promise((resolve) => {
      canvas.toBlob((blob) => resolve(blob), type, quality);
    });
  }

  async function compressImageToWebpPair(file) {
    const img = await loadFileAsImage(file);
    const renderScaled = async (maxEdge, quality, mime) => {
      const scale = Math.min(1, maxEdge / Math.max(img.width, img.height));
      const w = Math.max(1, Math.round(img.width * scale));
      const h = Math.max(1, Math.round(img.height * scale));
      const canvas = document.createElement('canvas');
      canvas.width = w;
      canvas.height = h;
      const ctx = canvas.getContext('2d');
      ctx.fillStyle = '#FFFFFF';
      ctx.fillRect(0, 0, w, h);
      ctx.drawImage(img, 0, 0, w, h);
      return canvasToBlob(canvas, mime, quality);
    };

    let mime = 'image/webp';
    let mainBlob = await renderScaled(1080, 0.75, 'image/webp');
    if (!mainBlob || mainBlob.type !== 'image/webp') {
      mime = 'image/jpeg';
      mainBlob = await renderScaled(1080, 0.78, 'image/jpeg');
    }
    let thumbBlob = await renderScaled(320, 0.70, mime);
    if (!thumbBlob) thumbBlob = mainBlob;
    return {
      mainBlob,
      thumbBlob,
      contentType: mime,
      previewUrl: URL.createObjectURL(thumbBlob),
    };
  }

  async function uploadCompressedPhotoPair(blobs) {
    const meta = await apiRequest('/api/wardrobe/upload-url', {
      method: 'POST',
      body: {
        content_type: blobs.contentType,
        main_size: blobs.mainBlob.size,
        thumb_size: blobs.thumbBlob.size,
      },
    });
    const isSameOrigin = meta.image_upload_url.startsWith('/');
    const putOpts = (blob) => ({
      method: 'PUT',
      headers: { 'Content-Type': blobs.contentType },
      body: blob,
      ...(isSameOrigin ? { credentials: 'same-origin' } : {}),
    });
    const [rMain, rThumb] = await Promise.all([
      fetch(meta.image_upload_url, putOpts(blobs.mainBlob)),
      fetch(meta.thumb_upload_url, putOpts(blobs.thumbBlob)),
    ]);
    if (!rMain.ok || !rThumb.ok) {
      throw new Error('Photo upload failed — please try again.');
    }
    return meta;
  }

  // =========================================================================
  // DATA LOADING & BADGE SYNC
  // =========================================================================
  async function loadWardrobeItems() {
    try {
      const qs = state.closetUnusedOnly ? '?unused_months=6' : '';
      const res = await apiRequest(`/api/wardrobe/items${qs}`);
      state.wardrobe = res.items || [];
      state.wardrobeTotal = res.total_count ?? state.wardrobe.length;
      state.wardrobeMax = res.max_items || 120;
    } catch (_) {}
  }

  async function loadTripOutfits() {
    if (typeof activeTrip === 'undefined' || !activeTrip) {
      state.outfits = [];
      updateOutfitsEntryBadges();
      return;
    }
    try {
      const res = await apiRequest(`/api/trips/${activeTrip.id}/outfits`);
      state.outfits = Array.isArray(res) ? res : [];
      state.loadedForTripId = activeTrip.id;
      state.outfitsLoadedOnce = true;
      if (state.outfits.length > 0) state.samplePreviewMode = false;
    } catch (_) {
      state.outfits = [];
    }
    updateOutfitsEntryBadges();
  }

  async function refreshActiveTripSilent() {
    if (typeof activeTrip === 'undefined' || !activeTrip) return;
    try {
      const detail = await apiRequest(`/api/trips/${activeTrip.id}`);
      activeTrip = detail;
      items = detail.items || [];
      laundryBatches = detail.laundry_batches || [];
      shoppingItems = detail.shopping_items || [];
      if (Array.isArray(trips)) {
        const idx = trips.findIndex(tr => tr.id === detail.id);
        if (idx !== -1 && detail.progress) trips[idx].progress = detail.progress;
      }
      if (typeof renderTripSelector === 'function') renderTripSelector();
      if (typeof renderChecklist === 'function') renderChecklist();
    } catch (_) {}
  }

  async function loadOutfitsSectionData() {
    await Promise.all([loadWardrobeItems(), loadTripOutfits()]);
    renderOutfitsSection();
  }

  function getPopulatedOutfitCount() {
    return state.outfits.filter(o => (o.items || []).length > 0).length;
  }

  function getTripTotalOutfitCount() {
    return state.outfits.length;
  }

  function getLinkedWardrobeIdsInTrip() {
    const set = new Set();
    (typeof items !== 'undefined' && Array.isArray(items) ? items : []).forEach(it => {
      if (it.wardrobe_item_id && it.status !== 'skipped') set.add(it.wardrobe_item_id);
    });
    return set;
  }

  function getTripDayCount() {
    let base = 3;
    if (typeof activeTrip !== 'undefined' && activeTrip && activeTrip.start_date && activeTrip.end_date) {
      const d1 = new Date(activeTrip.start_date + 'T00:00:00');
      const d2 = new Date(activeTrip.end_date + 'T00:00:00');
      const diff = Math.round((d2 - d1) / 86400000) + 1;
      if (diff >= 1 && diff <= 45) base = diff;
    }
    const maxExisting = state.outfits.reduce((m, o) => Math.max(m, o.day_index || 1), 0);
    return Math.max(base, maxExisting, state.extraDays);
  }

  function formatTripDayDate(dayIndex) {
    if (typeof activeTrip === 'undefined' || !activeTrip || !activeTrip.start_date) return '';
    try {
      const base = new Date(activeTrip.start_date + 'T00:00:00');
      base.setDate(base.getDate() + (dayIndex - 1));
      const lang = (typeof currentLang !== 'undefined') ? currentLang : 'en';
      const locale = lang === 'he' ? 'he-IL' : lang === 'ru' ? 'ru-RU' : lang === 'fr' ? 'fr-FR' : lang === 'es' ? 'es-ES' : 'en-GB';
      const wd = new Intl.DateTimeFormat(locale, { weekday: 'short' }).format(base);
      const dd = String(base.getDate()).padStart(2, '0');
      const mm = String(base.getMonth() + 1).padStart(2, '0');
      return `${wd}, ${dd}/${mm}`;
    } catch (_) { return ''; }
  }

  function formatShortDate(iso) {
    if (!iso) return '';
    try {
      const d = new Date(iso);
      return `${String(d.getDate()).padStart(2, '0')}/${String(d.getMonth() + 1).padStart(2, '0')}/${d.getFullYear()}`;
    } catch (_) { return ''; }
  }

  // =========================================================================
  // DOM INJECTION: NAV #2, SIDEBAR ENTRY CARD, NEW TRIP CHECKBOX, MODALS
  // =========================================================================
  function injectNavAndSection() {
    injectOutfitVioletStyles();

    const navShell = document.querySelector('#app-shell nav.mc-nav-shell');
    const navChecklist = document.getElementById('nav-checklist');
    if (navShell && !document.getElementById('nav-outfits')) {
      const btn = document.createElement('button');
      btn.id = 'nav-outfits';
      btn.type = 'button';
      btn.setAttribute('onclick', "switchSection('outfits')");
      btn.className = 'mc-nav-item px-2 sm:px-2.5 py-1.5 text-xs font-semibold whitespace-nowrap flex items-center gap-1.5 shrink-0';
      btn.innerHTML = `
        <i class="fa-solid fa-shirt text-[11px] dp-v-icon"></i>
        <span id="nav-outfits-label-short" class="sm:hidden">${esc(wt('navOutfitsShort'))}</span>
        <span id="nav-outfits-label-full" class="hidden sm:inline">${esc(wt('navOutfitsFull'))}</span>
        <span id="nav-outfits-badge" class="inline-flex items-center px-1.5 py-0.2 rounded-full font-mono text-[9.5px] font-bold dp-v-pill leading-tight">${esc(wt('navNewPill'))}</span>
      `;
      // Position #2: Active Trip -> Outfits -> To Buy -> My Lists -> Templates
      if (navChecklist) {
        navChecklist.insertAdjacentElement('afterend', btn);
      } else {
        navShell.appendChild(btn);
      }
    }

    const presetsMain = document.getElementById('section-presets');
    if (presetsMain && !document.getElementById('section-outfits')) {
      const main = document.createElement('main');
      main.id = 'section-outfits';
      main.className = 'hidden flex-1 max-w-6xl w-full mx-auto px-4 py-5 sm:px-6 space-y-5';
      presetsMain.insertAdjacentElement('afterend', main);
    }

    injectSidebarEntryCard();
    injectNewTripOutfitsCheckbox();
  }

  function injectSidebarEntryCard() {
    if (document.getElementById('rail-outfits-card')) return;
    const nextTimeCard = document.getElementById('rail-next-time-card');
    if (!nextTimeCard) return;

    const card = document.createElement('section');
    card.id = 'rail-outfits-card';
    card.className = 'rounded-2xl p-3 dp-v-soft transition-colors';
    card.innerHTML = `
      <button type="button" onclick="switchSection('outfits')" class="w-full flex items-center justify-between gap-2.5 text-start group focus:outline-none">
        <span class="flex items-center gap-2.5 min-w-0">
          <span class="w-9 h-9 rounded-xl flex items-center justify-center shrink-0 transition-transform group-hover:scale-105" style="background-color:var(--outfit-primary);color:#FFFFFF;">
            <i class="fa-solid fa-shirt text-sm"></i>
          </span>
          <span class="min-w-0">
            <span id="rail-outfits-title" class="block text-xs font-bold text-[var(--text-primary)] truncate">${esc(wt('sidebarTitle'))}</span>
            <span id="rail-outfits-sub" class="block text-[11px] dp-v-text opacity-90 leading-snug mt-0.5">${esc(wt('sidebarSubtitle'))}</span>
          </span>
        </span>
        <span class="flex items-center gap-1.5 shrink-0">
          <span id="rail-outfits-count" class="hidden font-mono text-[10px] font-bold px-2 py-0.5 rounded-full bg-white/80 dark:bg-black/25 dp-v-text tabular-nums">0</span>
          <i class="fa-solid fa-arrow-right rtl:rotate-180 text-[11px] dp-v-text opacity-80 group-hover:translate-x-0.5 rtl:group-hover:-translate-x-0.5 transition-transform"></i>
        </span>
      </button>
    `;
    nextTimeCard.insertAdjacentElement('beforebegin', card);
  }

  function injectNewTripOutfitsCheckbox() {
    if (document.getElementById('trip-setup-outfits-wrap')) return;
    const cloneSec = document.getElementById('trip-clone-section');
    if (!cloneSec) return;

    const wrap = document.createElement('label');
    wrap.id = 'trip-setup-outfits-wrap';
    wrap.className = 'flex items-center gap-2.5 px-3 py-2.5 rounded-xl dp-v-soft cursor-pointer select-none';
    wrap.innerHTML = `
      <input id="trip-setup-outfits-cb" type="checkbox" class="w-4 h-4 rounded accent-[#7C3AED] shrink-0" />
      <span class="flex items-center gap-1.5 text-xs font-semibold text-[var(--text-primary)]">
        <i class="fa-solid fa-shirt text-[11px] dp-v-icon"></i>
        <span id="trip-setup-outfits-label">${esc(wt('newTripOutfitsCb'))}</span>
      </span>
    `;
    cloneSec.insertAdjacentElement('afterend', wrap);
  }

  function updateOutfitsEntryBadges() {
    const navShort = document.getElementById('nav-outfits-label-short');
    const navFull = document.getElementById('nav-outfits-label-full');
    if (navShort) navShort.textContent = wt('navOutfitsShort');
    if (navFull) navFull.textContent = wt('navOutfitsFull');

    const planned = getPopulatedOutfitCount();
    const isBrandNewUser = planned === 0 && state.outfits.length === 0 && state.wardrobeTotal === 0;
    const navBadge = document.getElementById('nav-outfits-badge');
    if (navBadge) {
      if (planned > 0) {
        navBadge.textContent = String(planned);
        navBadge.classList.remove('hidden');
        navBadge.classList.add('inline-flex');
      } else if (isBrandNewUser) {
        navBadge.textContent = wt('navNewPill');
        navBadge.classList.remove('hidden');
        navBadge.classList.add('inline-flex');
      } else {
        navBadge.classList.add('hidden');
        navBadge.classList.remove('inline-flex');
      }
    }

    const railTitle = document.getElementById('rail-outfits-title');
    const railSub = document.getElementById('rail-outfits-sub');
    const railCount = document.getElementById('rail-outfits-count');
    if (railTitle) railTitle.textContent = wt('sidebarTitle');
    if (railSub) railSub.textContent = wt('sidebarSubtitle');
    if (railCount) {
      if (planned > 0) {
        railCount.textContent = String(planned);
        railCount.classList.remove('hidden');
      } else {
        railCount.classList.add('hidden');
      }
    }

    const cbLbl = document.getElementById('trip-setup-outfits-label');
    if (cbLbl) cbLbl.textContent = wt('newTripOutfitsCb');
  }

  function ensureWardrobeModals() {
    if (document.getElementById('wardrobe-garment-modal')) return;

    const wrap = document.createElement('div');
    wrap.id = 'wardrobe-modals-root';
    wrap.innerHTML = `
      <!-- Shared 1-Tap Photo Input (lets iOS/Android choose live Camera OR Photo Library!) -->
      <input id="dpw-direct-camera-input" type="file" accept="image/*" onchange="handleDirectCameraCapture(this)" class="hidden" />

      <!-- Add / Edit Garment Modal -->
      <div id="wardrobe-garment-modal" class="hidden fixed inset-0 z-[75] bg-black/55 backdrop-blur-xs items-center justify-center p-3 sm:p-5" onclick="if(event.target===this) closeGarmentModal()">
        <div class="mc-card w-full max-w-md shadow-2xl overflow-hidden flex flex-col max-h-[92vh]">
          <div class="px-5 py-3.5 border-b border-[var(--border-hairline)] flex items-center justify-between bg-[var(--bg-surface-elevated)]">
            <h3 id="gm-modal-title" class="nordic-serif text-base font-bold text-[var(--text-primary)]"></h3>
            <button type="button" onclick="closeGarmentModal()" class="w-7 h-7 rounded-lg flex items-center justify-center text-[var(--text-muted)] hover:text-[var(--text-primary)]"><i class="fa-solid fa-xmark text-xs"></i></button>
          </div>
          <form onsubmit="submitGarmentForm(event)" class="p-5 space-y-3.5 overflow-y-auto">
            <div>
              <label id="gm-photo-label" class="block text-xs font-semibold text-[var(--text-primary)] mb-1.5"></label>
              <div class="flex items-center gap-3">
                <div id="gm-photo-preview" class="w-20 h-20 rounded-xl bg-[var(--bg-canvas)] border border-dashed border-[var(--border-strong)] flex items-center justify-center overflow-hidden shrink-0 text-[var(--text-faint)]">
                  <i class="fa-solid fa-camera text-lg"></i>
                </div>
                <div class="flex-1 min-w-0 space-y-1.5">
                  <div class="flex flex-wrap items-center gap-2">
                    <label id="gm-camera-label" class="hidden inline-flex items-center gap-1.5 px-3 py-2 rounded-lg dp-v-btn text-xs font-bold cursor-pointer transition-colors shadow-2xs">
                      <i class="fa-solid fa-camera text-[11px]"></i>
                      <span id="gm-camera-btn-text"></span>
                      <input id="gm-camera-input" type="file" accept="image/*" capture="environment" onchange="handleGarmentPhotoFile(this)" class="hidden" />
                    </label>
                    <label class="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg bg-[var(--bg-canvas)] hover:bg-[var(--bg-surface-hover)] border border-[var(--border-hairline)] text-xs font-semibold text-[var(--text-primary)] cursor-pointer transition-colors">
                      <i id="gm-photo-btn-icon" class="fa-solid fa-images text-[11px] dp-v-icon"></i>
                      <span id="gm-photo-btn-text"></span>
                      <input id="gm-photo-input" type="file" accept="image/*" onchange="handleGarmentPhotoFile(this)" class="hidden" />
                    </label>
                  </div>
                  <div id="gm-photo-status" class="text-[11px] text-[var(--text-muted)]"></div>
                </div>
              </div>
            </div>
            <div>
              <div class="flex items-center justify-between gap-2 mb-1">
                <label for="gm-name-input" id="gm-name-label" class="block text-xs font-semibold text-[var(--text-primary)]"></label>
                <span id="gm-autoname-hint" class="hidden text-[10.5px] font-medium dp-v-text"></span>
              </div>
              <input id="gm-name-input" dir="auto" type="text" maxlength="200" oninput="onGarmentNameManualInput('gm')" class="w-full px-3 py-2 rounded-xl bg-[var(--bg-canvas)] border border-[var(--border-hairline)] text-sm text-[var(--text-primary)] focus:outline-none focus:border-[var(--border-strong)]" />
            </div>
            <div class="grid grid-cols-1 sm:grid-cols-2 gap-3">
              <div>
                <label for="gm-cat-select" id="gm-cat-label" class="block text-xs font-semibold text-[var(--text-primary)] mb-1"></label>
                <select id="gm-cat-select" onchange="onGarmentCategoryChange('gm')" class="w-full px-3 py-2 rounded-xl bg-[var(--bg-canvas)] border border-[var(--border-hairline)] text-sm text-[var(--text-primary)] focus:outline-none [&>option]:bg-white dark:[&>option]:bg-[#15181F]"></select>
              </div>
              <div>
                <label for="gm-traveler-select" id="gm-traveler-label" class="block text-xs font-semibold text-[var(--text-primary)] mb-1"></label>
                <select id="gm-traveler-select" class="w-full px-3 py-2 rounded-xl bg-[var(--bg-canvas)] border border-[var(--border-hairline)] text-sm text-[var(--text-primary)] focus:outline-none [&>option]:bg-white dark:[&>option]:bg-[#15181F]"></select>
              </div>
            </div>
            <div>
              <label for="gm-tags-input" id="gm-tags-label" class="block text-xs font-semibold text-[var(--text-primary)] mb-1"></label>
              <input id="gm-tags-input" dir="auto" type="text" maxlength="200" class="w-full px-3 py-2 rounded-xl bg-[var(--bg-canvas)] border border-[var(--border-hairline)] text-sm text-[var(--text-primary)] focus:outline-none focus:border-[var(--border-strong)]" />
            </div>
            <div class="flex items-center justify-end gap-2 pt-2 border-t border-[var(--border-hairline)]">
              <button type="button" id="gm-cancel-btn" onclick="closeGarmentModal()" class="px-3.5 py-2 rounded-xl border border-[var(--border-hairline)] text-xs font-semibold text-[var(--text-muted)]"></button>
              <button type="submit" id="gm-save-btn" class="px-4 py-2 rounded-xl dp-v-btn text-xs font-bold transition-colors"></button>
            </div>
          </form>
        </div>
      </div>

      <!-- Add / Edit Outfit Slot Modal -->
      <div id="wardrobe-outfit-modal" class="hidden fixed inset-0 z-[75] bg-black/55 backdrop-blur-xs items-center justify-center p-3 sm:p-5" onclick="if(event.target===this) closeOutfitModal()">
        <div class="mc-card w-full max-w-md shadow-2xl overflow-hidden flex flex-col">
          <div class="px-5 py-3.5 border-b border-[var(--border-hairline)] flex items-center justify-between bg-[var(--bg-surface-elevated)]">
            <h3 id="om-modal-title" class="nordic-serif text-base font-bold text-[var(--text-primary)]"></h3>
            <button type="button" onclick="closeOutfitModal()" class="w-7 h-7 rounded-lg flex items-center justify-center text-[var(--text-muted)] hover:text-[var(--text-primary)]"><i class="fa-solid fa-xmark text-xs"></i></button>
          </div>
          <form onsubmit="submitOutfitForm(event)" class="p-5 space-y-3.5">
            <div class="grid grid-cols-2 gap-3">
              <div>
                <label for="om-day-input" id="om-day-label" class="block text-xs font-semibold text-[var(--text-primary)] mb-1"></label>
                <select id="om-day-input" required class="w-full px-3 py-2 rounded-xl bg-[var(--bg-canvas)] border border-[var(--border-hairline)] text-sm text-[var(--text-primary)] [&>option]:bg-white dark:[&>option]:bg-[#15181F]"></select>
              </div>
              <div>
                <label for="om-traveler-select" id="om-traveler-label" class="block text-xs font-semibold text-[var(--text-primary)] mb-1"></label>
                <select id="om-traveler-select" class="w-full px-3 py-2 rounded-xl bg-[var(--bg-canvas)] border border-[var(--border-hairline)] text-sm text-[var(--text-primary)] [&>option]:bg-white dark:[&>option]:bg-[#15181F]"></select>
              </div>
            </div>
            <div>
              <label for="om-occasion-input" id="om-occasion-label" class="block text-xs font-semibold text-[var(--text-primary)] mb-1"></label>
              <input id="om-occasion-input" dir="auto" type="text" required maxlength="80" class="w-full px-3 py-2 rounded-xl bg-[var(--bg-canvas)] border border-[var(--border-hairline)] text-sm text-[var(--text-primary)]" />
              <div id="om-occasion-chips" class="flex flex-wrap gap-1.5 mt-2"></div>
            </div>
            <div>
              <label for="om-notes-input" id="om-notes-label" class="block text-xs font-semibold text-[var(--text-primary)] mb-1"></label>
              <input id="om-notes-input" dir="auto" type="text" maxlength="500" class="w-full px-3 py-2 rounded-xl bg-[var(--bg-canvas)] border border-[var(--border-hairline)] text-sm text-[var(--text-primary)]" />
            </div>
            <div class="flex items-center justify-end gap-2 pt-2 border-t border-[var(--border-hairline)]">
              <button type="button" id="om-cancel-btn" onclick="closeOutfitModal()" class="px-3.5 py-2 rounded-xl border border-[var(--border-hairline)] text-xs font-semibold text-[var(--text-muted)]"></button>
              <button type="submit" id="om-save-btn" class="px-4 py-2 rounded-xl dp-v-btn text-xs font-bold transition-colors"></button>
            </div>
          </form>
        </div>
      </div>

      <!-- Closet Multi-Picker Modal -->
      <div id="wardrobe-picker-modal" class="hidden fixed inset-0 z-[75] bg-black/55 backdrop-blur-xs items-center justify-center p-2.5 sm:p-5" onclick="if(event.target===this) closeOutfitPickerModal()">
        <div class="mc-card w-full max-w-2xl shadow-2xl overflow-hidden flex flex-col max-h-[90vh]">
          <div class="px-4 sm:px-5 py-3.5 border-b border-[var(--border-hairline)] flex items-center justify-between gap-2 bg-[var(--bg-surface-elevated)]">
            <div class="min-w-0">
              <h3 id="pk-title" class="nordic-serif text-base font-bold text-[var(--text-primary)] truncate"></h3>
              <p id="pk-subtitle" class="text-[11px] text-[var(--text-muted)] truncate"></p>
            </div>
            <button type="button" onclick="closeOutfitPickerModal()" class="w-7 h-7 rounded-lg flex items-center justify-center text-[var(--text-muted)] hover:text-[var(--text-primary)]"><i class="fa-solid fa-xmark text-xs"></i></button>
          </div>
          <div class="px-4 sm:px-5 pt-3 pb-2 border-b border-[var(--border-hairline)] flex flex-wrap items-center justify-between gap-2">
            <div class="inline-flex rounded-lg bg-[var(--bg-canvas)] border border-[var(--border-hairline)] p-0.5">
              <button type="button" id="pk-tab-existing" onclick="switchPickerTab('existing')" class="px-3 py-1 rounded-md text-xs font-semibold"></button>
              <button type="button" id="pk-tab-quicknew" onclick="switchPickerTab('quicknew')" class="px-3 py-1 rounded-md text-xs font-semibold"></button>
            </div>
          </div>
          <div id="pk-body" class="p-4 sm:p-5 overflow-y-auto flex-1"></div>
          <div id="pk-footer" class="px-4 sm:px-5 py-3 border-t border-[var(--border-hairline)] bg-[var(--bg-surface)] flex items-center justify-end gap-2">
            <button type="button" id="pk-cancel-btn" onclick="closeOutfitPickerModal()" class="px-3.5 py-2 rounded-xl border border-[var(--border-hairline)] text-xs font-semibold text-[var(--text-muted)]"></button>
            <button type="button" id="pk-apply-btn" onclick="applyOutfitPickerSelection()" class="px-4 py-2 rounded-xl dp-v-btn text-xs font-bold disabled:opacity-40 transition-colors"></button>
          </div>
        </div>
      </div>

      <!-- Full Photo Zoom Lightbox -->
      <div id="wardrobe-lightbox" class="hidden fixed inset-0 z-[85] bg-black/80 backdrop-blur-sm items-center justify-center p-4" onclick="closeWardrobeLightbox()">
        <div class="relative max-w-2xl w-full flex flex-col items-center gap-3" onclick="event.stopPropagation()">
          <button type="button" onclick="closeWardrobeLightbox()" class="self-end w-9 h-9 rounded-full bg-white/15 hover:bg-white/25 text-white flex items-center justify-center"><i class="fa-solid fa-xmark"></i></button>
          <img id="wardrobe-lightbox-img" src="" alt="" class="max-h-[76vh] w-auto rounded-2xl shadow-2xl border border-white/15 bg-white object-contain" />
          <div id="wardrobe-lightbox-caption" class="text-sm font-semibold text-white text-center"></div>
        </div>
      </div>

      <!-- Interactive Popover for "Used in X outfits" pill on Active Trip -->
      <div id="wardrobe-refs-popover" class="hidden fixed z-[80] mc-card shadow-2xl p-3 w-64 max-w-[90vw] space-y-2" style="border-color:var(--outfit-border);">
        <div class="flex items-center justify-between gap-2">
          <span id="wrp-title" class="text-[11px] font-bold dp-v-text flex items-center gap-1.5"><i class="fa-solid fa-shirt text-[10px]"></i><span></span></span>
          <button type="button" onclick="closeWardrobeRefsPopover()" class="w-5 h-5 rounded text-[var(--text-faint)] hover:text-[var(--text-primary)] flex items-center justify-center"><i class="fa-solid fa-xmark text-[10px]"></i></button>
        </div>
        <div id="wrp-list" class="space-y-1 text-xs text-[var(--text-primary)]"></div>
        <button type="button" id="wrp-open-btn" onclick="closeWardrobeRefsPopover(); switchWardrobeSubTab('outfits'); switchSection('outfits');" class="w-full py-1.5 rounded-lg dp-v-soft text-[11px] font-bold flex items-center justify-center gap-1.5 hover:opacity-90 transition-opacity">
          <span id="wrp-open-label"></span>
          <i class="fa-solid fa-arrow-right rtl:rotate-180 text-[10px]"></i>
        </button>
      </div>

      <!-- Non-blocking prompt bar when removing a garment from its last outfit -->
      <div id="wardrobe-prune-bar" class="hidden fixed bottom-20 left-1/2 -translate-x-1/2 z-[78] mc-card shadow-2xl px-4 py-2.5 flex items-center gap-3 max-w-[92vw]" style="border-color:var(--outfit-border);">
        <span id="wardrobe-prune-text" class="text-xs font-medium text-[var(--text-primary)]"></span>
        <button type="button" id="wardrobe-prune-action" class="px-3 py-1 rounded-lg dp-v-btn text-xs font-bold whitespace-nowrap"></button>
        <button type="button" onclick="dismissWardrobePruneBar()" class="text-[var(--text-muted)] hover:text-[var(--text-primary)]"><i class="fa-solid fa-xmark text-xs"></i></button>
      </div>
    `;
    document.body.appendChild(wrap);

    document.addEventListener('click', (ev) => {
      const pop = document.getElementById('wardrobe-refs-popover');
      if (pop && !pop.classList.contains('hidden') && !pop.contains(ev.target)) {
        pop.classList.add('hidden');
      }
    });
  }

  window.openWardrobeLightbox = function (url, caption) {
    if (!url) return;
    ensureWardrobeModals();
    document.getElementById('wardrobe-lightbox-img').src = url;
    document.getElementById('wardrobe-lightbox-caption').textContent = caption || '';
    const lb = document.getElementById('wardrobe-lightbox');
    lb.classList.remove('hidden');
    lb.classList.add('flex');
  };

  window.closeWardrobeLightbox = function () {
    const lb = document.getElementById('wardrobe-lightbox');
    if (lb) { lb.classList.add('hidden'); lb.classList.remove('flex'); }
  };

  window.closeWardrobeRefsPopover = function () {
    const pop = document.getElementById('wardrobe-refs-popover');
    if (pop) pop.classList.add('hidden');
  };

  function openWardrobeRefsPopover(anchorEl, itemName, refs) {
    ensureWardrobeModals();
    const pop = document.getElementById('wardrobe-refs-popover');
    document.querySelector('#wrp-title span').textContent = wt('popoverTitle');
    document.getElementById('wrp-open-label').textContent = wt('popoverOpenBtn');
    const listEl = document.getElementById('wrp-list');
    listEl.innerHTML = refs.map(r => `
      <div class="flex items-center gap-2 px-2 py-1 rounded-lg bg-[var(--bg-canvas)] border border-[var(--border-hairline)]">
        <span class="w-5 h-5 rounded-md dp-v-soft font-mono text-[10px] font-bold inline-flex items-center justify-center shrink-0">${r.day_index}</span>
        <span dir="auto" class="truncate font-medium">${esc(wt('dayLabel', r.day_index))} · ${esc(r.occasion)}</span>
      </div>
    `).join('');

    pop.classList.remove('hidden');
    const rect = anchorEl.getBoundingClientRect();
    const pw = pop.offsetWidth || 256;
    const ph = pop.offsetHeight || 160;
    let left = Math.max(12, Math.min(window.innerWidth - pw - 12, rect.left));
    let top = rect.bottom + 6;
    if (top + ph > window.innerHeight - 12) top = Math.max(12, rect.top - ph - 6);
    pop.style.left = `${left}px`;
    pop.style.top = `${top}px`;
  }

  let _pruneTimer = null;
  window.dismissWardrobePruneBar = function () {
    const bar = document.getElementById('wardrobe-prune-bar');
    if (bar) bar.classList.add('hidden');
    if (_pruneTimer) { clearTimeout(_pruneTimer); _pruneTimer = null; }
  };

  function showWardrobePruneBar(garmentName, checklistItemId) {
    ensureWardrobeModals();
    const bar = document.getElementById('wardrobe-prune-bar');
    document.getElementById('wardrobe-prune-text').textContent = wt('removedNotUsedToast', garmentName);
    const btn = document.getElementById('wardrobe-prune-action');
    btn.textContent = wt('removeFromPackingAction');
    btn.onclick = async () => {
      dismissWardrobePruneBar();
      try {
        await apiRequest(`/api/items/${checklistItemId}`, { method: 'DELETE' });
        await refreshActiveTripSilent();
        if (typeof showToast === 'function') showToast(wt('removedFromPackingToast'));
      } catch (_) {}
    };
    bar.classList.remove('hidden');
    if (_pruneTimer) clearTimeout(_pruneTimer);
    _pruneTimer = setTimeout(dismissWardrobePruneBar, 8000);
  }

  window.dismissOutfitsChecklistHint = function () {
    try { localStorage.setItem(DISMISS_HINT_KEY, '1'); } catch (_) {}
    const el = document.getElementById('dp-outfits-checklist-hint');
    if (el) el.remove();
  };

  window.toggleSampleOutfitPreview = function (enable) {
    state.samplePreviewMode = !!enable;
    state.subTab = 'outfits';
    renderOutfitsSection();
  };

  // =========================================================================
  // VISUAL ONBOARDING EMPTY STATE + TEMPORARY IN-MEMORY SAMPLE PREVIEW
  // =========================================================================
  function renderVisualOnboardingCard(hasClosetItems) {
    const mockTile = (icon, label, tint) => `
      <div class="rounded-xl bg-[var(--bg-surface)] border border-[var(--border-hairline)] p-2 flex flex-col items-center gap-1.5">
        <div class="w-full aspect-square rounded-lg flex items-center justify-center" style="background:${tint};">
          <i class="fa-solid ${icon} text-2xl sm:text-3xl dp-v-text opacity-80"></i>
        </div>
        <span class="text-[11px] font-semibold text-[var(--text-primary)] text-center dp-line-clamp-2 leading-tight">${esc(label)}</span>
      </div>
    `;

    return `
      <div class="mc-card overflow-hidden" style="border-color:var(--outfit-border);">
        <div class="p-6 sm:p-8 grid grid-cols-1 lg:grid-cols-12 gap-6 items-center">
          <!-- Left: Clear Value Prop & Primary Violet Actions -->
          <div class="lg:col-span-6 space-y-4 text-start">
            <span class="inline-flex items-center gap-1.5 px-2.5 py-1 rounded-full text-[11px] font-bold dp-v-pill">
              <i class="fa-solid fa-shirt text-[10px]"></i>
              <span>${esc(wt('sidebarTitle'))}</span>
            </span>
            <div class="space-y-2">
              <h2 class="nordic-serif text-xl sm:text-2xl font-bold text-[var(--text-primary)] leading-snug">${esc(wt('onboardHeadline'))}</h2>
              <p class="text-xs sm:text-sm text-[var(--text-muted)] leading-relaxed">${esc(wt('onboardSubtitle'))}</p>
            </div>
            <div class="flex flex-wrap items-center gap-2.5 pt-1">
              ${hasClosetItems
                ? `<button type="button" onclick="openOutfitModal(null, 1)" class="px-4 py-2.5 rounded-xl dp-v-btn text-xs sm:text-sm font-bold inline-flex items-center gap-2 shadow-sm transition-colors"><i class="fa-solid fa-plus text-xs"></i><span>${esc(wt('onboardAddFirstOutfitBtn'))}</span></button>`
                : `<button type="button" onclick="${isMobileCameraCapable() ? 'triggerDirectCameraToCloset()' : 'openGarmentModal(null)'}" class="px-4 py-2.5 rounded-xl dp-v-btn text-xs sm:text-sm font-bold inline-flex items-center gap-2 shadow-sm transition-colors"><i class="fa-solid fa-camera text-xs"></i><span>${esc(wt('onboardPrimaryBtn'))}</span></button>`
              }
              <button type="button" onclick="toggleSampleOutfitPreview(true)" class="px-4 py-2.5 rounded-xl dp-v-outline-btn text-xs sm:text-sm font-semibold inline-flex items-center gap-1.5 transition-colors">
                <i class="fa-regular fa-eye text-xs"></i>
                <span>${esc(wt('onboardSampleBtn'))}</span>
              </button>
            </div>
          </div>

          <!-- Right: Lightweight Illustrative Day 1 Preview Mockup -->
          <div class="lg:col-span-6">
            <div class="rounded-2xl p-4 dp-v-soft space-y-3 shadow-xs">
              <div class="flex items-center justify-between gap-2">
                <div class="flex items-center gap-2">
                  <span class="w-6 h-6 rounded-lg dp-v-btn font-mono text-xs font-bold inline-flex items-center justify-center">1</span>
                  <span class="text-xs sm:text-sm font-bold text-[var(--text-primary)]">${esc(wt('onboardMockDay'))}</span>
                </div>
                <span class="px-2 py-0.5 rounded-full text-[10.5px] font-bold bg-[#EEF6F1] dark:bg-[#22C55E]/15 text-[#2F5D46] dark:text-[#4ADE80] border border-[#9ECDB2]/70 dark:border-[#22C55E]/30">${esc(wt('onboardMockBadge'))}</span>
              </div>
              <div class="grid grid-cols-3 gap-2.5">
                ${mockTile('fa-shirt', wt('onboardMockTop'), 'rgba(124,58,237,0.08)')}
                ${mockTile('fa-person-dress', wt('onboardMockBottom'), 'rgba(124,58,237,0.12)')}
                ${mockTile('fa-shoe-prints', wt('onboardMockShoes'), 'rgba(124,58,237,0.08)')}
              </div>
            </div>
          </div>
        </div>
      </div>
    `;
  }

  function renderSamplePreviewBody() {
    const sampleTile = (icon, name, badge) => `
      <div class="rounded-xl bg-[var(--bg-surface)] border border-[var(--border-hairline)] overflow-hidden flex flex-col">
        <div class="aspect-square w-full dp-v-soft border-0 flex items-center justify-center relative">
          <i class="fa-solid ${icon} text-3xl dp-v-text opacity-80"></i>
          ${badge ? `<span class="absolute bottom-1.5 inset-x-1.5 text-center px-1.5 py-0.5 rounded-md text-[9.5px] font-bold dp-v-btn shadow-2xs truncate">${esc(badge)}</span>` : ''}
        </div>
        <div class="px-2 py-1.5 text-[11px] font-semibold text-[var(--text-primary)] text-center dp-line-clamp-2 leading-tight">${esc(name)}</div>
      </div>
    `;

    const topN = wt('onboardMockTop');
    const botN = wt('onboardMockBottom');
    const shoN = wt('onboardMockShoes');
    const presets = wt('occasionPresets') || WARDROBE_I18N.en.occasionPresets;
    const x2Lbl = wt('dayCountPlanned', 2, 0);
    const x3Lbl = wt('dayCountPlanned', 3, 0);

    return `
      <div class="rounded-2xl p-4 dp-v-soft flex flex-wrap items-center justify-between gap-3">
        <div class="space-y-0.5 min-w-0">
          <div class="text-xs sm:text-sm font-bold text-[var(--text-primary)] flex items-center gap-1.5">
            <i class="fa-solid fa-sparkles dp-v-icon"></i>
            <span>${esc(wt('sampleBannerTitle'))}</span>
          </div>
          <p class="text-xs dp-v-text opacity-90">${esc(wt('sampleBannerDesc'))}</p>
        </div>
        <div class="flex flex-wrap items-center gap-2 shrink-0">
          <button type="button" onclick="toggleSampleOutfitPreview(false); openGarmentModal(null);" class="px-3.5 py-2 rounded-xl dp-v-btn text-xs font-bold shadow-xs">${esc(wt('onboardPrimaryBtn'))}</button>
          <button type="button" onclick="toggleSampleOutfitPreview(false)" class="px-3 py-2 rounded-xl bg-[var(--bg-surface)] border border-[var(--border-hairline)] text-xs font-semibold text-[var(--text-muted)] hover:text-[var(--text-primary)]">${esc(wt('sampleExitBtn'))}</button>
        </div>
      </div>

      <div class="rounded-xl px-4 py-2.5 dp-v-soft flex items-center gap-2 text-xs font-semibold">
        <i class="fa-solid fa-circle-check dp-v-icon"></i>
        <span>${esc(wt('syncBanner', 3, 3, 0))}</span>
      </div>

      <div class="space-y-4">
        <section class="mc-card overflow-hidden">
          <div class="px-4 py-2.5 bg-[var(--bg-surface-elevated)] border-b border-[var(--border-hairline)] flex items-center gap-2">
            <span class="w-6 h-6 rounded-lg dp-v-btn font-mono text-xs font-bold inline-flex items-center justify-center">1</span>
            <h3 class="nordic-serif text-sm font-bold text-[var(--text-primary)]">${esc(wt('dayLabel', 1))}</h3>
            <span class="text-[10.5px] font-semibold px-2 py-0.5 rounded-full dp-v-pill">${esc(wt('dayCountPlanned', 2, 0))}</span>
          </div>
          <div class="p-3.5 sm:p-4 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
            <div class="rounded-xl bg-[var(--bg-canvas)] border border-[var(--border-hairline)] p-3 space-y-2.5">
              <div class="text-xs sm:text-sm font-bold text-[var(--text-primary)]">${esc(presets[0] || 'Morning / Breakfast')}</div>
              <div class="grid grid-cols-2 sm:grid-cols-3 gap-2">
                ${sampleTile('fa-shirt', topN, x2Lbl)}
                ${sampleTile('fa-shoe-prints', shoN, x3Lbl)}
              </div>
            </div>
            <div class="rounded-xl bg-[var(--bg-canvas)] border border-[var(--border-hairline)] p-3 space-y-2.5">
              <div class="text-xs sm:text-sm font-bold text-[var(--text-primary)]">${esc(presets[3] || 'Evening / Restaurant')}</div>
              <div class="grid grid-cols-2 sm:grid-cols-3 gap-2">
                ${sampleTile('fa-person-dress', botN, x2Lbl)}
                ${sampleTile('fa-shoe-prints', shoN, x3Lbl)}
              </div>
            </div>
          </div>
        </section>

        <section class="mc-card overflow-hidden">
          <div class="px-4 py-2.5 bg-[var(--bg-surface-elevated)] border-b border-[var(--border-hairline)] flex items-center gap-2">
            <span class="w-6 h-6 rounded-lg dp-v-btn font-mono text-xs font-bold inline-flex items-center justify-center">2</span>
            <h3 class="nordic-serif text-sm font-bold text-[var(--text-primary)]">${esc(wt('dayLabel', 2))}</h3>
            <span class="text-[10.5px] font-semibold px-2 py-0.5 rounded-full dp-v-pill">${esc(wt('dayCountPlanned', 1, 0))}</span>
          </div>
          <div class="p-3.5 sm:p-4 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
            <div class="rounded-xl bg-[var(--bg-canvas)] border border-[var(--border-hairline)] p-3 space-y-2.5">
              <div class="text-xs sm:text-sm font-bold text-[var(--text-primary)]">${esc(presets[2] || 'Sightseeing / Casual')}</div>
              <div class="grid grid-cols-2 sm:grid-cols-3 gap-2">
                ${sampleTile('fa-shirt', topN, x2Lbl)}
                ${sampleTile('fa-person-dress', botN, x2Lbl)}
                ${sampleTile('fa-shoe-prints', shoN, x3Lbl)}
              </div>
            </div>
          </div>
        </section>
      </div>
    `;
  }

  // =========================================================================
  // MAIN SECTION RENDERER (Trip Outfits | My Closet)
  // =========================================================================
  window.switchWardrobeSubTab = function (sub) {
    state.subTab = sub === 'closet' ? 'closet' : 'outfits';
    state.bulkMode = false;
    state.bulkSelected.clear();
    renderOutfitsSection();
  };

  function renderOutfitsSection() {
    const el = document.getElementById('section-outfits');
    if (!el) return;
    updateOutfitsEntryBadges();

    const isCloset = state.subTab === 'closet';
    const tripTitle = (typeof activeTrip !== 'undefined' && activeTrip) ? activeTrip.title : '';
    const plannedCount = getPopulatedOutfitCount();

    const topBar = `
      <div class="flex flex-wrap items-center justify-between gap-3">
        <div class="flex flex-wrap items-center gap-2.5">
          <div class="inline-flex items-center p-1 rounded-xl bg-[var(--bg-surface)] border border-[var(--border-hairline)] shadow-2xs">
            <button type="button" onclick="switchWardrobeSubTab('outfits')" class="px-3.5 py-1.5 rounded-lg text-xs font-bold transition-colors inline-flex items-center gap-1.5 ${!isCloset ? 'dp-v-btn shadow-xs' : 'text-[var(--text-muted)] hover:text-[var(--text-primary)]'}">
              <i class="fa-solid fa-calendar-day text-[11px]"></i>
              <span>${esc(wt('subTabOutfits'))}</span>
              ${plannedCount > 0 ? `<span class="font-mono text-[10px] px-1.5 py-0.2 rounded-full ${!isCloset ? 'bg-white/20 text-white' : 'bg-[var(--bg-surface-elevated)]'} tabular-nums">${plannedCount}</span>` : ''}
            </button>
            <button type="button" onclick="switchWardrobeSubTab('closet')" class="px-3.5 py-1.5 rounded-lg text-xs font-bold transition-colors inline-flex items-center gap-1.5 ${isCloset ? 'dp-v-btn shadow-xs' : 'text-[var(--text-muted)] hover:text-[var(--text-primary)]'}">
              <i class="fa-solid fa-shirt text-[11px]"></i>
              <span>${esc(wt('subTabCloset'))}</span>
              <span class="font-mono text-[10px] px-1.5 py-0.2 rounded-full ${isCloset ? 'bg-white/20 text-white' : 'bg-[var(--bg-surface-elevated)]'} tabular-nums">${state.wardrobeTotal}</span>
            </button>
          </div>
          ${!isCloset && tripTitle ? `<span class="text-xs font-medium text-[var(--text-muted)] hidden sm:inline">· <span dir="auto">${esc(tripTitle)}</span></span>` : ''}
          ${!isCloset && typeof activeTrip !== 'undefined' && activeTrip && !activeTrip.start_date ? `<button type="button" onclick="openTripModal('edit')" class="text-[11px] font-semibold dp-v-text hover:underline inline-flex items-center gap-1"><i class="fa-regular fa-calendar text-[10px]"></i><span>${esc(wt('setDatesHint'))}</span></button>` : ''}
        </div>
        <div class="flex items-center gap-2 w-full sm:w-auto">
          ${!isCloset
            ? `<button type="button" onclick="openOutfitModal(null, 1)" class="w-full sm:w-auto justify-center px-3.5 py-2.5 sm:py-2 rounded-xl dp-v-btn text-xs font-bold inline-flex items-center gap-1.5 shadow-xs transition-colors">${esc(wt('addOutfitBtn'))}</button>`
            : `${isMobileCameraCapable() ? `<button type="button" onclick="triggerDirectCameraToCloset()" class="flex-1 sm:flex-none justify-center px-3 py-2.5 sm:py-2 rounded-xl dp-v-outline-btn text-xs font-bold inline-flex items-center gap-1.5 transition-colors"><i class="fa-solid fa-camera text-[11px]"></i><span>${esc(wt('snapPhotoOrGalleryBtn'))}</span></button>` : ''}
               <button type="button" onclick="openGarmentModal(null)" class="flex-1 sm:flex-none justify-center px-3.5 py-2.5 sm:py-2 rounded-xl dp-v-btn text-xs font-bold inline-flex items-center gap-1.5 shadow-xs transition-colors">${esc(wt('addGarmentBtn'))}</button>`
          }
        </div>
      </div>
    `;

    el.innerHTML = topBar + (isCloset ? renderClosetBodyHtml() : renderTripOutfitsBodyHtml());
    refreshMobileScrollFades();
  }

  function renderTripOutfitsBodyHtml() {
    if (typeof activeTrip === 'undefined' || !activeTrip) {
      return renderVisualOnboardingCard(state.wardrobeTotal > 0);
    }

    if (state.samplePreviewMode) {
      return renderSamplePreviewBody();
    }

    // Visual onboarding when user has 0 outfits on this trip (unless showing day slots after New Trip checkbox)
    const emptyOnboardHtml = state.outfits.length === 0 ? renderVisualOnboardingCard(state.wardrobeTotal > 0) : '';
    if (state.outfits.length === 0 && !state.showEmptyDaySlots) {
      return emptyOnboardHtml;
    }

    const checklistMap = getChecklistItemMapByWardrobeId();
    const members = getAllKnownFamilyMembers();
    const visibleOutfits = state.outfits.filter(o => {
      if (state.outfitTraveler === 'all') return true;
      const owners = getOutfitEffectiveOwners(o, checklistMap);
      if (state.outfitTraveler === '__unassigned__') return owners.length === 0;
      return owners.includes(state.outfitTraveler);
    });

    const populatedCount = visibleOutfits.filter(o => (o.items || []).length > 0).length;
    const emptyCount = visibleOutfits.length - populatedCount;
    const uniqueGarmentIds = new Set();
    visibleOutfits.forEach(o => (o.items || []).forEach(g => uniqueGarmentIds.add(g.id)));

    const syncStrip = state.outfits.length > 0 ? `
      <div class="rounded-xl dp-v-soft px-4 py-2.5 flex flex-wrap items-center justify-between gap-2 text-xs">
        <span class="flex items-center gap-2 font-medium">
          <i class="fa-solid ${populatedCount > 0 ? 'fa-circle-check' : 'fa-shirt'} dp-v-icon"></i>
          <span>${esc(wt('syncBanner', uniqueGarmentIds.size, populatedCount, emptyCount))}</span>
        </span>
        <button type="button" onclick="switchSection('checklist')" class="font-bold dp-v-text hover:underline inline-flex items-center gap-1">
          <span>${esc(wt('viewPackingLink'))}</span>
          <i class="fa-solid fa-arrow-right rtl:rotate-180 text-[10px]"></i>
        </button>
      </div>
    ` : '';

    const outfitMemberBar = members.length > 0 ? `
      <div class="flex flex-wrap items-center gap-1.5">
        <button type="button" onclick="setOutfitTraveler('all')" class="px-2.5 py-1 rounded-full text-[11px] font-semibold border transition-colors ${state.outfitTraveler === 'all' ? 'dp-v-pill-active' : 'bg-[var(--bg-surface)] text-[var(--text-muted)] border-[var(--border-hairline)] hover:text-[var(--text-primary)]'}">${esc(wt('allMembersFilter'))}</button>
        ${members.map(m => `
          <button type="button" onclick="setOutfitTraveler('${esc(m).replace(/'/g, "\\'")}')" class="px-2.5 py-1 rounded-full text-[11px] font-semibold border inline-flex items-center gap-1.5 transition-colors ${state.outfitTraveler === m ? 'dp-v-pill-active' : 'bg-[var(--bg-surface)] text-[var(--text-muted)] border-[var(--border-hairline)] hover:text-[var(--text-primary)]'}">
            <span class="w-1.5 h-1.5 rounded-full" style="background-color:${state.outfitTraveler === m ? '#FFFFFF' : travelerDotColor(m)}"></span>
            <span dir="auto">${esc(m)}</span>
          </button>
        `).join('')}
        <button type="button" onclick="setOutfitTraveler('__unassigned__')" class="px-2.5 py-1 rounded-full text-[11px] font-semibold border transition-colors ${state.outfitTraveler === '__unassigned__' ? 'dp-v-pill-active' : 'bg-[var(--bg-surface)] text-[var(--text-muted)] border-[var(--border-hairline)] hover:text-[var(--text-primary)]'}">${esc(wt('unassignedFilter'))}</button>
      </div>
    ` : '';

    const totalDays = getTripDayCount();
    const byDay = {};
    for (let d = 1; d <= totalDays; d++) byDay[d] = [];
    visibleOutfits.forEach(o => {
      const d = Math.max(1, o.day_index || 1);
      if (!byDay[d]) byDay[d] = [];
      byDay[d].push(o);
    });

    const quickPresets = (wt('occasionPresets') || []).slice(0, 5);

    const daysHtml = Object.keys(byDay).map(Number).sort((a, b) => a - b).map(dayNum => {
      const slots = byDay[dayNum];
      const dateStr = formatTripDayDate(dayNum);
      const dayPop = slots.filter(o => (o.items || []).length > 0).length;
      const dayEmpty = slots.length - dayPop;
      const countBadge = slots.length > 0
        ? (dayPop > 0 ? wt('dayCountPlanned', dayPop, dayEmpty) : wt('dayCountEmptyOnly', dayEmpty))
        : '';

      const quickChipsHtml = quickPresets.map((label, idx) => {
        const ic = QUICK_OCCASION_ICONS[idx] || 'fa-plus';
        return `<button type="button" onclick="quickCreateDayOccasion(${dayNum}, '${esc(label).replace(/'/g, "\\'")}')" class="px-2.5 py-1 rounded-full bg-[var(--bg-surface)] hover:opacity-95 border border-[var(--border-hairline)] text-[11px] font-medium text-[var(--text-body)] inline-flex items-center gap-1.5 transition-colors hover:border-[var(--outfit-border)] hover:text-[var(--outfit-text)]"><i class="fa-solid ${ic} text-[10px] opacity-75"></i><span>${esc(label)}</span></button>`;
      }).join('');

      return `
        <section class="mc-card overflow-hidden">
          <div class="px-4 py-2.5 bg-[var(--bg-surface-elevated)] border-b border-[var(--border-hairline)] flex items-center justify-between gap-2">
            <div class="flex flex-wrap items-center gap-2 min-w-0">
              <span class="w-6 h-6 rounded-lg dp-v-btn font-mono text-xs font-bold inline-flex items-center justify-center shrink-0 shadow-2xs">${dayNum}</span>
              <h3 class="nordic-serif text-sm font-bold text-[var(--text-primary)]">${esc(wt('dayLabel', dayNum))}</h3>
              ${dateStr ? `<span class="text-xs font-medium text-[var(--text-muted)]">· ${esc(dateStr)}</span>` : ''}
              ${countBadge ? `<span class="text-[10.5px] font-semibold px-2 py-0.5 rounded-full dp-v-pill tabular-nums">${esc(countBadge)}</span>` : ''}
            </div>
            <button type="button" onclick="openOutfitModal(null, ${dayNum})" class="px-2.5 py-1 rounded-lg dp-v-outline-btn text-[11px] font-bold transition-colors shrink-0">${esc(wt('addOccasionBtn'))}</button>
          </div>
          ${slots.length > 0 ? `
            <div class="p-3.5 sm:p-4 grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3">
              ${slots.map(o => renderOutfitCardHtml(o, checklistMap)).join('')}
            </div>
          ` : ''}
          <!-- Slim horizontal quick-add footer strip (never steals a grid column!) -->
          <div class="px-3.5 sm:px-4 py-2.5 ${slots.length > 0 ? 'border-t border-dashed border-[var(--border-hairline)]' : ''} bg-[var(--bg-canvas)]/50 flex flex-wrap items-center gap-1.5">
            <span class="text-[11px] font-semibold text-[var(--text-faint)] me-1">${esc(wt('quickAddPrefix'))}</span>
            ${quickChipsHtml}
            <button type="button" onclick="openOutfitModal(null, ${dayNum})" class="px-2.5 py-1 rounded-full dp-v-soft text-[11px] font-bold transition-colors">${esc(wt('customOccasionBtn'))}</button>
          </div>
        </section>
      `;
    }).join('');

    return `
      ${emptyOnboardHtml}
      ${syncStrip}
      ${outfitMemberBar}
      <div class="space-y-4">${daysHtml}</div>
      <div class="flex justify-center pt-1">
        <button type="button" onclick="addExtraOutfitDay()" class="px-4 py-2 rounded-xl bg-[var(--bg-surface)] hover:bg-[var(--bg-surface-hover)] border border-dashed border-[var(--border-strong)] text-xs font-semibold text-[var(--text-muted)] hover:text-[var(--text-primary)] transition-colors">${esc(wt('addDayBtn'))}</button>
      </div>
    `;
  }

  function renderOutfitCardHtml(o, checklistMap) {
    const owners = getOutfitEffectiveOwners(o, checklistMap);
    const ownerBadgesHtml = owners.map(name => `
      <span class="inline-flex items-center gap-1 px-2 py-0.5 rounded-full bg-[var(--bg-surface-elevated)] text-[10.5px] font-medium text-[var(--text-body)]">
        <span class="w-1.5 h-1.5 rounded-full" style="background-color:${travelerDotColor(name)}"></span>
        <span dir="auto">${esc(name)}</span>
      </span>
    `).join('');

    const garments = o.items || [];
    const isEmpty = garments.length === 0;
    const tilesHtml = isEmpty
      ? `<div class="text-xs text-[var(--text-faint)] py-4 text-center italic">${esc(wt('emptyOutfitSlot'))}</div>`
      : `<div class="grid grid-cols-2 sm:grid-cols-3 gap-2.5">
          ${garments.map(g => {
            const ci = checklistMap[g.id];
            const isSkipped = ci && ci.status === 'skipped';
            const isMissing = !ci;
            const isPacked = ci && ci.status === 'packed';
            const isBroken = isSkipped || isMissing;
            return `
              <div class="group relative rounded-xl bg-[var(--bg-surface)] border ${isBroken ? 'border-amber-400/70 dark:border-amber-500/50' : 'border-[var(--border-hairline)]'} overflow-hidden flex flex-col">
                <button type="button" onclick="openWardrobeLightbox('${esc(g.image_url || g.thumb_url || '')}', '${esc(g.name).replace(/'/g, "\\'")}')" class="aspect-square w-full dp-garment-frame bg-[var(--bg-canvas)] flex items-center justify-center overflow-hidden relative">
                  ${g.thumb_url
                    ? `<img src="${esc(g.thumb_url)}" alt="${esc(g.name)}" loading="lazy" class="dp-garment-img w-full h-full object-cover ${isBroken ? 'grayscale opacity-50' : 'group-hover:scale-105'} transition-all duration-200" />`
                    : `<i class="fa-solid ${CAT_ICONS[g.category] || 'fa-shirt'} text-2xl text-[var(--text-faint)] ${isBroken ? 'opacity-45' : ''}"></i>`
                  }
                  ${isPacked ? `<span class="absolute top-1.5 start-1.5 w-4 h-4 rounded-full bg-[#2F5D46] text-white text-[9px] flex items-center justify-center shadow-2xs" title="Packed"><i class="fa-solid fa-check"></i></span>` : ''}
                  ${isBroken ? `<span class="absolute bottom-1 inset-x-1 px-1.5 py-0.5 rounded-md bg-amber-500/95 text-white text-[9.5px] font-bold text-center truncate">${esc(isSkipped ? wt('tileSkippedBadge') : wt('tileMissingBadge'))}</span>` : ''}
                </button>
                <button type="button" onclick="removeGarmentFromOutfit('${o.id}', '${g.id}', '${esc(g.name).replace(/'/g, "\\'")}')" title="Remove" class="absolute top-1 end-1 w-5 h-5 rounded-full bg-black/60 hover:bg-rose-600 text-white text-[10px] flex items-center justify-center opacity-85 sm:opacity-0 sm:group-hover:opacity-100 transition-opacity"><i class="fa-solid fa-xmark"></i></button>
                <div class="px-1.5 py-1.5 space-y-1 flex-1 flex flex-col justify-between">
                  <div dir="auto" class="text-[11px] font-medium ${isBroken ? 'text-[var(--text-muted)] line-through' : 'text-[var(--text-primary)]'} dp-line-clamp-2 leading-tight text-center">${esc(g.name)}</div>
                  ${isBroken ? `<button type="button" onclick="restoreGarmentToBag('${g.id}', '${ci ? ci.id : ''}', '${esc(g.name).replace(/'/g, "\\'")}')" class="w-full py-0.5 rounded-md dp-v-soft text-[10px] font-bold">${esc(wt('tileRestoreBtn'))}</button>` : ''}
                </div>
              </div>
            `;
          }).join('')}
          ${garments.length === 1 ? `
            <button type="button" onclick="openOutfitPickerModal('${o.id}')" class="rounded-xl border border-dashed border-[var(--border-strong)] hover:border-[var(--outfit-primary)] bg-[var(--bg-surface)]/50 hover:bg-[var(--outfit-soft-bg)] flex flex-col items-center justify-center gap-1.5 p-3 min-h-[120px] transition-colors group">
              <span class="w-8 h-8 rounded-full dp-v-soft flex items-center justify-center group-hover:scale-105 transition-transform"><i class="fa-solid fa-plus text-xs dp-v-icon"></i></span>
              <span class="text-[11px] font-semibold text-[var(--text-muted)] group-hover:text-[var(--outfit-text)]">${esc(wt('addItemSlotBtn'))}</span>
            </button>
          ` : ''}
        </div>`;

    return `
      <div class="rounded-xl ${isEmpty ? 'bg-[var(--bg-canvas)]/55 border-dashed' : 'bg-[var(--bg-canvas)]'} border border-[var(--border-hairline)] p-3 space-y-2.5 flex flex-col justify-between">
        <div class="space-y-2">
          <div class="flex items-start justify-between gap-2">
            <div class="min-w-0">
              <div class="flex flex-wrap items-center gap-1.5">
                <span dir="auto" class="text-xs sm:text-sm font-bold text-[var(--text-primary)]">${esc(o.occasion)}</span>
                ${ownerBadgesHtml}
              </div>
              ${o.notes ? `<p dir="auto" class="text-[11px] text-[var(--text-muted)] mt-0.5 leading-snug">${esc(o.notes)}</p>` : ''}
            </div>
            <div class="flex items-center gap-1 shrink-0">
              <button type="button" onclick="openOutfitModal('${o.id}', ${o.day_index})" class="w-6 h-6 rounded-md text-[var(--text-faint)] hover:text-[var(--text-primary)] hover:bg-[var(--bg-surface-hover)] flex items-center justify-center"><i class="fa-solid fa-pen text-[10px]"></i></button>
              <button type="button" onclick="deleteOutfitSlot('${o.id}')" class="w-6 h-6 rounded-md text-[var(--text-faint)] hover:text-rose-500 hover:bg-rose-500/10 flex items-center justify-center"><i class="fa-regular fa-trash-can text-[10px]"></i></button>
            </div>
          </div>
          ${tilesHtml}
        </div>
        <div class="flex items-center gap-2">
          <button type="button" onclick="openOutfitPickerModal('${o.id}')" class="flex-1 py-1.5 rounded-lg bg-[var(--bg-surface)] hover:bg-[var(--bg-surface-hover)] border border-dashed text-[11px] font-bold dp-v-text transition-colors" style="border-color:var(--outfit-border);">${esc(wt('pickFromClosetBtn'))}</button>
          ${isMobileCameraCapable()
            ? `<button type="button" onclick="triggerDirectCameraToOutfit('${o.id}')" class="px-2.5 py-1.5 rounded-lg dp-v-btn text-[11px] font-bold inline-flex items-center gap-1.5 shadow-2xs transition-colors shrink-0"><i class="fa-solid fa-camera text-[10px]"></i><span>${esc(wt('snapPhotoOrGalleryBtn'))}</span></button>`
            : ''
          }
        </div>
      </div>
    `;
  }

  // =========================================================================
  // MY CLOSET RENDERER
  // =========================================================================
  function buildClosetGridHtml() {
    const linkedIds = getLinkedWardrobeIdsInTrip();
    const filtered = state.wardrobe.filter(g => {
      if (state.closetCategory !== 'all' && g.category !== state.closetCategory) return false;
      if (state.closetTraveler === '__unassigned__' && g.traveler) return false;
      if (state.closetTraveler !== 'all' && state.closetTraveler !== '__unassigned__' && g.traveler !== state.closetTraveler) return false;
      if (state.closetSearch.trim()) {
        const q = state.closetSearch.trim().toLowerCase();
        const hit = g.name.toLowerCase().includes(q)
          || (g.tags || []).some(tg => tg.toLowerCase().includes(q))
          || (g.traveler && g.traveler.toLowerCase().includes(q));
        if (!hit) return false;
      }
      return true;
    });

    if (state.wardrobeTotal === 0) {
      return renderVisualOnboardingCard(false);
    }
    if (filtered.length === 0) {
      return `<div class="mc-card p-8 text-center text-xs sm:text-sm text-[var(--text-muted)]">${esc(wt('emptyClosetFilter'))}</div>`;
    }
    return `<div class="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-4 gap-3">
            ${filtered.map(g => {
              const inTrip = linkedIds.has(g.id);
              const sel = state.bulkSelected.has(g.id);
              return `
                <div class="mc-card overflow-hidden flex flex-col group ${sel ? 'ring-2 ring-[#7C3AED]' : ''}">
                  <div class="relative aspect-square dp-garment-frame bg-[var(--bg-canvas)] flex items-center justify-center overflow-hidden">
                    ${state.bulkMode
                      ? `<button type="button" onclick="toggleClosetSelect('${g.id}')" class="w-full h-full flex items-center justify-center">
                           ${g.thumb_url ? `<img src="${esc(g.thumb_url)}" alt="${esc(g.name)}" loading="lazy" class="dp-garment-img w-full h-full object-cover ${sel ? 'opacity-80' : ''}" />` : `<i class="fa-solid ${CAT_ICONS[g.category] || 'fa-shirt'} text-3xl text-[var(--text-faint)]"></i>`}
                           <span class="absolute top-2 start-2 w-6 h-6 rounded-md border-2 flex items-center justify-center ${sel ? 'dp-v-btn border-transparent' : 'bg-white/90 border-black/30'}">${sel ? '<i class="fa-solid fa-check text-xs"></i>' : ''}</span>
                         </button>`
                      : `<button type="button" onclick="openWardrobeLightbox('${esc(g.image_url || g.thumb_url || '')}', '${esc(g.name).replace(/'/g, "\\'")}')" class="w-full h-full flex items-center justify-center">
                           ${g.thumb_url ? `<img src="${esc(g.thumb_url)}" alt="${esc(g.name)}" loading="lazy" class="dp-garment-img w-full h-full object-cover group-hover:scale-105 transition-transform duration-200" />` : `<i class="fa-solid ${CAT_ICONS[g.category] || 'fa-shirt'} text-3xl text-[var(--text-faint)]"></i>`}
                         </button>`
                    }
                    ${inTrip ? `<span class="absolute top-2 end-2 px-2 py-0.5 rounded-full text-[10px] font-bold dp-v-btn shadow-xs">${esc(wt('inTripPill'))}</span>` : ''}
                  </div>
                  <div class="p-2.5 flex-1 flex flex-col justify-between gap-2">
                    <div>
                      <div dir="auto" class="text-xs sm:text-[13px] font-bold text-[var(--text-primary)] dp-line-clamp-2 leading-snug">${esc(g.name)}</div>
                      <div class="flex flex-wrap items-center gap-1 mt-1">
                        <span class="px-1.5 py-0.5 rounded bg-[var(--bg-surface-elevated)] text-[10px] font-semibold text-[var(--text-muted)]">${esc(catLabel(g.category))}</span>
                        ${g.traveler ? `<span class="inline-flex items-center gap-1 px-1.5 py-0.5 rounded bg-[var(--bg-surface-elevated)] text-[10px] font-semibold text-[var(--text-body)]"><span class="w-1.5 h-1.5 rounded-full" style="background-color:${travelerDotColor(g.traveler)}"></span><span dir="auto">${esc(g.traveler)}</span></span>` : ''}
                        ${(g.tags || []).slice(0, 2).map(tg => `<span dir="auto" class="px-1.5 py-0.5 rounded bg-[var(--bg-canvas)] border border-[var(--border-hairline)] text-[10px] text-[var(--text-muted)]">#${esc(tg)}</span>`).join('')}
                      </div>
                      <div class="text-[10px] text-[var(--text-faint)] mt-1">${g.last_used_at ? esc(wt('lastUsedLabel', formatShortDate(g.last_used_at))) : esc(wt('neverUsedLabel'))}</div>
                    </div>
                    ${!state.bulkMode ? `
                      <div class="flex items-center justify-between gap-1 pt-1.5 border-t border-[var(--border-hairline)]">
                        ${inTrip
                          ? `<span></span>`
                          : `<button type="button" onclick="packSingleClosetItem('${g.id}')" class="px-2 py-1 rounded-lg text-[11px] font-semibold bg-[var(--bg-canvas)] hover:bg-[var(--bg-surface-hover)] border border-[var(--border-hairline)] text-[var(--text-primary)] transition-colors">${esc('+ ' + wt('packOneBtn'))}</button>`
                        }
                        <div class="flex items-center gap-0.5">
                          <button type="button" onclick="openGarmentModal('${g.id}')" class="w-7 h-7 rounded-lg text-[var(--text-muted)] hover:text-[var(--text-primary)] hover:bg-[var(--bg-surface-hover)] flex items-center justify-center"><i class="fa-solid fa-pen text-[10px]"></i></button>
                          <button type="button" onclick="deleteSingleGarment('${g.id}', '${esc(g.name).replace(/'/g, "\\'")}')" class="w-7 h-7 rounded-lg text-[var(--text-muted)] hover:text-rose-500 hover:bg-rose-500/10 flex items-center justify-center"><i class="fa-regular fa-trash-can text-[10px]"></i></button>
                        </div>
                      </div>
                    ` : ''}
                  </div>
                </div>
              `;
            }).join('')}
          </div>`;
  }

  function renderClosetBodyHtml() {
    if (state.wardrobeTotal === 0) {
      return renderVisualOnboardingCard(false);
    }

    const members = getAllKnownFamilyMembers();
    const cats = ['all', 'top', 'bottom', 'dress', 'shoes', 'outerwear', 'swimwear', 'accessory'];
    const catPills = cats.map(c => {
      const act = state.closetCategory === c;
      return `<button type="button" onclick="setClosetCategory('${c}')" class="px-2.5 py-1 rounded-full text-[11px] font-semibold border whitespace-nowrap transition-colors ${act ? 'dp-v-pill-active' : 'bg-[var(--bg-surface)] text-[var(--text-muted)] border-[var(--border-hairline)] hover:text-[var(--text-primary)]'}">${esc(catLabel(c))}</button>`;
    }).join('');

    const memberPills = members.length > 0 ? `
      <div class="flex flex-wrap items-center gap-1.5">
        <button type="button" onclick="setClosetTraveler('all')" class="px-2.5 py-1 rounded-full text-[11px] font-semibold border transition-colors ${state.closetTraveler === 'all' ? 'dp-v-pill-active' : 'bg-[var(--bg-surface)] text-[var(--text-muted)] border-[var(--border-hairline)] hover:text-[var(--text-primary)]'}">${esc(wt('allMembersFilter'))}</button>
        ${members.map(m => `
          <button type="button" onclick="setClosetTraveler('${esc(m).replace(/'/g, "\\'")}')" class="px-2.5 py-1 rounded-full text-[11px] font-semibold border inline-flex items-center gap-1.5 transition-colors ${state.closetTraveler === m ? 'dp-v-pill-active' : 'bg-[var(--bg-surface)] text-[var(--text-muted)] border-[var(--border-hairline)] hover:text-[var(--text-primary)]'}">
            <span class="w-1.5 h-1.5 rounded-full" style="background-color:${state.closetTraveler === m ? '#FFFFFF' : travelerDotColor(m)}"></span>
            <span dir="auto">${esc(m)}</span>
          </button>
        `).join('')}
        <button type="button" onclick="setClosetTraveler('__unassigned__')" class="px-2.5 py-1 rounded-full text-[11px] font-semibold border transition-colors ${state.closetTraveler === '__unassigned__' ? 'dp-v-pill-active' : 'bg-[var(--bg-surface)] text-[var(--text-muted)] border-[var(--border-hairline)] hover:text-[var(--text-primary)]'}">${esc(wt('unassignedFilter'))}</button>
      </div>
    ` : '';

    const bulkBar = state.bulkMode ? `
      <div class="rounded-xl dp-v-soft px-4 py-2.5 flex flex-wrap items-center justify-between gap-2">
        <span class="text-xs font-bold text-[var(--text-primary)]">${esc(wt('bulkSelectedCount', state.bulkSelected.size))}</span>
        <div class="flex flex-wrap items-center gap-2">
          <button type="button" onclick="packSelectedClosetItems()" ${state.bulkSelected.size === 0 ? 'disabled' : ''} class="px-3 py-1.5 rounded-lg dp-v-btn text-xs font-bold disabled:opacity-40">${esc(wt('bulkPackBtn'))}</button>
          <button type="button" onclick="bulkDeleteSelectedCloset()" ${state.bulkSelected.size === 0 ? 'disabled' : ''} class="px-3 py-1.5 rounded-lg bg-rose-600 hover:bg-rose-700 text-white text-xs font-bold disabled:opacity-40">${esc(wt('bulkDeleteBtn'))}</button>
          <button type="button" onclick="toggleClosetBulkMode(false)" class="px-3 py-1.5 rounded-lg border border-[var(--border-hairline)] bg-[var(--bg-surface)] text-xs font-semibold text-[var(--text-muted)]">${esc(wt('bulkCancelBtn'))}</button>
        </div>
      </div>
    ` : '';

    return `
      <div class="mc-card p-3.5 sm:p-4 space-y-3">
        <div class="flex flex-wrap items-center justify-between gap-2">
          <div>
            <h2 class="nordic-serif text-base font-bold text-[var(--text-primary)]">${esc(wt('closetTitle'))}</h2>
            <p class="text-[11px] text-[var(--text-muted)]">${esc(wt('closetSubtitle'))}</p>
          </div>
          <span class="font-mono text-[11px] font-semibold px-2.5 py-1 rounded-full dp-v-pill tabular-nums">${esc(wt('quotaLabel', state.wardrobeTotal, state.wardrobeMax))}</span>
        </div>
        <div class="flex flex-wrap items-center gap-2">
          <div class="relative flex-1 min-w-[180px]">
            <i class="fa-solid fa-magnifying-glass text-xs text-[var(--text-faint)] absolute start-3 top-1/2 -translate-y-1/2"></i>
            <input id="closet-search-input" type="text" value="${esc(state.closetSearch)}" oninput="setClosetSearch(this.value)" placeholder="${esc(wt('searchClosetPlaceholder'))}" class="w-full ps-8 pe-7 py-1.5 rounded-xl bg-[var(--bg-canvas)] border border-[var(--border-hairline)] text-xs text-[var(--text-primary)] focus:outline-none focus:border-[var(--border-strong)]" />
            <button type="button" id="closet-search-clear" onclick="clearClosetSearch()" class="${state.closetSearch ? '' : 'hidden'} absolute end-2 top-1/2 -translate-y-1/2 w-5 h-5 rounded-full text-[var(--text-faint)] hover:text-[var(--text-primary)] flex items-center justify-center"><i class="fa-solid fa-xmark text-[10px]"></i></button>
          </div>
          <button type="button" onclick="toggleClosetUnusedFilter()" class="px-2.5 py-1.5 rounded-xl text-[11px] font-semibold border transition-colors ${state.closetUnusedOnly ? 'bg-amber-500/15 border-amber-500/45 text-[#92400E] dark:text-[#FCD34D]' : 'bg-[var(--bg-canvas)] border-[var(--border-hairline)] text-[var(--text-muted)] hover:text-[var(--text-primary)]'}">
            <i class="fa-regular fa-clock me-1"></i>${esc(wt('unusedFilterBtn'))}
          </button>
          <button type="button" onclick="toggleClosetBulkMode()" class="px-2.5 py-1.5 rounded-xl text-[11px] font-semibold border transition-colors ${state.bulkMode ? 'dp-v-pill-active' : 'bg-[var(--bg-canvas)] border-[var(--border-hairline)] text-[var(--text-muted)] hover:text-[var(--text-primary)]'}">
            <i class="fa-regular fa-square-check me-1"></i>${esc(state.bulkMode ? wt('bulkCancelBtn') : wt('bulkSelectBtn'))}
          </button>
        </div>
        ${memberPills}
        <div class="flex flex-wrap items-center gap-1.5">${catPills}</div>
      </div>
      ${bulkBar}
      <div id="closet-results-grid">${buildClosetGridHtml()}</div>
    `;
  }

  // =========================================================================
  // CLOSET ACTIONS & GARMENT MODAL
  // =========================================================================
  window.setOutfitTraveler = function (trav) { state.outfitTraveler = trav || 'all'; renderOutfitsSection(); };
  window.setClosetTraveler = function (trav) { state.closetTraveler = trav || 'all'; renderOutfitsSection(); };
  window.setClosetCategory = function (cat) { state.closetCategory = cat; renderOutfitsSection(); };
  window.setClosetSearch = function (val) {
    state.closetSearch = val;
    const grid = document.getElementById('closet-results-grid');
    if (grid) grid.innerHTML = buildClosetGridHtml();
    else renderOutfitsSection();
    const clr = document.getElementById('closet-search-clear');
    if (clr) clr.classList.toggle('hidden', !val);
  };
  window.clearClosetSearch = function () {
    const inp = document.getElementById('closet-search-input');
    if (inp) { inp.value = ''; inp.focus(); }
    window.setClosetSearch('');
  };
  window.toggleClosetUnusedFilter = async function () {
    state.closetUnusedOnly = !state.closetUnusedOnly;
    await loadWardrobeItems();
    renderOutfitsSection();
  };
  window.toggleClosetBulkMode = function (force) {
    state.bulkMode = typeof force === 'boolean' ? force : !state.bulkMode;
    if (!state.bulkMode) state.bulkSelected.clear();
    renderOutfitsSection();
  };
  window.toggleClosetSelect = function (id) {
    if (state.bulkSelected.has(id)) state.bulkSelected.delete(id);
    else state.bulkSelected.add(id);
    renderOutfitsSection();
  };

  function populateTravelerDropdown(selectEl, currentVal) {
    if (!selectEl) return;
    const members = getAllKnownFamilyMembers();
    const opts = [`<option value="">${esc(wt('sharedOpt'))}</option>`]
      .concat(members.map(name => `<option value="${esc(name)}">${esc(name)}</option>`));
    selectEl.innerHTML = opts.join('');
    selectEl.value = currentVal || '';
  }

  window.onGarmentNameManualInput = function (prefix) {
    const nameInp = document.getElementById(prefix === 'qk' ? 'qk-name' : 'gm-name-input');
    const hintEl = document.getElementById(prefix === 'qk' ? 'qk-autoname-hint' : 'gm-autoname-hint');
    if (nameInp) nameInp.dataset.autoGenerated = '0';
    if (hintEl) hintEl.classList.add('hidden');
  };

  window.onGarmentCategoryChange = function (prefix) {
    const nameInp = document.getElementById(prefix === 'qk' ? 'qk-name' : 'gm-name-input');
    const catSel = document.getElementById(prefix === 'qk' ? 'qk-cat' : 'gm-cat-select');
    const hintEl = document.getElementById(prefix === 'qk' ? 'qk-autoname-hint' : 'gm-autoname-hint');
    if (nameInp && catSel && nameInp.dataset.autoGenerated === '1') {
      nameInp.value = buildAutoGarmentName(catSel.value);
      if (hintEl) {
        hintEl.textContent = wt('autoNamedHint');
        hintEl.classList.remove('hidden');
      }
    }
  };

  window.triggerDirectCameraToCloset = function () {
    ensureWardrobeModals();
    state.directCameraTarget = { mode: 'closet' };
    const cam = document.getElementById('dpw-direct-camera-input');
    if (cam) { cam.value = ''; cam.click(); }
  };

  window.triggerDirectCameraToOutfit = function (outfitId) {
    ensureWardrobeModals();
    state.directCameraTarget = { mode: 'outfit', outfitId };
    const cam = document.getElementById('dpw-direct-camera-input');
    if (cam) { cam.value = ''; cam.click(); }
  };

  window.handleDirectCameraCapture = async function (input) {
    const file = input && input.files && input.files[0];
    if (input) input.value = '';
    const target = state.directCameraTarget;
    state.directCameraTarget = null;
    if (!file || !target) return;

    if (target.mode === 'outfit' && target.outfitId) {
      openOutfitPickerModal(target.outfitId);
      switchPickerTab('quicknew');
      await processQuickGarmentPhotoFile(file, true);
    } else {
      openGarmentModal(null);
      await processGarmentPhotoFile(file, true);
    }
  };

  window.openGarmentModal = function (itemId) {
    ensureWardrobeModals();
    state.garmentEditId = itemId || null;
    state.pendingPhotoBlobs = null;
    const existing = itemId ? state.wardrobe.find(w => w.id === itemId) : null;
    const isMob = isMobileCameraCapable();

    document.getElementById('gm-modal-title').textContent = existing ? wt('editGarmentTitle') : wt('addGarmentTitle');
    document.getElementById('gm-photo-label').textContent = wt('garmentPhotoLabel');
    const camLbl = document.getElementById('gm-camera-label');
    if (camLbl) {
      camLbl.classList.toggle('hidden', !isMob);
      const camTxt = document.getElementById('gm-camera-btn-text');
      if (camTxt) camTxt.textContent = wt('takePhotoBtn');
    }
    const photoIcon = document.getElementById('gm-photo-btn-icon');
    if (photoIcon) photoIcon.className = isMob ? 'fa-solid fa-images text-[11px] dp-v-icon' : 'fa-solid fa-camera text-[11px] dp-v-icon';
    document.getElementById('gm-photo-btn-text').textContent = isMob
      ? wt('fromGalleryBtn')
      : ((existing && existing.thumb_url) ? wt('changePhotoBtn') : wt('choosePhotoBtn'));
    document.getElementById('gm-photo-status').textContent = '';
    document.getElementById('gm-name-label').textContent = wt('garmentNameLabel');
    document.getElementById('gm-cat-label').textContent = wt('garmentCatLabel');
    document.getElementById('gm-traveler-label').textContent = wt('garmentTravelerLabel');
    document.getElementById('gm-tags-label').textContent = wt('garmentTagsLabel');
    document.getElementById('gm-cancel-btn').textContent = wt('cancelBtn');
    document.getElementById('gm-save-btn').textContent = wt('saveBtn');

    const nameInp = document.getElementById('gm-name-input');
    nameInp.placeholder = wt('garmentNamePlaceholder');
    nameInp.value = existing ? existing.name : '';
    nameInp.dataset.autoGenerated = '0';
    const hintEl = document.getElementById('gm-autoname-hint');
    if (hintEl) hintEl.classList.add('hidden');

    const tagsInp = document.getElementById('gm-tags-input');
    tagsInp.placeholder = wt('garmentTagsPlaceholder');
    tagsInp.value = existing ? (existing.tags || []).join(', ') : '';

    const catSel = document.getElementById('gm-cat-select');
    catSel.innerHTML = ['top', 'bottom', 'dress', 'shoes', 'outerwear', 'swimwear', 'accessory']
      .map(c => `<option value="${c}">${esc(catLabel(c))}</option>`).join('');
    catSel.value = existing ? existing.category : 'top';

    const defaultClosetTrav = existing
      ? existing.traveler
      : ((state.closetTraveler !== 'all' && state.closetTraveler !== '__unassigned__') ? state.closetTraveler : '');
    populateTravelerDropdown(document.getElementById('gm-traveler-select'), defaultClosetTrav);

    const prev = document.getElementById('gm-photo-preview');
    prev.innerHTML = (existing && existing.thumb_url)
      ? `<img src="${esc(existing.thumb_url)}" alt="" class="w-full h-full object-cover" />`
      : `<i class="fa-solid fa-camera text-lg"></i>`;

    const fileInp = document.getElementById('gm-photo-input');
    if (fileInp) fileInp.value = '';
    const camInp = document.getElementById('gm-camera-input');
    if (camInp) camInp.value = '';

    const modal = document.getElementById('wardrobe-garment-modal');
    modal.classList.remove('hidden');
    modal.classList.add('flex');
    setTimeout(() => nameInp.focus(), 40);
  };

  window.closeGarmentModal = function () {
    const modal = document.getElementById('wardrobe-garment-modal');
    if (modal) { modal.classList.add('hidden'); modal.classList.remove('flex'); }
  };

  async function processGarmentPhotoFile(file, selectNameAfter) {
    if (!file) return;
    const statusEl = document.getElementById('gm-photo-status');
    statusEl.textContent = wt('compressingMsg');
    try {
      const blobs = await compressImageToWebpPair(file);
      state.pendingPhotoBlobs = blobs;
      document.getElementById('gm-photo-preview').innerHTML = `<img src="${blobs.previewUrl}" alt="" class="w-full h-full object-cover" />`;
      const kb = Math.max(1, Math.round(blobs.mainBlob.size / 1024));
      const tkb = Math.max(1, Math.round(blobs.thumbBlob.size / 1024));
      statusEl.textContent = wt('compressedHint', kb, tkb);
      const nameInp = document.getElementById('gm-name-input');
      const catSel = document.getElementById('gm-cat-select');
      const hintEl = document.getElementById('gm-autoname-hint');
      applyAutoNameIfEligible(nameInp, catSel ? catSel.value : 'top', hintEl);
      if (selectNameAfter && nameInp) {
        setTimeout(() => { nameInp.focus(); nameInp.select(); }, 50);
      }
    } catch (err) {
      statusEl.textContent = err && err.message ? err.message : 'Image error';
    }
  }

  window.handleGarmentPhotoFile = async function (input) {
    const file = input && input.files && input.files[0];
    if (input) input.value = '';
    if (!file) return;
    await processGarmentPhotoFile(file, false);
  };

  window.submitGarmentForm = async function (e) {
    e.preventDefault();
    const saveBtn = document.getElementById('gm-save-btn');
    saveBtn.disabled = true;
    saveBtn.textContent = wt('savingBtn');
    try {
      let uploadMeta = null;
      if (state.pendingPhotoBlobs) uploadMeta = await uploadCompressedPhotoPair(state.pendingPhotoBlobs);
      const category = document.getElementById('gm-cat-select').value;
      const rawName = document.getElementById('gm-name-input').value.trim();
      const name = rawName || buildAutoGarmentName(category);
      const traveler = document.getElementById('gm-traveler-select').value || null;
      const tags = document.getElementById('gm-tags-input').value.split(',').map(s => s.trim()).filter(Boolean);

      if (state.garmentEditId) {
        const body = { name, category, traveler, tags };
        if (uploadMeta) {
          body.image_key = uploadMeta.image_key;
          body.thumb_key = uploadMeta.thumb_key;
        }
        await apiRequest(`/api/wardrobe/items/${state.garmentEditId}`, { method: 'PATCH', body });
      } else {
        const body = { name, category, traveler, tags };
        if (uploadMeta) {
          body.id = uploadMeta.item_id;
          body.image_key = uploadMeta.image_key;
          body.thumb_key = uploadMeta.thumb_key;
        }
        await apiRequest('/api/wardrobe/items', { method: 'POST', body });
      }
      state.samplePreviewMode = false;
      closeGarmentModal();
      await loadOutfitsSectionData();
      await refreshActiveTripSilent();
      if (typeof showToast === 'function') showToast(wt('garmentSavedToast'));
    } catch (err) {
      if (typeof showToast === 'function') showToast(err.message || 'Error');
    } finally {
      saveBtn.disabled = false;
      saveBtn.textContent = wt('saveBtn');
    }
  };

  function getGarmentOutfitUseCount(id) {
    const activeUses = state.outfits.filter(o => (o.items || []).some(g => g.id === id)).length;
    const item = state.wardrobe.find(w => w.id === id);
    const totalUses = item && typeof item.outfit_count === 'number' ? item.outfit_count : 0;
    return Math.max(activeUses, totalUses);
  }

  function showWardrobeDangerConfirm(title, desc, btnLabel, onConfirm, extraOption = null) {
    if (typeof openCustomConfirmModal === 'function') {
      openCustomConfirmModal(title, desc, btnLabel, true, onConfirm, null, extraOption);
    } else if (window.confirm(desc)) {
      onConfirm(false);
    }
  }

  window.deleteSingleGarment = function (id, name) {
    const uses = getGarmentOutfitUseCount(id);
    showWardrobeDangerConfirm(
      wt('deleteGarmentTitle'),
      wt('deleteGarmentDesc', name, uses),
      wt('deleteBtn'),
      async () => {
        try {
          await apiRequest(`/api/wardrobe/items/${id}`, { method: 'DELETE' });
          await loadOutfitsSectionData();
          await refreshActiveTripSilent();
          if (typeof showToast === 'function') showToast(wt('garmentDeletedToast'));
        } catch (err) {
          if (typeof showToast === 'function') showToast(err.message || 'Error');
        }
      }
    );
  };

  window.bulkDeleteSelectedCloset = function () {
    const ids = Array.from(state.bulkSelected);
    if (!ids.length) return;
    const totalUses = ids.reduce((acc, id) => acc + getGarmentOutfitUseCount(id), 0);
    showWardrobeDangerConfirm(
      wt('bulkDeleteTitle'),
      wt('bulkDeleteDesc', ids.length, totalUses),
      wt('deleteBtn'),
      async () => {
        try {
          const res = await apiRequest('/api/wardrobe/items/bulk-delete', { method: 'POST', body: { ids } });
          state.bulkSelected.clear();
          state.bulkMode = false;
          await loadOutfitsSectionData();
          await refreshActiveTripSilent();
          if (typeof showToast === 'function') showToast(wt('bulkDeletedToast', res.deleted || ids.length));
        } catch (err) {
          if (typeof showToast === 'function') showToast(err.message || 'Error');
        }
      }
    );
  };

  window.packSingleClosetItem = async function (id) {
    if (typeof activeTrip === 'undefined' || !activeTrip) return;
    try {
      await apiRequest(`/api/trips/${activeTrip.id}/pack-from-wardrobe`, {
        method: 'POST',
        body: { wardrobe_item_ids: [id] },
      });
      await refreshActiveTripSilent();
      await loadWardrobeItems();
      renderOutfitsSection();
      if (typeof showToast === 'function') showToast(wt('packedToTripToast', 1));
    } catch (err) {
      if (typeof showToast === 'function') showToast(err.message || 'Error');
    }
  };

  window.packSelectedClosetItems = async function () {
    const ids = Array.from(state.bulkSelected);
    if (!ids.length || typeof activeTrip === 'undefined' || !activeTrip) return;
    try {
      await apiRequest(`/api/trips/${activeTrip.id}/pack-from-wardrobe`, {
        method: 'POST',
        body: { wardrobe_item_ids: ids },
      });
      state.bulkSelected.clear();
      state.bulkMode = false;
      await refreshActiveTripSilent();
      await loadWardrobeItems();
      renderOutfitsSection();
      if (typeof showToast === 'function') showToast(wt('packedToTripToast', ids.length));
    } catch (err) {
      if (typeof showToast === 'function') showToast(err.message || 'Error');
    }
  };

  window.restoreGarmentToBag = async function (wardrobeItemId, checklistItemId, garmentName) {
    if (typeof activeTrip === 'undefined' || !activeTrip) return;
    try {
      if (checklistItemId) {
        await apiRequest(`/api/items/${checklistItemId}`, { method: 'PATCH', body: { status: 'pending' } });
      } else {
        await apiRequest(`/api/trips/${activeTrip.id}/pack-from-wardrobe`, {
          method: 'POST',
          body: { wardrobe_item_ids: [wardrobeItemId] },
        });
      }
      await refreshActiveTripSilent();
      await loadOutfitsSectionData();
      if (typeof showToast === 'function') showToast(wt('tileRestoredToast', garmentName));
    } catch (err) {
      if (typeof showToast === 'function') showToast(err.message || 'Error');
    }
  };

  // =========================================================================
  // OUTFIT PLANNER ACTIONS & CLOSET MULTI-PICKER
  // =========================================================================
  window.addExtraOutfitDay = function () {
    state.extraDays = getTripDayCount() + 1;
    renderOutfitsSection();
  };

  window.quickCreateDayOccasion = async function (dayIndex, occasionLabel) {
    if (typeof activeTrip === 'undefined' || !activeTrip || state.quickCreatingOutfit) return;
    state.quickCreatingOutfit = true;
    try {
      const existingCount = state.outfits.filter(o => (o.day_index || 1) === dayIndex).length;
      const activeTrav = (state.outfitTraveler !== 'all' && state.outfitTraveler !== '__unassigned__')
        ? state.outfitTraveler
        : null;
      const res = await apiRequest(`/api/trips/${activeTrip.id}/outfits`, {
        method: 'POST',
        body: {
          day_index: dayIndex,
          occasion: occasionLabel,
          traveler: activeTrav,
          notes: '',
          sort_order: existingCount,
        },
      });
      await loadOutfitsSectionData();
      if (res && res.id) openOutfitPickerModal(res.id);
    } catch (err) {
      if (typeof showToast === 'function') showToast(err.message || 'Error');
    } finally {
      state.quickCreatingOutfit = false;
    }
  };

  window.openOutfitModal = function (outfitId, defaultDay = 1) {
    ensureWardrobeModals();
    state.outfitEditId = outfitId || null;
    const existing = outfitId ? state.outfits.find(o => o.id === outfitId) : null;

    document.getElementById('om-modal-title').textContent = existing ? wt('editOutfitTitle') : wt('createOutfitTitle');
    document.getElementById('om-day-label').textContent = wt('dayFieldLabel');
    document.getElementById('om-traveler-label').textContent = wt('travelerFieldLabel');
    document.getElementById('om-occasion-label').textContent = wt('occasionLabel');
    document.getElementById('om-notes-label').textContent = wt('notesLabel');
    document.getElementById('om-cancel-btn').textContent = wt('cancelBtn');
    document.getElementById('om-save-btn').textContent = wt('saveBtn');

    const selectedDay = existing ? existing.day_index : (defaultDay || 1);
    const maxDay = Math.min(60, Math.max(getTripDayCount() + 2, selectedDay));
    const daySel = document.getElementById('om-day-input');
    const dayOpts = [];
    for (let d = 1; d <= maxDay; d++) {
      const ds = formatTripDayDate(d);
      const lbl = ds ? `${wt('dayLabel', d)} · ${ds}` : wt('dayLabel', d);
      dayOpts.push(`<option value="${d}">${esc(lbl)}</option>`);
    }
    daySel.innerHTML = dayOpts.join('');
    daySel.value = String(selectedDay);

    const occInp = document.getElementById('om-occasion-input');
    occInp.value = existing ? existing.occasion : '';
    occInp.placeholder = (wt('occasionPresets') || [])[0] || 'Evening / Restaurant';
    document.getElementById('om-notes-input').value = existing ? (existing.notes || '') : '';
    document.getElementById('om-notes-input').placeholder = wt('notesPlaceholder');

    const defaultOutfitTrav = existing
      ? existing.traveler
      : ((state.outfitTraveler !== 'all' && state.outfitTraveler !== '__unassigned__') ? state.outfitTraveler : '');
    populateTravelerDropdown(document.getElementById('om-traveler-select'), defaultOutfitTrav);

    const chipsEl = document.getElementById('om-occasion-chips');
    chipsEl.innerHTML = (wt('occasionPresets') || []).map(p =>
      `<button type="button" onclick="document.getElementById('om-occasion-input').value='${esc(p).replace(/'/g, "\\'")}'" class="px-2 py-0.5 rounded-full bg-[var(--bg-surface-elevated)] hover:bg-[var(--bg-surface-hover)] border border-[var(--border-hairline)] text-[10.5px] font-medium text-[var(--text-muted)] hover:text-[var(--text-primary)]">${esc(p)}</button>`
    ).join('');

    const modal = document.getElementById('wardrobe-outfit-modal');
    modal.classList.remove('hidden');
    modal.classList.add('flex');
    setTimeout(() => occInp.focus(), 40);
  };

  window.closeOutfitModal = function () {
    const modal = document.getElementById('wardrobe-outfit-modal');
    if (modal) { modal.classList.add('hidden'); modal.classList.remove('flex'); }
  };

  window.submitOutfitForm = async function (e) {
    e.preventDefault();
    if (typeof activeTrip === 'undefined' || !activeTrip) return;
    const day_index = Math.max(1, parseInt(document.getElementById('om-day-input').value || '1', 10) || 1);
    const occasion = document.getElementById('om-occasion-input').value.trim();
    const traveler = document.getElementById('om-traveler-select').value || null;
    const notes = document.getElementById('om-notes-input').value.trim();
    if (!occasion) return;

    try {
      let createdId = null;
      if (state.outfitEditId) {
        await apiRequest(`/api/outfits/${state.outfitEditId}`, {
          method: 'PATCH',
          body: { day_index, occasion, traveler, notes },
        });
      } else {
        const sort_order = state.outfits.filter(o => (o.day_index || 1) === day_index).length;
        const res = await apiRequest(`/api/trips/${activeTrip.id}/outfits`, {
          method: 'POST',
          body: { day_index, occasion, traveler, notes, sort_order },
        });
        createdId = res.id;
      }
      state.samplePreviewMode = false;
      closeOutfitModal();
      await loadOutfitsSectionData();
      if (createdId) openOutfitPickerModal(createdId);
    } catch (err) {
      if (typeof showToast === 'function') showToast(err.message || 'Error');
    }
  };

  window.deleteOutfitSlot = function (outfitId) {
    const outfit = state.outfits.find(o => o.id === outfitId);
    const occ = outfit ? outfit.occasion : '';
    const itemCount = outfit ? (outfit.items || []).length : 0;
    const extraOpt = itemCount > 0
      ? { label: wt('deleteOutfitPrunePrompt'), checked: false }
      : null;

    showWardrobeDangerConfirm(
      wt('deleteOutfitTitle'),
      wt('deleteOutfitDesc', occ, itemCount),
      wt('deleteBtn'),
      async (pruneUnused) => {
        try {
          await apiRequest(`/api/outfits/${outfitId}?prune_unused=${pruneUnused ? 'true' : 'false'}`, { method: 'DELETE' });
          await loadOutfitsSectionData();
          await refreshActiveTripSilent();
        } catch (err) {
          if (typeof showToast === 'function') showToast(err.message || 'Error');
        }
      },
      extraOpt
    );
  };

  window.removeGarmentFromOutfit = async function (outfitId, wardrobeItemId, garmentName) {
    const outfitObj = state.outfits.find(o => o.id === outfitId);
    const occLabel = outfitObj ? outfitObj.occasion : '';
    try {
      const res = await apiRequest(`/api/outfits/${outfitId}/items/${wardrobeItemId}`, { method: 'DELETE' });
      await loadOutfitsSectionData();
      await refreshActiveTripSilent();
      if (typeof showToast === 'function') {
        showToast(wt('removedFromOutfitUndo', garmentName, occLabel), {
          label: wt('undoAction'),
          onClick: async () => {
            dismissWardrobePruneBar();
            try {
              await apiRequest(`/api/outfits/${outfitId}/items`, {
                method: 'POST',
                body: { wardrobe_item_ids: [wardrobeItemId] },
              });
              await loadOutfitsSectionData();
              await refreshActiveTripSilent();
            } catch (_) {}
          },
        });
      }
      if (res.remaining_outfit_uses === 0 && res.checklist_item_id && res.checklist_item_status !== 'packed') {
        showWardrobePruneBar(garmentName, res.checklist_item_id);
      }
    } catch (err) {
      if (typeof showToast === 'function') showToast(err.message || 'Error');
    }
  };

  window.openOutfitPickerModal = async function (outfitId) {
    ensureWardrobeModals();
    state.pickerOutfitId = outfitId;
    state.pickerSelected.clear();
    state.pickerCat = 'all';
    state.pickerSearch = '';
    state.pickerTab = state.wardrobe.length > 0 ? 'existing' : 'quicknew';
    state.quickPhotoBlobs = null;
    if (!state.wardrobe.length) await loadWardrobeItems();

    const outfit = state.outfits.find(o => o.id === outfitId);
    const effOwners = outfit ? getOutfitEffectiveOwners(outfit) : [];
    const activeFilterOwner = (state.outfitTraveler !== 'all' && state.outfitTraveler !== '__unassigned__') ? state.outfitTraveler : null;
    const primaryOwner = (effOwners.length === 1 ? effOwners[0] : null) || activeFilterOwner;
    state.pickerTraveler = primaryOwner || 'all';
    state.pickerIncludeUnassigned = true;

    document.getElementById('pk-title').textContent = wt('pickerTitle');
    document.getElementById('pk-subtitle').textContent = outfit
      ? `${wt('dayLabel', outfit.day_index)} · ${outfit.occasion}${primaryOwner ? ' · ' + primaryOwner : ''}`
      : '';
    document.getElementById('pk-tab-existing').textContent = wt('pickerTabExisting');
    document.getElementById('pk-tab-quicknew').textContent = wt('pickerTabQuickNew');
    document.getElementById('pk-cancel-btn').textContent = wt('cancelBtn');

    renderOutfitPickerBody();
    const modal = document.getElementById('wardrobe-picker-modal');
    modal.classList.remove('hidden');
    modal.classList.add('flex');
  };

  window.closeOutfitPickerModal = function () {
    const modal = document.getElementById('wardrobe-picker-modal');
    if (modal) { modal.classList.add('hidden'); modal.classList.remove('flex'); }
  };

  window.switchPickerTab = function (tab) {
    state.pickerTab = tab === 'quicknew' ? 'quicknew' : 'existing';
    renderOutfitPickerBody();
  };

  function buildPickerGridHtml() {
    const outfit = state.outfits.find(o => o.id === state.pickerOutfitId);
    const alreadyInOutfit = new Set(((outfit && outfit.items) || []).map(x => x.id));
    const specificMember = (state.pickerTraveler !== 'all' && state.pickerTraveler !== '__unassigned__')
      ? state.pickerTraveler
      : null;

    const filtered = state.wardrobe.filter(g => {
      if (state.pickerCat !== 'all' && g.category !== state.pickerCat) return false;
      if (state.pickerTraveler === '__unassigned__') {
        if (g.traveler) return false;
      } else if (specificMember) {
        const isOwn = g.traveler === specificMember;
        const isUnassigned = !g.traveler;
        if (!isOwn && !(state.pickerIncludeUnassigned && isUnassigned)) return false;
      }
      if (state.pickerSearch.trim()) {
        const q = state.pickerSearch.trim().toLowerCase();
        if (!g.name.toLowerCase().includes(q) && !(g.tags || []).some(tg => tg.toLowerCase().includes(q))) return false;
      }
      return true;
    });

    if (specificMember && state.pickerIncludeUnassigned) {
      filtered.sort((a, b) => (a.traveler === specificMember ? 0 : 1) - (b.traveler === specificMember ? 0 : 1));
    }

    if (filtered.length === 0) {
      const canResetMember = state.pickerTraveler !== 'all';
      return `<div class="py-8 text-center space-y-2">
                <div class="text-xs text-[var(--text-muted)]">${esc(wt('emptyClosetFilter'))}</div>
                ${canResetMember ? `<button type="button" onclick="setPickerTraveler('all')" class="px-3 py-1 rounded-lg dp-v-soft text-[11px] font-semibold">${esc(wt('showAllClosetAction'))}</button>` : ''}
              </div>`;
    }
    return `<div class="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
              ${filtered.map(g => {
                const isAlready = alreadyInOutfit.has(g.id);
                const isSel = state.pickerSelected.has(g.id);
                return `
                  <button type="button" ${isAlready ? 'disabled' : ''} onclick="togglePickerGarment('${g.id}')" class="relative rounded-xl border overflow-hidden text-start flex flex-col transition-all ${isAlready ? 'opacity-50 border-[var(--border-hairline)] cursor-not-allowed' : isSel ? 'ring-2 dp-v-soft' : 'border-[var(--border-hairline)] bg-[var(--bg-surface)] hover:border-[var(--border-strong)]'}" style="${isSel ? 'border-color:var(--outfit-primary);--tw-ring-color:var(--outfit-border);' : ''}">
                    <div class="aspect-square w-full dp-garment-frame bg-[var(--bg-canvas)] flex items-center justify-center overflow-hidden">
                      ${g.thumb_url ? `<img src="${esc(g.thumb_url)}" alt="${esc(g.name)}" loading="lazy" class="dp-garment-img w-full h-full object-cover" />` : `<i class="fa-solid ${CAT_ICONS[g.category] || 'fa-shirt'} text-2xl text-[var(--text-faint)]"></i>`}
                    </div>
                    <span class="absolute top-1.5 end-1.5 w-5 h-5 rounded-full flex items-center justify-center text-[10px] ${(isAlready || isSel) ? 'dp-v-btn' : 'bg-white/85 border border-black/25'}">${(isAlready || isSel) ? '<i class="fa-solid fa-check"></i>' : ''}</span>
                    <div class="px-2 py-1.5 space-y-0.5">
                      <div dir="auto" class="text-[11px] font-semibold text-[var(--text-primary)] dp-line-clamp-2 leading-tight">${esc(g.name)}</div>
                      ${g.traveler ? `<div class="inline-flex items-center gap-1 text-[9.5px] font-medium text-[var(--text-muted)] truncate max-w-full"><span class="w-1.5 h-1.5 rounded-full shrink-0" style="background-color:${travelerDotColor(g.traveler)}"></span><span dir="auto" class="truncate">${esc(g.traveler)}</span></div>` : ''}
                    </div>
                  </button>
                `;
              }).join('')}
            </div>`;
  }

  function updatePickerApplyBtn() {
    const applyBtn = document.getElementById('pk-apply-btn');
    if (applyBtn) {
      applyBtn.textContent = wt('pickerApplyBtn', state.pickerSelected.size);
      applyBtn.disabled = state.pickerSelected.size === 0;
    }
  }

  window.setPickerTraveler = function (trav) { state.pickerTraveler = trav || 'all'; renderOutfitPickerBody(); };
  window.togglePickerIncludeUnassigned = function () {
    state.pickerIncludeUnassigned = !state.pickerIncludeUnassigned;
    renderOutfitPickerBody();
  };
  window.setPickerCat = function (c) { state.pickerCat = c; renderOutfitPickerBody(); };
  window.setPickerSearch = function (v) {
    state.pickerSearch = v;
    const grid = document.getElementById('pk-results-grid');
    if (grid) grid.innerHTML = buildPickerGridHtml();
    else renderOutfitPickerBody();
    const clr = document.getElementById('pk-search-clear');
    if (clr) clr.classList.toggle('hidden', !v);
  };
  window.clearPickerSearch = function () {
    const inp = document.getElementById('pk-search-input');
    if (inp) { inp.value = ''; inp.focus(); }
    window.setPickerSearch('');
  };
  window.togglePickerGarment = function (id) {
    if (state.pickerSelected.has(id)) state.pickerSelected.delete(id);
    else state.pickerSelected.add(id);
    const grid = document.getElementById('pk-results-grid');
    if (grid) {
      grid.innerHTML = buildPickerGridHtml();
      updatePickerApplyBtn();
    } else {
      renderOutfitPickerBody();
    }
  };

  function renderOutfitPickerBody() {
    const isNew = state.pickerTab === 'quicknew';
    const tabEx = document.getElementById('pk-tab-existing');
    const tabNw = document.getElementById('pk-tab-quicknew');
    tabEx.className = !isNew ? 'px-3 py-1 rounded-md text-xs font-bold dp-v-btn' : 'px-3 py-1 rounded-md text-xs font-semibold text-[var(--text-muted)]';
    tabNw.className = isNew ? 'px-3 py-1 rounded-md text-xs font-bold dp-v-btn' : 'px-3 py-1 rounded-md text-xs font-semibold text-[var(--text-muted)]';

    const footer = document.getElementById('pk-footer');
    const body = document.getElementById('pk-body');

    if (isNew) {
      footer.classList.add('hidden');
      const isMob = isMobileCameraCapable();
      const outfit = state.outfits.find(o => o.id === state.pickerOutfitId);
      const members = getAllKnownFamilyMembers();
      const defaultTrav = (outfit && outfit.traveler)
        || ((state.pickerTraveler !== 'all' && state.pickerTraveler !== '__unassigned__') ? state.pickerTraveler : '');
      body.innerHTML = `
        <form onsubmit="submitQuickGarmentIntoOutfit(event)" class="space-y-3.5 max-w-md mx-auto">
          <div class="flex items-center gap-3">
            <div id="qk-photo-preview" class="w-20 h-20 rounded-xl bg-[var(--bg-canvas)] border border-dashed border-[var(--border-strong)] flex items-center justify-center overflow-hidden shrink-0 text-[var(--text-faint)]">
              <i class="fa-solid fa-camera text-lg"></i>
            </div>
            <div class="flex-1 space-y-1.5">
              <div class="flex flex-wrap items-center gap-2">
                ${isMob ? `
                  <label class="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg dp-v-btn text-xs font-bold cursor-pointer transition-colors shadow-2xs">
                    <i class="fa-solid fa-camera text-[11px]"></i>
                    <span>${esc(wt('takePhotoBtn'))}</span>
                    <input id="qk-camera-input" type="file" accept="image/*" capture="environment" onchange="handleQuickGarmentPhoto(this)" class="hidden" />
                  </label>
                ` : ''}
                <label class="inline-flex items-center gap-1.5 px-3 py-2 rounded-lg bg-[var(--bg-canvas)] hover:bg-[var(--bg-surface-hover)] border border-[var(--border-hairline)] text-xs font-semibold text-[var(--text-primary)] cursor-pointer transition-colors">
                  <i class="fa-solid ${isMob ? 'fa-images' : 'fa-camera'} text-[11px] dp-v-icon"></i>
                  <span>${esc(isMob ? wt('fromGalleryBtn') : wt('choosePhotoBtn'))}</span>
                  <input id="qk-gallery-input" type="file" accept="image/*" onchange="handleQuickGarmentPhoto(this)" class="hidden" />
                </label>
              </div>
              <div id="qk-photo-status" class="text-[11px] text-[var(--text-muted)]"></div>
            </div>
          </div>
          <div>
            <div class="flex items-center justify-between gap-2 mb-1">
              <label for="qk-name" class="block text-xs font-semibold text-[var(--text-primary)]">${esc(wt('garmentNameLabel'))}</label>
              <span id="qk-autoname-hint" class="hidden text-[10.5px] font-medium dp-v-text"></span>
            </div>
            <input id="qk-name" dir="auto" type="text" maxlength="200" oninput="onGarmentNameManualInput('qk')" placeholder="${esc(wt('garmentNamePlaceholder'))}" class="w-full px-3 py-2 rounded-xl bg-[var(--bg-canvas)] border border-[var(--border-hairline)] text-sm text-[var(--text-primary)]" />
          </div>
          <div class="grid grid-cols-2 gap-3">
            <div>
              <label for="qk-cat" class="block text-xs font-semibold text-[var(--text-primary)] mb-1">${esc(wt('garmentCatLabel'))}</label>
              <select id="qk-cat" onchange="onGarmentCategoryChange('qk')" class="w-full px-3 py-2 rounded-xl bg-[var(--bg-canvas)] border border-[var(--border-hairline)] text-sm text-[var(--text-primary)] [&>option]:bg-white dark:[&>option]:bg-[#15181F]">
                ${['top', 'bottom', 'dress', 'shoes', 'outerwear', 'swimwear', 'accessory'].map(c => `<option value="${c}">${esc(catLabel(c))}</option>`).join('')}
              </select>
            </div>
            <div>
              <label for="qk-traveler" class="block text-xs font-semibold text-[var(--text-primary)] mb-1">${esc(wt('garmentTravelerLabel'))}</label>
              <select id="qk-traveler" class="w-full px-3 py-2 rounded-xl bg-[var(--bg-canvas)] border border-[var(--border-hairline)] text-sm text-[var(--text-primary)] [&>option]:bg-white dark:[&>option]:bg-[#15181F]">
                <option value="">${esc(wt('sharedOpt'))}</option>
                ${members.map(m => `<option value="${esc(m)}" ${m === defaultTrav ? 'selected' : ''}>${esc(m)}</option>`).join('')}
              </select>
            </div>
          </div>
          <div>
            <label for="qk-tags" class="block text-xs font-semibold text-[var(--text-primary)] mb-1">${esc(wt('garmentTagsLabel'))}</label>
            <input id="qk-tags" dir="auto" type="text" placeholder="${esc(wt('garmentTagsPlaceholder'))}" class="w-full px-3 py-2 rounded-xl bg-[var(--bg-canvas)] border border-[var(--border-hairline)] text-sm text-[var(--text-primary)]" />
          </div>
          <div class="flex justify-end gap-2 pt-2">
            <button type="button" onclick="closeOutfitPickerModal()" class="px-3.5 py-2 rounded-xl border border-[var(--border-hairline)] text-xs font-semibold text-[var(--text-muted)]">${esc(wt('cancelBtn'))}</button>
            <button type="submit" id="qk-submit-btn" class="px-4 py-2 rounded-xl dp-v-btn text-xs font-bold">${esc(wt('saveBtn'))}</button>
          </div>
        </form>
      `;
      return;
    }

    footer.classList.remove('hidden');
    updatePickerApplyBtn();

    const members = getAllKnownFamilyMembers();
    const cats = ['all', 'top', 'bottom', 'dress', 'shoes', 'outerwear', 'swimwear', 'accessory'];
    const isSpecificMember = state.pickerTraveler !== 'all' && state.pickerTraveler !== '__unassigned__';
    const pickerMemberRow = members.length > 0 ? `
      <div class="flex flex-wrap items-center gap-1.5">
        <button type="button" onclick="setPickerTraveler('all')" class="px-2.5 py-1 rounded-full text-[11px] font-semibold border transition-colors ${state.pickerTraveler === 'all' ? 'dp-v-pill-active' : 'bg-[var(--bg-surface)] text-[var(--text-muted)] border-[var(--border-hairline)] hover:text-[var(--text-primary)]'}">${esc(wt('allMembersFilter'))}</button>
        ${members.map(m => `
          <button type="button" onclick="setPickerTraveler('${esc(m).replace(/'/g, "\\'")}')" class="px-2.5 py-1 rounded-full text-[11px] font-semibold border inline-flex items-center gap-1.5 transition-colors ${state.pickerTraveler === m ? 'dp-v-pill-active' : 'bg-[var(--bg-surface)] text-[var(--text-muted)] border-[var(--border-hairline)] hover:text-[var(--text-primary)]'}">
            <span class="w-1.5 h-1.5 rounded-full" style="background-color:${state.pickerTraveler === m ? '#FFFFFF' : travelerDotColor(m)}"></span>
            <span dir="auto">${esc(m)}</span>
          </button>
        `).join('')}
        <button type="button" onclick="setPickerTraveler('__unassigned__')" class="px-2.5 py-1 rounded-full text-[11px] font-semibold border transition-colors ${state.pickerTraveler === '__unassigned__' ? 'dp-v-pill-active' : 'bg-[var(--bg-surface)] text-[var(--text-muted)] border-[var(--border-hairline)] hover:text-[var(--text-primary)]'}">${esc(wt('unassignedFilter'))}</button>
        ${isSpecificMember ? `
          <button type="button" onclick="togglePickerIncludeUnassigned()" class="px-2.5 py-1 rounded-full text-[11px] font-semibold border inline-flex items-center gap-1 transition-colors ${state.pickerIncludeUnassigned ? 'dp-v-pill' : 'bg-[var(--bg-canvas)] border-dashed border-[var(--border-strong)] text-[var(--text-faint)]'}">
            <i class="fa-solid ${state.pickerIncludeUnassigned ? 'fa-check' : 'fa-plus'} text-[9px]"></i>
            <span>${esc(wt('includeUnassignedChip'))}</span>
          </button>
        ` : ''}
      </div>
    ` : '';

    body.innerHTML = `
      <div class="space-y-3">
        <div class="relative">
          <i class="fa-solid fa-magnifying-glass text-xs text-[var(--text-faint)] absolute start-3 top-1/2 -translate-y-1/2"></i>
          <input id="pk-search-input" type="text" value="${esc(state.pickerSearch)}" oninput="setPickerSearch(this.value)" placeholder="${esc(wt('searchClosetPlaceholder'))}" class="w-full ps-8 pe-7 py-1.5 rounded-xl bg-[var(--bg-canvas)] border border-[var(--border-hairline)] text-xs text-[var(--text-primary)] focus:outline-none focus:border-[var(--border-strong)]" />
          <button type="button" id="pk-search-clear" onclick="clearPickerSearch()" class="${state.pickerSearch ? '' : 'hidden'} absolute end-2 top-1/2 -translate-y-1/2 w-5 h-5 rounded-full text-[var(--text-faint)] hover:text-[var(--text-primary)] flex items-center justify-center"><i class="fa-solid fa-xmark text-[10px]"></i></button>
        </div>
        ${pickerMemberRow}
        <div class="flex flex-wrap gap-1.5">
          ${cats.map(c => `<button type="button" onclick="setPickerCat('${c}')" class="px-2.5 py-1 rounded-full text-[11px] font-semibold border ${state.pickerCat === c ? 'dp-v-pill-active' : 'bg-[var(--bg-surface)] text-[var(--text-muted)] border-[var(--border-hairline)]'}">${esc(catLabel(c))}</button>`).join('')}
        </div>
        <div id="pk-results-grid">${buildPickerGridHtml()}</div>
      </div>
    `;
  }

  async function processQuickGarmentPhotoFile(file, selectNameAfter) {
    if (!file) return;
    const statusEl = document.getElementById('qk-photo-status');
    if (statusEl) statusEl.textContent = wt('compressingMsg');
    try {
      const blobs = await compressImageToWebpPair(file);
      state.quickPhotoBlobs = blobs;
      const prev = document.getElementById('qk-photo-preview');
      if (prev) prev.innerHTML = `<img src="${blobs.previewUrl}" alt="" class="w-full h-full object-cover" />`;
      if (statusEl) {
        statusEl.textContent = wt('compressedHint', Math.max(1, Math.round(blobs.mainBlob.size / 1024)), Math.max(1, Math.round(blobs.thumbBlob.size / 1024)));
      }
      const nameInp = document.getElementById('qk-name');
      const catSel = document.getElementById('qk-cat');
      const hintEl = document.getElementById('qk-autoname-hint');
      applyAutoNameIfEligible(nameInp, catSel ? catSel.value : 'top', hintEl);
      if (selectNameAfter && nameInp) {
        setTimeout(() => { nameInp.focus(); nameInp.select(); }, 50);
      }
    } catch (err) {
      if (statusEl) statusEl.textContent = err && err.message ? err.message : 'Error';
    }
  }

  window.handleQuickGarmentPhoto = async function (input) {
    const file = input && input.files && input.files[0];
    if (input) input.value = '';
    if (!file) return;
    await processQuickGarmentPhotoFile(file, false);
  };

  window.submitQuickGarmentIntoOutfit = async function (e) {
    e.preventDefault();
    const btn = document.getElementById('qk-submit-btn');
    btn.disabled = true;
    btn.textContent = wt('savingBtn');
    try {
      let uploadMeta = null;
      if (state.quickPhotoBlobs) uploadMeta = await uploadCompressedPhotoPair(state.quickPhotoBlobs);
      const category = document.getElementById('qk-cat').value;
      const rawName = document.getElementById('qk-name').value.trim();
      const name = rawName || buildAutoGarmentName(category);
      const travEl = document.getElementById('qk-traveler');
      const traveler = (travEl && travEl.value) ? travEl.value : null;
      const tags = document.getElementById('qk-tags').value.split(',').map(s => s.trim()).filter(Boolean);
      const body = { name, category, traveler, tags };
      if (uploadMeta) {
        body.id = uploadMeta.item_id;
        body.image_key = uploadMeta.image_key;
        body.thumb_key = uploadMeta.thumb_key;
      }
      const created = await apiRequest('/api/wardrobe/items', { method: 'POST', body });
      await apiRequest(`/api/outfits/${state.pickerOutfitId}/items`, {
        method: 'POST',
        body: { wardrobe_item_ids: [created.id] },
      });
      closeOutfitPickerModal();
      await loadOutfitsSectionData();
      await refreshActiveTripSilent();
      if (typeof showToast === 'function') showToast(wt('pickerAssignedToast', 1));
    } catch (err) {
      if (typeof showToast === 'function') showToast(err.message || 'Error');
    } finally {
      btn.disabled = false;
      btn.textContent = wt('saveBtn');
    }
  };

  window.applyOutfitPickerSelection = async function () {
    const ids = Array.from(state.pickerSelected);
    if (!ids.length || !state.pickerOutfitId) return;
    try {
      await apiRequest(`/api/outfits/${state.pickerOutfitId}/items`, {
        method: 'POST',
        body: { wardrobe_item_ids: ids },
      });
      closeOutfitPickerModal();
      await loadOutfitsSectionData();
      await refreshActiveTripSilent();
      if (typeof showToast === 'function') showToast(wt('pickerAssignedToast', ids.length));
    } catch (err) {
      if (typeof showToast === 'function') showToast(err.message || 'Error');
    }
  };

  // =========================================================================
  // LAYER 3: DECORATE ACTIVE TRIP ROWS + DISMISSIBLE ZERO-OUTFIT HINT BANNER
  // =========================================================================
  function injectChecklistHintBannerIfNeeded() {
    const existing = document.getElementById('dp-outfits-checklist-hint');
    if (existing) existing.remove();
    if (typeof activeTrip === 'undefined' || !activeTrip) return;

    // Show only when trip has 0 planned outfits and user hasn't dismissed it
    let dismissed = false;
    try { dismissed = localStorage.getItem(DISMISS_HINT_KEY) === '1'; } catch (_) {}
    if (dismissed) return;

    const anyLinkedOutfit = (typeof items !== 'undefined' && Array.isArray(items))
      && items.some(it => Array.isArray(it.outfit_refs) && it.outfit_refs.length > 0);
    if (anyLinkedOutfit || state.outfits.length > 0) return;

    const container = document.getElementById('checklist-container');
    if (!container || !container.firstElementChild) return;

    const banner = document.createElement('div');
    banner.id = 'dp-outfits-checklist-hint';
    banner.className = 'rounded-xl px-3.5 py-2.5 dp-v-soft flex items-center justify-between gap-2.5 text-xs';
    banner.innerHTML = `
      <button type="button" onclick="switchSection('outfits')" class="flex items-center gap-2 min-w-0 text-start font-semibold hover:underline focus:outline-none">
        <i class="fa-solid fa-shirt text-[11px] dp-v-icon shrink-0"></i>
        <span>${esc(wt('hintBannerText'))}</span>
        <i class="fa-solid fa-arrow-right rtl:rotate-180 text-[10px] shrink-0"></i>
      </button>
      <button type="button" onclick="dismissOutfitsChecklistHint()" aria-label="Dismiss" class="w-6 h-6 rounded-md dp-v-text opacity-70 hover:opacity-100 flex items-center justify-center shrink-0">
        <i class="fa-solid fa-xmark text-xs"></i>
      </button>
    `;

    // Place right above Clothing & Footwear category card if present, else top of checklist
    const clothingHeader = container.querySelector("[onclick*=\"toggleCategoryCollapse('clothing'\"]");
    const clothingCard = clothingHeader ? clothingHeader.closest('.mc-card') : null;
    if (clothingCard && clothingCard.parentNode === container) {
      clothingCard.insertAdjacentElement('beforebegin', banner);
    } else {
      container.insertAdjacentElement('afterbegin', banner);
    }
  }

  function decorateChecklistWithWardrobeInfo() {
    if (typeof items === 'undefined' || !Array.isArray(items)) return;
    items.forEach(it => {
      if (!it.wardrobe_item_id && (!it.outfit_refs || !it.outfit_refs.length)) return;
      const row = document.getElementById(`row-${it.id}`);
      if (!row || row.dataset.wardrobeDecorated === '1') return;
      row.dataset.wardrobeDecorated = '1';

      const primaryWrap = row.firstElementChild;
      if (!primaryWrap) return;

      // 1. Subtle 32x32 garment photo thumbnail (click zooms full photo)
      if (it.wardrobe_thumb_url) {
        const thumbBtn = document.createElement('button');
        thumbBtn.type = 'button';
        thumbBtn.className = 'w-8 h-8 rounded-lg overflow-hidden border border-[var(--border-hairline)] dp-garment-frame bg-[var(--bg-canvas)] shrink-0 hover:scale-105 transition-transform';
        thumbBtn.title = it.text;
        thumbBtn.innerHTML = `<img src="${esc(it.wardrobe_thumb_url)}" alt="" loading="lazy" class="dp-garment-img w-full h-full object-cover" />`;
        thumbBtn.addEventListener('click', (ev) => {
          ev.stopPropagation();
          openWardrobeLightbox(it.wardrobe_image_url || it.wardrobe_thumb_url, it.text);
        });
        const checkboxBtn = primaryWrap.firstElementChild;
        if (checkboxBtn && checkboxBtn.nextSibling) {
          primaryWrap.insertBefore(thumbBtn, checkboxBtn.nextSibling);
        }
      }

      // 2. Crisp rounded-md single-line violet outfit badge:
      // - Desktop (sm:+): compact inline badge in meta sub-row under title
      // - Mobile (<640px): full-width sub-row beneath the row so "Used in 2 outfits" / "Outfit: Day 1 · Daily jeans" NEVER truncates to "Used..."!
      const refs = Array.isArray(it.outfit_refs) ? it.outfit_refs : [];
      if (refs.length > 0) {
        const textCol = primaryWrap.querySelector('div.flex-1.min-w-0');
        const summaryTitle = refs.map(r => `${wt('dayLabel', r.day_index)} · ${r.occasion}`).join(', ');
        const shortLbl = refs.length === 1
          ? wt('usedInOne', `${wt('dayLabel', refs[0].day_index)} · ${refs[0].occasion}`)
          : wt('usedInMany', refs.length);

        const makeBadgeBtn = (extraCls) => {
          const pill = document.createElement('button');
          pill.type = 'button';
          pill.title = summaryTitle;
          pill.className = `items-center gap-1 px-2 py-0.5 rounded-md text-[10.5px] font-semibold dp-v-pill whitespace-nowrap max-w-full hover:opacity-90 transition-opacity ${extraCls}`;
          pill.innerHTML = `<i class="fa-solid fa-shirt text-[9px] shrink-0"></i><span class="truncate">${esc(shortLbl)}</span>${refs.length > 1 ? '<i class="fa-solid fa-chevron-down text-[8px] opacity-70 ms-0.5 shrink-0"></i>' : ''}`;
          pill.addEventListener('click', (ev) => {
            ev.stopPropagation();
            if (refs.length > 1) {
              openWardrobeRefsPopover(pill, it.text, refs);
            } else {
              state.subTab = 'outfits';
              switchSection('outfits');
            }
          });
          return pill;
        };

        if (textCol) {
          let metaRow = textCol.children[1];
          if (!metaRow) {
            metaRow = document.createElement('div');
            metaRow.className = 'hidden sm:flex flex-wrap items-center gap-x-2 gap-y-1 mt-1 text-[11px] text-[var(--text-faint)]';
            textCol.appendChild(metaRow);
          }
          metaRow.appendChild(makeBadgeBtn('hidden sm:inline-flex'));
        }

        // Full-width mobile sub-row under title + action icons
        row.classList.add('flex-wrap', 'sm:flex-nowrap');
        const mobSub = document.createElement('div');
        mobSub.className = 'flex sm:hidden items-center gap-1.5 w-full ps-8 pt-1.5 min-w-0';
        mobSub.appendChild(makeBadgeBtn('inline-flex'));
        row.appendChild(mobSub);
      }
    });

    injectChecklistHintBannerIfNeeded();
    refreshMobileScrollFades();
  }

  function refreshMobileScrollFades() {
    const targets = [
      document.querySelector('nav.mc-nav-shell'),
      document.getElementById('category-jump-bar'),
      document.querySelector('#family-filter-strip > div:first-child'),
    ].filter(Boolean);
    targets.forEach(el => {
      const hasOverflow = el.scrollWidth > el.clientWidth + 4;
      el.classList.toggle('mc-scroll-fade-active', hasOverflow);
    });
    syncMobileStickyHeaderOffset();
  }

  function syncMobileStickyHeaderOffset() {
    const hdr = document.querySelector('header.mc-header');
    const navRow = document.getElementById('mc-nav-trip-row');
    if (!hdr || !navRow) return;
    if (window.innerWidth < 640) {
      // Dynamically hide BOTH brand logo AND Admin/Ops/Theme/HE utility row (even if they wrap to 2 rows!)
      const hidePx = Math.max(0, navRow.offsetTop - 6);
      hdr.style.setProperty('--mc-mobile-header-top', `-${hidePx}px`);
    } else {
      hdr.style.removeProperty('--mc-mobile-header-top');
    }
  }

  // =========================================================================
  // HOOKS INTO APP NAVIGATION, TRIP LIFECYCLE, SKIP GUARD & LANGUAGE
  // =========================================================================
  function initWardrobeModule() {
    injectNavAndSection();
    ensureWardrobeModals();
    syncMobileStickyHeaderOffset();

    if (!window._dpMobileStickyBound) {
      window._dpMobileStickyBound = true;
      window.addEventListener('resize', refreshMobileScrollFades, { passive: true });
      const hdr = document.querySelector('header.mc-header');
      if (hdr && typeof ResizeObserver !== 'undefined') {
        try {
          const ro = new ResizeObserver(() => syncMobileStickyHeaderOffset());
          ro.observe(hdr);
        } catch (_) {}
      }
    }

    if (typeof window.switchSection === 'function' && !window.switchSection._wardrobeWrapped) {
      const origSwitch = window.switchSection;
      window.switchSection = function (section) {
        const secEl = document.getElementById('section-outfits');
        const navEl = document.getElementById('nav-outfits');
        if (section === 'outfits') {
          currentSection = 'outfits';
          ['checklist', 'tobuy', 'masters', 'presets'].forEach(s => {
            const el = document.getElementById(`section-${s}`);
            const nav = document.getElementById(`nav-${s}`);
            if (el) el.classList.add('hidden');
            if (nav) nav.className = 'mc-nav-item px-2.5 py-1.5 text-xs font-semibold whitespace-nowrap flex items-center gap-1.5';
          });
          if (secEl) secEl.classList.remove('hidden');
          if (navEl) navEl.className = 'mc-nav-item mc-nav-item--active px-2 sm:px-2.5 py-1.5 text-xs font-semibold whitespace-nowrap flex items-center gap-1.5 shrink-0';
          loadOutfitsSectionData();
          return;
        }
        if (secEl) secEl.classList.add('hidden');
        if (navEl) navEl.className = 'mc-nav-item px-2 sm:px-2.5 py-1.5 text-xs font-semibold whitespace-nowrap flex items-center gap-1.5 shrink-0';
        return origSwitch.apply(this, arguments);
      };
      window.switchSection._wardrobeWrapped = true;
    }

    if (typeof window.selectTrip === 'function' && !window.selectTrip._wardrobeWrapped) {
      const origSelectTrip = window.selectTrip;
      window.selectTrip = async function (...args) {
        state.extraDays = 0;
        state.outfitTraveler = 'all';
        state.samplePreviewMode = false;
        const out = await origSelectTrip.apply(this, args);
        // Always refresh outfit & wardrobe counts in background so nav badge, sidebar card & hint banner stay accurate
        Promise.all([loadTripOutfits(), loadWardrobeItems()]).then(() => {
          updateOutfitsEntryBadges();
          if (typeof currentSection !== 'undefined' && currentSection === 'outfits') {
            renderOutfitsSection();
          } else {
            injectChecklistHintBannerIfNeeded();
          }
        });
        return out;
      };
      window.selectTrip._wardrobeWrapped = true;
    }

    if (typeof window.openTripModal === 'function' && !window.openTripModal._wardrobeWrapped) {
      const origOpenTrip = window.openTripModal;
      window.openTripModal = function (mode, preselectMasterId) {
        injectNewTripOutfitsCheckbox();
        const out = origOpenTrip.apply(this, arguments);
        const wrap = document.getElementById('trip-setup-outfits-wrap');
        const cb = document.getElementById('trip-setup-outfits-cb');
        const lbl = document.getElementById('trip-setup-outfits-label');
        if (lbl) lbl.textContent = wt('newTripOutfitsCb');
        if (cb) cb.checked = false;
        if (wrap) wrap.classList.toggle('hidden', mode === 'edit');
        return out;
      };
      window.openTripModal._wardrobeWrapped = true;
    }

    if (typeof window.saveTripModal === 'function' && !window.saveTripModal._wardrobeWrapped) {
      const origSaveTrip = window.saveTripModal;
      window.saveTripModal = async function (e) {
        const mode = document.getElementById('trip-modal-mode')?.value;
        const openOutfitsAfter = mode !== 'edit' && !!document.getElementById('trip-setup-outfits-cb')?.checked;
        const out = await origSaveTrip.apply(this, arguments);
        if (openOutfitsAfter && typeof activeTrip !== 'undefined' && activeTrip) {
          state.showEmptyDaySlots = true;
          state.subTab = 'outfits';
          switchSection('outfits');
        }
        return out;
      };
      window.saveTripModal._wardrobeWrapped = true;
    }

    if (typeof window.setItemStatus === 'function' && !window.setItemStatus._wardrobeWrapped) {
      const origSetStatus = window.setItemStatus;
      window.setItemStatus = async function (id, newStatus, bypassLaundryGuard) {
        const item = (typeof items !== 'undefined' && Array.isArray(items)) ? items.find(i => i.id === id) : null;
        const refs = (item && Array.isArray(item.outfit_refs)) ? item.outfit_refs : [];
        const prevStatus = item ? item.status : 'pending';
        const out = await origSetStatus.apply(this, arguments);
        if (newStatus === 'skipped' && item && refs.length > 0 && typeof showToast === 'function') {
          const listStr = refs.map(r => `${wt('dayLabel', r.day_index)} · ${r.occasion}`).join(', ');
          showToast(wt('skipBreaksOutfitsToast', item.text, refs.length, listStr), {
            label: (typeof t === 'function' ? t('undoBtn') : 'Undo'),
            onClick: () => window.setItemStatus(id, prevStatus, true),
          });
        }
        return out;
      };
      window.setItemStatus._wardrobeWrapped = true;
    }

    if (typeof window.renderChecklist === 'function' && !window.renderChecklist._wardrobeWrapped) {
      const origRenderChecklist = window.renderChecklist;
      window.renderChecklist = function (...args) {
        const out = origRenderChecklist.apply(this, args);
        decorateChecklistWithWardrobeInfo();
        return out;
      };
      window.renderChecklist._wardrobeWrapped = true;
    }

    if (typeof window.applyLanguageToDOM === 'function' && !window.applyLanguageToDOM._wardrobeWrapped) {
      const origApplyLang = window.applyLanguageToDOM;
      window.applyLanguageToDOM = function (...args) {
        const out = origApplyLang.apply(this, args);
        updateOutfitsEntryBadges();
        if (typeof currentSection !== 'undefined' && currentSection === 'outfits') {
          renderOutfitsSection();
        } else {
          decorateChecklistWithWardrobeInfo();
        }
        syncMobileStickyHeaderOffset();
        return out;
      };
      window.applyLanguageToDOM._wardrobeWrapped = true;
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initWardrobeModule);
  } else {
    initWardrobeModule();
  }
})();
