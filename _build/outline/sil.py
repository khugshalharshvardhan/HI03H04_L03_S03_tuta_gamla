import cv2, numpy as np
from PIL import Image
OUT="/Users/harshiiii/FLN /GRADE 3/HI03H04_L03_S03_file-3/HI03H04_L03_S03/assets/Images/"
rects={"aman":(271,88,346,771),"dadaji":(696,13,393,851),"riya":(1154,88,346,771)}
P=30; R=11.0   # silhouette reaches out to the ring's outer edge (GAP 3 + TH 8)
for k,(x,y,w,h) in rects.items():
    m=cv2.imread(f"seg/{k}_mask.png",0)
    m=cv2.GaussianBlur(m,(0,0),3); m=(m>127).astype(np.uint8)
    d=cv2.distanceTransform(1-m,cv2.DIST_L2,5)
    a=np.clip(R-d+0.5,0,1)
    H,W=m.shape; x0,y0,x1,y1=x-P,y-P,x+w+P,y+h+P
    crop=np.zeros((y1-y0,x1-x0),np.float32)
    sx0,sy0,sx1,sy1=max(0,x0),max(0,y0),min(W,x1),min(H,y1)
    crop[sy0-y0:sy1-y0,sx0-x0:sx1-x0]=a[sy0:sy1,sx0:sx1]
    rgba=np.zeros((*crop.shape,4),np.uint8); rgba[...,:3]=255; rgba[...,3]=(crop*255).astype(np.uint8)
    Image.fromarray(rgba).save(OUT+f"sil_{k}.png",optimize=True); print(k,"ok")
