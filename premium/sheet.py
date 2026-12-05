import sys,glob
from PIL import Image
def sheet(files,out,scale=0.5,cols=4):
    ims=[Image.open(f) for f in files];w=int(ims[0].width*scale);h=int(max(i.height for i in ims)*scale)
    rows=(len(ims)+cols-1)//cols;S=Image.new('RGB',(cols*w+(cols-1)*8,rows*h+(rows-1)*8),'white')
    for k,i in enumerate(ims):S.paste(i.resize((w,int(i.height*scale))),((k%cols)*(w+8),(k//cols)*(h+8)))
    S.save(out)
d=sys.argv[1]
ph=sorted(glob.glob(f'{d}/phone-light-*.png'))
sheet(ph[:8],f'{d}/S-phone-a.png');sheet(ph[8:16],f'{d}/S-phone-b.png')
lp=sorted(glob.glob(f'{d}/laptop-light-*.png'));sheet(lp[:6],f'{d}/S-laptop-a.png',0.4,3);sheet(lp[6:12],f'{d}/S-laptop-b.png',0.4,3)
dk=sorted(glob.glob(f'{d}/phone-dark-*.png'));sheet(dk[:8],f'{d}/S-dark-a.png')
print(len(ph),len(lp),len(dk))
