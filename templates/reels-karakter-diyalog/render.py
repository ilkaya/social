import sys, json, subprocess, os, time
from playwright.sync_api import sync_playwright
HERE=os.path.dirname(os.path.abspath(__file__))
T=json.load(open(os.path.join(HERE,'timing.json')))
html=open(os.path.join(HERE,'reel.html')).read().replace('__TIMING__',json.dumps(T,ensure_ascii=False))
open(os.path.join(HERE,'reel_built.html'),'w').write(html)
mode=sys.argv[1]
with sync_playwright() as p:
    b=p.chromium.launch(); pg=b.new_page(viewport={'width':1080,'height':1920},device_scale_factor=1)
    pg.goto('file://'+os.path.join(HERE,'reel_built.html')); pg.wait_for_timeout(600)
    if mode=='test':
        for tt in sys.argv[2].split(','):
            t=float(tt); pg.evaluate(f"render({t})")
            if len(sys.argv)>3: pg.evaluate("document.getElementById('guides').style.display='block'")
            pg.screenshot(path=os.path.join(HERE,f's_{t:05.2f}.png'))
    elif mode=='still':
        pg.evaluate(f"render({float(sys.argv[2])})"); pg.screenshot(path=os.path.join(HERE,sys.argv[3]))
    else:
        NF=int(round(T['total']*30)); out=os.path.join(HERE,'video_tmp.mp4')
        ff=subprocess.Popen(['ffmpeg','-v','error','-y','-f','image2pipe','-c:v','mjpeg','-framerate','30','-i','-','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-r','30',out],stdin=subprocess.PIPE)
        t0=time.time()
        for fi in range(NF):
            pg.evaluate(f"render({fi/30})")
            ff.stdin.write(pg.screenshot(type='jpeg',quality=92))
            if fi%150==0: print(fi,NF,round(time.time()-t0,1),flush=True)
        ff.stdin.close(); ff.wait(); assert ff.returncode==0
        os.replace(out,os.path.join(HERE,'video.mp4')); print('done')
    b.close()
