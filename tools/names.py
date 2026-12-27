# -*- coding: utf-8 -*-
"""Names of services and broadcast sites. A site without a verified Arabic spelling is shown as HACA writes it."""
SVC = {
 'medi1': ('ميدي 1', 'Medi 1', 'Medi 1'), 'hit': ('هيت راديو', 'Hit Radio', 'Hit Radio'), 'atlantic': ('أطلنتيك', 'Atlantic', 'Atlantic'),
 'aswat': ('أصوات', 'Aswat', 'Aswat'), 'mfm': ('إم إف إم', 'MFM', 'MFM'), 'medradio': ('ميد راديو', 'Med Radio', 'Med Radio'),
 'medina': ('مدينة FM', 'Medina FM', 'Medina FM'), 'azawan': ('أزوان', 'Azawan', 'Azawan'), 'cap': ('كاب راديو', 'Cap Radio', 'Cap Radio'),
 'chada': ('شذى FM', 'Chada FM', 'Chada FM'), 'mars': ('راديو مارس', 'Radio Mars', 'Radio Mars'), 'plus': ('راديو بلوس', 'Radio Plus', 'Radio Plus'),
 'luxe': ('لوكس راديو', 'Luxe Radio', 'Luxe Radio'), 'uradio': ('يو راديو', 'U Radio', 'U Radio'),
 'nationale': ('الإذاعة الوطنية', 'Radio Nationale', 'National Radio'), 'internationale': ('الإذاعة الدولية (Chaîne Inter)', 'Chaîne Inter', 'Chaîne Inter'),
 'amazigh': ('الإذاعة الأمازيغية', 'Radio Amazigh', 'Radio Amazigh'), 'coran': ('إذاعة محمد السادس للقرآن الكريم', 'Radio Mohammed VI du Saint Coran', 'Mohammed VI Quran Radio'),
 '2m': ('راديو 2M', 'Radio 2M', 'Radio 2M'), 'reg': ('الجهوية (SNRT)', 'Régionale (SNRT)', 'Regional (SNRT)')}
