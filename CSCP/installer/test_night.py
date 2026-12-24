"""Release 2 -> 3 transition: no game or network needed."""
from types import SimpleNamespace
import unittest
from pathlib import Path
from engine import profile_delta, Conflict, digest

DLL = "opengl32.dll"
SCRIPT = "override/c03_start4.ncs"


class NightTests(unittest.TestCase):
    def setUp(self):
        blocks = {digest(k):k for k in (b"rc4",b"night",b"easy",b"normal")}
        self.before = {DLL:digest(b"rc4"),SCRIPT:digest(b"normal")}
        self.receipt = dict(build="old",mode="Normal",release=2,before={DLL:None,SCRIPT:None})
        self.pkg = SimpleNamespace(data=SimpleNamespace(read=blocks.__getitem__),m={
            "release":3, "files":{DLL:digest(b"night"),SCRIPT:digest(b"normal")},
            "rc4":{"Normal":dict(build="old",script=digest(b"normal"),dll=digest(b"rc4"))},
            "modes":{"Normal":dict(build="new",files={DLL:digest(b"night"),SCRIPT:digest(b"normal")})}})

    def delta(self):
        return profile_delta(self.pkg,self.receipt,self.before,Path("."))

    def test_same_mode_migrates(self):
        self.assertEqual(self.delta(),{DLL:b"night"})

    def test_switch_and_migrate(self):
        self.pkg.m["files"][SCRIPT]=digest(b"easy")
        self.assertEqual(self.delta(),{DLL:b"night",SCRIPT:b"easy"})

    def test_shared_library(self):
        self.receipt["before"][DLL]=digest(b"rc4")
        with self.assertRaises(Conflict):
            self.delta()

    def test_wrong_parent(self):
        self.receipt["build"]="unknown"
        with self.assertRaises(Conflict):
            self.delta()

    def test_modified_library(self):
        self.before[DLL]=digest(b"other")
        with self.assertRaises(Conflict):
            self.delta()

    def test_repeat_and_switch(self):
        self.receipt.update(release=3,build="new")
        self.before[DLL]=digest(b"night")
        self.assertEqual(self.delta(),{})
        self.pkg.m["files"][SCRIPT]=digest(b"easy")
        self.assertEqual(self.delta(),{SCRIPT:b"easy"})

