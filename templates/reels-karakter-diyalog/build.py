import json, wave, subprocess, sys, os, time
import numpy as np
from engine import load_wav, build_timeline, rms_env
HERE=os.path.dirname(os.path.abspath(__file__)); SR=44100
EPN=int(sys.argv[1]); MODE=sys.argv[2]
DENIZ=dict(key='deniz',label='DENİZ · PASTANE SAHİBİ',skin='#EDBE98',skinL='#F7D3B4',skinD='#D49C78',hair='#3A2418',hairL='#7A5038',brow='#3A2418',iris='#5A3A22',lash=5,shirt='#F1ECE2',apron='#C2410C',collar='#FFFFFF',tag='DENİZ',style='bun',lip='#B9505C',blushA=.3,earring=True)
KAAN=dict(key='kaan',label='KAAN · USTA YARDIMCISI',skin='#D9A27C',skinL='#E8B994',skinD='#BF8763',hair='#1F1A17',hairL='#5A4A40',brow='#1F1A17',iris='#3B2A1E',lash=4,shirt='#2F6F5E',apron='#101A88',collar='#E6F0EC',tag='KAAN',style='curly',stubble='#2a201a',glasses='#14142B',lip='#8E4A48',blushA=.15,mirror=True)
if EPN==1:
    SRC={'deniz':('e1_deniz.mp3',[(0.0,7.51,[(0.0,1.96,"Alo, Tatlı Köşe, buyurun…"),(2.43,4.28,"200 kişilik yılbaşı ikramı mı?"),(4.66,7.51,"1 saat içinde teklif… Tamam, gönderiyorum!")]),
                                (7.95,12.74,[(7.95,12.74,"Sakin. Argist'i aç. Ürünleri listeden seç, adetleri gir.")]),
                                (12.95,16.07,[(12.95,16.07,"Logolu PDF'i gönder, onayı telefondan versinler.")]),
                                (16.41,18.05,[(16.41,18.05,"Süper! Teslim ne zaman?")])]),
         'kaan':('e1_kaan.mp3',[(0.0,4.08,[(0.0,0.82,"Bir saatte mi?"),(1.29,4.08,"Excel'de fiyat hesaplamak bile yarım gün sürer abla!")]),
                              (4.43,8.09,[(4.43,8.09,"Aaa… KDV de, toplam da kendiliğinden geldi.")]),
                              (8.66,11.45,[(8.66,11.45,"Gönderdim… Bir dakika! Onaylamışlar!")]),
                              (11.90,15.85,[(11.90,12.98,"Yarın sabah 9'da…"),(13.46,15.85,"200 kişi için malzememiz yeter mi ki?")])])}
    ORDER=[('deniz',0),('kaan',0),('deniz',1),('kaan',1),('deniz',2),('kaan',2),('deniz',3),('kaan',3)]
elif EPN==2:
    SRC={'deniz':('e2_deniz.mp3',[(0.0,5.12,[(0.0,0.64,"Sayma."),(1.16,5.12,"Teklif satışa dönünce stoktan zaten düştü. Argist'e bak.")]),
                                (5.52,8.94,[(5.52,8.94,"Uyarı bana da e-postayla geldi. Tedarikçiyi aradım bile.")]),
                                (9.17,11.65,[(9.17,11.65,"Sabah 6'da kapıda. Kurtardık!")]),
                                (11.87,16.68,[(11.87,13.18,"Ama bir sorun var…"),(13.51,16.68,"Bu firma geçen sefer ödemeyi 2 ay geciktirmişti.")])]),
         'kaan':('e2_kaan.mp3',[(0.0,4.07,[(0.0,4.07,"Abla, un çuvallarını tek tek sayıyorum. Bu gidişle sabah olur.")]),
                              (4.52,9.73,[(4.52,6.18,"Hmm… Un yetiyor."),(6.60,9.73,"Ama tereyağı turuncu yanıyor, kritik seviyenin altında!")]),
                              (10.16,10.64,[(10.16,10.64,"Ne dedi?")]),
                              (11.01,11.76,[(11.01,11.76,"Oh be!")]),
                              (12.05,13.97,[(12.05,13.97,"Eyvah. Bu sefer ne yapacağız?")])])}
    ORDER=[('kaan',0),('deniz',0),('kaan',1),('deniz',1),('kaan',2),('deniz',2),('kaan',3),('deniz',3),('kaan',4)]
