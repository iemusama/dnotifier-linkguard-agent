import unittest

from main import check_link


class CheckLinkTests(unittest.TestCase):
    def test_ip_login_link_is_high_risk(self):
        result = check_link("http://192.168.1.1/login/verify-account")
        self.assertEqual(result["risk_level"], "high")
        self.assertGreaterEqual(result["risk_score"], 4)
        self.assertTrue(result["reasons"])

    def test_normal_https_link_is_low_risk(self):
        result = check_link("https://www.google.com")
        self.assertEqual(result["risk_level"], "low")
        self.assertEqual(result["risk_score"], 0)

    def test_missing_scheme_is_handled(self):
        result = check_link("secure-login-verify.example.com/account/update")
        self.assertIn(result["risk_level"], ("medium", "high"))


if __name__ == "__main__":
    unittest.main()
