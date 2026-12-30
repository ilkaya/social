import json, wave, subprocess, numpy as np
from engine import load_wav, build_timeline, rms_env
SR=44100
SRC = {
 'emre': ('emre.mp3', [
   (0.0, 4.03, [(0.0, 2.13, "Selin abla, kasa yine tutmadı."), (2.52, 4.03, "850 TL eksik.")]),
   (4.58, 8.60, [(4.58, 6.30, "Ayşe, Burak, bir de ben."), (6.70, 8.60, "Kim ne aldı, kimse hatırlamıyor.")]),
   (8.92, 13.97, [(8.92, 11.57, "Haa... Burak öğlen malzemeye vermiş."), (11.95, 13.97, "Adıyla, işlem numarasıyla yazıyor.")]),
   (14.50, 16.43, [(14.50, 16.43, "Gün sonu raporunu da buradan mı alıyorum?")]),
 ]),
 'selin': ('selin.mp3', [
   (0.0, 2.45, [(0.0, 2.45, "Yine mi? Bugün kasaya kimler baktı?")]),
   (2.99, 5.98, [(2.99, 5.98, "Tamam, sakin. Argist'i aç, bir bakalım.")]),
   (6.49, 12.13, [(6.49, 8.79, "Gördün mü? Kimseyi suçlamaya gerek yok."), (9.18, 12.13, "Herkes kendi yetkisiyle giriyor, her hareket kayıtlı.")]),
   (12.53, 16.71, [(12.53, 14.82, "Tek tık. PDF ya da Excel."), (15.23, 16.71, "Hadi kapatalım, eve gidelim.")]),
 ]),
}
ORDER=[('emre',0),('selin',0),('emre',1),('selin',1),('emre',2),('selin',2),('emre',3),('selin',3)]
TEMPO=1.0
src={k:(load_wav(v[0]),v[1]) for k,v in SRC.items()}
mix,lines,end=build_timeline(src,ORDER,0.25,TEMPO)
with wave.open('pre.wav','wb') as w:
    w.setnchannels(1);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(mix,-1,1)*32767).astype(np.int16).tobytes())
total=end+1.1+1.5
subprocess.run(['ffmpeg','-v','error','-y','-i','pre.wav','-af',f'apad=whole_dur={total:.3f}','-ar','44100','voice.wav'],check=True)
env=rms_env('voice.wav'); p=np.percentile(env[env>0.01],90); env=np.clip(env/p,0,1.5)
json.dump(dict(total=total,speechEnd=end,lines=lines,env=[round(float(x),3) for x in env]),open('timing.json','w'),ensure_ascii=False)
print(total,[(l['who'],round(l['t0'],2),round(l['t1'],2),[round(c[0],2) for c in l['chunks']]) for l in lines])
