"""Troca o audio de um card 'Bichos do dia' pela voz do Professor (design intocado).
uso: python3 tools/voz_bichos.py entrada.mp4 AAAA-MM-DD saida.mp4
Dia da semana -> tools/voz/<dia>.m4a ; quarta e sabado (Federal) usam federal.m4a. O card e estendido (ultimo quadro) ate a fala acabar."""
import sys, subprocess, datetime as dt, os
H = os.path.dirname(os.path.abspath(__file__)) + '/voz/'
NOMES = ['segunda','terca','quarta','quinta','sexta','sabado','domingo']
def main(src, data, out):
    d = dt.date.fromisoformat(data); wd = d.weekday()
    nome = 'federal' if wd in (2, 5) else NOMES[wd]
    aud = H + nome + '.m4a'
    dur = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',aud]).decode())
    vd = float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src]).decode())
    T = max(vd, dur + 0.6)
    subprocess.run(['ffmpeg','-y','-v','error','-i',src,'-i',aud,'-filter_complex',f'[0:v]tpad=stop_mode=clone:stop_duration={max(0,T-vd)+0.1:.2f},format=yuv420p[v]','-map','[v]','-map','1:a','-t',f'{T:.2f}','-af','apad','-c:v','libx264','-crf','20','-preset','veryfast','-c:a','aac','-b:a','160k','-movflags','+faststart',out],check=True)
    print(out, nome, round(T,1))
if __name__ == '__main__': main(*sys.argv[1:4])
