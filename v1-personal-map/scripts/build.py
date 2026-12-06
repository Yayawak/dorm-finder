import json,re,math
d=json.load(open('data2.json'))
geo={}
for l in open('geo.txt'):
    s,la,ln,_=l.rstrip('\n').split('|'); geo[s]=(float(la),float(ln))
def slug(h): return h.replace('https://www.renthub.in.th/','')
def num(s):
    m=re.search(r'(\d[\d,]*)',s or '');
    return int(m.group(1).replace(',','')) if m else None
def rows(sheet,hdr_idx):
    v=d[sheet]; H=[c['t'] for c in v[hdr_idx]]
    out=[]
    for r in v[hdr_idx+1:]:
        cells={H[i]:r[i] for i in range(min(len(H),len(r)))}
        link=None
        for c in r:
            for h in c.get('h',[]):
                if 'renthub' in h: link=h
        if not link: continue
        out.append((H,cells,link))
    return out
TOWER=(13.72535,100.54655)
def km(a,b):
    return math.hypot((a[0]-b[0])*111.0,(a[1]-b[1])*111.0*math.cos(math.radians(13.7)))
# reviews
rev={}
R=d['รีวิว']; RH=[c['t'] for c in R[2]]
for r in R[3:]:
    t=[c['t'] for c in r]+['']*9
    if not t[0].strip().isdigit(): 
        if t[0]=='ทุกหอ': rev.setdefault('all',[]).append({'src':t[2],'score':t[3],'text':t[6]})
        continue
    rev.setdefault(int(t[0]),[]).append({'src':t[2],'score':t[3],'stars':t[4],'when':t[5],'text':t[6],'tag':t[7],'note':t[8] if t[8] not in('เปิดลิงก์',) else ''})
# commute sheet
com={}
C=d['ค่าเดินทาง']; CH=[c['t'] for c in C[4]]
for r in C[5:]:
    t=[c['t'] for c in r]+['']*13
    if t[0].strip().isdigit():
        com[int(t[0])]={'station':t[2],'method':t[4],'trip':t[5],'month':t[7],'month22':t[8],'total':t[10],'vs':t[11],'note':t[12]}
dorms=[]
skip={'ลิงก์ประกาศ','ลิงก์'}
def details(H,cells):
    return [[h,cells[h]['t']] for h in H if h and h in cells and cells[h]['t'].strip() and h not in skip and cells[h]['t'] not in('เปิดประกาศ','ดูรูป/ประกาศ')]
# sheet 1
for H,c,link in rows('ใกล้ลุมพินี 40 แห่ง',3):
    g=lambda k:c.get(k,{'t':''})['t'].strip()
    n=int(g('#'))
    rt=g('my comment'); m=re.match(r'(\d(?:\.\d)?)\s*/\s*5',rt)
    x={'id':'L%d'%n,'no':n,'sheet':'ใกล้ลุมพินี 40 แห่ง','name':g('ชื่อหอ'),'area':g('ย่าน'),'rent':num(g('ค่าเช่าเริ่มต้น')),
       'rentText':g('ช่วงราคา (สัญญา 1 ปี)'),'contract':' • '.join(x for x in [('6 เดือน: '+g('สัญญา 6 เดือน')) if g('สัญญา 6 เดือน') else '',('สั้นสุด: '+g('สัญญา 3 เดือน / ขั้นต่ำ')) if g('สัญญา 3 เดือน / ขั้นต่ำ') else '',g('สัญญา')] if x),
       'contact':g('ติดต่อ'),'rating':float(m.group(1)) if m else None,'looks':g('ความใหม่ (ปีรูป)'),'pick':g('ความเหมาะสม'),
       'mine':' • '.join(x for x in [g('ราคา') and 'ราคาที่ได้มา: '+g('ราคา'),g('more comment'),g('more')] if x),
       'warn':g('ข้อควรระวัง'),'room':g('ห้อง / เฟอร์นิเจอร์'),'kitchen':g('ครัว / ทำอาหาร'),'deposit':g('มัดจำ + ล่วงหน้า'),'util':g('ค่าไฟ / ค่าน้ำ'),
       'link':link,'reviews':rev.get(n,[]),'commute':com.get(n),'details':details(H,c)}
    dorms.append(x)
