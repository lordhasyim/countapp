"""Hardware-fingerprint based licensing for offline activation."""

import hashlib
import uuid


SECRET_SALT = "FILTER_COUNTER_2024"


def get_hardware_id() -> str:
    """Generate a unique hardware identifier based on the machine's MAC address.

    Returns:
        A hexadecimal string derived from the MAC address.
    """
    mac_address = uuid.getnode()
    return hashlib.sha256(str(mac_address).encode("utf-8")).hexdigest()


def generate_license_key(hardware_id: str, secret: str = SECRET_SALT) -> str:
    """Generate a license key for a given hardware id.

    Args:
        hardware_id: The hardware identifier returned by get_hardware_id().
        secret: Secret salt used to derive the key.

    Returns:
        A license key formatted as XXXX-XXXX-XXXX-XXXX (16 characters split by dashes).
    """
    digest = hashlib.sha256((hardware_id + secret).encode("utf-8")).hexdigest().upper()
    raw_key = digest[:16]
    return "-".join(raw_key[i:i + 4] for i in range(0, 16, 4))


def validate_license(license_key: str) -> bool:
    """Check whether a license key is valid for this machine.

    Args:
        license_key: The license key to validate, formatted as XXXX-XXXX-XXXX-XXXX.

    Returns:
        True if the license key matches this machine's hardware id, False otherwise.
    """
    hardware_id = get_hardware_id()
    expected_key = generate_license_key(hardware_id)
    return license_key.strip().upper() == expected_key
