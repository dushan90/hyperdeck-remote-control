import re


def validate_hyperdeck_ip(ip_address: str) -> bool:
    """
    Validates a standard IPv4 address.
    """
    # Simple regex for IPv4
    pattern = r"^(?:[0-9]{1,3}\.){3}[0-9]{1,3}$"
    if not re.match(pattern, ip_address):
        return False

    # Check if each octet is between 0 and 255
    parts = ip_address.split('.')
    return all(0 <= int(part) <= 255 for part in parts)

def validate_command(command: str) -> bool:
    """
    Validates if the command is in the allowed list.
    """
    allowed_commands = [
        'play', 'stop', 'record', 'goto: clip previous',
        'goto: clip next', 'input: sdi', 'input: hdmi', 'quit'
    ]
    return command in allowed_commands
