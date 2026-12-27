# -*- coding: utf-8 -*-
import freq as F
TIMELINE = [
 ('1925', ('أول مرسل إذاعي يُذكر في المغرب: Poste Oméga في الدار البيضاء.', 'Premier émetteur habituellement cité : Poste Oméga, à Casablanca.', 'The first transmitter usually cited: Poste Oméga, in Casablanca.')),
 ('1928-02-15', ('تأسيس راديو المغرب في الرباط، والبث يبدأ في أبريل.', 'Fondation de Radio-Maroc à Rabat ; les émissions débutent en avril.', 'Radio-Maroc is founded in Rabat; broadcasts begin in April.')),
 ('1962-03', ('التلفزيون ينضم إلى الإذاعة.', 'La télévision rejoint la radio.', 'Television joins radio.')),
 ('1980-07-12', ('اتفاقية إنشاء ميدي 1.', 'Accord de création de Medi 1.', 'Agreement creating Medi 1.')),
 ('1982', ('ميدي 1 على الهواء بحسب بطاقتها لدى الهاكا.', 'Medi 1 est à l’antenne, selon sa fiche HACA.', 'Medi 1 is on air, according to its HACA file.')),
 ('2002-09-10', ('نهاية احتكار الدولة للبث الإذاعي والتلفزي.', 'Fin du monopole de l’État sur la radio et la télévision.', 'End of the state monopoly on radio and television.')),
 ('2004-10', ('تدشين إذاعة محمد السادس للقرآن الكريم.', 'Inauguration de la Radio Mohammed VI du Saint Coran.', 'Mohammed VI Quran Radio is inaugurated.')),
 ('2006-05-10', ('الجيل الأول من الرخص: عشر إذاعات خاصة.', 'Première vague de licences : dix radios privées.', 'First round of licences: ten private stations.')),
 ('2006-10-21', ('انطلاق هيت راديو.', 'Lancement de Hit Radio.', 'Hit Radio launches.')),
 ('2007-04', ('أصوات وإم إف إم وشذى FM تنطلق في شهر واحد.', 'Aswat, MFM et Chada FM démarrent le même mois.', 'Aswat, MFM and Chada FM all start in the same month.')),
 ('2009-02-23', ('الجيل الثاني من الرخص.', 'Deuxième vague de licences.', 'Second round of licences.')),
 ('2009-11-25', ('انطلاق راديو مارس.', 'Lancement de Radio Mars.', 'Radio Mars launches.')),
 ('2019-05-01', ('انطلاق أزوان الموجهة إلى الجنوب.', 'Lancement d’Azawan, tournée vers le Sud.', 'Azawan launches, aimed at the south.')),
 ('2021-05-01', ('انطلاق يو راديو.', 'Lancement de U Radio.', 'U Radio launches.')),
 ('2026-03', ('491 تردداً مخصصاً للإذاعات الخاصة.', '491 fréquences assignées aux radios privées.', '491 frequencies assigned to private stations.')),
]
_S = lambda t: (t, t, t)
STAT = (F.URL_STATS, ('الهاكا: البث بالأرقام (مارس 2026)', 'HACA : la diffusion en chiffres (mars 2026)', 'HACA: broadcasting in figures (March 2026)'))
PRIV = (F.URL_PRIV, ('الهاكا: ترددات الإذاعات الخاصة', 'HACA : fréquences des radios privées', 'HACA: frequencies of private stations'))
PUB = (F.URL_PUB, ('الهاكا: ترددات الإذاعات العمومية والجهوية (أكتوبر 2023)', 'HACA : fréquences des radios publiques et régionales (octobre 2023)', 'HACA: frequencies of public and regional stations (October 2023)'))
M1 = (F.URL_PRIV23, ('الهاكا: جدول أكتوبر 2023 (ميدي 1)', 'HACA : tableau d’octobre 2023 (Medi 1)', 'HACA: October 2023 table (Medi 1)'))
GMT = ('https://www.aljazeera.net/news/2026/6/25/%D8%A7%D9%84%D9%85%D8%BA%D8%B1%D8%A8-%D9%8A%D9%84%D8%BA%D9%8A-%D8%A7%D9%84%D8%B3%D8%A7%D8%B9%D8%A9-%D8%A7%D9%84%D8%A5%D8%B6%D8%A7%D9%81%D9%8A%D8%A9-%D9%86%D9%87%D8%A7%D8%A6%D9%8A%D8%A7', ('الجزيرة: المغرب يعود إلى توقيت غرينتش (25 يونيو 2026)', 'Al Jazeera : le Maroc revient à l’heure GMT (25 juin 2026, en arabe)', 'Al Jazeera: Morocco returns to GMT (25 June 2026, in Arabic)'))
AZ = ('https://fr.hespress.com/127468-radio-azawan-la-nouvelle-voix-du-sud-du-maroc.html', ('هسبريس: أزوان، صوت الجنوب (بالفرنسية)', 'Hespress : Radio Azawan, la nouvelle voix du Sud', 'Hespress: Radio Azawan, the new voice of the south (in French)'))
REGH = ('https://www.haca.ma/fr/printpdf/66', ('الهاكا: بطاقة الإذاعة الوطنية والإذاعات الجهوية', 'HACA : fiche de la Radio Nationale et des régionales', 'HACA: file on National Radio and the regional stations'))
SOURCES = {
 'fm-frequencies': [PRIV, M1, PUB, STAT], 'casablanca': [PRIV, M1, PUB], 'marrakech-tangier': [PRIV, M1, PUB], 'french-radio': [PRIV, M1, PUB], 'chaabi': [PRIV, PUB],
 'history': [STAT, ('https://haca.ma/fr/printpdf/1289', ('الهاكا: محطات زمنية', 'HACA : repères chronologiques', 'HACA: chronology')), ('https://haca.ma/sites/default/files/upload/documents/demarche_HACA.pdf', ('الهاكا: الجيل الأول من الرخص (ماي 2006)', 'HACA : première vague de licences (mai 2006)', 'HACA: first round of licences (May 2006)')), ('https://www.haca.ma/fr/printpdf/546', ('الهاكا: الجيل الثاني من الرخص (فبراير 2009)', 'HACA : deuxième vague de licences (février 2009)', 'HACA: second round of licences (February 2009)')), ('https://maroc.mom-rsf.org/en/media/detail/outlet/al-idaa-al-watania/', _S('Media Ownership Monitor: Al Idaa Al Watania')), ('https://radiomuseum.org/dsp_audio_station.cfm?station_id=1143', _S('Radiomuseum: SNRT'))],
 'best': [STAT, PRIV, AZ], 'news': [PRIV, M1, PUB], 'sports': [PRIV, GMT], 'regional': [PUB, PRIV, REGH, AZ], 'amazigh': [PUB, PRIV, AZ], 'music': [PRIV, AZ], 'ramadan': [PUB, GMT], 'abroad': [GMT], 'car': [PRIV, M1, PUB]}