else:
    SRC={'deniz':('e3_deniz.mp3',[(0.0,3.86,[(0.0,3.86,"Satışa bak. Ödeme durumu, kalan tutar, hepsi orada.")]),
                                (4.30,9.73,[(4.30,8.04,"Argist hatırlatmayı SMS ve e-postayla kendisi gönderdi."),(8.37,9.73,"Biz peşinden koşmuyoruz.")]),
                                (10.06,12.27,[(10.06,10.57,"Aynen."),(10.90,12.27,"Bak, telefonun titriyor.")]),
                                (12.69,16.95,[(12.69,13.52,"İşte böyle."),(13.72,16.95,"Teklif, stok, tahsilat… Hepsi tek yerde.")])]),
         'kaan':('e3_kaan.mp3',[(0.0,3.90,[(0.0,3.90,"Abla, ikram çok beğenilmiş. Ama ödeme hâlâ yok.")]),
                              (4.25,7.10,[(4.25,7.10,"Kalan 18.400 TL. Vadesi bugün.")]),
                              (7.56,10.94,[(7.56,10.94,"Müşteri portalından faturayı açıp online ödeyebiliyorlar, değil mi?")]),
                              (11.47,14.93,[(11.47,12.32,"Ödeme alındı!"),(12.55,14.93,"18.400 TL, tamamı!")])])}
    ORDER=[('kaan',0),('deniz',0),('kaan',1),('deniz',1),('kaan',2),('deniz',2),('kaan',3),('deniz',3)]
