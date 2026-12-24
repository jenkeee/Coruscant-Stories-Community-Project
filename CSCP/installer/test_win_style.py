"""Portable contract checks for the shared RF/CSCP native presentation."""
from pathlib import Path
import tempfile
import unittest

import freeze
import win_capture
import win_style as style
from um_shared import metrics as common


class WinStyleTests(unittest.TestCase):
    def test_shared_coordinates(self):
        self.assertEqual((style.WIDTH,style.HEIGHT,style.INNER),(616,514,552))
        for name,expected in {
            'input':common.FIELD, 'path':common.PATH_BOX, 'browse':common.BROWSE,
            'brand':common.BRAND, 'platform':common.BADGE, 'status':common.STATUS,
            'normal':(32,172,268,114), 'easy':(316,172,268,114),
            'tips':(32,217,552,124), 'bar':(32,346,552,4)
        }.items():
            self.assertEqual(style.RECT[name],expected,name)
        for name,(x,y,w,h) in style.RECT.items():
            self.assertTrue(0<=x<x+w<=style.WIDTH and 0<=y<y+h<=style.HEIGHT,name)
        self.assertEqual(sum(style.HOME_TITLE[::2])+style.GAP,style.BADGE[0])
        self.assertEqual(style.HOME_TITLE[1]+style.HOME_TITLE[3]/2,143)

    def test_action_order_and_primary(self):
        self.assertEqual(list(style.actions(('Install','Back'))),
                         [('Install',common.PRIMARY,True),('Back',common.SECONDARY,False)])
        for captions, expected in [
            (('Check','Remove mod…','Exit'),[(440,144,True),(280,148,False),(188,80,False)]),
            (('Install','Back'), [(410,174,True),(269,129,False)]),
            (('Back','Close'), [(456,128,False),(316,128,False)]),
            (('Cancel',),[(456,128,False)]), (('Finish',),[(410,174,True)]), ((), [])]:
            self.assertEqual(list(style.actions(captions)),
                             [(text,(x,446,w,46),primary)
                              for text,(x,w,primary) in zip(captions,expected)])

    def test_font_colors_states(self):
        self.assertEqual((style.INK,style.MUTED,style.BLUE,style.RED),
                         (common.INK,common.MUTED,common.BLUE,common.RED))
        self.assertEqual(style.STATES,('idle','hot','down','off','focus'))
        self.assertEqual(set(style.TONES),{'info','check','warning','error'})
        self.assertEqual(style.ART_SCALE,3)

    def test_capture_regions(self):
        expected = dict(style.required_tiles())
        for scene in ('home','normal','easy','error','finish'):
            for key,box in win_capture.fixed_tiles(scene):
                self.assertEqual(box[2:],expected[key],key)
                for scale in (1,1.25,1.5,2):
                    x,y,w,h = (round(scale*v) for v in box)
                    self.assertTrue(0<=x<x+w<=round(style.WIDTH*scale))
                    self.assertTrue(0<=y<y+h<=round(style.HEIGHT*scale))

    def test_generated_atlas(self):
        # The production build generates a fresh panel. Exercise a supplied preview,
        # or run the generator in a private temporary directory on a clean checkout.
        with tempfile.TemporaryDirectory() as tmp:
            src = style.ASSETS
            if not (src/'panel.bmp').exists() and not (src/'panel.json').exists():
                from make_setup_panel import generate
                src = Path(tmp)
                generate(style.ASSETS,src)
            tiles = style.validate_artwork(src)
            for name,size in style.required_tiles():
                self.assertEqual(tiles[name][2:],size,name)
            self.assertNotEqual(tiles['field'],tiles['field-focus'])

    def test_scale_and_layout(self):
        for dpi in (96,120,144,192):
            self.assertEqual(style.fit_scale(dpi,1920,1080),dpi/96)
        self.assertEqual(style.fit_scale(144,616,1080),1)
        self.assertEqual(style.fit_scale(144,1920,514),1)

    def test_report(self):
        message = '\u041e\u0448\u0438\u0431\u043a\u0430' * 500
        end = '\n\nLocal error report\n'
        path = 'C:\\\u041c\u043e\u0438 \u0444\u0430\u0439\u043b\u044b\\report.json'
        self.assertEqual(style.split_report(message+end+path, 'D:\\KOTOR'),
                         (message+'\n\nD:\\KOTOR',path))
        for text in (message,message+end,message+end+path+'\nUnexpected'):
            self.assertEqual(style.split_report(text),(text,''))

    def test_native_build_inventory(self):
        self.assertTrue({'win_view','win_style','um_shared','um_shared.metrics'}<=freeze.MODULES)
        self.assertFalse({'um_ui','make_setup_panel','PIL'} & freeze.MODULES)
        self.assertEqual(freeze.ASSETS,{'setup.ico','UM-Detail.svg','umblack.webp','Exo2-Variable.ttf',
                         'RussoOne-Regular.ttf','Exo2-Italic-Variable.ttf','Exo2-OFL.txt',
                         'RussoOne-OFL.txt','panel.bmp','panel.json'})
        for name in freeze.ASSETS-{'panel.bmp','panel.json'}:
            self.assertTrue((style.ASSETS/name).is_file(),name)


if __name__ == '__main__':
    unittest.main()


class FractionalScaleTests(unittest.TestCase):
    def test_single_surface_for_125_percent(self):
        required = dict(style.required_tiles())
        for tile in ('panel', 'home-panel'):
            self.assertEqual(required[tile], (616, 514))
        self.assertEqual(round(514 * 1.25), 642)
