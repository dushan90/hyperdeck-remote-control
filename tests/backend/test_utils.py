import unittest
from src.backend.utils import validate_hyperdeck_ip, validate_command

class TestBackendUtils(unittest.TestCase):

    def test_validate_hyperdeck_ip_valid(self):
        self.assertTrue(validate_hyperdeck_ip("192.168.1.100"))
        self.assertTrue(validate_hyperdeck_ip("10.0.0.1"))

    def test_validate_hyperdeck_ip_invalid(self):
        self.assertFalse(validate_hyperdeck_ip("192.168.1.256"))
        self.assertFalse(validate_hyperdeck_ip("192.168.1"))
        self.assertFalse(validate_hyperdeck_ip("abc.def.ghi.jkl"))
        self.assertFalse(validate_hyperdeck_ip("192.168.1.100.1"))

    def test_validate_command_valid(self):
        self.assertTrue(validate_command("play"))
        self.assertTrue(validate_command("stop"))
        self.assertTrue(validate_command("record"))
        self.assertTrue(validate_command("goto: clip previous"))
        self.assertTrue(validate_command("goto: clip next"))
        self.assertTrue(validate_command("input: sdi"))
        self.assertTrue(validate_command("input: hdmi"))
        self.assertTrue(validate_command("quit"))

    def test_validate_command_invalid(self):
        self.assertFalse(validate_command("explode"))
        self.assertFalse(validate_command(""))
        self.assertFalse(validate_command("reboot"))

if __name__ == '__main__':
    unittest.main()