src={k:(load_wav(os.path.join(HERE,v[0])),v[1]) for k,v in SRC.items()}
mix,lines,end=build_timeline(src,ORDER,0.25,1.0)
CTA_HOLD=1.3; total=end+CTA_HOLD+1.5
pre=os.path.join(HERE,f'ep{EPN}_pre.wav'); voice=os.path.join(HERE,f'ep{EPN}_voice.wav')
with wave.open(pre,'wb') as w: w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes())
subprocess.run(['ffmpeg','-v','error','-y','-i',pre,'-af',f'apad=whole_dur={total:.3f}','-ar','44100',voice],check=True)
env=rms_env(voice);p=np.percentile(env[env>0.01],90);env=np.clip(env/p,0,1.5)
T=dict(total=total,speechEnd=end,lines=lines,env=[round(float(x),3) for x in env])
L=lambda i,dt=0: lines[i]['t0']+dt
C=lambda i,c,dt=0: lines[i]['chunks'][c][0]+dt
CHK='<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="#fff" stroke-width="3.5" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12l5 5L20 7"/></svg>'
def tag(txt,bg,fg): return f'<span class="tagc" style="background:{bg};color:{fg}">{txt}</span>'
def row(ic,icbg,title,sub,right,id_=''): return f'<div class="r" {("id="+chr(34)+id_+chr(34)) if id_ else ""}><div class="ic" style="background:{icbg}">{ic}</div><div class="t"><b>{title}</b><small>{sub}</small></div>{right}</div>'
def cta(nexttxt): return f'<div class="plate"><img src="logo.png"></div><div class="p">Aylık <em>370 TL</em>\'den</div><div class="p2">başlayan paketler</div><div class="pill2">14 gün ücretsiz dene</div><div class="url">argist.com</div>'
END=end+0.15
if EPN==1:
    EP=dict(pill='TATLI KÖŞE · BÖLÜM 1/3',h1='1 saatte teklif mi?',h2="Argist'le 5 dakikada hazır.",next='Bölüm 2: Gece sayımı →',scenes=['pastane'],headUntil=L(1),ctaHold=CTA_HOLD,
     chars=dict(L=DENIZ,R=KAAN),
     poses={'deniz':[dict(t=-1,L='phone',hold='L'),dict(t=L(1),L='down',hold='none'),dict(t=L(2,0.9),R='point'),dict(t=L(3),R='down'),dict(t=L(4,0.3),R='point'),dict(t=L(5),R='down'),dict(t=L(5,2.0),R='up',L='up'),dict(t=L(6,0.6),L='down',R='down'),dict(t=L(7,1.2),R='chin')],
            'kaan':[dict(t=L(1,0.1),L='shrug',R='shrug'),dict(t=L(2),L='down',R='down'),dict(t=L(2,2.2),R='tablet',gaze='down'),dict(t=L(5,1.7),R='up',gaze='at'),dict(t=L(6,0.5),R='down'),dict(t=L(7,0.3),R='chin',gaze='up')]},
     act={0:{'deniz':{'brow':1}},1:{'kaan':{'brow':-1}},3:{'kaan':{'brow':1}},5:{'kaan':{'brow':1,'happy':1},'deniz':{'happy':1}},6:{'deniz':{'happy':1},'kaan':{'happy':1}},7:{'kaan':{'brow':-1},'deniz':{'brow':-1}}},
     cards=[
      dict(from_=L(1,-0.1),to=L(2),html='<div class="ch"><div class="app"><div class="dot" style="background:#1D6F42"></div><b>fiyatlar_SON_v3.xlsx</b></div><span>Excel</span></div>'+
        ''.join(f'<div class="r" style="font-size:24px;font-weight:700"><span style="flex:1">{a}</span><span style="color:#C83737;font-weight:800">{b}</span></div>' for a,b in [('Mini pasta x 200','#DEĞER!'),('Kurabiye kutusu x 200','???'),('KDV · Toplam','#BAŞV!')])),
      dict(from_=L(2,0.3),to=L(4),html='<div class="ch"><div class="app"><div class="dot"></div><b>Teklif #T-0412</b></div><span>Yılbaşı ikramı</span></div>'+
        row('MP','#F2A6B3','Mini pasta','200 x 52 ₺','<div class="amt">10.400 ₺</div>','r1')+row('KK','#F4C27A','Kurabiye kutusu','200 x 40 ₺','<div class="amt">8.000 ₺</div>','r2')+
        '<div class="r" id="r3" style="background:#EAF6EF"><div class="t"><b>Toplam</b><small>KDV otomatik hesaplandı</small></div><div class="amt pos" id="tot">0 ₺</div></div>',
        anims=[dict(sel='#r1',type='in',at=C(2,0,1.9)),dict(sel='#r2',type='in',at=C(2,0,2.5)),dict(sel='#r3',type='in',at=L(3,0.5)),dict(sel='#tot',type='count',at=L(3,0.7),to=18400,suf=' ₺')]),
      dict(from_=L(4),to=L(5),html='<div class="ch"><b>Teklif gönder</b><span>#T-0412</span></div><div style="display:flex;gap:18px;align-items:center"><div style="width:120px;height:150px;border-radius:14px;background:#FBE4E4;position:relative"><div style="background:#C83737;color:#fff;font-weight:800;font-size:24px;text-align:center;border-radius:14px 14px 0 0;padding:6px">PDF</div><div style="margin:14px;height:8px;background:#E8C4C4;border-radius:4px"></div><div style="margin:0 14px;height:8px;background:#E8C4C4;border-radius:4px"></div></div><div style="flex:1"><div style="font-size:28px;font-weight:800">Logolu teklif</div><div style="font-size:21px;color:#7A7F99;font-weight:600;margin:4px 0 14px">Dijital onay bağlantısıyla</div><div style="display:flex;gap:12px"><div class="btn" id="b1" style="flex:1;background:#101A88;color:#fff">E-posta</div><div class="btn" id="b2" style="flex:1;background:#248C5A;color:#fff">SMS</div></div></div></div>',
        anims=[dict(sel='#b1',type='pop',at=L(4,1.0)),dict(sel='#b2',type='pop',at=L(4,1.4))]),
      dict(from_=L(5),to=L(6),html='<div class="ch"><b>Teklif #T-0412</b><span>18.400 ₺</span></div><div class="r"><div class="t"><b>Gönderildi</b><small>E-posta · SMS</small></div>'+tag('✓ İletildi','#E2E5FA','#101A88')+'</div><div style="margin-top:16px" id="st"><span class="stamp">'+CHK.replace('22','34')+' Müşteri onayladı</span></div>',
        anims=[dict(sel='#st',type='pop',at=L(5,1.95))]),
      dict(from_=L(6),to=L(7),html='<div class="ch"><b>Sipariş</b><span>Onaylı teklif</span></div>'+row('200','#C2410C','Yılbaşı ikramı','Mini pasta · Kurabiye kutusu','')+'<div class="r" style="background:#FFF6D6"><div class="t"><b>Teslim</b><small>Yarın sabah</small></div><div class="amt">09:00</div></div>'),
      dict(from_=L(7),to=END,html='<div class="ch"><b>Stok yeter mi?</b>'+tag('BÖLÜM 2\'DE','#F5E15A','#14142B')+'</div><div style="display:flex;gap:14px">'+''.join(f'<div style="flex:1;border-radius:22px;background:#F5F6FA;padding:18px;text-align:center"><div style="font-size:26px;font-weight:800">{n}</div><div style="font-size:52px;font-weight:800;color:#F5A33A">?</div></div>' for n in ['Un','Tereyağı','Şeker'])+'</div>'),
      dict(from_=END,to=total+1,cls='cta',html=cta('')),
     ])
