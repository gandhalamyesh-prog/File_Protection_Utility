#!/usr/bin/env python3
"""Password-based file encryption/decryption using PBKDF2HMAC and Fernet."""

import argparse
import getpass
import hashlib
import os
import sys
from pathlib import Path

from cryptography.fernet import Fernet, InvalidToken
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

MAGIC = b"FPUTIL1"
SALT_LENGTH = 16
ITERATIONS = 600_000
KEY_LENGTH = 32


def derive_fernet_key(password: str, salt: bytes) -> bytes:
    """Derive a Fernet-compatible key from a password and salt."""
    if not password:
        raise ValueError("Password cannot be empty.")
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=KEY_LENGTH,
        salt=salt,
        iterations=ITERATIONS,
    )
    return __import__("base64").urlsafe_b64encode(
        kdf.derive(password.encode("utf-8"))
    )


def encrypt_file(input_path: Path, output_path: Path, password: str) -> None:
    if not input_path.is_file():
        raise FileNotFoundError(f"Input file not found: {input_path}")
    if input_path.resolve() == output_path.resolve():
        raise ValueError("Input and output paths must be different.")
    if output_path.exists():
        raise FileExistsError(f"Output already exists: {output_path}")

    original_data = input_path.read_bytes()
    salt = os.urandom(SALT_LENGTH)
    key = derive_fernet_key(password, salt)
    token = Fernet(key).encrypt(original_data)
    output_path.write_bytes(MAGIC + salt + token)
    print(f"Encrypted successfully: {output_path}")


def decrypt_file(input_path: Path, output_path: Path, password: str) -> None:
    if not input_path.is_file():
        raise FileNotFoundError(f"Encrypted file not found: {input_path}")
    if input_path.resolve() == output_path.resolve():
        raise ValueError("Input and output paths must be different.")
    if output_path.exists():
        raise FileExistsError(f"Output already exists: {output_path}")

    encrypted_data = input_path.read_bytes()
    header_length = len(MAGIC) + SALT_LENGTH
    if len(encrypted_data) <= header_length or not encrypted_data.startswith(MAGIC):
        raise ValueError("This file is not a valid File Protection Utility file.")

    salt = encrypted_data[len(MAGIC):header_length]
    token = encrypted_data[header_length:]
    key = derive_fernet_key(password, salt)

    try:
        # Decrypt completely before creating the output file. A wrong password
        # raises InvalidToken and therefore never leaves a partial output file.
        restored_data = Fernet(key).decrypt(token)
    except InvalidToken:
        print("Decryption failed: wrong password or damaged encrypted file.")
        return

    output_path.write_bytes(restored_data)
    print(f"Decrypted successfully: {output_path}")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Encrypt or decrypt files using PBKDF2HMAC and Fernet."
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    for command in ("encrypt", "decrypt"):
        subparser = subparsers.add_parser(command)
        subparser.add_argument("input", type=Path, help="Input file path")
        subparser.add_argument("output", type=Path, help="Output file path")

    args = parser.parse_args()
    password = getpass.getpass("Enter password: ")
    if not password:
        print("Error: Password cannot be empty.")
        return 1

    try:
        if args.command == "encrypt":
            encrypt_file(args.input, args.output, password)
        else:
            decrypt_file(args.input, args.output, password)
    except (OSError, ValueError, FileExistsError) as exc:
        print(f"Error: {exc}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
