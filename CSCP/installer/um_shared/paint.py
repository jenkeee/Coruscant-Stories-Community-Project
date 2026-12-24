"""Common build-only artwork. Shared by K1 RF and CSCP Setup. Pillow 13."""
import re
from types import SimpleNamespace
from PIL import Image, ImageColor, ImageDraw, ImageFilter, ImageFont
from .metrics import (WIDTH, HEIGHT, HEADER_EDGE, FOOTER_EDGE, ART_SCALE, INK,
                      RED, BLUE as CYAN, FOOTER, BLACK, BRAND, SLANT, WHITE,
                      BORDER, TONES, TITLE, SUBTITLE, FIELD_LABEL, BOLD)

S = ART_SCALE


def edge_panels(sheet):
    """Two parallel cuts. Draw the contact shadows on the paper side."""
    s = ART_SCALE
    w, h = WIDTH*s, HEIGHT*s
    for top, (left, right) in ((True, HEADER_EDGE), (False, FOOTER_EDGE)):
        layer = Image.new('RGBA', (w, h))
        # Supersample just the slanted seam. Even a shallow line must
        # remain smooth at 200% without allocating an oversized panel.
        n = 5
        y0,y1 = (min(left,right)-4)*s, (max(left,right)+4)*s
        band = Image.new('RGBA',(w*n,(y1-y0)*n))
        d = ImageDraw.Draw(band)
        line = [(0,(left*s-y0)*n),(w*n,(right*s-y0)*n)]
        side = 0 if top else band.height
        color = BLACK if top else FOOTER
        d.polygon([(0,side), *line, (w*n,side)],color)
        d.line(line,fill=RED,width=round(1.7*s*n))
        layer.paste(color,(0,0,w,y0) if top else (0,y1,w,h))
        layer.paste(band.resize((w,y1-y0),Image.Resampling.BOX),(0,y0))
        offset = 2 if top else -2
        shadow = layer.getchannel('A').filter(ImageFilter.GaussianBlur(3*s))
        shadow = shadow.point(lambda a: round(a*(.18 if top else .11)))
        sheet.paste((8,10,15),(0,offset*s,w,h+offset*s),shadow)
        sheet.paste(layer,(0,0),layer)


