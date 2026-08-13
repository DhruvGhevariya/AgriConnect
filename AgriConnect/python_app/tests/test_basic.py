import unittest
import sys
import os

# Ensure we can import the module for testing
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils import validate_email, validate_mobile, hash_password, validate_card

class TestUtils(unittest.TestCase):
    def test_validate_email(self):
        self.assertTrue(validate_email("test@example.com"))
        self.assertFalse(validate_email("invalid-email"))
        self.assertFalse(validate_email("test@.com"))

    def test_validate_mobile(self):
        self.assertTrue(validate_mobile("9876543210"))
        self.assertFalse(validate_mobile("123"))
        self.assertFalse(validate_mobile("abcdefghij"))

    def test_hash_password(self):
        pw1 = hash_password("secret")
        pw2 = hash_password("secret")
        self.assertEqual(pw1, pw2)
        self.assertNotEqual(hash_password("admin"), hash_password("1234"))

    def test_validate_card(self):
        # Valid Luhn number
        self.assertTrue(validate_card("4532 0151 1283 036")) 
        # Invalid length
        self.assertFalse(validate_card("12345"))
        # Non-digit
        self.assertFalse(validate_card("abcd"))

if __name__ == '__main__':
    unittest.main()
