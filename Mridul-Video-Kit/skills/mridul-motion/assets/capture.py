from settings import FPS,FRAMES,PREVIEWS
from timeline import SHOTS
from playwright.sync_api import sync_playwright
import base64,sys,math
from pathlib import Path
import numpy as np,cv2 as c
root=Path.cwd()
def respond(route):
 file=root/route.request.url.split('local/')[1]
 if file==root:route.fulfill(body='<script type="module" src="objects.js"></script>',content_type='text/html')
 elif file.resolve().is_relative_to(root) and file.exists():route.fulfill(path=str(file),content_type='text/javascript')
 else:route.abort()
with sync_playwright() as pw:
 b=pw.chromium.launch(args=['--enable-unsafe-swiftshader']);page=b.new_page();page.on('pageerror',lambda e:print(e,flush=True));page.route('**/*',respond);page.goto('http://local/');page.wait_for_function('typeof draw==="function"',timeout=5000)
 for i,a,z in SHOTS:
  for n in (range(math.ceil(FPS*a),math.ceil(FPS*z)) if len(sys.argv)>1 else [math.ceil((a+.45*(z-a))*FPS)]):
   frames=[]
   for offset in ([-.375,-.125,.125,.375] if len(sys.argv)>1 else [0]):
    data=page.evaluate('([i,t])=>draw(i,t)',[i,n/FPS-a+offset/(2*FPS)])
    frames.append(c.imdecode(np.frombuffer(base64.b64decode(data),np.uint8),1))
   img=c.convertScaleAbs(sum(m.astype(np.uint16) for m in frames),alpha=1/len(frames))
   if len(sys.argv)==1:(PREVIEWS/f'test{i}.jpg').write_bytes(c.imencode('.jpg',c.resize(img,(320,280)))[1].tobytes())
   else:(FRAMES/f'f{n}.jpg').write_bytes(c.imencode('.jpg',img,[1,96])[1].tobytes())
   if n%20==0:print(n,flush=True)
 b.close()
