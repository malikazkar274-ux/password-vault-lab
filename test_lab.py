"""Run with python -m unittest -v test_lab. AGPL-3.0-or-later."""
import json
import os
import unittest

from lab import Lab
from password_manager import EntryAlreadyExistsError


class DemoTests(unittest.TestCase):
    def setUp(self):
        self.lab = Lab.start()

    def test_private_sessions(self):
        second = Lab.start()
        self.assertNotEqual(self.lab.blob, second.blob)
        self.assertNotEqual(self.lab.master, second.master)
        self.assertNotEqual(self.lab.view("campus")[0][3], second.view("campus")[0][3])
        self.assertEqual(self.lab.view(), second.view())

    def test_hidden_until_selected(self):
        self.assertTrue(all(row[-1] is None for row in self.lab.view()))
        shown = self.lab.view("campus")
        self.assertEqual(len(shown[0][-1]), 24)
        self.assertIsNone(shown[1][-1])
        for field in ("demo_student", "guest_reader", shown[0][-1], self.lab.master):
            self.assertNotIn(field.encode(), self.lab.blob)

    def test_add_and_delete(self):
        updated = self.lab.edit("mail")
        self.assertEqual(len(updated.view()), 3)
        self.assertEqual(len(self.lab.view()), 2)
        self.assertNotEqual(json.loads(updated.blob)["cipher"]["nonce"],
                            json.loads(self.lab.blob)["cipher"]["nonce"])
        self.assertEqual(updated.edit("mail", delete=True).view(), self.lab.view())
        with self.assertRaises(EntryAlreadyExistsError):
            self.lab.edit("campus")
        with self.assertRaises(ValueError):
            self.lab.edit("not_a_preset")

    def test_incorrect_password(self):
        self.assertTrue(self.lab.try_incorrect())
        self.assertEqual(len(self.lab.view()), 2)

    def test_check_copy(self):
        before = self.lab.view("campus")
        checks = self.lab.check_copy()
        self.assertEqual(len(checks), 6 if os.name == "posix" else 5)
        self.assertTrue(all(passed for _, passed, _ in checks))
        self.assertEqual(before, self.lab.view("campus"))

    def test_empty_state(self):
        empty = self.lab.edit("library", True).edit("campus", True)
        self.assertEqual(empty.view(), [])
        self.assertTrue(all(passed for _, passed, _ in empty.check_copy()))
        self.assertEqual(empty.view(), [])


if __name__ == "__main__":
    unittest.main()
