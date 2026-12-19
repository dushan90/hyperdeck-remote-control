import unittest
from unittest.mock import MagicMock, patch
import socket
from src.hardware.hyperdeck import HyperDeck, active_devices
from src.backend.exceptions import DeviceConnectionError

class TestHyperDeck(unittest.TestCase):
    def setUp(self):
        self.ip = "192.168.1.100"
        # Patching the socket class within the hyperdeck module
        # This is more robust than patching the global socket module
        self.mock_socket_patcher = patch('src.hardware.hyperdeck.socket.socket')
        self.mock_socket_class = self.mock_socket_patcher.start()
        self.mock_socket_instance = MagicMock()
        self.mock_socket_class.return_value = self.mock_socket_instance

        # Mock the connect success
        self.mock_socket_instance.connect.return_value = None

        # Initialize device (it will call connect())
        self.device = HyperDeck(self.ip)
        # Manually add to active_devices so cache tests work correctly
        active_devices[self.ip] = self.device

    def tearDown(self):
        self.mock_socket_patcher.stop()
        # Clear global state
        active_devices.clear()

    def test_connect_success(self):
        """Test successful connection to HyperDeck."""
        self.assertTrue(self.device.connect())
        self.mock_socket_instance.connect.assert_called_with((self.ip, 9993))

    def test_connect_failure(self):
        """Test connection failure."""
        self.mock_socket_instance.connect.side_effect = socket.timeout("Timeout")
        # Need to re-instantiate or clear state since __init__ calls connect
        with self.assertRaises(DeviceConnectionError) as cm:
            dev = HyperDeck(self.ip)
        self.assertIn("Failed to connect", str(cm.exception))

    def test_send_command_success(self):
        """Test sending a command that returns a 200 status."""
        # Mock recv to return a valid response
        # The code expects a 2-digit status code followed by a space and then text
        # and it looks for 'video input' and 'video output' lines.
        mock_response = (
            "200 Success\n"
            "video input: HDMI1\n"
            "video output: HDMI2\n"
            "Command executed successfully.\r\n"
        )

        # simulate recv behavior
        self.mock_socket_instance.recv.side_effect = [mock_response.encode('ascii'), b'']

        success, message, full_response, input_source, input_format = self.device.send_command("get_status")

        self.assertTrue(success)
        self.assertEqual(message, "Command sent successfully.")
        self.assertEqual(input_source, "HDMI1")
        self.assertEqual(input_format, "HDMI2")
        self.assertIn("200 Success", full_response)

    def test_send_command_error_status(self):
        """Test sending a command that returns a non-200 status (e.g., 201)."""
        mock_response = (
            "201 Error\n"
            "Some error occurred.\r\n"
        )
        self.mock_socket_instance.recv.side_effect = [mock_response.encode('ascii'), b'']

        success, message, full_response, input_source, input_format = self.device.send_command("invalid_cmd")

        self.assertFalse(success)
        self.assertIn("HyperDeck Error (201)", message)
        self.assertIn("201 Error", full_response)

    def test_send_command_unhandled_status(self):
        """Test sending a command that returns an unhandled status code."""
        mock_response = (
            "999 Unknown Status\n"
            "Something weird happened.\r\n"
        )
        self.mock_socket_instance.recv.side_effect = [mock_response.encode('ascii'), b'']

        success, message, full_response, input_source, input_format = self.device.send_command("weird_cmd")

        self.assertFalse(success)
        self.assertIn("unhandled status code: 999", message)

    def test_send_command_socket_timeout(self):
        """Test send_command when a socket timeout occurs."""
        self.mock_socket_instance.sendall.side_effect = [socket.timeout("Timeout"), None]

        with self.assertRaises(DeviceConnectionError) as cm:
            self.device.send_command("timeout_cmd")

        self.assertIn("Connection error", str(cm.exception))
        self.assertIsNone(self.device.socket)

    def test_close(self):
        """Test closing the device connection."""
        self.device.close()
        self.mock_socket_instance.sendall.assert_any_call(b"quit\r\n")
        self.assertIsNone(self.device.socket)

    def test_send_command_specific_errors(self):
        """Test specific error status codes."""
        error_codes = {
            '202': 'Invalid state',
            '203': 'Invalid parameter',
            '204': 'Disk full',
            '205': 'No clip with that name',
            '206': 'Invalid clip id',
            '207': 'No record disk',
            '500': 'Server error'
        }
        for code, message in error_codes.items():
            mock_response = f"{code} {message}\r\n"
            self.mock_socket_instance.recv.side_effect = [mock_response.encode('ascii'), b'']

            success, msg, _, _, _ = self.device.send_command(f"test_{code}")

            self.assertFalse(success)
            self.assertIn(f"HyperDeck Error ({code})", msg)
            self.assertIn(message, msg)

    def test_get_device_new(self):
        """Test getting a new device and caching it."""
        from src.hardware.hyperdeck import get_device
        new_ip = "192.168.1.200"
        device = get_device(new_ip)
        self.assertIsNotNone(device)
        self.assertEqual(device.ip, new_ip)
        self.assertIn(new_ip, active_devices)

    def test_get_device_cached(self):
        """Test getting a cached device."""
        from src.hardware.hyperdeck import get_device
        device = get_device(self.ip)
        print(f"DEBUG: self.device id: {id(self.device)}")
        print(f"DEBUG: device id: {id(device)}")
        self.assertEqual(device, self.device)

    def test_release_device(self):
        """Test releasing a device."""
        from src.hardware.hyperdeck import release_device
        release_device(self.ip)
        self.assertNotIn(self.ip, active_devices)
        self.assertIsNone(self.device.socket)

if __name__ == '__main__':
    unittest.main()
