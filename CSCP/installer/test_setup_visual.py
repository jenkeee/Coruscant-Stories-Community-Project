"""Presentation regressions on synthetic inputs. Never open Steam or a live game."""
import struct
import unittest
from unittest.mock import patch
from pathlib import Path

from test_cs_release import setup
from um_ui import ASSETS, QApplication, Details, Panel


class PresentationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        self.panel = Panel("test")
        with patch.object(setup, "locate", return_value=""):
            self.wizard = setup.Wizard(self.panel)
        self.wizard.timer.stop()
        self.addCleanup(self.panel.close)

    def test_icon_sizes_and_decoding(self):
        b = (ASSETS/"setup.ico").read_bytes()
        self.assertEqual(struct.unpack_from("<HHH", b), (0,1,10))
        for i, size in enumerate((16,20,24,32,40,48,64,96,128,256)):
            w,h,_,_,_,_,length,offset = struct.unpack_from("<BBBBHHII",b,6+16*i)
            self.assertEqual((w or 256,h or 256),(size,size))
            self.assertLessEqual(offset+length,len(b))
            self.assertEqual(b[offset:offset+8],b"\x89PNG\r\n\x1a\n")
            self.assertFalse(self.panel.windowIcon().pixmap(size,size).isNull())

    def test_folder_and_modes(self):
        w = self.wizard
        self.assertIn("folder",w.status.heading.text())
        w.path.setText(r"E:\Games\KOTOR")
        self.assertIn("difficulty",w.status.heading.text())
        w.difficulty("Easy")
        self.assertTrue(w.options[0][0].isChecked())
        self.assertIn("Easy",w.mode_note.text())
        w.options[1][0].click()
        self.assertIn("Easy",w.status.heading.text())
        with patch.object(w,"scan") as scan:
            w.controls[0].click()
            scan.assert_called_once_with("install","Easy")
        w.controls[1].click()
        self.assertEqual(w.path.text(),r"E:\Games\KOTOR")

    def test_report_and_reset(self):
        d = Details(self.panel)
        report = 'C:\\Users\\\u041c\u0438\u0445\u0430\u0438\u043b\\AppData\\' + ("long path\\"*18) + "diagnostic.json"
        d.present("Missing file\n\nLocal error report\n"+report, "E:\\KOTOR")
        self.assertTrue(d.report.text().endswith(".json"))
        self.assertEqual(d.report.toolTip(),report)
        with patch.object(QApplication,"clipboard") as cb:
            d.copy.click()
            cb.return_value.setText.assert_called_once_with(report)
        d.present("Cancelled")
        self.assertTrue(d.copy.isHidden())
        self.assertEqual(d.copy.path,"")
        self.assertEqual(d.notes.toPlainText(),"Cancelled")

    def test_recover_still_requires_a_click(self):
        w = self.wizard
        w.layout("result")
        w.root = Path("example")
        with patch.object(w,"run") as run:
            w.complete("pending")
            run.assert_not_called()
            self.assertEqual(w.controls[0].text(),"Recover")
            w.controls[0].click()
            self.assertEqual(run.call_args.args[1],"recover")

    def test_error_return(self):
        w = self.wizard
        w.layout("result")
        w.root = Path("test")
        w.events.put(("error","Missing file"))
        w.poll()
        self.assertEqual(w.status.tone,"error")
        self.assertNotIn("below",w.status.detail.text())
        self.assertIn("Missing file",w.notes.toPlainText())
        w.controls[0].click()
        self.assertEqual(w.page,"home")
        self.assertTrue(w.details.isHidden())


if __name__ == "__main__":
    unittest.main()
