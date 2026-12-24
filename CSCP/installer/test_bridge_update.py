"""Regression coverage for the pinned catalog's west bridge delta."""
from pathlib import Path
from types import SimpleNamespace
import unittest

from engine import Conflict, digest, profile_delta


class BridgeUpdateTests(unittest.TestCase):
    def setUp(self):
        self.room = 'override/cora01r0.mdx'
        self.script = 'override/c03_start4.ncs'
        self.blocks = {digest(b): b for b in (b'dll', b'normal', b'easy', b'west', b'both')}
        current = {self.room: digest(b'both'), self.script: digest(b'normal'),
                   'opengl32.dll': digest(b'dll')}
        self.before = current | {self.room: digest(b'west')}
        self.receipt = dict(build='parent', mode='Normal', release=4,
                            before=dict.fromkeys(current))
        self.pkg = SimpleNamespace(data=SimpleNamespace(read=self.blocks.__getitem__), m={
            'release': 4, 'files': current.copy(),
            'modes': {'Normal': {'files': current, 'build': 'current'}},
            'bridge_parent': {'builds': {'Normal': 'parent'}, 'sha256': digest(b'west')}})

    def delta(self):
        return profile_delta(self.pkg, self.receipt, self.before, Path('.'))

    def test_install_over_parent_and_switch_mode(self):
        self.assertEqual(self.delta(), {self.room: b'both'})
        self.pkg.m['files'][self.script] = digest(b'easy')
        self.assertEqual(self.delta(), {self.room: b'both', self.script: b'easy'})

    def test_reject_foreign_parent_or_room(self):
        for key in ('unknown', None):
            self.receipt['build'] = key
            with self.assertRaises(Conflict):
                self.delta()
        self.receipt['build'] = 'parent'
        self.receipt['before'][self.room] = self.before[self.room]
        with self.assertRaises(Conflict):
            self.delta()
        self.receipt['before'][self.room] = None
        self.before[self.room] = digest(b'foreign')
        with self.assertRaises(Conflict):
            self.delta()
