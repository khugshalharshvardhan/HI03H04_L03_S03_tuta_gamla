import re, sys, json
import numpy as np, cv2
from PIL import Image
D='/private/tmp/claude-501/s/907331862244/scratchpad/'
def slide_img(s):
    rel=open(D+f'deckx/ppt/slides/_rels/slide{s}.xml.rels').read()
    return np.array(Image.open(D+'deckx/ppt/media/'+re.search(r'media/(image\d+\.png)',rel).group(1)).convert('RGB'))
def white(p): return p[0]>=253 and p[1]>=253 and p[2]>=253
def scan(a, x, y, dx, dy, run=5):
    # walk from (x,y) in direction until a run of pure white pixels; return first white coord
    h,w,_=a.shape; n=0
    while 0<=x<w and 0<=y<h:
        if white(a[y,x]): n+=1
        else: n=0
        if n>=run: return (x-dx*(run-1), y-dy*(run-1))
        x+=dx; y+=dy
    return None
def frame(a, sx, sy, colx=None, rowy=None):
    rowy = rowy or sy; colx = colx or sx
    L=scan(a,sx,rowy,-1,0)[0]+1; R=scan(a,sx,rowy,1,0)[0]-1
    T=scan(a,colx,sy,0,-1)[1]+1; B=scan(a,colx,sy,0,1)[1]-1
    return L,T,R,B
def clean_crop(a, box, inset=3):
    L,T,R,B=box; c=a[T+inset:B-inset+1, L+inset:R-inset+1].copy()
    # rounded corners: pure-white pixels within 60px of a corner get inpainted
    h,w,_=c.shape; m=np.zeros((h,w),np.uint8)
    wh=(c[:,:,0]>=248)&(c[:,:,1]>=248)&(c[:,:,2]>=248)
    k=60
    for ys in (slice(0,k),slice(h-k,h)):
        for xs in (slice(0,k),slice(w-k,w)):
            m[ys,xs]=wh[ys,xs].astype(np.uint8)*255
    m=cv2.dilate(m,np.ones((3,3),np.uint8))
    return cv2.inpaint(c,m,5,cv2.INPAINT_TELEA)
if __name__=='__main__':
    out={}
    # story pages T1..T10 = slides 5..14; seed inside the picture (ground, left part)
    for n,s in enumerate(range(5,15),1):
        a=slide_img(s); box=frame(a, 800, 780, colx=800, rowy=780)
        out[f'story_{n:02d}']=(s,box)
        Image.fromarray(clean_crop(a,box)).save(D+f'art/story_{n:02d}.png')
    print(json.dumps(out))
