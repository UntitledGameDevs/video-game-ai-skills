"""60 Hz prompt overlay. Configure one production per process with prepare()."""
from __future__ import annotations
import os, math, re
from functools import lru_cache
from bisect import bisect_right
import unicodedata
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps

layers={}
FONTS={}
ROWS=[]
A=3
AA=Image.Resampling.LANCZOS
WHITE='#ffffff'
GOLD='#FFDB32'
MINT='#80FF92'
BLACK='#071023'
# Layout in whole master pixels. The input, caret and controls share a single origin.
# Everything that must be read sits inside the phone's safe box: YouTube, TikTok and Reels draw the title, channel and
# description from about y 1500 down and their buttons from x 930 across (SAFE).
SAFE=(60,210,930,1460)
LEFT,TOP=60,1186
PW,PH=860,274
INTRO_END=115          # the title fades out by this frame
CARD_X,CARD_Y=60,TOP-99 # the end card's top-left: its text row sits where the audit reads the prompt row
X0=36
SEND=(PW-77,PH-68)
SINGLE=89
ROW=(64,128)
S=28
CLAIM=re.compile(r"\b\d+([.,]\d+)?\s*-?\s*(s|secs?|seconds?|mins?|minutes?|h|hrs?|hours?|days?)\b|\blive\b|\breal[- ]?time\b|\bin one take\b",re.I)
def clamp(x):return min(1.,max(0.,x))
def smooth(x):
    q=clamp(x)
    return q*q*(3-2*q)
def xy(*p):return tuple(round(q*A) for q in p)
def art(w,h):return Image.new('RGBA',(w*A,h*A))

def select_face(paths):
    for path in paths:
        if path:
            try:
                ImageFont.truetype(str(path),48)
                return str(path)
            except OSError:
                continue
    raise ValueError("Set SHORT_FONT to a sans-serif bold TTF or OTF with the required glyphs.")

@lru_cache(maxsize=60)
def face(size,name='seguibl.ttf'):
    return ImageFont.truetype(FONTS.get(name,FONTS['seguisb.ttf']),round(size*A))

def fit(text,sz,width,minimum=35,name='seguibl.ttf',split=False):
    for size in range(sz,minimum-1,-1):
        f=face(size,name)
        w=sum(f.getlength(ch) for ch in text) if split else f.getlength(text)
        if w <= width*A:
            return size
    raise ValueError(f"Shorten for phone readability: {text}")