elif EPN==2:
    EP=dict(pill='TATLI KÖŞE · BÖLÜM 2/3',h1='Sabaha 200 kişilik sipariş!',h2='Stok yeter mi? Saymadan gör.',next='Bölüm 3: Ödeme nerede? →',scenes=['depo'],headUntil=L(1),ctaHold=CTA_HOLD,walkDur=1.3,
     chars=dict(L=DENIZ,R=KAAN),
     poses={'kaan':[dict(t=-1,R='count',gaze='down'),dict(t=L(1),R='down',gaze='at'),dict(t=L(2,0.2),R='tablet',gaze='down'),dict(t=L(3,0.3),R='down',gaze='at'),dict(t=L(4),R='shrug'),dict(t=L(5,1.0),R='down'),dict(t=L(6),L='up',R='up'),dict(t=L(7,0.4),L='down',R='down'),dict(t=L(8),L='head',R='head')],
            'deniz':[dict(t=-1,x=-640),dict(t=L(1,-1.5),x=0),dict(t=L(1,1.0),R='point'),dict(t=L(2),R='down'),dict(t=L(3,1.8),L='phone',hold='L'),dict(t=L(5),L='show'),dict(t=L(6,0.2),L='down',hold='none'),dict(t=L(7,0.5),R='chin')]},
     act={0:{'kaan':{'brow':-1}},2:{'kaan':{'brow':1}},4:{'kaan':{'brow':1}},5:{'deniz':{'happy':1}},6:{'kaan':{'happy':1},'deniz':{'happy':1}},7:{'deniz':{'brow':-1}},8:{'kaan':{'brow':-1},'deniz':{'brow':-1}}},
     cards=[
      dict(from_=L(1,0.2),to=L(3),html='<div class="ch"><div class="app"><div class="dot"></div><b>Stok</b></div>'+tag('Teklif satışa dönüştü · stoktan düştü','#EAF6EF','#1C6E46')+'</div>'+
        row('U','#C79A62','Un','8 çuval',tag('Yeterli','#DDF1E6','#1C6E46'))+row('Ş','#9FB7C9','Şeker','6 paket',tag('Yeterli','#DDF1E6','#1C6E46'))+
        row('T','#F4C27A','Tereyağı','4 kg · kritik seviye 10 kg',tag('Kritik','#FDEBD3','#B85A10')+'<div class="ring" id="rg"></div>'),
        anims=[dict(sel='#rg',type='pulse',at=C(2,1,0.4))]),
      dict(from_=L(3),to=L(4),html='<div class="ch"><b>Bildirimler</b><span>şimdi</span></div>'+row('@','#101A88','Kritik stok uyarısı','E-posta · Tereyağı seviyenin altında','')+'<div id="cl">'+row('☎','#248C5A','Tedarikçi aranıyor…','Tereyağı · 10 kg','')+'</div>',
        anims=[dict(sel='#cl',type='in',at=L(3,1.9))]),
      dict(from_=L(4),to=L(7),html='<div class="ch"><b>Tedarikçi</b><span>Tereyağı · 10 kg</span></div><div class="r" style="background:#EAF6EF"><div class="t"><b>Teslim</b><small>Yarın sabah</small></div><div class="big pos">06:00</div></div><div style="margin-top:14px" id="st"><span class="stamp">'+CHK.replace('22','34')+' Sipariş yetişir</span></div>',
        anims=[dict(sel='#st',type='pop',at=L(5,1.4))]),
      dict(from_=L(7),to=END,html='<div class="ch"><b>Geçen sipariş</b>'+tag('BÖLÜM 3\'TE','#F5E15A','#14142B')+'</div><div class="r" style="background:#FBE4E4"><div class="t"><b>Ödeme</b><small>Aynı firma</small></div><div class="big neg">2 ay gecikti</div></div>'),
      dict(from_=END,to=total+1,cls='cta',html=cta('')),
     ])
