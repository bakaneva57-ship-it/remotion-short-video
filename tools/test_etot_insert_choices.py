"""Регрессия: реализованная «Своя» остаётся в монтаже; новая правка снова исключает кандидат."""
import unittest
from etot_build import rejected_insert_files


class InsertChoicesTest(unittest.TestCase):
    def test_unresolved_own_removes_candidate(self):
        self.assertEqual(rejected_insert_files([dict(file='old.png', verdict='own', own='улитка')]), {'old.png'})

    def test_applied_own_keeps_replacement_and_removes_original(self):
        item = dict(file='snail.png', approved_preview='old.png', verdict='own', own='улитка', applied_own='улитка')
        self.assertEqual(rejected_insert_files([item]), {'old.png'})

    def test_new_user_edit_requires_new_replacement(self):
        item = dict(file='snail.png', approved_preview='old.png', verdict='own', own='дом', applied_own='улитка')
        self.assertEqual(rejected_insert_files([item]), {'snail.png'})

    def test_no_always_removes_even_previously_applied(self):
        item = dict(file='snail.png', verdict='no', own='улитка', applied_own='улитка')
        self.assertEqual(rejected_insert_files([item]), {'snail.png'})

    def test_yes_keeps_candidate(self):
        self.assertEqual(rejected_insert_files([dict(file='yes.png', verdict='yes')]), set())


if __name__ == '__main__':
    unittest.main()
