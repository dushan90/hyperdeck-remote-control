import logging

from src.backend.exceptions import (
    CommandExecutionError,
    DeviceConnectionError,
    HyperDeckError,
)
from src.backend.models import CommandResult
from src.hardware.hyperdeck import get_device, release_device

logger = logging.getLogger(__name__)

def execute_hyperdeck_command(hyperdeck_ip: str, command: str) -> CommandResult:
    """
    Executes a command on a HyperDeck device and returns a CommandResult object.
    """
    logger.info(f"Attempting to get device at {hyperdeck_ip} for command: {command}")

    try:
        device = get_device(hyperdeck_ip)
        if not device:
            raise DeviceConnectionError(f"Could not get device at {hyperdeck_ip}")

        # Handle the special 'quit' command.
        if command == 'quit':
            logger.info(f"Received 'quit' command for {hyperdeck_ip}")
            device.close()
            release_device(hyperdeck_ip)
            return CommandResult.from_tuple(True, 'Connection closed.', 'Connection to HyperDeck quit successfully.', "", "", None, None, None)

        # Handle all other commands.
        success, message, response, input_source, input_format, timecode, status, audio_channels = device.send_command(command)

        if not success:
            logger.error(f"Command '{command}' failed on {hyperdeck_ip}: {message}")
            raise CommandExecutionError(f"HyperDeck Error: {message}",
                                           response=response,
                                           input_source=input_source,
                                           input_format=input_format)

        logger.info(f"Command '{command}' successful on {hyperdeck_ip}. Response: {response}")
        return CommandResult(
            success=success,
            message=message,
            response=response,
            input_source=input_source,
            input_format=input_format,
            timecode=timecode,
            status=status,
            audio_channels=audio_channels
        )

    except (DeviceConnectionError, CommandExecutionError, HyperDeckError) as e:
        logger.error(f"Error executing command for {hyperdeck_ip}: {e}")
        raise
    except Exception as e:
        logger.exception(f"Unexpected error executing command on {hyperdeck_ip}: {e}")
        raise HyperDeckError(f"An unexpected error occurred: {e}") from e