else:
    EP=dict(pill='TATLI KÖŞE · BÖLÜM 3/3',h1='Ödeme yine mi gecikti?',h2='Argist hatırlatır, sen işine bak.',next='',scenes=['pastane2'],headUntil=L(1),ctaHold=CTA_HOLD,
     chars=dict(L=DENIZ,R=KAAN),
     props=[dict(x=800,y=1452,until=L(6,-0.35),ring=[C(5,1,0.2),L(6,-0.35)])],
     poses={'kaan':[dict(t=-1,R='tablet',gaze='down'),dict(t=L(1,0.3),gaze='at'),dict(t=L(2),gaze='down'),dict(t=L(3,0.4),R='down',gaze='at'),dict(t=L(4,0.4),R='point'),dict(t=L(5),R='down'),dict(t=L(6,-0.35),R='show',hold='R',gaze='down'),dict(t=L(6,1.2),L='up',gaze='at'),dict(t=L(7,0.6),L='down')],
            'deniz':[dict(t=L(1,0.5),R='point'),dict(t=L(2),R='down'),dict(t=L(3,0.3),R='shrug'),dict(t=L(4),R='down'),dict(t=C(5,1,0),R='point'),dict(t=L(6),R='down'),dict(t=L(6,1.2),L='up',R='up'),dict(t=L(7,0.3),L='down',R='shrug')]},
     act={0:{'kaan':{'brow':-1}},2:{'kaan':{'brow':-1}},3:{'deniz':{'happy':1}},4:{'kaan':{'brow':1}},5:{'deniz':{'happy':1}},6:{'kaan':{'brow':1,'happy':1},'deniz':{'happy':1}},7:{'deniz':{'happy':1},'kaan':{'happy':1}}},
     cards=[
      dict(from_=L(1,0.2),to=L(3),html='<div class="ch"><div class="app"><div class="dot"></div><b>Satış #S-2031</b></div><span>Yılbaşı ikramı · 200 kişi</span></div>'+
        '<div class="r"><div class="t"><b>Ödeme durumu</b></div>'+tag('Ödenmedi','#FBE4E4','#C83737')+'</div><div class="r"><div class="t"><b>Kalan tutar</b></div><div class="amt neg" id="kt">18.400 ₺</div></div><div class="r"><div class="t"><b>Vade</b></div><div class="amt">Bugün</div><div class="ring" id="rg"></div></div>',
        anims=[dict(sel='#rg',type='pulse',at=L(2,1.9))]),
      dict(from_=L(3),to=L(4),html='<div class="ch"><b>Otomatik hatırlatma</b><span>Satış #S-2031</span></div><div id="a1">'+row('SMS','#248C5A','SMS hatırlatma','Müşteriye gönderildi','<div class="ic" style="background:#248C5A;width:40px;height:40px;border-radius:50%;margin:0">'+CHK+'</div>')+'</div><div id="a2">'+row('@','#101A88','E-posta hatırlatma','Müşteriye gönderildi','<div class="ic" style="background:#248C5A;width:40px;height:40px;border-radius:50%;margin:0">'+CHK+'</div>')+'</div>',
        anims=[dict(sel='#a1',type='in',at=L(3,0.9)),dict(sel='#a2',type='in',at=L(3,1.6))]),
      dict(from_=L(4),to=L(6),html='<div class="ch"><b>Müşteri portalı</b><span>Firmanın ekranı</span></div>'+row('F','#101A88','Fatura #F-1188','Yılbaşı ikramı','<div class="amt">18.400 ₺</div>')+'<div class="btn" id="ob" style="margin-top:14px;background:#248C5A;color:#fff">Online öde</div>',
        anims=[dict(sel='#ob',type='pop',at=L(4,1.2))]),
      dict(from_=L(6),to=L(7),html='<div class="ch"><b>Ödeme alındı</b><span>şimdi</span></div><div class="r" style="background:#EAF6EF"><div class="t"><b>Satış #S-2031</b><small>Tamamı ödendi</small></div><div class="big pos" id="pv">0 ₺</div></div><div style="margin-top:14px" id="st">'+tag('Durum: Ödendi ✓','#248C5A','#fff').replace('tagc"','tagc" ').replace('font','font')+'</div>',
        anims=[dict(sel='#pv',type='count',at=L(6,0.2),to=18400,suf=' ₺'),dict(sel='#st',type='pop',at=L(6,1.2))]),
      dict(from_=L(7),to=END,html='<div class="ch"><b>Tatlı Köşe · bu hafta</b><span>Argist</span></div><div style="display:flex;gap:14px">'+''.join(f'<div id="s{i}" style="flex:1;border-radius:22px;background:#EAF6EF;padding:20px;text-align:center"><div style="font-size:30px;font-weight:800">{n}</div><div style="margin:10px auto 0;width:48px;height:48px;border-radius:50%;background:#248C5A;display:flex;align-items:center;justify-content:center">{CHK}</div></div>' for i,n in enumerate(['Teklif','Stok','Tahsilat']))+'</div>',
        anims=[dict(sel=f'#s{i}',type='pop',at=C(7,1,0.3+i*0.55)) for i in range(3)]),
      dict(from_=END,to=total+1,cls='cta',html=cta('')),
     ])
