import sys; sys.path.insert(0,'/private/tmp/claude-501/s/907331862244/scripts')
from crop import *
a=slide_img(16)
box=(385,332,2279,1306)
print('frame', box)
L,T,R,B=box
c=a[T+3:B-2, L+3:R-2].copy(); h,w,_=c.shape
wh=((c[:,:,0]>=244)&(c[:,:,1]>=244)&(c[:,:,2]>=244)).astype(np.uint8)*255
hor=cv2.morphologyEx(wh,cv2.MORPH_OPEN,np.ones((1,60),np.uint8))
ver=cv2.morphologyEx(wh,cv2.MORPH_OPEN,np.ones((60,1),np.uint8))
lines=cv2.bitwise_or(hor,ver)
# box rectangles = connected components of the line mask
n,lab,st,_=cv2.connectedComponentsWithStats(cv2.dilate(lines,np.ones((25,25),np.uint8)))
boxes=[tuple(int(v) for v in st[i][:4]) for i in range(1,n) if st[i][2]>150 and st[i][3]>300]
boxes.sort()
print('boxes px', boxes, 'img', w, h)
print('hotspots %', [[round(x/w*100,1),round(y/h*100,1),round(bw/w*100,1),round(bh/h*100,1)] for x,y,bw,bh in boxes])
# mask: the lines plus their soft halo; corner arcs too (white near the box edges)
band=np.zeros((h,w),np.uint8)
for x,y,bw,bh in boxes: cv2.rectangle(band,(x+12,y+12),(x+bw-12,y+bh-12),255,thickness=34)
m=cv2.dilate(lines,np.ones((11,11),np.uint8))&band
for x,y,bw,bh in boxes:
    x,y,bw,bh=x+12,y+12,bw-24,bh-24
    ring=np.zeros((h,w),np.uint8); cv2.rectangle(ring,(x+5,y+5),(x+bw-5,y+bh-5),255,thickness=26)
    near=((c[:,:,0]>=150)&(np.abs(c[:,:,0].astype(int)-c[:,:,2].astype(int))<40)).astype(np.uint8)*255  # white or grey, not skin/brown
    cornerzone=np.zeros((h,w),np.uint8)
    for cx,cy in ((x,y),(x+bw,y),(x,y+bh),(x+bw,y+bh)): cv2.rectangle(cornerzone,(cx-40,cy-40),(cx+40,cy+40),255,-1)
    m|=ring&near&cornerzone
m=cv2.dilate(m,np.ones((5,5),np.uint8))
out=cv2.inpaint(c,m,7,cv2.INPAINT_TELEA)
corner=np.zeros((h,w),np.uint8)
cw=((out[:,:,0]>=248)&(out[:,:,1]>=248)&(out[:,:,2]>=248)).astype(np.uint8)*255
for ys in (slice(0,60),slice(h-60,h)):
    for xs in (slice(0,60),slice(w-60,w)): corner[ys,xs]=cw[ys,xs]
out=cv2.inpaint(out,cv2.dilate(corner,np.ones((3,3),np.uint8)),5,cv2.INPAINT_TELEA)
Image.fromarray(out).save(D+'art/scene_g1.png')
Image.fromarray(m).save(D+'shots/g1_mask.png')
