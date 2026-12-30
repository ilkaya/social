# 2 karakterli diyalog Reels şablonu (30.12.2026 örneği: kasa takibi, Selin & Emre)

Kullanıcının onayladığı yön: kaliteli çizgi karakterler (SVG vektör, gölgeli ten, saç ışığı, göz/kaş/ağız mimikleri),
gerçek bir iş yeri sahnesi, doğal ve samimi diyalog, üstte temsili Argist arayüz kartları, konuşma balonu altyazı.

Akış:
1. Her karakterin tüm replikleri tek ElevenLabs çağrısı (replikler arası boş satır) -> emre.mp3 / selin.mp3 gibi.
2. silencedetect ile replik/cümle sınırlarını bul, timeline.py içindeki SRC ve ORDER'ı doldur, `python3 timeline.py` -> voice.wav + timing.json (RMS zarfı dahil).
3. reel.html: sahne (bgsvg/fgsvg), karakter parametreleri (charSVG: skin, hair, style short/long, outfit apron/blazer, stubble, earring...),
   ACT tablosu (replik başına kaş/bakış), kartlar (k1..k4, cta) ve zamanlamaları içeriğe göre değiştir. Font dosyası ve logo.png aynı klasörde olmalı.
4. `python3 render.py test 0,5,10 g` ile kareleri güvenli alan çizgileriyle kontrol et; `python3 render.py video` -> video.mp4; sesi -c:v copy ile ekle.
Her içerikte karakterleri (isim, saç, ten, kıyafet), mekânı ve renkleri değiştir; bu dosyayı birebir tekrar kullanma.

## Hareketli seri motoru (series.html + build.py, 30.12.2026 "Tatlı Köşe")
Kullanıcı karakterlerin hareket etmesini istedi (telefonu eline alma, yürüme vb.). series.html: IK ile kollar (NAMED pozlar: phone, point, up, shrug, chin, tablet, show, head, count, wave), elde telefon (hold), sahneye yürüme (x), tezgâhta titreyen telefon (props), sahne arka planları (pastane, pastane2, depo). build.py: bölüm başına SRC/ORDER, poses, act, cards; `python3 build.py N test 0,5 g` / `video` / `still t dosya.png`.
