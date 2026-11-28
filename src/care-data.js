// PARVARISH kontenti. Har bir maslahatda "ilmiy asos" darajasi ko'rsatiladi:
//   strong — klinik tadqiqotlar bilan tasdiqlangan
//   some   — kichik tadqiqotlar bor, natija va'da beradi
//   low    — ommabop, lekin ilmiy dalil kam (zarari kam bo'lsa — sinab ko'rish mumkin)
// Bu tibbiy maslahat emas. Kuchli soch to'kilishida dermatolog/trixologga murojaat qiling.

export const EVIDENCE = {
  strong: { label: 'Ilmiy asos: kuchli', cls: 'ev-strong' },
  some: { label: 'Ilmiy asos: o\'rtacha', cls: 'ev-some' },
  low: { label: 'Ilmiy asos: kam', cls: 'ev-low' },
};

export const CARE = {
  thick: {
    title: 'Soch qalinlashtirish',
    lead: 'Qalinlik — yangi tolalar soni va har bir tolaning yo\'g\'onligi. Ikkalasiga bosh terisi salomatligi va sabr kerak: natija 3–6 oyda ko\'rinadi.',
    routine: [
      { id: 'th-massage', time: 'Har kuni · 4 daqiqa', title: 'Bosh terisi massaji', text: 'Barmoq uchlari bilan (tirnoq emas) aylanma harakatlar: peshonadan ensaga. Qon aylanishini yaxshilaydi.', ev: 'some', note: '2016-yilgi tadqiqotda kuniga 4 daqiqa massaj 24 haftada tola qalinligini oshirgan.' },
      { id: 'th-rosemary', time: 'Haftada 2–3 marta', title: 'Rozmarin moyi', text: '3–5 tomchi rozmarin efir moyini 1 osh qoshiq tayanch moyga (jojoba, bodom) qo\'shing, ildizlarga surting, 1–2 soatdan keyin yuving.', ev: 'some', note: '2015-yilgi kichik tadqiqotda 6 oyda 2% minoksidilga yaqin natija bergan. Avval tirsak ichida allergiya sinovi qiling.' },
      { id: 'th-protein', time: 'Har kuni', title: 'Oqsil va temir', text: 'Soch — bu oqsil (keratin). Tuxum, baliq, yasmiq, mol go\'shti, yong\'oq. Ko\'p to\'kilsa, ferritin, D vitamini va qalqonsimon bez tahlilini topshiring.', ev: 'strong', note: 'Temir tanqisligi va qalqonsimon bez muammolari soch siyraklashishining tez-tez uchraydigan sabablari.' },
      { id: 'th-gentle', time: 'Doimiy', title: 'Tolalarni asrash', text: 'Qattiq turmak va rezinkalardan qoching, fen va dazmoldan oldin termohimoya surting, nam sochni tarash o\'rniga keng tishli taroq ishlating.', ev: 'strong', note: 'Doimiy tortilish "traksion alopetsiya"ga olib keladi — bu oldini olsa bo\'ladigan to\'kilish turi.' },
      { id: 'th-minox', time: 'Shifokor bilan', title: 'Minoksidil', text: 'Irsiy siyraklashishda eng ko\'p o\'rganilgan dorixona vositasi. Faqat dermatolog maslahati bilan boshlang.', ev: 'strong', note: 'Homiladorlik va emizish davrida tavsiya etilmaydi.' },
    ],
  },
  growth: {
    title: 'Soch o\'sishi',
    lead: 'Soch oyiga o\'rtacha 1–1,5 sm o\'sadi va buni sezilarli tezlashtirib bo\'lmaydi. Lekin uchlar sinmasa, uzunlik to\'planib boradi. Asosiy sir shu.',
    routine: [
      { id: 'gr-trim', time: 'Har 8–12 haftada', title: 'Uchlarni 0,5 sm kesish', text: 'Ayri uchlar yuqoriga qarab yoriladi. Muntazam kesish sinishni to\'xtatadi va uzunlik saqlanadi.', ev: 'some', note: 'Kesish o\'sishni tezlashtirmaydi, lekin sinishning oldini oladi.' },
      { id: 'gr-silk', time: 'Har kecha', title: 'Ipak yostiq jild yoki ipak bosh o\'rami', text: 'Paxta matoga nisbatan ishqalanish kamroq, ertalab tugun va sinishlar kamayadi.', ev: 'low' },
      { id: 'gr-condition', time: 'Har yuvishda', title: 'Konditsioner — faqat uzunlikka', text: 'Shampunni ildizga, konditsionerni uzunlik o\'rtasidan uchgacha surting. Haftada bir marta chuqur parvarish maskasi qiling.', ev: 'strong' },
      { id: 'gr-heat', time: 'Doimiy', title: 'Issiqlikni kamaytirish', text: 'Fenni o\'rta haroratda, 15 sm masofadan ishlating. Dazmolni 185°C dan oshirmang.', ev: 'strong' },
      { id: 'gr-water', time: 'Har kuni', title: 'Suv va uyqu', text: 'Kuniga 1,5–2 litr suv, 7–8 soat uyqu. Kuchli stress 2–3 oydan keyin soch to\'kilishiga olib kelishi mumkin.', ev: 'some' },
    ],
  },
  lashes: {
    title: 'Kiprik va qosh',
    lead: 'Kipriklarning hayot sikli 4–11 hafta. Ularni asrash ko\'pincha "o\'stirish"dan muhimroq: ishqalamang, to\'g\'ri tozalang.',
    routine: [
      { id: 'la-remove', time: 'Har kecha', title: 'Makiyajni yumshoq olish', text: 'Ikki fazali vosita bilan paxta diskni 10 soniya ushlab turing va pastga qarab arting. Ishqalamang.', ev: 'strong' },
      { id: 'la-castor', time: 'Kechqurun', title: 'Kanakunjut moyi', text: 'Toza cho\'tkacha bilan kiprik o\'rtasidan uchiga yupqa surting. Ko\'zga tushirmang, ertalab yuvib tashlang.', ev: 'low', note: 'Namlaydi va kiprikni qalinroq ko\'rsatadi, lekin o\'sishni tezlashtirishi isbotlanmagan. Ko\'z qizarsa, to\'xtating.' },
      { id: 'la-mascara', time: 'Har 3 oyda', title: 'Tushni almashtirish', text: 'Eski tushda bakteriyalar ko\'payadi: ko\'z yallig\'lanishi kiprik to\'kilishiga olib keladi.', ev: 'strong' },
      { id: 'la-serum', time: 'Har kuni', title: 'Peptidli serum', text: 'Kosmetik serumlar kiprikni oziqlantiradi. Bimatoprost asosidagi vositalar samarali, lekin faqat retsept bilan beriladi.', ev: 'some', note: 'Bimatoprost ko\'z rangi va qovoq terisiga ta\'sir qilishi mumkin — faqat oftalmolog nazoratida.' },
      { id: 'la-brow', time: 'Haftada 2 marta', title: 'Qosh uchun moy', text: 'Bodom yoki kanakunjut moyini qosh yo\'nalishi bo\'yicha taroqcha bilan surting. Qoshni ortiqcha yulmang — follikula shikastlanadi.', ev: 'low' },
    ],
  },
  masks: {
    title: 'Uy maskalari',
    lead: 'Uy maskalari asosan uzunlikni namlaydi va yumshatadi. Ular follikulaga ta\'sir qilmaydi, lekin sinishni kamaytirib, sochni chiroyli ko\'rsatadi.',
    masks: [
      { name: 'Tuxum + qatiq', for: 'Mo\'rt, siyrak soch', time: '20 daq', freq: 'Haftada 1', ingredients: ['1 ta tuxum sarig\'i', '3 osh qoshiq tabiiy qatiq', '1 choy qoshiq zaytun moyi'], steps: ['Aralashtiring', 'Nam sochga, uzunlik bo\'ylab surting', 'Sovuq yoki iliq suv bilan yuving (issiq suvda tuxum pishib qoladi)'], ev: 'low' },
      { name: 'Aloe vera + kokos moyi', for: 'Quruq bosh terisi', time: '30 daq', freq: 'Haftada 1–2', ingredients: ['2 osh qoshiq aloe gel', '1 osh qoshiq kokos moyi'], steps: ['Kokos moyini iliq holatga keltiring', 'Aloe bilan aralashtiring', 'Bosh terisi va uzunlikka surting, so\'ng shampun bilan yuving'], ev: 'some', note: 'Kokos moyi tola ichiga kirib, oqsil yo\'qotilishini kamaytirishi tadqiqotlarda ko\'rsatilgan.' },
      { name: 'Banan + asal', for: 'Quruq, jingalak soch', time: '25 daq', freq: 'Haftada 1', ingredients: ['1 ta pishgan banan', '1 osh qoshiq asal', '1 osh qoshiq bodom moyi'], steps: ['Blenderda bo\'laklarsiz eziling (aks holda sochda qoladi)', 'Uzunlikka surting, shapka kiying', 'Yaxshilab yuving'], ev: 'low' },
      { name: 'Piyoz sharbati', for: 'O\'choqli to\'kilish (shifokor bilan)', time: '15 daq', freq: 'Haftada 2', ingredients: ['1 ta piyoz sharbati', 'bir necha tomchi limon (hid uchun)'], steps: ['Sharbatni ildizlarga surting', '15 daqiqadan keyin shampun bilan yuving'], ev: 'some', note: '2002-yilgi kichik tadqiqotda o\'choqli alopetsiyada ijobiy natija qayd etilgan. Terini achitishi mumkin — avval sinab ko\'ring.' },
      { name: 'Guruch suvi bilan chayish', for: 'Silliqlik va porlash', time: '10 daq', freq: 'Haftada 1', ingredients: ['½ stakan guruch', '2 stakan suv'], steps: ['Guruchni 30 daqiqa ivitib, suvini suzib oling', 'Shampundan keyin chaying, 10 daqiqadan so\'ng yuving'], ev: 'low', note: 'Juda ko\'p ishlatilsa, oqsil ortiqchaligi sochni qattiq qiladi — haftada 1 martadan oshirmang.' },
      { name: 'Rozmarin chayish suvi', for: 'Bosh terisi tonusi', time: '—', freq: 'Har yuvishda', ingredients: ['2 osh qoshiq quritilgan rozmarin', '500 ml qaynoq suv'], steps: ['20 daqiqa damlang va soviting', 'Oxirgi chayishda bosh terisiga quying, yuvmang'], ev: 'low' },
    ],
  },
};