for c in EP['cards']: c['from']=c.pop('from_')
EP['ctaHold']=CTA_HOLD
html=open(os.path.join(HERE,'series.html')).read().replace('__TIMING__',json.dumps(T,ensure_ascii=False)).replace('__EP__',json.dumps(EP,ensure_ascii=False))
bp=os.path.join(HERE,f'ep{EPN}.html'); open(bp,'w').write(html)
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1080,'height':1920})
    errs=[]; pg.on('pageerror',lambda e: errs.append(str(e)))
    pg.goto('file://'+bp); pg.wait_for_timeout(700)
    if errs: print('ERR',errs); sys.exit(1)
    if MODE=='test':
        for tt in sys.argv[3].split(','):
            pg.evaluate(f"render({float(tt)})")
            if len(sys.argv)>4: pg.evaluate("document.getElementById('guides').style.display='block'")
            pg.screenshot(path=os.path.join(HERE,f'ep{EPN}_s{float(tt):05.2f}.png'))
        print('lines',[(l['who'],round(l['t0'],2)) for l in lines],'total',round(total,2))
    elif MODE=='still':
        pg.evaluate(f"render({float(sys.argv[3])})"); pg.screenshot(path=os.path.join(HERE,sys.argv[4]))
    else:
        NF=int(round(total*30)); out=os.path.join(HERE,f'ep{EPN}_tmp.mp4')
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-i',voice,'-map','0:v','-map','1:a','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-r','30','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',out],stdin=subprocess.PIPE)
        for fi in range(NF):
            pg.evaluate(f"render({fi/30})"); ff.stdin.write(pg.screenshot(type='jpeg',quality=92))
        ff.stdin.close(); ff.wait(); assert ff.returncode==0
        os.replace(out,os.path.join(HERE,f'ep{EPN}.mp4')); print('done',NF)
    b.close()
