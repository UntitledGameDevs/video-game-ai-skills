"""Plan and finish 9:16, 60 fps prompt Shorts. All generated files live beside the project, never in the skill."""
import argparse
import csv
from fractions import Fraction
import json
import math
import os
from pathlib import Path
import subprocess as sp
from tempfile import TemporaryDirectory
from PIL import Image, ImageDraw, ImageChops
import panel

FF=os.getenv('FFMPEG','ffmpeg')
FP=os.getenv('FFPROBE','ffprobe')
SIZE=(1080,1920)
RGB=SIZE[0]*SIZE[1]*3

def check(test,message):
    if not test:
        raise ValueError(message)

def write_json(path,value):
    path.write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n',encoding='utf8')

def moments(pair):
    a,b,c=pair['start'],pair['contact'],pair['end']
    return [(s,t) for s,t in [('entry',a),('before',b-1),('closest',b),('after',b+1),
                              ('exit',c),('recovery',c+1)] if 0<=t<panel.TOTAL]

def interactions(spec,job):
    cast={actor['id']:actor['type'] for actor in spec.get('cast',[])}
    check(len(cast)==len(spec.get('cast',[])) and all(k.strip() and v.strip() for k,v in cast.items()),
          'Give each actor a unique ID and a movement type')
    rows=[]
    for pair in spec.get('interactions',[]):
        ids=pair['actors']
        check(ids and all(actor in cast for actor in ids) and len(ids)==len(set(ids)),f'Check actor IDs in {ids}')
        a,b,c=pair['start'],pair['contact'],pair['end']
        check(all(type(f)==int for f in (a,b,c)) and 0<=a<=b<=c<panel.TOTAL and pair['check'].strip(),
              f'Check interaction times and review goal for {ids}')
        for tag,t in moments(pair):
            rows.append((t,round(t/60,4),tag,' + '.join(ids),' + '.join(cast[k] for k in ids),pair['check']))
    with (job/'checks.csv').open('w',newline='',encoding='utf-8') as file:
        writer=csv.writer(file)
        writer.writerow(['frame','seconds','phase','actors','types','inspect'])
        writer.writerows(sorted(rows))

