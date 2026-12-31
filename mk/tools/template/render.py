import pathlib, subprocess, os, sys, json
from playwright.sync_api import sync_playwright
here=pathlib.Path(__file__).parent; out=here/'scenes'; out.mkdir(exist_ok=True)
TM=json.load(open(here/'timing.json')) if (here/'timing.json').exists() else {'L':[0,4.0,5.8,7.6,12.2,16.0,20.4,22.6,28.4,33.4],'END':39.6}
L=TM['L']; END=TM['END']
B=L+[END]
S=[(i+1,B[i],B[i+1]) for i in range(len(L))]
FPS=30; ONLY=[int(x) for x in sys.argv[1:]]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--allow-file-access-from-files']); pg=b.new_page(viewport={"width":1080,"height":1920})
    pg.add_init_script(f"window.LINES={json.dumps(L)};window.END={END};window.SPLIT={json.dumps(TM.get('SPLIT',{}))};")
    pg.goto((here/'index.html').as_uri()); pg.wait_for_timeout(800)
    for n,a,e in S:
        if ONLY and n not in ONLY: continue
        tmp=out/f's{n}.tmp.mp4'; fin=out/f's{n}.mp4'
        ff=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate',str(FPS),'-c:v','mjpeg','-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p','-r',str(FPS),str(tmp)],stdin=subprocess.PIPE)
        for f in range(round(a*FPS),round(e*FPS)):
            pg.evaluate(f"renderA({f/FPS})"); ff.stdin.write(pg.screenshot(type='jpeg',quality=92))
        ff.stdin.close()
        if ff.wait()!=0: raise SystemExit('ffmpeg fail')
        os.replace(tmp,fin)
    b.close()
(out/'list.txt').write_text(''.join(f"file 's{n}.mp4'\n" for n,a,e in S))
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',str(out/'list.txt'),'-c','copy',str(here/'video.mp4')],check=True)
