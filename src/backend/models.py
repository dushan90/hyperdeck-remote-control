from dataclasses import dataclass


@dataclass
class CommandResult:
    """
    Represents the result of a HyperDeck command execution.
    """
    success: bool
    message: str
    response: str | None = None
    input_source: str | None = None
    input_format: str | None = None
    timecode: str | None = None
    status: str | None = None
    audio_channels: str | None = None

    @classmethod
    def from_tuple(cls, success: bool, message: str, response: str | None,
                    input_source: str | None, input_format: str | None,
                    timecode: str | None = None, status: str | None = None,
                    audio_channels: str | None = None) -> 'CommandResult':
        """
        Helper method to create a CommandResult from the hardware layer's tuple.
        """
        return cls(
            success=success,
            message=message,
            response=response,
            input_source=input_source,
            input_format=input_format,
            timecode=timecode,
            status=status,
            audio_channels=audio_channels
        )
