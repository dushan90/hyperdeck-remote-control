import unittest
from unittest.mock import MagicMock, patch
from src.backend.services import execute_hyperdeck_command
from src.backend.exceptions import DeviceConnectionError, CommandExecutionError, HyperDeckError
from src.backend.models import CommandResult

class TestHyperdeckServices(unittest.TestCase):

    @patch('src.backend.services.get_device')
    def test_execute_hyperdeck_command_success(self, mock_get_device):
        # Arrange
        mock_device = MagicMock()
        # Now returns a 8-tuple
        mock_device.send_command.return_value = (True, "Success", "Response Data", "Source", "Format", "00:00:00:00", "Stopped", "8")
        mock_get_device.return_value = mock_device

        # Act
        result = execute_hyperdeck_command("192.168.1.100", "play")

        # Assert
        self.assertIsInstance(result, CommandResult)
        self.assertTrue(result.success)
        self.assertEqual(result.message, "Success")
        self.assertEqual(result.response, "Response Data")
        self.assertEqual(result.input_source, "Source")
        self.assertEqual(result.input_format, "Format")
        self.assertEqual(result.timecode, "00:00:00:00")
        self.assertEqual(result.status, "Stopped")
        self.assertEqual(result.audio_channels, "8")
        mock_device.send_command.assert_called_once_with("play")

    @patch('src.backend.services.get_device')
    def test_execute_hyperdeck_command_connection_failure(self, mock_get_device):
        # Arrange
        mock_get_device.return_value = None

        # Act & Assert
        with self.assertRaises(DeviceConnectionError):
            execute_hyperdeck_command("192.168.1.100", "play")

    @patch('src.backend.services.get_device')
    def test_execute_hyperdeck_command_quit(self, mock_get_device):
        # Arrange
        mock_device = MagicMock()
        mock_get_device.return_value = mock_device

        # Act
        result = execute_hyperdeck_command("192.168.1.100", "quit")

        # Assert
        self.assertIsInstance(result, CommandResult)
        self.assertTrue(result.success)
        self.assertEqual(result.message, "Connection closed.")
        mock_device.close.assert_called_once()

    @patch('src.backend.services.get_device')
    def test_execute_hyperdeck_command_execution_failure(self, mock_get_device):
        # Arrange
        mock_device = MagicMock()
        # Now returns a 8-tuple
        mock_device.send_command.return_value = (False, "Error Message", "Error Response", "Source", "Format", "00:00:00:00", "Error", "8")
        mock_get_device.return_value = mock_device

        # Act & Assert
        with self.assertRaises(CommandExecutionError) as cm:
            execute_hyperdeck_command("192.168.1.100", "record")

        self.assertIn("HyperDeck Error: Error Message", str(cm.exception))
        self.assertEqual(cm.exception.response, "Error Response")
        self.assertEqual(cm.exception.input_source, "Source")
        self.assertEqual(cm.exception.input_format, "Format")

    @patch('src.backend.services.get_device')
    def test_execute_hyperdeck_command_unexpected_error(self, mock_get_device):
        # Arrange
        mock_device = MagicMock()
        mock_device.send_command.side_effect = Exception("Unexpected")
        mock_get_device.return_value = mock_device

        # Act & Assert
        with self.assertRaises(HyperDeckError) as cm:
            execute_hyperdeck_command("192.168.1.100", "play")

        self.assertIn("An unexpected error occurred: Unexpected", str(cm.exception))

if __name__ == '__main__':
    unittest.main()
