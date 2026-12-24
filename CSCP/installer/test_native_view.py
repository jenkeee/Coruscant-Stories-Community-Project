"""Exercise the native controls without running game or installer actions."""
import unittest
from unittest.mock import Mock

from win_view import Panel, View, user


class NativeTests(unittest.TestCase):
    def setUp(self):
        self.panel = Panel('test')
        self.addCleanup(self.panel.close)
        self.view = View(self.panel, '\u0422\u0435\u0441\u0442 \u0438\u0433\u0440\u044b')
        self.view.scan = Mock()
        self.view.home = Mock()
        self.view.difficulty(None)

    def test_native_selection(self):
        self.assertEqual(self.view.path.text(), '\u0422\u0435\u0441\u0442 \u0438\u0433\u0440\u044b')
        self.view.install_selected()
        self.view.scan.assert_called_once_with('install', 'Normal')
        user.SendMessageW(self.view.radios[1].h, 245, 0, 0)
        user.SendMessageW(self.view.controls[0].h, 245, 0, 0)
        self.view.scan.assert_called_with('install', 'Easy')
        user.SendMessageW(self.view.controls[1].h, 245, 0, 0)
        self.view.home.assert_called_once()

    def test_long_report_and_reset(self):
        self.view.layout('result')
        report = '\u041e\u0448\u0438\u0431\u043a\u0430 ' * 500 + 'report.json'
        self.view.operation_error(report, '\u0422\u0435\u0441\u0442')
        self.assertIn('report.json', self.view.notes.text())
        self.view.layout('home')
        self.assertEqual(self.view.notes.text(), '')

    def test_reference_status_and_focus_order(self):
        self.assertEqual(self.view.status.heading, 'Normal selected')
        user.SendMessageW(self.view.radios[1].h, 245, 0, 0)
        self.assertEqual(self.view.status.heading, 'Easy selected')
        self.view.layout('home')
        self.view.path.setText('')
        self.view.home_tips()
        self.assertEqual(self.view.status.heading, 'Select your game folder')
        self.view.path.setText('D:\\\u0418\u0433\u0440\u044b\\KotOR')
        self.assertEqual(self.view.status.heading, 'Choose a difficulty next')
        self.assertFalse(self.view.notes.visible)
        self.assertTrue(self.view.platform.visible)
        self.assertLessEqual(self.view.title.box[0]+self.view.title.box[2], self.view.platform.box[0])

    def test_report_and_steps_are_exclusive(self):
        self.view.layout('result')
        report = 'D:\\\u041e\u0442\u0447\u0451\u0442\u044b \u0438 \u0436\u0443\u0440\u043d\u0430\u043b\u044b\\\u0441\u0431\u043e\u0439.json'
        self.view.operation_error('Stop\n\nLocal error report\n'+report, 'D:\\K1')
        self.assertEqual(self.view.report.text(), report)
        self.assertTrue(self.view.copy.visible)
        self.assertEqual(self.view.status.tone, 'error')
        self.view.result_banner('installed', 'D:\\K1')
        self.view.steps(('One', 'A'), ('Two', 'B'))
        self.assertFalse(self.view.notes.visible)
        self.assertFalse(self.view.copy.visible)
        self.assertTrue(all(w.visible for w in self.view.steps_ui))
        self.assertEqual(self.view.status.tone, 'check')

    def test_system_picker_cancel_and_long_path(self):
        from unittest.mock import patch
        import win_view as native
        view = self.view
        view.layout('home')
        path = 'D:/' + '\u0422\u0435\u0441\u0442 \u0438\u0433\u0440\u044b/' * 40
        view.path.setText(path)
        with patch.object(native.shell, 'SHBrowseForFolderW', return_value=None):
            view.browse()
        self.assertEqual(view.path.text(), path)

        def select(item, buf, length, flags):
            self.assertEqual(length, 32768)
            buf.value = path + 'KOTOR'
            return True

        with patch.object(native.shell, 'SHBrowseForFolderW', return_value=123), \
                patch.object(native.shell, 'SHGetPathFromIDListEx', side_effect=select), \
                patch.object(native.ole, 'CoTaskMemFree') as free:
            view.browse()
            free.assert_called_once_with(123)
        self.assertEqual(view.path.text(), path + 'KOTOR')
        view.scan.assert_not_called()

    def test_title_bar_hit_targets(self):
        import ctypes as C
        from ctypes import wintypes as W
        h = self.panel.h
        user.ShowWindow(h, 4)  # SW_SHOWNOACTIVATE, use themed caption geometry
        bounds = W.RECT()
        self.assertTrue(user.GetWindowRect(h, C.byref(bounds)))
        dpi = user.GetDpiForWindow(h)

        def hit(x, y):
            point = ((y & 0xffff) << 16) | (x & 0xffff)
            return user.SendMessageW(h, 0x84, 0, point)

        y = bounds.top + round(16 * dpi / 96)
        self.assertEqual(hit(bounds.left + 100, y), 2)  # HTCAPTION
        self.assertEqual(hit(bounds.right - round(115 * dpi / 96), y), 8)
        self.assertEqual(hit(bounds.right - round(23 * dpi / 96), y), 20)
        self.assertEqual(hit(bounds.left + 100, bounds.top + 200), 1)

    def test_frame_is_not_a_static_control(self):
        # A STATIC can return correct hit codes yet ignore actual mouse input.
        import ctypes as C
        name = C.create_unicode_buffer(256)
        self.assertTrue(user.GetClassNameW(self.panel.h, name, len(name)))
        self.assertEqual(name.value, 'CoruscantStoriesSetupFrame')