def layers(source, kind, state, w, h, label, size, primary):
    """Transparent bevel-free layers, at 3x, in painter's order."""
    s = ART_SCALE
    pressed, off = state=='down', state=='off'
    focused = state=='focus'
    hot = state in ('hot','focus')
    dark = pressed or (primary and hot)
    accent = '#adb3b9' if off else RED if primary or pressed else CYAN
    ink = '#85878a' if off else '#ffffff' if dark else '#101012' if primary else '#20252a'
    # Render contours on a finer grid, downsample before the release atlas.
    k = 3
    q = k*s
    def points(*pts):
        return [(round(x*q),round(y*q)) for x,y in pts]
    def layer():
        return Image.new('RGBA',(w*q,h*q))
    def reduce(im):
        return im.resize((w*s,h*s),Image.Resampling.LANCZOS)
    shift = 1 if pressed else 0
    cy = h/2 + shift
    top,bottom = 1.0, h-1.0
    corners = ((SLANT+1,top),(w-1,top),(w-1-SLANT,bottom),(1,bottom))
    plate = layer()
    if dark or hot:
        color = '#151517' if pressed else '#252525' if dark else '#eaf7fc'
        ImageDraw.Draw(plate).polygon(points(*corners),fill=color)
    edges = layer()
    d = ImageDraw.Draw(edges)
    weight = 1.65 if primary and not off else 1.2
    lw = round(weight*q)
    if dark:
        d.line(points(*corners,corners[0]), RED, lw, joint='curve')
    else:
        # Keep the two open ends. One contour starts at the lower left;
        # the other starts at the top right. Neither crosses the label.
        tl,tr,br,bl = corners
        d.line(points((tl[0]-.24,top+1.4),bl),accent,lw)
        d.line(points(tr,(br[0]+.48,bottom-2.6)),accent,lw)
        span = w-2-SLANT
        rgb = ImageColor.getrgb(accent)
        for upper, reach in ((True,.42 if primary else .52),
                             (False,.23 if primary else .35)):
            length = round(span*reach*q)
            start = round((w-1 if upper else 1)*q)
            height = round((top if upper else bottom)*q)-lw//2
            for j in range(length):
                xx = start-j if upper else start+j
                alpha = round(255*(1-j/length))
                d.line([(xx,height),(xx,height+lw-1)],(*rgb,alpha))
    # Keyboard cue follows the same shape. A real BUTTON still owns the
    # whole rectangle and keeps its native tab order and hit target.
    if focused:
        ring=((SLANT+4,5),(w-6,5),(w-4-SLANT,h-5),(6,h-5))
        color='#ffffff' if primary else '#135878'
        for a,b in zip(ring,(*ring[1:],ring[0])):
            dx,dy=b[0]-a[0],b[1]-a[1]
            count=max(1,round((dx*dx+dy*dy)**.5/3.5))
            for j in range(count):
                d.line(points(*[(a[0]+dx*t/count,a[1]+dy*t/count)
                                for t in (j,j+.46)]),color,q)
    marks=layer()
    d=ImageDraw.Draw(marks)
    font=ImageFont.truetype(str(source/'Exo2-Italic-Variable.ttf'),round(size*q))
    font.set_variation_by_axes([800 if primary else 730])
    a,b,c,e=d.textbbox((0,0),label,font=font)
    icon_space = 0 if kind in ('recover','plain') else 24
    left = (w-(c-a)/q-icon_space)/2
    xx = round((left+icon_space)*q-a)
    yy = round(cy*q-(b+e)/2)
    d.text((xx,yy),label,font=font,fill=ink)
    glow=Image.new('RGBA',(w*s,h*s))
    if primary and not off and not pressed:
        # Diffuse red only around the label, like the earlier UM buttons.
        mask=reduce(marks).getchannel('A')
        light=mask.filter(ImageFilter.GaussianBlur(3.2*s))
        light=light.point(lambda a:round(a*(.58 if hot else .38)))
        glow=Image.new('RGBA',mask.size,RED)
        glow.putalpha(light)
    if kind=='play':
        triangle = '#9b9fa4' if off else '#ffffff' if dark else RED
        d.polygon(points((left+3,cy-7),(left+1,cy+7),(left+15,cy)),triangle)
    elif kind=='next':
        x=left+2
        d.line(points((x,cy),(x+12,cy)),ink,round(1.55*q))
        d.line(points((x+7,cy-5),(x+12,cy),(x+7,cy+5)),ink,round(1.55*q),joint='curve')
    elif kind=='browse':
        x=left
        d.line(points((x,cy-5.8),(x+5.5,cy-5.8),(x+8,cy-3.5),(x+16,cy-3.5),
                      (x+16,cy+6),(x,cy+6),(x,cy-6.5)),ink,round(1.55*q),joint='curve')
        d.line(points((x,cy-1),(x+16,cy-1)),ink,round(1.2*q))
    elif kind=='restore':
        x=left+8
        d.arc(points((x-6.8,cy-6.8),(x+6.8,cy+6.8)),214,510,ink,round(1.65*q))
        d.line(points((x-6.1,cy-8),(x-6.1,cy-3),(x-1,cy-3)),ink,round(1.6*q))
    return {'plate':reduce(plate),'outline':reduce(edges),'glow':glow,'label':reduce(marks)}


def compose(layers):
    out = Image.new('RGBA',layers['plate'].size)
    for part in layers.values():
        out.alpha_composite(part)
    return out


def _xy(a):
    return tuple(round(n*S) for n in a)


