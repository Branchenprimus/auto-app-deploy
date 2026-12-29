import unittest

from check_access_aud import problems


def app(aud=None):
    return {"env": [{"name": "OTHER", "value": "x"}] + ([{"name": "ACCESS_AUD", "value": aud}] if aud else [])}


class ProblemsTest(unittest.TestCase):
    def test_match_and_apps_without_the_variable(self):
        self.assertEqual(problems({"a": app("1"), "b": app(), "c": {}}, {"a": {"aud": "1"}, "b": {"aud": "2"}}), [])

    def test_recreated_application(self):
        found = problems({"a": app("old")}, {"a": {"aud": "new"}})
        self.assertEqual(len(found), 1)
        self.assertIn("must be new (is old)", found[0])

    def test_login_removed(self):
        self.assertEqual(len(problems({"a": app("1")}, {})), 1)


if __name__ == "__main__":
    unittest.main()
