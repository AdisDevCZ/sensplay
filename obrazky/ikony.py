"""Pět ikon spodní řady úvodní stránky ve stejném stylu: 72 x 72, tah 2 (6 bodů), kulaté konce. Čtyři jsou vlastní kresby.
rada-carplay*: vlastní kresba, telefon se šipkou."""
import io,os,sys,resvg_py
from PIL import Image
OUT=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','qml','img')
def icon(n,body,c):
    s='<svg xmlns="http://www.w3.org/2000/svg" width="72" height="72" viewBox="0 0 24 24" fill="none" stroke="%s" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">%s</svg>'%(c,body.replace('PLNÁ',c))
    Image.open(io.BytesIO(bytes(resvg_py.svg_to_bytes(svg_string=s)))).convert('RGBA').save(os.path.join(OUT,n+'.png'))
B={'rada-navigace':'<path d="M12 3.5L19 20L12 16.2L5 20Z"/>','rada-hudba':'<path d="M9.5 17.5V5.5L19 4V16"/><circle cx="7" cy="17.5" r="2.5"/><circle cx="16.5" cy="16" r="2.5"/>',
 'rada-telefon':'<path d="M6.2 3.8H9.3L10.9 8L8.8 9.4C9.9 11.9 12.1 14.1 14.6 15.2L16 13.1L20.2 14.7V17.8C20.2 19.1 19.1 20.2 17.8 20.2C10.2 20.2 3.8 13.8 3.8 6.2C3.8 4.9 4.9 3.8 6.2 3.8Z"/>',
 'rada-budiky':'<path d="M4.5 18A9 9 0 1 1 19.5 18M12 13L15.5 8.5"/><circle cx="12" cy="13" r="1.2"/>'}
B['rada-carplay']='<rect x="6" y="2.8" width="12" height="18.4" rx="3"/><path d="M10.8 9L13.8 12L10.8 15"/>'
for n,b in B.items():
    icon(n,b,'#ffffff')
    if n!='rada-budiky': icon(n+'-ne',b,'#6f757c')
