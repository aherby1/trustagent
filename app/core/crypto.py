"""Ed25519 cryptographic operations for agent authentication."""
from __future__ import annotations

from nacl.signing import SigningKey, VerifyKey
from nacl.encoding import HexEncoder
from nacl.exceptions import BadSignatureError


def generate_keypair() -> tuple[str, str]:
    """Generate an Ed25519 keypair.

    Returns:
        (private_key_hex, public_key_hex)
    """
    signing_key = SigningKey.generate()
    private_key_hex = signing_key.encode(encoder=HexEncoder).decode()
    public_key_hex = signing_key.verify_key.encode(encoder=HexEncoder).decode()
    return private_key_hex, public_key_hex


def sign_message(message: str, private_key_hex: str) -> str:
    """Sign a message with an Ed25519 private key.

    Returns:
        Hex-encoded signature.
    """
    signing_key = SigningKey(private_key_hex.encode(), encoder=HexEncoder)
    signed = signing_key.sign(message.encode())
    return signed.signature.hex()


def verify_signature(message: str, signature_hex: str, public_key_hex: str) -> bool:
    """Verify an Ed25519 signature.

    Returns:
        True if signature is valid, False otherwise.
    """
    try:
        verify_key = VerifyKey(public_key_hex.encode(), encoder=HexEncoder)
        verify_key.verify(message.encode(), bytes.fromhex(signature_hex))
        return True
    except (BadSignatureError, ValueError, Exception):
        return False
