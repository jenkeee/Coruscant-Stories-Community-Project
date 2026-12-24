"""Generate the Setup GDI atlas at build time using the same painter as K1 RF."""
import argparse
import json
from pathlib import Path
from PIL import Image, __version__
from um_shared import paint
from um_shared.metrics import (WIDTH, HEIGHT, ART_SCALE as S, BROWSE, BRAND, FIELD,
                               TONES, STATES, INK, MUTED, BLUE, BORDER, RED, WHITE)
import win_style as view


def asset_bank(source):
    if __version__!='13.0.0':
        raise RuntimeError('The paired UM builds use Pillow 13.0.0')
    surface = Image.new('RGB',(WIDTH*S,HEIGHT*S),WHITE)
    paint.base(source,surface,'CORUSCANT STORIES','Knights of the Old Republic   /   Installer')
    # Match RF's single full-client StretchBlt, including fractional heights.
    yield 'panel', surface.copy()
    home = surface.copy()
    paint.field(paint.pens(source, home), FIELD)
    yield 'home-panel', home
    def region(rect):
        x,y,w,h = rect
        return surface.crop((x*S,y*S,(x+w)*S,(y+h)*S))
    def tile(w,h):
        im=Image.new('RGB',(w*S,h*S),WHITE)
        return im,paint.pens(source,im)
    hx,hy,hw,hh=view.HOME_TITLE
    paint.folder_label(paint.pens(source,surface),view.FOLDER_TITLE)
    yield 'folder-label',region((hx,hy,hw,hh))
    for name in ('header','footer','brand'):
        yield name,region(view.RECT[name])
    for key in ('field','field-focus'):
        im,p=tile(*FIELD[2:])
        paint.field(p,(0,0,*FIELD[2:]),key=='field-focus')
        yield key,im
    im,p=tile(*view.RECT['platform'][2:])
    p.text(view.BADGE[2],11,'Steam EN   ·   Windows',13,550,MUTED,'rm')
    yield 'platform',im
    im,p=tile(*view.RECT['tips'][2:])
    p.text(0,14,'Before you install',16,650)
    for i,tip in enumerate(view.TIPS):
        p.text(28,45+30*i,tip,15,400,MUTED)
    p.rect(1,38,16,14,WHITE,2,MUTED,1.5)
    p.stroke([(1,42),(16,42)],MUTED)
    p.stroke([(2,68),(12,68),(16,72),(16,82),(2,82),(2,68)],MUTED)
    p.stroke([(5,68),(5,73),(11,73),(11,68)],MUTED)
    p.stroke([(5,82),(5,77),(13,77),(13,82)],MUTED)
    p.stroke([(4,105),(7.5,108.5),(14,101.5)],MUTED)
    yield 'tips',im
    for name in TONES:
        w,h=view.STATUS[2:]
        im,p=tile(w,h)
        paint.status(p,(0,0,w,h),name)
        yield 'status-'+name,im
    for name,description in view.MODES:
        for state in ('idle','hot','checked'):
            active,hot=state=='checked',state=='hot'
            im,p=tile(268,114)
            bg='#fff7f7' if active else '#f7fbfd' if hot else WHITE
            p.rect(1,1,266,112,bg,7,RED if active else BLUE if hot else BORDER,1.5 if active else 1)
            p.dot(27,27,8.5,bg,RED if active else '#738397',1.5)
            if active:
                p.dot(27,27,5,RED)
            p.text(46,26,name,18,650)
            lines = (('Experience the battle as the','designer intended.') if name=='Normal'
                     else ('Face a slightly easier battle on','Coruscant.'))
            if ' '.join(lines)!=description:
                raise ValueError('Update the mode line breaks')
            for n,line in enumerate(lines):
                p.text(18,62+19*n,line,15,400,MUTED)
            yield name+'-'+state,im
    configs=[view.HOME_ACTIONS,('Back','Close'),('Cancel',),('Back',),('Select Folder','Cancel')]
    configs += [(name,'Back') for name in ('Install','Remove','Continue','Recover','Update','Close','Finish')]
    layouts=[('Browse',BROWSE,False)]
    for config in configs:
        layouts.extend(view.actions(config))
    seen=set()
    for caption,rect,primary in layouts:
        x,y,w,h=rect
        if (caption,w) in seen:
            continue
        seen.add((caption,w))
        for state in STATES:
            if caption=='Browse':
                art=paint.browse(source,state)
            else:
                icon='next' if primary else 'plain'
                size=18 if primary else 16
                art=paint.layers(source,icon,state,w,h,caption,size,primary)
            layer=paint.compose(art)
            im=region(rect)
            im.paste(layer,(0,0),layer)
            yield f'{caption}-{w}-{state}',im


def generate(source,dest):
    tiles={}
    images=[]
    x=y=row=0
    for name,im in asset_bank(source):
        w,h=im.width//S,im.height//S
        if x+w>WIDTH:
            x,y,row=0,y+row,0
        if name in tiles:
            raise ValueError('Duplicate sprite '+name)
        tiles[name]=[x,y,w,h]
        images.append((im,x*S,y*S))
        x+=w
        row=max(row,h)
    atlas=Image.new('RGB',(WIDTH*S,(y+row)*S),WHITE)
    for im,left,top in images:
        atlas.paste(im,(left,top))
    dest.mkdir(parents=True,exist_ok=True)
    atlas.save(dest/'panel.bmp')
    (dest/'panel.json').write_text(json.dumps(tiles,sort_keys=True,ensure_ascii=True)+'\n',
                                  encoding='ascii',newline='\n')
    view.validate_artwork(dest)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preview',action='store_true',required=True)
    parser.parse_args()
    generate(view.ASSETS,view.ASSETS)