def plan(spec,job):
    rows=panel.cues()
    interactions(spec,job)
    write_json(job/'cues.json',rows)
    with (job/'board.csv').open('w',newline='',encoding='utf-8') as file:
        w=csv.writer(file)
        w.writerow(['frame','seconds','typing','last_command_result','beats_in_next_half_second'])
        for t in range(0,panel.TOTAL,30):
            row,k=panel.active(t)
            done=[r for r in rows if r['end_exclusive']<=t]
            beats=[label for frame,label in spec.get('beats',[]) if t<=frame<t+30]
            w.writerow([t,t/60,row['text'][:k+1] if row else '',done[-1]['result'] if done else '', ' / '.join(beats)])
    frames=[0]+[r['press']-1 for r in rows]+[panel.TOTAL-1]
    sheet=Image.new('RGB',(3*360,math.ceil(len(frames)/3)*640),'#0c1320')
    for i,t in enumerate(frames):
        plate=panel.apply(Image.new('RGB',SIZE,'#354660'),t)
        sheet.paste(plate.resize((360,640),Image.Resampling.LANCZOS),(360*(i%3),640*(i//3)))
    sheet.save(job/'layout.png')
    print(f"{len(rows)} prompts, {sum(len(r['text']) for r in rows)} keys, {panel.TOTAL//30} half-second frames")

def probe(source,master=False):
    info=json.loads(sp.check_output([FP,'-v','error','-show_streams','-of','json',str(source)]))['streams']
    video=next(s for s in info if s['codec_type']=='video')
    w,h=video['width'],video['height']
    check(w*16==h*9,'Clean picture must be portrait 9:16')
    check(Fraction(video['avg_frame_rate'])==60 and Fraction(video['r_frame_rate'])==60,'Picture must be 60 fps CFR')
    check(int(video.get('nb_frames') or 0)==panel.TOTAL and abs(float(video['duration'])-panel.TOTAL/60)<.001,
          'Frame count or duration differs from the plan. Supply a constant-frame-rate MP4.')
    if master:
        check((w,h)==SIZE and video['codec_name']=='h264','Expected 1080x1920 H.264')
        audio=next((s for s in info if s['codec_type']=='audio'),None)
        check(audio and audio['codec_name']=='aac' and audio['sample_rate']=='48000' and audio['channels']==2,
              'Expected 48 kHz stereo AAC')
        check(abs(float(audio['duration'])-panel.TOTAL/60)<.023,'Audio duration differs from picture')
        check(all(abs(float(s.get('start_time',0)))<.001 for s in (audio,video)), 'Non-zero stream start')
        return dict(frames=panel.TOTAL,width=w,height=h,fps=60,audio=audio['codec_name'],duration=float(video['duration']))

def decode(path,vf,fmt):
    return sp.Popen([FF,'-v','error','-nostdin','-threads','2','-filter_threads','1','-i',str(path),
                     '-an','-vf',vf,'-fps_mode','passthrough','-pix_fmt',fmt,'-f','rawvideo','pipe:1'],stdout=sp.PIPE)

def finish(clean,mix,dest):
    probe(clean)
    check(dest.suffix.lower()=='.mp4' and dest.resolve() not in (mix.resolve(),clean.resolve()),'Choose a separate MP4 output')
    check(not dest.exists(),'Choose a fresh version name for the output')
    a=json.loads(sp.check_output([FP,'-v','error','-select_streams','a:0','-show_streams','-of','json',str(mix)]))['streams'][0]
    check(a['channels']==2 and a['sample_rate']=='48000' and abs(float(a['duration'])-panel.TOTAL/60)<.001,
          'Mix must be 48 kHz stereo at the exact plan length')
    with TemporaryDirectory(dir=dest.parent) as tmp:
        movie=Path(tmp)/'render.mp4'
        args=[FF,'-v','error','-nostdin','-f','rawvideo','-pixel_format','rgb24','-video_size','1080x1920',
              '-framerate','60','-i','pipe:0','-i',str(mix),'-map','0:v','-map','1:a:0',
              '-c:v','libx264','-threads','3','-preset','fast','-crf','16','-pix_fmt','yuv420p',
              '-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',str(movie)]
        with sp.Popen(args,stdin=sp.PIPE) as encoder, decode(clean,'scale=1080:1920:flags=lanczos','rgb24') as decoder:
            try:
                for t in range(panel.TOTAL):
                    frame=decoder.stdout.read(RGB)
                    check(len(frame)==RGB,f'Short decode at frame {t}')
                    if t<panel.INTRO_END or t>=panel.OUTRO or panel.active(t)[0]:
                        frame=panel.apply(Image.frombytes('RGB',SIZE,frame),t).tobytes()
                    encoder.stdin.write(frame)
                check(not decoder.stdout.read(1),'Extra frame in clean picture')
            finally:
                decoder.stdout.close()
                encoder.stdin.close()
            check(decoder.wait()==0 and encoder.wait()==0,'Encoding failed')
        print(probe(movie,True))
        movie.replace(dest)

def contact_strips(path,spec,folder):
    pairs=spec.get('interactions',[])
    if not pairs:
        return
    # A half-second board often misses the frame a part changes owner or passes
    # through another mesh. Decode the precise contact and its neighbors too.
    frames=sorted({t for pair in pairs for label,t in moments(pair)})
    vf='select='+'+'.join(f'eq(n\\,{t})' for t in frames)+',scale=270:480:flags=lanczos'
    poses={}
    with decode(path,vf,'rgb24') as src:
        try:
            for t in frames:
                pixels=src.stdout.read(270*480*3)
                check(len(pixels)==270*480*3,f'Failed to read interaction frame {t}')
                poses[t]=Image.frombytes('RGB',(270,480),pixels)
        finally:
            src.stdout.close()
        check(src.wait()==0,'Contact frame decode failed')
    for index,pair in enumerate(pairs,1):
        cells=moments(pair)
        strip=Image.new('RGB',(270*len(cells),568),'#12172c')
        draw=ImageDraw.Draw(strip)
        title=' + '.join(pair['actors'])
        font=panel.face(8)
        draw.text((12,9),title,font=font,fill='#ffdb32')
        for j,(label,t) in enumerate(cells):
            strip.paste(poses[t],(270*j,44))
            draw.text((270*j+12,530),f'{label}   f{t}',font=panel.face(6),
                      fill='#80ff92' if label=='closest' else 'white')
        strip.save(folder/f'contact-{index:02}.png')

def board(path,job,spec):
    probe(path)
    folder=job/(path.stem+'-board')
    folder.mkdir(exist_ok=True)
    pat=folder/'%04d.png'
    sp.run([FF,'-v','error','-nostdin','-y','-threads','2','-filter_threads','1','-i',str(path),
            '-vf',r'select=not(mod(n\,30)),scale=360:640:flags=lanczos','-fps_mode','passthrough',
            '-start_number','0','-threads','1',str(pat)],check=True)
    count=panel.TOTAL//30
    cols=min(8,count)
    sheet=Image.new('RGB',(cols*180,math.ceil(count/cols)*344),'#12172c')
    draw=ImageDraw.Draw(sheet)
    for n in range(count):
        x,y=(n%cols)*180,(n//cols)*344
        with Image.open(folder/f'{n:04}.png') as im:
            sheet.paste(im.resize((180,320),Image.Resampling.LANCZOS),(x,y))
        draw.text((x+6,y+323),f'{n/2:04.1f}s    f{n*30:04}',fill='white')
    sheet.save(folder/'contact.jpg',quality=94)
    interactions(spec,job)
    contact_strips(path,spec,folder)
    sp.run([FF,'-v','error','-nostdin','-y','-framerate','2','-start_number','0','-i',str(pat),
            '-vf','fps=30','-t',str(panel.TOTAL/60),'-c:v','libx264','-threads','2','-pix_fmt','yuv420p',
            '-crf','16',str(folder/'flipbook.mp4')],check=True)
    print(f'{count} frames in {folder}')

def audit(movie,job):
    report=probe(movie,True)
    # The dark panel and callout occupy a common, flat rectangle. Test actual
    # encoded glyphs and caret against the intended raster on every relevant frame.
    x,y,w,h=panel.LEFT+24,panel.TOP+12,panel.PW-60,128
    def mask(im):
        return im.point([0]*135+[255]*121)
    worst=[1.0,None]
    letters=checked=outro=0
    with decode(movie,f'crop={w}:{h}:{x}:{y}:exact=1','gray') as src:
        try:
            for t in range(panel.TOTAL):
                buf=src.stdout.read(w*h)
                check(len(buf)==w*h,'Short video during audit')
                r,k=panel.active(t)
                if not r and t<panel.OUTRO:
                    continue
                im=Image.frombytes('L',(w,h),buf)
                if r:
                    letters+=int(r['keystrokes'][k]==t)
                    checked+=1
                    px=x-panel.LEFT+panel.S
                    py=y-panel.TOP+panel.S
                    want=panel.plate(r['prompt'],k).crop((px,py,px+w,py+h)).convert('L')
                    ev=r['typing'][k]
                    if t<r['press'] and ((t-r['start'])%34<23 or t-ev['frame']<=1):
                        i,j=ev['caret_x']-x,ev['caret_y']-y
                        ImageDraw.Draw(want).rounded_rectangle((i,j,i+3,j+51),radius=1.6,fill=215)
                else:
                    outro+=1
                    px=x-panel.CARD_X
                    py=y-panel.card_y(t-panel.OUTRO)
                    want=panel.asset('discord').crop((px,py,px+w,py+h)).convert('L')
                    # Exclude the rounded edge and transparency below the moving card.
                    inner=(32,0,w-30,90)
                    im,want=im.crop(inner),want.crop(inner)
                a,b=mask(want),mask(im)
                iou=ImageChops.darker(a,b).histogram()[255]/max(1,ImageChops.lighter(a,b).histogram()[255])
                if iou<worst[0]:
                    worst=[iou,t]
        finally:
            src.stdout.close()
        check(src.wait()==0,'Decode failed')
    stats=sp.run([FF,'-nostdin','-hide_banner','-i',str(movie),'-map','0:a:0','-af',
                  'loudnorm=print_format=json','-f','null','-'],
                 capture_output=True,check=True).stderr.decode(errors='replace')
    levels=json.loads(stats[stats.rindex('{'):stats.rindex('}')+1])
    report.update(typed=letters,panel_frames=checked,outro_frames=outro,worst_text_iou_frame=worst,
                  integrated_lufs=levels['input_i'],true_peak_dbtp=levels['input_tp'])
    write_json(job/(movie.stem+'-audit.json'),report)
    print(report)
    check(letters==sum(len(r['text']) for r in panel.cues()) and worst[0]>.90,'Inspect glyphs, caret, font and timing at worst frame')
    check(float(levels['input_tp'])<-1 and math.isfinite(float(levels['input_i'])),'Missing audio, or peaks over -1 dBTP')
    want=float(panel.LUFS)
    check(abs(float(levels['input_i'])-want)<=1,f"Loudness {levels['input_i']} LUFS: the plan asks for {want} (re-run audio.py mix)")

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    sub=cli.add_subparsers(dest='command',required=True)
    for cmd,fields in [('plan',[]),('finish',['clean','mix','dest']),('board',['movie']),('audit',['movie'])]:
        p=sub.add_parser(cmd)
        p.add_argument('spec',type=Path)
        for field in fields:
            p.add_argument(field,type=Path)
    args=cli.parse_args()
    job=args.spec.resolve().parent
    check(Path(__file__).resolve().parents[1] not in [job,*job.parents], 'Copy the example into your own project before use')
    spec=json.loads(args.spec.read_text(encoding='utf-8-sig'))
    panel.prepare(spec,job)
    if args.command=='plan':
        plan(spec,job)
    elif args.command=='finish':
        finish(args.clean,args.mix,args.dest)
    elif args.command=='board':
        board(args.movie,job,spec)
    elif args.command=='audit':
        audit(args.movie,job)
