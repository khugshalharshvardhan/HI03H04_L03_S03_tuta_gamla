import cv2, numpy as np
from PIL import Image
SRC="/Users/harshiiii/FLN /GRADE 3/HI03H04_L03_S03_file-3/HI03H04_L03_S03/assets/Images/scene_people.webp"
im=np.array(Image.open(SRC).convert("RGB"))[:,:,::-1].copy()
H,W=im.shape[:2]
# frame 904x509 cover-fit
FW,FH=904,509; s=FH/H; dispW=W*s; off=(dispW-FW)/2
hots={"aman":(10.9,10,22,87),"dadaji":(37.9,1.5,25,96),"riya":(67,10,22,87)}
out={}
for k,(l,t,w,h) in hots.items():
    x0=(l/100*FW+off)/s; y0=t/100*FH/s; x1=((l+w)/100*FW+off)/s; y1=(t+h)/100*FH/s
    r=(int(x0),int(y0),int(x1-x0),int(y1-y0)); out[k]=r
    mask=np.zeros((H,W),np.uint8); bg=np.zeros((1,65),np.float64); fg=np.zeros((1,65),np.float64)
    cv2.grabCut(im,mask,r,bg,fg,8,cv2.GC_INIT_WITH_RECT)
    m=np.where((mask==1)|(mask==3),255,0).astype(np.uint8)
    n,lab,st,_=cv2.connectedComponentsWithStats(m)
    if n>1:
        big=1+np.argmax(st[1:,cv2.CC_STAT_AREA]); m=np.where(lab==big,255,0).astype(np.uint8)
    # fill holes
    ff=m.copy(); h2,w2=m.shape; fm=np.zeros((h2+2,w2+2),np.uint8); cv2.floodFill(ff,fm,(0,0),255); m=m|cv2.bitwise_not(ff)
    cv2.imwrite(f"seg/{k}_mask.png",m)
    vis=im.copy(); cnts,_=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(vis,cnts,-1,(0,0,255),4); cv2.rectangle(vis,r[:2],(r[0]+r[2],r[1]+r[3]),(255,0,0),2)
    cv2.imwrite(f"seg/{k}_vis.jpg",vis[r[1]:r[1]+r[3],r[0]:r[0]+r[2]])
    print(k,r)