REG = {'agadir': 'Agadir', 'casablanca': 'Casablanca', 'laayoune': 'Laâyoune', 'dakhla': 'Dakhla', 'oujda': 'Oujda', 'marrakech': 'Marrakech', 'hoceima': 'Al Hoceima', 'meknes': 'Meknès', 'fes': 'Fès', 'tanger': 'Tanger', 'tetouan': 'Tétouan'}
# HACA, "Diffusion en chiffres", October 2023, rounded
REG_POP = {'casablanca': 9.0, 'fes': 5.2, 'marrakech': 4.5, 'meknes': 4.1, 'agadir': 3.6, 'tanger': 3.4, 'oujda': 2.1, 'tetouan': 1.9, 'hoceima': 1.4, 'laayoune': 0.86, 'dakhla': 0.59}
MAIN = ['Casablanca', 'Rabat', 'Fès', 'Marrakech', 'Tanger', 'Agadir', 'Meknès', 'Oujda', 'Kénitra', 'Tétouan', 'Safi', 'El Jadida', 'Beni Mellal', 'Nador', 'Khouribga', 'Settat', 'Al Hoceima', 'Essaouira', 'Laâyoune', 'Dakhla', 'Taza', 'Guelmim', 'Errachidia', 'Ouarzazate', 'Larache', 'Khénifra', 'Berrechid', 'Taroudant', 'Tiznit', 'Taourirt']
EN = {'Fès': 'Fez', 'Tanger': 'Tangier', 'Tétouan': 'Tetouan', 'Meknès': 'Meknes', 'Kénitra': 'Kenitra', 'Khénifra': 'Khenifra', 'Khémisset': 'Khemisset', 'Saïdia': 'Saidia', 'Tanger Med': 'Tanger Med port'}
AR = {'Casablanca': 'الدار البيضاء', 'Rabat': 'الرباط', 'Fès': 'فاس', 'Marrakech': 'مراكش', 'Tanger': 'طنجة', 'Agadir': 'أكادير', 'Meknès': 'مكناس', 'Oujda': 'وجدة', 'Kénitra': 'القنيطرة', 'Tétouan': 'تطوان', 'Safi': 'آسفي', 'El Jadida': 'الجديدة', 'Beni Mellal': 'بني ملال', 'Nador': 'الناظور', 'Khouribga': 'خريبكة', 'Settat': 'سطات', 'Al Hoceima': 'الحسيمة', 'Essaouira': 'الصويرة', 'Laâyoune': 'العيون', 'Dakhla': 'الداخلة', 'Taza': 'تازة', 'Guelmim': 'كلميم', 'Errachidia': 'الرشيدية', 'Ouarzazate': 'ورزازات', 'Larache': 'العرائش', 'Khénifra': 'خنيفرة', 'Berrechid': 'برشيد', 'Taroudant': 'تارودانت', 'Tiznit': 'تزنيت', 'Taourirt': 'تاوريرت',
 'Salé': 'سلا', 'Khémisset': 'الخميسات', 'Chefchaouen': 'شفشاون', 'Ouazzane': 'وزان', 'Asilah': 'أصيلة', 'Fnideq': 'الفنيدق', "M'diq": 'المضيق', 'Oued Laou': 'واد لاو', 'Ksar Sghir': 'القصر الصغير', 'Tanger Med': 'ميناء طنجة المتوسط', 'Taounate': 'تاونات', 'Sefrou': 'صفرو', 'Ifrane': 'إفران', 'Azrou': 'أزرو', 'Midelt': 'ميدلت', 'Missour': 'ميسور', 'Outat El Haj': 'أوطاط الحاج', 'Targuist': 'تارجيست', 'Bouarfa': 'بوعرفة', 'Figuig': 'فكيك', 'Saïdia': 'السعيدية', 'Ain Beni Mathar': 'عين بني مطهر', 'Tendrara': 'تندرارة', 'Talsint': 'تالسينت', 'Benslimane': 'بنسليمان', 'Bouznika': 'بوزنيقة', 'Rommani': 'الرماني', 'Sidi Slimane': 'سيدي سليمان', 'Souk El Arbaa': 'سوق الأربعاء', 'Moulay Bousselham': 'مولاي بوسلهام', 'Oualidia': 'الوليدية', 'Youssoufia': 'اليوسفية', 'Skhour Rhamna': 'صخور الرحامنة', 'Imintanoute': 'إيمنتانوت', 'Demnate': 'دمنات', 'Azilal': 'أزيلال', 'Afourar': 'أفورار', 'Zaouiat Cheikh': 'زاوية الشيخ', "M'rirt": 'مريرت', 'Imilchil': 'إملشيل', 'Rich': 'الريش', 'Goulmima': 'كلميمة', 'Erfoud': 'أرفود', 'Tinghir': 'تنغير', 'Boumalne Dades': 'بومالن دادس', "Kelaat M'Gouna": 'قلعة مكونة', 'Zagora': 'زاكورة', 'Agdez': 'أكدز', 'Tazarine': 'تازارين', "N'Kob": 'نقوب', 'Alnif': 'ألنيف', "M'hamid": 'امحاميد', 'Foum Zguid': 'فم زكيد', 'Tata': 'طاطا', 'Akka': 'أقا', 'Taliouine': 'تاليوين', 'Taznakht': 'تازناخت', 'Aoulouz': 'أولوز', 'Tafraout': 'تافراوت', 'Massa': 'ماسة', 'Tamri': 'تامري', 'Aourir': 'أورير', 'Tamanar': 'تمنار', 'Mirleft': 'ميرلفت', 'Sidi Ifni': 'سيدي إفني', 'Tan-Tan': 'طانطان', 'El Ouatia': 'الوطية', 'Akhfenir': 'أخفنير', 'Tarfaya': 'طرفاية', 'Smara': 'السمارة', 'Boujdour': 'بوجدور', 'El Marsa': 'المرسى', 'Boukraa': 'بوكراع', 'Assa': 'آسا', 'Zag': 'الزاك', 'Mahbes': 'المحبس', 'Guergarate': 'الكركرات', 'Bir Guendouz': 'بئر كندوز', 'Boudnib': 'بودنيب', 'Mokrisset': 'مقريصات', 'Ghafsai': 'غفساي', 'Moulay Bouazza': 'مولاي بوعزة', 'Souk Tnine': 'سوق الاثنين', 'Tissint': 'تيسينت', 'Ajdir': 'أجدير', 'Foum Lahcen': 'فم الحصن', 'Bni Tajit': 'بني تجيت', 'Boumia': 'بومية', 'Ouaouizeght': 'واويزغت', 'Bzou': 'بزو', 'Taouz': 'الطاوس'}
ROUTES = {'south': ['Casablanca', 'Berrechid', 'Settat', 'Skhour Rhamna', 'Marrakech', 'Imintanoute', 'Agadir'],
          'north': ['Casablanca', 'Bouznika', 'Rabat', 'Kénitra', 'Souk El Arbaa', 'Larache', 'Asilah', 'Tanger'],
          'east': ['Rabat', 'Khémisset', 'Meknès', 'Fès', 'Taza', 'Taourirt', 'Oujda']}
ROUTE_SVC = ['hit', 'mfm', 'medi1', 'medradio', 'mars', 'chada', 'aswat', 'nationale', 'coran']
LI = {'ar': 0, 'fr': 1, 'en': 2}
def svc(k, lang):
    if k.startswith('reg-'):
        c = city(REG[k[4:]], lang)
        return {'ar': 'الإذاعة الجهوية – ' + c, 'fr': 'Radio régionale – ' + c, 'en': 'Regional radio – ' + c}[lang]
    return SVC[k][LI[lang]]
def city(s, lang):
    return AR.get(s, s) if lang == 'ar' else EN.get(s, s) if lang == 'en' else s