def finish(pic,name):
    layers[name]=pic.resize((pic.width//A,pic.height//A),AA)
def pen(draw,pts,c,w):
    draw.line([xy(*p) for p in pts],fill=c,width=round(w*A),joint='curve')
def disc(draw,x,y,r,c,stroke=None,w=1):
    draw.ellipse(xy(x-r,y-r,x+r,y+r),fill=c,outline=stroke,width=round(w*A))
def rect(draw,x,y,w,h,r,c,stroke=None,line=1):
    draw.rounded_rectangle(xy(x,y,x+w,y+h),radius=round(r*A),fill=c,outline=stroke,width=round(line*A))
def polygon(draw,pts,c):
    draw.polygon([xy(*p) for p in pts],fill=c)
def label(draw,x,y,size,text,c=WHITE,name='seguisb.ttf',anchor='lm'):
    draw.text(xy(x,y),text,font=face(size,name),fill=c,anchor=anchor)
def gleam(d,x,y,r,c):
    points=[(x,y-r),(x+r*.2,y-r*.2),(x+r*.78,y),(x+r*.2,y+r*.2),
            (x,y+r),(x-r*.2,y+r*.2),(x-r*.78,y),(x-r*.2,y-r*.2)]
    polygon(d,points,c)
def display(pic,x,baseline,sz,runs,stroke=7,shadow=5,tracking=0):
    # All spans share the exact same baseline. Fill only after inking all boundaries.
    d=ImageDraw.Draw(pic)
    f=face(sz)
    glyphs=[(letter,c,f.getlength(letter)+tracking*A) for text,c in runs for letter in text]
    width=sum(g[2] for g in glyphs)-tracking*A
    origin=round(x*A-width/2)
    assert origin>(stroke+2)*A and origin+width<pic.width-(stroke+3)*A,(runs,width/A)
    for dy,sw,c in [(shadow,stroke+1,BLACK),(0,stroke,BLACK),(0,0,None)]:
        pos=origin
        for ch,color,advance in glyphs:
            if ch!=' ':
                d.text((round(pos),round((baseline+dy)*A)),ch,font=f,fill=c or color,
                       stroke_width=round(sw*A),stroke_fill=BLACK,anchor='ls')
            pos+=advance
    return width/A


def build_intro(spec,base):
    title=art(1080,200)
    pre,key=spec['title']
    n=fit(pre+' '+key,82,965,52,split=True)
    display(title,540,82,n,[(pre+' ',WHITE),(key,GOLD)],7)
    sub=spec['subtitle']
    display(title,540,154,fit(sub,58,935,42,split=True),[(sub,MINT)],6)
    finish(title,'intro')
    if spec.get('preview'):
        with Image.open(base/spec['preview']) as src:
            if 'A' not in src.getbands() or src.getchannel('A').getextrema()[0]!=0:
                raise ValueError('Preview needs a transparent background')
            hero=ImageOps.contain(src.convert('RGBA'),(378,424),AA)
        layer=Image.new('RGBA',(426,480))
        shadow=Image.new('RGBA',hero.size,(6,13,34,0))
        shadow.putalpha(hero.getchannel('A').filter(ImageFilter.GaussianBlur(7)).point(lambda v:v*.69))
        x,y=(426-hero.width)//2,(480-hero.height)//2
        layer.alpha_composite(shadow,(x+3,y+10))
        layer.alpha_composite(hero,(x,y))
        layers['preview']=layer

def build_panel():
    pic=art(PW,PH);d=ImageDraw.Draw(pic)
    rect(d,0,0,PW-1,PH-1,49,'#18191C','#4A4C54',1.8)
    # One toolbar across every prompt. Left and right clusters are vertically aligned.
    cy=SEND[1]
    disc(d,66,cy,32,'#26282C','#44474D',1.4)
    for pts in [[(52,cy),(80,cy)],[(66,cy-14),(66,cy+14)]]:
        pen(d,pts,'#F3F6FF',4)
        for u,v in pts:disc(d,u,v,2,'#F3F6FF')

    gleam(d,151,cy,24,MINT)
    label(d,190,cy-3,35,'Prompt',WHITE)
    label(d,673,cy-3,33,'Build','#E1E3E9','seguisb.ttf','rm')
    pen(d,[(695,cy-5),(706,cy+6),(717,cy-5)],'#CED1DB',3.7)
    rounded=pic.resize((PW,PH),AA)
    panel=Image.new('RGBA',(PW+2*S,PH+2*S))
    shade=Image.new('L',panel.size)
    shade.paste(rounded.getchannel('A'),(S,S+8))
    panel.putalpha(shade.filter(ImageFilter.GaussianBlur(11)).point(lambda v:v*.47))
    panel.alpha_composite(rounded,(S,S))
    layers['panel']=panel
    for state in range(10):
        icon=art(124,124);d=ImageDraw.Draw(icon)
        r=[43,41,37,34,35,39,43,45,44,43][state]
        tint=[WHITE,'#E3E7EE','#C8D5E4','#AFC3DD','#B5D7EA','#D6F6FB',
              '#EBFBFF',WHITE,WHITE,WHITE][state]
        if state>=4:
            opacity=[0,0,0,0,180,145,114,78,52,23][state]
            disc(d,62,62,38+(state-3)*3.7,None,(202,234,255,opacity),2.8)
        disc(d,62,62,r,tint)
        # The arrow compresses into a short tick upon submission.
        if state<5:
            pts=[(42,61),(62,41),(82,61)]
            line=[(62,43),(62,83)]
            sl=-min(state,3)*.85
        else:
            pts=[(42,62),(56,76),(82,48)];line=[];sl=0
        for path in (pts,line):
            if not path:continue
            fit=[(62+(u-62)*r/43,62+(v-62)*r/43+sl) for u,v in path]
            pen(d,fit,'#121419',7.5*r/43)
            for u,v in fit:disc(d,u,v,3.75*r/43,'#121419')
        finish(icon,'send%02d'%state)


def build_outro(spec):
    top=art(1080,412)
    d=ImageDraw.Draw(top)
    first,big,tail=spec['headline']
    for txt,y,sz,col,stroke in [(first,98,76,WHITE,7),(big,228,111,GOLD,10),(tail,332,90,WHITE,8)]:
        n=fit(txt,sz,910,55,split=True)
        display(top,518,y,n,[(txt,col)],stroke)
    # Tapered marker line beneath the final phrase.
    for dy,c in [(5,BLACK),(0,MINT)]:
        polygon(d,[(338,361+dy),(404,347+dy),(535,343+dy),(655,347+dy),
                   (706,355+dy),(571,353+dy),(435,359+dy),(349,368+dy)],c)
    finish(top,'headline')
    # Dark indigo panel with a raised rim and a single violet Discord brand accent.
    w,h=810,208
    card=art(w+40,h+40);d=ImageDraw.Draw(card)
    rect(d,20,27,w,h,45,'#081028')
    rect(d,20,20,w,h,45,'#101637','#A6B6FF',2.5)
    rect(d,23,23,w-6,h-6,42,None,'#313F77',2.9)

    callout,dest=spec['card']
    discord='discord' in (callout+' '+dest).lower()
    rect(d,49,49,145,145,34,'#5865F2' if discord else '#2B3566')
    if discord:
        mark=[
           (85,87),(96,83),(101,82),(105,90),(122,88),(139,90),(143,82),
           (151,84),(162,88),(168,98),(175,115),(178,132),(178,142),
           (164,152),(149,158),(142,146),(154,140),(152,137),(143,141),
           (131,144),(115,144),(101,142),(91,138),(89,141),(101,147),
           (95,158),(79,152),(65,142),(65,131),(68,115),(75,98)]
        polygon(d,mark,WHITE)
        for x in (103,141):
            d.ellipse(xy(x-8.1,111,x+8.1,131),fill='#5865F2')
    else:
        gleam(d,121,120,53,WHITE)
    size=fit(callout,50,574)
    label(d,220,87,size,callout,WHITE,'seguibl.ttf')
    size=fit(dest,44,574,32,'seguisb.ttf')
    label(d,220,153,size,dest,MINT)
    finish(card,'discord')
    sparkle=art(90,100)
    gleam(ImageDraw.Draw(sparkle),45,50,44,BLACK)
    gleam(ImageDraw.Draw(sparkle),45,49,33,GOLD)
    gleam(ImageDraw.Draw(sparkle),45,49,13,WHITE)
    finish(sparkle,'spark')

def stroke_times(src,a,b,word):
    # Allocate one frame to every single character, then spread the remaining
    # ticks using word-level tempo, finger runs and natural breath points.
    import random
    hold=src.get('hold',18)
    end=b-hold
    left=end-a-(len(word)-1)
    if left<0:raise ValueError(f'Shorten prompt {src["prompt"]} or lengthen its type window')
    rng=random.Random(62017+src['prompt']*43)
    weights=[]
    tempo=1.10
    within=0
    for i,(ch,nxt) in enumerate(zip(word,word[1:])):
        if ch==' ':
            within=0
            tempo=rng.uniform(.68,1.24)
            w=1.72+rng.uniform(-.21,.38)
        elif ch in '.,?!':
            w=(3.4 if ch=='.' else 2.55)+rng.uniform(-.15,.26)
        else:
            within+=1
            w=tempo*rng.uniform(.70,1.31)*(.74 if within in (2,3) else 1.)
            if nxt==ch:w*=.43
            elif nxt==' ':w*=.84
            elif nxt.isupper():w+=.20
            if i==0:w*=1.32
        weights.append(w)
    frames=[a];amount=0.
    for index,w in enumerate(weights,1):
        amount+=w
        frames.append(a+index+round(amount*left/sum(weights)))
    # At 60 Hz fractional gaps can round to the same number for a whole
    # word. Shift a single internal boundary to preserve a small run-and-rest.
    for i in range(2,len(frames)-1):
        dt=frames[i]-frames[i-1]
        if dt<2 or frames[i+1]-frames[i]!=dt or frames[i-1]-frames[i-2]!=dt:continue
        if word[i-1] in ' .,!?':continue
        frames[i]-=1
    assert frames[-1]==end and all(y>x for x,y in zip(frames,frames[1:]))
    return frames


def wrap(text):
    # Commit to one split before typing. Previously entered letters never move.
    width=PW-X0*2-14
    for size in range(51,39,-1):
        f=face(size,'seguisb.ttf')
        def widthof(s):
            return f.getlength(s)/A
        if widthof(text)<=width:
            return f,-1
        options=[i for i,c in enumerate(text) if c==' ' and max(widthof(text[:i]),widthof(text[i+1:]))<=width]
        if options:
            return f,min(options,key=lambda i:abs(widthof(text[:i])-widthof(text[i+1:])))
    raise ValueError(f'Too long for two lines. Rewrite: {text}')

def prepare(spec,base):
    global OUTRO, TOTAL, LUFS
    layers.clear()
    ROWS.clear()
    plate.cache_clear()
    sparkle.cache_clear()
    face.cache_clear()
    bold=select_face([os.getenv('SHORT_FONT'),'seguisb.ttf','DejaVuSans-Bold.ttf','Arial Bold.ttf',
                      '/System/Library/Fonts/Supplemental/Arial Bold.ttf',
                      '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'])
    FONTS['seguisb.ttf']=bold
    FONTS['seguibl.ttf']=select_face([os.getenv('SHORT_DISPLAY_FONT'),os.getenv('SHORT_FONT'),'seguibl.ttf',bold])
    TOTAL,OUTRO=spec['frames'],spec['outro']
    LUFS=spec.get('lufs',-14)
    if type(LUFS) not in (int,float) or not -40<=LUFS<=-9:
        raise ValueError('Set "lufs" between -40 and -9 (YouTube plays -14; quieter channels choose lower)')
    if type(TOTAL)!=int or type(OUTRO)!=int or not 0<OUTRO<=TOTAL or TOTAL%30:
        raise ValueError('Use integer frame counts and finish on a half-second boundary')
    # Never state a live build, a build time or a capture that did not happen, unless the plan says where it is proven.
    shown=[spec.get('subtitle','')]+list(spec.get('title') or [])
    if OUTRO<TOTAL:
        shown+=list(spec.get('headline') or [])+list(spec.get('card') or [])
    claim=[s for s in shown if isinstance(s,str) and CLAIM.search(s)]
    if claim and not str(spec.get('claim_source','')).strip():
        raise ValueError(f'On-screen claim {claim[0]!r} names a time or a live build: remove it, or give "claim_source" (where it is proven)')
    if not spec['prompts'] or not spec['concept'].strip():
        raise ValueError('Supply a concept and prompts')
    if spec.get('title'):
        build_intro(spec,base)
    build_panel()
    if OUTRO<TOTAL:
        for key,n in (('headline',3),('card',2)):
            if not (isinstance(spec.get(key),list) and len(spec[key])==n and all(isinstance(s,str) and s.strip() for s in spec[key])):
                raise ValueError(f'The end card needs "{key}": {n} short lines (or set "outro" equal to "frames" to leave it out)')
        build_outro(spec)
    prev=0
    for n,item in enumerate(spec['prompts'],1):
        a,b=item['start'],item['action']
        word=item['text']
        hold=item.get('hold',25 if n==len(spec['prompts']) else 21 if n in (2,3) else 18)
        if any(type(x)!=int for x in (a,b,hold)) or not prev<=a<b<=OUTRO or hold<10:
            raise ValueError(f'Prompt {n} has overlapping, invalid or out-of-range times')
        if len(word)<2 or word!=' '.join(word.split()) or not word.isprintable() or not item['result'].strip():
            raise ValueError(f'Write prompt {n} on one line, with its visible result')
        odd=[ch for ch in word if ord(ch)>0xFFFF or unicodedata.category(ch) in ('So','Sk','Mn','Me','Cs','Co','Cn')]
        if odd:
            raise ValueError(f'Prompt {n} has characters the panel font cannot type ({"".join(odd)}): use plain letters')
        prev=b
        stamps=stroke_times(dict(prompt=n,hold=hold),a,b,word)
        f,br=wrap(word)
        marks=[]
        for j,(ch,t) in enumerate(zip(word,stamps)):
            row=int(br!=-1 and j>=br)
            baseline=SINGLE if br==-1 else ROW[row]
            prefix=word[br+1:j+1] if row else word[:j+1]
            end=X0+round(f.getlength(prefix)/A)
            if end>PW-X0-6:
                raise ValueError(f'Caret would clip on prompt {n}, character {j+1}')
            marks.append(dict(frame=t,character=ch,line=row+1,caret_x=LEFT+end+4,caret_y=TOP+baseline-42))
        ROWS.append(dict(prompt=n,start=a,end_exclusive=b,text=word,keystrokes=stamps,press=b-9,submit=b-4,
                         typing=marks,split=br,size=round(f.size/A),result=item['result']))
    for t,label in spec.get('beats',[]):
        if type(t)!=int or not 0<=t<TOTAL or not label.strip():
            raise ValueError('Invalid beat')
    return ROWS

def asset(name):
    return layers[name]

def cues():
    return ROWS

@lru_cache(maxsize=12)
def plate(n,k):
    r=ROWS[n-1]
    br=r['split']
    text=r['text'][:k+1]
    lines=[(text,SINGLE)] if br<0 else [(text[:br],ROW[0]),(text[br+1:],ROW[1])]
    sheet=Image.new('L',(PW*A,151*A))
    d=ImageDraw.Draw(sheet)
    for line,y in lines:
        d.text(xy(X0,y),line,font=face(r['size'],'seguisb.ttf'),fill=255,anchor='ls')
    mask=sheet.resize((PW,151),AA)
    base=asset('panel').copy()
    base.paste((249,250,252,255),(S,S,S+PW,S+151),mask)
    return base

def active(t):
    for row in cues():
        if row['start']<=t<row['end_exclusive']:
            return row,bisect_right(row['keystrokes'],t)-1
    return None,-1

def paste(im,pic,x,y,a=1.):
    if a<=0:return
    m=pic.getchannel('A')
    if a<1:m=m.point(lambda v:v*a)
    im.paste(pic,(round(x),round(y)),m)

@lru_cache(maxsize=16)
def sparkle(d):
    return asset('spark').resize((d,round(d*10/9)),AA)
def card_y(s):
    return round(CARD_Y+24*(1-smooth(s/13)))

def apply(im,t):
    """In-place compositing. Returns the same RGB plate, also when there are no cues."""
    if t<INTRO_END and 'intro' in layers:
        fade=1-smooth((t-98)/17)
        paste(im,asset('intro'),0,348,fade)
        if 'preview' in layers:paste(im,asset('preview'),327,477+5*math.sin(.062*t),fade)
    if t<OUTRO:
        row,k=active(t)
        if row is not None:
            mark=row['typing'][k]
            paste(im,plate(row['prompt'],k),LEFT-S,TOP-S)
            phase=(t-row['start'])%34
            caret=phase<23 or t-mark['frame']<=1
            if t<row['press'] and caret:
                x,y=mark['caret_x'],mark['caret_y']
                ImageDraw.Draw(im).rounded_rectangle((x,y,x+3,y+51),radius=1.6,fill='#D1E1FE')
            # Nine visible press frames. The first tick coincides with the send sample.
            state=0 if t<row['press'] else (1,2,3,4,4,5,6,7,9)[t-row['press']]
            paste(im,asset('send%02d'%state),LEFT+SEND[0]-62,TOP+SEND[1]-62)
    end_start=OUTRO
    if end_start<=t<TOTAL:
        s=t-end_start
        # The first frame remains readable. A subtle, single settling movement
        # separates the text above and below the final pose.
        y=SAFE[1]-10-17*(1-smooth(s/11))
        paste(im,asset('headline'),0,y)
        paste(im,asset('discord'),CARD_X,card_y(s))
        for i,(x,cy,r) in enumerate([(144,183,45),(891,201,42),(270,427,32),(762,391,37)]):
            # Small rhythmic gleams, restrained so the central pose stays legible.
            sz=round(r*(.84+.16*math.sin(s*.09+i*1.79)))
            glint=sparkle(sz)
            paste(im,glint,x-sz/2,cy+y-119-glint.height/2)
    return im
