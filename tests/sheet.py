import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))+'/../tools'); from paths import ROOT,WORK
import sys; from PIL import Image; S=WORK+''; o,c,*n=sys.argv[1:]; c=int(c); I=[Image.open(S+x+'.png').convert('RGB') for x in n]; w,h=I[0].size; r=(len(I)+c-1)//c; im=Image.new('RGB',(w*c,h*r)); [im.paste(a,((k%c)*w,(k//c)*h)) for k,a in enumerate(I)]; im.save(S+o+'.png')
