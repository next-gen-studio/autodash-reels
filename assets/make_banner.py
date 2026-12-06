# usage: python3 make_banner.py "LINE ONE" "LINE TWO" [OUT.png] [HEIGHT]  -> default banner_tall.png (1080x270)
# TRANSPARENT banner (user rule, 6 Dec 2026): no solid/dark background bar, only the hook text with a
# dark outline + soft shadow so it reads on any video. The video stays visible behind it.
import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
P='/usr/share/fonts/truetype/google-fonts/Poppins-Bold.ttf'
l1,l2=(sys.argv[1].upper(),sys.argv[2].upper())
out=sys.argv[3] if len(sys.argv)>3 else 'banner_tall.png'
H=int(sys.argv[4]) if len(sys.argv)>4 else 270
sc=H/270
txt_layer=Image.new('RGBA',(1080,H),(0,0,0,0)); d=ImageDraw.Draw(txt_layer)
def fit(txt,size):
    size=int(size*sc)
    while size>30:
        f=ImageFont.truetype(P,size)
        if d.textlength(txt,font=f)<=860: return f
        size-=2
    return ImageFont.truetype(P,30)
lines=[(l1,70,40,(255,255,255)),(l2,84,128,(48,224,98))]
# soft drop shadow
sh=Image.new('RGBA',(1080,H),(0,0,0,0)); ds=ImageDraw.Draw(sh)
for txt,size,y,col in lines:
    f=fit(txt,size); w=d.textlength(txt,font=f); x=(1080-w)/2; y=int(y*sc)
    ds.text((x+4,y+6),txt,font=f,fill=(0,0,0,170),stroke_width=int(9*sc),stroke_fill=(0,0,0,170))
    d.text((x,y),txt,font=f,fill=col,stroke_width=max(3,int(7*sc)),stroke_fill=(10,10,20,255))
sh=sh.filter(ImageFilter.GaussianBlur(6))
Image.alpha_composite(sh,txt_layer).save(out)
print(out,l1,l2)
