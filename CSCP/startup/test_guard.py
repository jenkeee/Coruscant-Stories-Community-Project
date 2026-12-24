from pathlib import Path
import tempfile,unittest,PyInstaller
from guard import verify
class Guard(unittest.TestCase):
    def test_artifact(self):
        root=Path(__file__).parent
        exe=Path(PyInstaller.__file__).parent/'bootloader/Windows-64bit-intel/runw.exe'
        verify(exe,root)
        with tempfile.TemporaryDirectory() as d:
            other=Path(d)/'runw.exe'
            data=bytearray(exe.read_bytes())
            data[2048]^=1
            other.write_bytes(data)
            with self.assertRaises(ValueError):verify(other,root)
if __name__=='__main__':unittest.main()
