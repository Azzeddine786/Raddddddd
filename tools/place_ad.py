# Places the A-ADS unit as a normal in-page block just above the footer (not fixed, so it never covers the header or the player).
import sys,glob,re
AD='''<!-- BEGIN AADS AD UNIT 2464441 -->
<div class="adslot" style="width:100%;text-align:center;margin:28px auto 8px;padding:0 12px;font-size:0"><div id="frame" style="width:100%;margin:auto;position:relative"><iframe data-aa=2464441 src=//acceptable.a-ads.com/2464441/?size=Adaptive loading="lazy" title="Advertisement" style='border:0; padding:0; width:100%; max-width:728px; height:auto; overflow:hidden; margin: auto'></iframe></div></div>
<!-- END AADS AD UNIT 2464441 -->
'''
root=sys.argv[1] if len(sys.argv)>1 else '.'
n=0
for f in glob.glob(root+'/**/*.html',recursive=True):
    s=open(f,encoding='utf-8').read()
    s=re.sub(r'<!-- BEGIN AADS AD UNIT 2464441 -->.*?<!-- END AADS AD UNIT 2464441 -->\n?','',s,flags=re.S)
    if '</body>' not in s: continue
    i=s.find('<footer')
    if i<0: i=s.rfind('</body>')
    s=s[:i]+AD+s[i:]
    open(f,'w',encoding='utf-8').write(s);n+=1
print('ad placed in',n,'pages')
