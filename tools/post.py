import glob,re,html,os,sys
os.chdir(sys.argv[1] if len(sys.argv)>1 else '.')
T=re.compile(r'<title>(.*?)</title>',re.S)
D=re.compile(r'<meta name="description" content="(.*?)">')
OV={ # file -> (title, description or None)
'index.html':('راديو المغرب مباشر | Radio Maroc – استمع للإذاعات المغربية مجاناً',
 'راديو المغرب (Radio Maroc) مباشر ومجاني: استمع أونلاين إلى ميدي 1 وهيت راديو وإم إف إم وراديو مارس وشذى FM وإذاعة محمد السادس للقرآن بضغطة واحدة.'),
'fr/index.html':('Radio Maroc en direct : écouter les radios marocaines gratuitement',
 'Écoutez Radio Maroc en direct et gratuitement : Medi 1, Hit Radio, MFM, Radio Mars, Chada FM, Aswat, Cap Radio… En un clic, sans inscription, au Maroc ou depuis l’étranger.'),
'en/index.html':('Radio Maroc Live: Listen to Moroccan Radio Online Free',
 'Listen to Moroccan radio live and free: Medi 1, Hit Radio, MFM, Radio Mars, Chada FM, Mohammed VI Quran Radio and more. One tap, no sign-up, from Morocco or abroad.'),
'en/casablanca-radio-stations.html':('Casablanca Radio Stations: Listen Live Online Free | Radio Maroc',
 'Listen live to the radio stations of Casablanca online and for free: news, music and talk stations in Arabic, Darija and French. One tap, no sign-up, on any phone.'),
'fr/radios-casablanca-en-direct.html':('Radios de Casablanca en direct : écouter gratuitement | Radio Maroc',
 'Écoutez en direct les radios de Casablanca, gratuitement et en ligne : info, musique et débats en arabe, darija et français. Un clic, sans inscription, sur mobile.'),
'casablanca-radio-stations.html':('إذاعات الدار البيضاء مباشر: استمع أونلاين مجاناً | راديو المغرب',None),
'en/marrakech-tangier-radio-stations.html':('Marrakech and Tangier Radio Stations: Listen Live | Radio Maroc',None),
'fr/radios-marrakech-tanger.html':('Radios de Marrakech et Tanger : écouter en direct | Radio Maroc',None),
}
OV['radios-casablanca-en-direct.html']=OV['fr/radios-casablanca-en-direct.html']
OV['radios-marrakech-tanger.html']=OV['fr/radios-marrakech-tanger.html']
def new_title(f,old):
    if f in OV: return OV[f][0]
    m=re.match(r'^(.+?) en direct(?: : fréquence et programmes)? \| Radio Maroc$',old)
    if m and 'fréquence' in old:
        n=m.group(1);t='Écouter %s en direct gratuit | Radio Maroc'%n
        return t if len(t)<=66 else 'Écouter %s en direct | Radio Maroc'%n
    m=re.match(r'^(.+?) live: frequency and programs \| Radio Maroc$',old)
    if m: return 'Listen to %s Live Online Free | Radio Maroc'%m.group(1)
    m=re.match(r'^(.+?): (?:التردد والبرامج|البرامج والتردد) \| راديو المغرب$',old)
    if m: return 'استمع إلى %s أونلاين مجاناً | راديو المغرب'%m.group(1)
    m=re.match(r'^(.+?): التردد والرياضة \| راديو المغرب$',old)
    if m: return '%s: البرامج والرياضة | راديو المغرب'%m.group(1)
    return None
PH=[(' en direct : fréquence, programmes et écoute gratuite',' en direct : programmes et écoute gratuite'),
 ('Fréquence FM, programmes et écoute gratuite sur mobile.','Écoute gratuite en un clic sur mobile, sans inscription.'),
 (' Live: Listen Online, FM Frequency and Programs',' Live: Listen Online Free, Programs and Info'),
 ('FM frequency info, programs and free online listening.','Free one-tap online listening, no sign-up.')]
files=glob.glob('**/*.html',recursive=True)+['feed.xml']
ch=0;log=[]
for f in files:
    s=open(f,encoding='utf-8').read();o=s
    if f.endswith('.html'):
        tm=T.search(s);dm=D.search(s)
        if tm:
            old=html.unescape(tm.group(1)).strip();nt=new_title(f,old)
            if nt and nt!=old:
                for a in {tm.group(1),html.escape(old,quote=False),old}: s=s.replace(a,html.escape(nt,quote=False).replace('&amp;','&amp;'))
                log.append((f,old,nt))
        if f in OV and OV[f][1] and dm:
            for a in {dm.group(1),html.unescape(dm.group(1))}: s=s.replace(a,OV[f][1].replace('"','&quot;'))
    for a,b in PH: s=s.replace(a,b)
    if s!=o: open(f,'w',encoding='utf-8').write(s);ch+=1
print('changed files',ch,'| titles changed',len(log))
for l in log[:6]+log[-6:]: print(l)
over=[(f,len(t)) for f,_,t in log if len(t)>68];print('long titles:',over)

# ---- Arabic station pages: no frequency wording in H1s that the page does not back up
R=[('بث مباشر وتردد وبرامج','بث مباشر وبرامج'),('البث المباشر والتردد والبرامج','البث المباشر والبرامج'),('التردد والبث المباشر والبرامج','البث المباشر والبرامج'),
('البث المباشر والبرامج والتردد','البث المباشر والبرامج'),('البث المباشر والتردد وأشهر البرامج','البث المباشر وأشهر البرامج'),('التردد والبث المباشر','البث المباشر والبرامج'),
('بث مباشر وبرامج وتردد','بث مباشر وبرامج'),('بث مباشر وتردد وتغطية المباريات','بث مباشر وتغطية المباريات')]
for f in glob.glob('*.html'):
    t=open(f,encoding='utf-8').read();o=t
    if 'lang="ar"' not in t[:400] or 'class="freq"' in t: continue
    for a,b in R: t=t.replace(a,b)
    if t!=o: open(f,'w',encoding='utf-8').write(t)
# ---- sitemap dates
if os.path.exists('sitemap.xml'):
    m=open('sitemap.xml',encoding='utf-8').read()
    m=re.sub(r'<lastmod>2026-1[12]-\d\d</lastmod>','<lastmod>2026-12-07</lastmod>',m)
    open('sitemap.xml','w',encoding='utf-8').write(m)