for H,c,link in rows('หอพัก 20 แห่ง',3):
    g=lambda k:c.get(k,{'t':''})['t'].strip()
    x={'id':'C%d'%len(dorms),'sheet':'หอพัก 20 แห่ง','name':g('ชื่อหอ'),'area':g('ย่าน'),'rent':num(g('ค่าเช่าเริ่มต้น')),'rentText':g('ช่วงราคา (สัญญา 1 ปี)'),
       'contract':g('ราคาสัญญาสั้น'),'contact':g('ติดต่อ'),'rating':None,'looks':'','pick':g('ความเหมาะสม'),'mine':'','warn':g('ข้อควรระวัง'),
       'room':'','kitchen':'','deposit':g('มัดจำ + ล่วงหน้า'),'util':g('ค่าไฟ / ค่าน้ำ (ต่อหน่วย)'),'stationNote':g('ระยะถึงสถานี'),'link':link,'reviews':[],'commute':None,'details':details(H,c)}
    dorms.append(x)
for H,c,link in rows('หอโซนอื่น (MRT ตรง)',4):
    g=lambda k:c.get(k,{'t':''})['t'].strip()
    x={'id':'M%d'%len(dorms),'sheet':'หอโซนอื่น (MRT ตรง)','name':g('ชื่อหอ'),'area':g('โซน'),'rent':num(g('ค่าเช่า+ส่วนกลาง/เดือน')),'rentText':g('ค่าเช่า+ส่วนกลาง/เดือน')+' (รวมส่วนกลาง) • '+g('ขนาด (ตร.ม.)')+' ตร.ม.',
       'contract':'โทรถามสัญญา 6 เดือน','contact':'ดูในประกาศ Renthub','rating':None,'looks':g('ความสวย (ดูจากรูป)'),'pick':'','mine':'','warn':'',
       'room':g('ขนาด (ตร.ม.)')+' ตร.ม.','kitchen':'','deposit':'','util':'','link':link,
       'reviews':[{'src':'สรุป','text':g('รีวิว')}] if g('รีวิว') else [],
       'commute':{'station':g('สถานี MRT ใกล้สุด')+' • เดิน '+g('เดินถึงสถานี (ม.)')+' ม.','method':'MRT สายสีน้ำเงินตรงถึงลุมพินี ไม่ต้องต่อสาย','trip':g('ค่า MRT/เที่ยว (≈)'),'month':g('MRT/เดือน (9 วัน)'),'total':g('ค่าเช่า+MRT/เดือน'),'vs':g('เทียบงบ 6,924'),'note':'ขี่มอไซเอง '+g('ขี่มอไซเอง ระยะ/เที่ยว (กม.)')+' กม./เที่ยว • ค่าน้ำมัน ~'+g('ค่าน้ำมัน/เดือน (9 วัน)')+' บาท/เดือน'},
       'details':details(H,c)}
    dorms.append(x)
for x in dorms:
    s=slug(x['link']); la,ln=geo[s]; x['lat']=la; x['lng']=ln; x['km']=round(km((la,ln),TOWER),2)
    a=x['area']; z=None
    if x['sheet']=='หอพัก 20 แห่ง': z='thonburi' if a=='อิสรภาพ' else 'charoenkrung'
    elif x['sheet']=='หอโซนอื่น (MRT ตรง)':
        z={'พระราม 9':'rama9','ศูนย์วัฒนธรรม':'rama9','ห้วยขวาง':'huaikhwang','สุทธิสาร':'huaikhwang'}.get(a,'samyan' if 'สามย่าน' in a else None)
        if 'ดีวารี' in x['name']: z='ploenchit'
    else:
        if x['km']<=1.0: z='lumpini'
        elif la>=13.735: z='ploenchit'
        elif ln<=100.531 and la>13.727: z='samyan'
        elif ln>=100.553: z='khlongtoei'
        else: z='sathorn'
    if 'ทูโฟร์' in x['name']: z='samyan'
    x['zone']=z
from collections import Counter
print(len(dorms),Counter(x['zone'] for x in dorms))
for z in ['ploenchit','samyan']:
    print(z,[x['name'] for x in dorms if x['zone']==z])
print([ (x['name'],x['rent']) for x in dorms if not x['rent']])
json.dump(dorms,open('dorms.json','w'),ensure_ascii=False,separators=(',',':'))
import os;print(os.path.getsize('dorms.json'))
