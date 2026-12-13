"""Troca o audio de um card 'Bichos do dia' pela voz do Professor (design intocado).
uso: python3 tools/voz_bichos.py entrada.mp4 AAAA-MM-DD saida.mp4
Dia da semana -> tools/voz/<dia>.m4a ; quarta e sabado (Federal) usam federal.m4a. O card e estendido (ultimo quadro) ate a fala acabar."""
import sys, subprocess, datetime as dt, os
from PIL import Image, ImageDraw, ImageFont
H = os.path.dirname(os.path.abspath(__file__)) + '/voz/'
NOMES = ['segunda','terca','quarta','quinta','sexta','sabado','domingo']
def patch_cta(src, png):
    # card e imagem parada: pega o 1o quadro e troca a pilula 'Comenta GRUPO...' por 'Link do grupo na bio'
    subprocess.run(['ffmpeg','-y','-v','error','-i',src,'-frames:v','1',png],check=True)
    im = Image.open(png).convert('RGB'); dr = ImageDraw.Draw(im)
    dr.rectangle((100,1540,980,1640), fill=(255,255,255))
    dr.rounded_rectangle((110,1549,969,1630), radius=24, fill=(17,17,17))
    f = ImageFont.truetype(os.path.dirname(H.rstrip('/')) + '/fonts/roboto-900.ttf', 44)
    t = 'Link do grupo na bio'; w = dr.textlength(t, font=f)
    dr.text((540 - w/2, 1589), t, font=f, fill=(255,196,0), anchor='lm')
    im.save(png)

def main(src, data, out):
    d = dt.date.fromisoformat(data); wd = d.weekday()
    nome = 'federal' if wd in (2, 5) else NOMES[wd]
    aud = H + nome + '.m4a'
    dur = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',aud]).decode())
    vd = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src]).decode())
    T = max(vd, dur + 0.6)
    png = '/tmp/_bichos_cta.png'; patch_cta(src, png)
    subprocess.run(['ffmpeg','-y','-v','error','-framerate','30','-loop','1','-i',png,'-i',aud,'-vf','format=yuv420p','-map','0:v','-map','1:a','-t',f'{T:.2f}','-af','apad','-c:v','libx264','-crf','20','-preset','veryfast','-r','30','-c:a','aac','-b:a','160k','-movflags','+faststart',out],check=True)
    print(out, nome, round(T,1))
if __name__ == '__main__': main(*sys.argv[1:4])
