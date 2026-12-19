import logging
import socket
import textwrap

# Configure logging
logger = logging.getLogger(__name__)

# Constants
COMMAND_TERMINATOR = '\r\n'
HYPERDECK_PORT = 9993
SOCKET_TIMEOUT = 5

# A mapping of HyperDeck command responses to a user-friendly status.
STATUS_CODES = {
    '200': 'Success',
    '201': 'Error',
    '202': 'Invalid state',
    '203': 'Invalid parameter',
    '204': 'Disk full',
    '205': 'No clip with that name',
    '206': 'Invalid clip id',
    '207': 'No record disk',
    '500': 'Server error',
}

class HyperDeck:
    """
    Handles the connection and command execution for a Blackmagic HyperDeck device.
    """
    def __init__(self, ip: str):
        self.ip = ip
        self.socket: socket.socket | None = None
        self.connect()

    def connect(self) -> bool:
        """Establishes a TCP connection to the HyperDeck."""
        try:
            self.socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.socket.settimeout(SOCKET_TIMEOUT)
            self.socket.connect((self.ip, HYPERDECK_PORT))
            logger.info(f"Connection established with HyperDeck at {self.ip}.")
            return True
        except (TimeoutError, ConnectionRefusedError, OSError) as e:
            logger.error(f"Failed to connect to HyperDeck at {self.ip}: {e}")
            self.socket = None
            from src.backend.exceptions import DeviceConnectionError
            raise DeviceConnectionError(f"Failed to connect to HyperDeck at {self.ip}: {e}") from e

    def send_command(self, command: str) -> tuple[bool, str, str | None, str | None, str | None, str | None, str | None, str | None]:
        """
        Sends a command to the HyperDeck and returns an 8-tuple:
        (success, message, full_response, input_source, input_format, timecode, status, audio_channels)
        """
        if self.socket is None:
            self.connect()
            assert self.socket is not None

        try:
            self.socket.sendall(f"{command}{COMMAND_TERMINATOR}".encode('ascii'))

            full_response = ""
            last_line = ""
            while True:
                response_chunk = self.socket.recv(1024).decode('ascii')
                if not response_chunk:
                    break
                full_response += response_chunk
                last_line = full_response.strip().split('\n')[-1].strip()
                if last_line.startswith(('2', '5')):
                    break

            hyperdeck_response = textwrap.dedent(full_response).strip()

            input_source = None
            input_format = None
            timecode = None
            status = None
            audio_channels = None

            for line in hyperdeck_response.split('\n'):
                if line.strip().startswith('video input:'):
                    input_source = line.split(':')[-1].strip()
                if line.strip().startswith('video output:'):
                    input_format = line.split(':')[-1].strip()
                if line.strip().startswith('timecode:'):
                    timecode = line.split(':')[-1].strip()
                if line.strip().startswith('status:'):
                    status = line.split(':')[-1].strip()
                if line.strip().startswith('audio channels:'):
                    audio_channels = line.split(':')[-1].strip()

            # Parse the status code from the first line of the response.
            first_line = hyperdeck_response.split('\n')[0].strip()
            status_code = first_line.split(' ')[0]

            if status_code in STATUS_CODES:
                if status_code == '200':
                    return True, "Command sent successfully.", hyperdeck_response, input_source, input_format, timecode, status, audio_channels
                else:
                    message = STATUS_CODES.get(status_code, "Unknown error")
                    return False, f"HyperDeck Error ({status_code}): {message}", hyperdeck_response, input_source, input_format, timecode, status, audio_channels
            else:
                return False, f"HyperDeck returned an unhandled status code: {status_code}", hyperdeck_response, input_source, input_format, timecode, status, audio_channels

        except (TimeoutError, BrokenPipeError, ConnectionResetError) as e:
            logger.error(f"Connection error: {e}")
            self.close()
            from src.backend.exceptions import DeviceConnectionError
            raise DeviceConnectionError(f"Connection error: {e}") from e
        except Exception as e:
            logger.exception(f"An unexpected error occurred: {e}")
            from src.backend.exceptions import HyperDeckError
            raise HyperDeckError(f"An unexpected error occurred: {e}") from e

    def close(self) -> None:
        """Closes the socket connection."""
        if self.socket:
            try:
                self.socket.sendall(f"quit{COMMAND_TERMINATOR}".encode('ascii'))
                self.socket.close()
            except Exception:
                pass
            finally:
                self.socket = None
            logger.info(f"Connection to {self.ip} closed.")

# Global dictionary to hold active HyperDeck instances.
active_devices: dict[str, HyperDeck] = {}

def get_device(ip: str) -> HyperDeck | None:
    """Retrieves an existing HyperDeck instance or creates a new one."""
    if ip in active_devices and active_devices[ip].socket:
        return active_devices[ip]

    device = HyperDeck(ip)
    # connect() now raises DeviceConnectionError if it fails
    device.connect()
    active_devices[ip] = device
    return device

def release_device(ip: str) -> None:
    """Closes and removes a HyperDeck instance from the cache."""
    if ip in active_devices:
        device = active_devices[ip]
        device.close()
        del active_devices[ip]
