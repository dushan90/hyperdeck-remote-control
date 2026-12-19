"""
Custom exceptions for the HyperDeck remote control system.
"""


class HyperDeckError(Exception):
    """Base exception for all HyperDeck related errors."""
    def __init__(self, message: str, response: str | None = None,
                  input_source: str | None = None, input_format: str | None = None):
        super().__init__(message)
        self.message = message
        self.response = response
        self.input_source = input_source
        self.input_format = input_format

class DeviceConnectionError(HyperDeckError):
    """Raised when a connection to a HyperDeck device cannot be established."""
    pass

class CommandExecutionError(HyperDeckError):
    """Raised when a command fails to execute on a connected HyperDeck device."""
    pass

class InvalidCommandError(HyperDeckError):
    """Raised when an invalid command is received."""
    pass