def _brand(source, sheet):
    # Reuse the two supplied UM brand assets at a smaller optical size.
    x,y,w,h = BRAND
    logo = Image.open(source/'umblack.webp').convert('RGBA')
    size = _xy((99,32))
    logo = logo.resize(size,Image.Resampling.LANCZOS)
    place = _xy((x,y+(h-32)/2))
    sheet.paste(logo,place,logo)
    detail = Image.new('RGB',(819,648),FOOTER)
    draw = ImageDraw.Draw(detail)
    for a,b,ww,hh in ((13,24,158,153),(55,202,116,113),(78,346,87,85)):
        draw.rectangle((a,b,a+ww,b+hh),'#e41c22' if a==78 else 'black')
    for item in re.findall(r'M(\d+) (\d+) L(\d+) (\d+)',(source/'UM-Detail.svg').read_text()):
        draw.line(tuple(map(int,item)), 'black', 35)
    sheet.paste(detail.resize(_xy((18,14)),Image.Resampling.LANCZOS),
                (place[0]+101*S,place[1]))


def pens(source, sheet):
    d = ImageDraw.Draw(sheet)
    fonts = {}

    def text(x,y,value,sz=15,weight=600,color=INK,anchor='lm',display=False):
        key=sz,weight,display
        if key not in fonts:
            file='RussoOne-Regular.ttf' if display else 'Exo2-Variable.ttf'
            f=ImageFont.truetype(str(source/file),round(S*sz))
            if not display:
                f.set_variation_by_axes([weight])
            fonts[key]=f
        f=fonts[key]
        a,b,c,e=d.textbbox((0,0),value,font=f)
        xx=x*S - (a if anchor=='lm' else c if anchor=='rm' else (a+c)/2)
        d.text((round(xx),round(y*S-(b+e)/2)),value,font=f,fill=color)

    def rect(x,y,w,h,color,corner=6,edge=None,lw=1):
        d.rounded_rectangle((x*S,y*S,(x+w)*S-1,(y+h)*S-1),corner*S,
                            fill=color,outline=edge,width=round(lw*S))

    def stroke(points,col,weight=1.6):
        w=round(weight*S)
        d.line([_xy(pt) for pt in points],fill=col,width=w,joint='curve')
        for a,b in (points[0],points[-1]):
            r=(w-1)/2
            d.ellipse((a*S-r,b*S-r,a*S+r,b*S+r),fill=col)

    def dot(x,y,r,col,edge=None,lw=1):
        d.ellipse(_xy((x-r,y-r,x+r,y+r)),fill=col,outline=edge,width=round(lw*S))

    def arrow(x,y,col):
        stroke([(x-2,y-4),(x+2,y),(x-2,y+4)],col)

    return SimpleNamespace(text=text, rect=rect, stroke=stroke, dot=dot, arrow=arrow, fonts=fonts)


def base(source, sheet, title, subtitle):
    edge_panels(sheet)
    _brand(source,sheet)
    p = pens(source,sheet)
    x,y,size = TITLE
    p.text(x,y,title,size,700,WHITE,display=True)
    x,y,size = SUBTITLE
    p.text(x,y,subtitle,size,450,'#e5e5e5')
    return p


def folder_label(p,label):
    x,y,size = FIELD_LABEL
    p.text(x,y,label,size,BOLD)


def field(p,box,focus=False):
    p.rect(*box,WHITE,edge='#303e57' if focus else BORDER,lw=1.6 if focus else 1)


def status(p,box,tone,details=False):
    x,y,w,h = box
    cy=y+h/2
    bg, color=TONES[tone]
    p.rect(x,y,w,h,bg,7)
    p.dot(x+27,cy,9.5,color)
    if tone=='check':
        p.stroke([(x+22.5,cy),(x+26,cy+3.5),(x+32,cy-3)],WHITE,1.9)
    else:
        p.text(x+27,cy,'i' if tone=='info' else '!',14,750,WHITE,'mm')
    if details:
        p.text(x+w-34,cy,'Details',13.5,600,'#435060','rm')
        p.arrow(x+w-20,cy,'#435060')


def browse(source,state):
    from .metrics import BROWSE
    return layers(source,'browse',state,*BROWSE[2:],'Browse',16,False)
