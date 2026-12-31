import pathlib,sys
from playwright.sync_api import sync_playwright
from PIL import Image
here=pathlib.Path(__file__).parent
T=[float(x) for x in sys.argv[1:]] or [1.0,3.5,5.2,6.8,9.5,11.5,14.0,18.5,21.5,24.0,27.0,30.0,32.5,35.5,37.0,38.8]
with sync_playwright() as p:
    b=p.chromium.launch(args=['--allow-file-access-from-files']); pg=b.new_page(viewport={"width":1080,"height":1920})
    import json;TM=json.load(open(here/'timing.json'));pg.add_init_script(f"window.LINES={json.dumps(TM['L'])};window.END={TM['END']};")
    pg.goto((here/'index.html').as_uri()); pg.wait_for_timeout(800)
    for t in T: pg.evaluate(f"renderA({t})"); pg.screenshot(path=str(here/f'shot_{t}.jpg'),type='jpeg',quality=80)
    b.close()
W,H=270,480; n=len(T); S=Image.new('RGB',(W*8,H*((n+7)//8)))
for i,t in enumerate(T): S.paste(Image.open(here/f'shot_{t}.jpg').resize((W,H)),((i%8)*W,(i//8)*H))
S.save(here/'sheet.jpg')
