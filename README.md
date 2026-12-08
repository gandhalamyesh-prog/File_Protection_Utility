# File Protection Utility

A Python command-line utility that encrypts and decrypts files using the established `cryptography` library. It uses PBKDF2HMAC (SHA-256, a random 16-byte salt, 600,000 iterations) to derive a Fernet key from a password.

## Files

- `file_protection_utility.py` — encryption/decryption program.
- `test_samples/sample_text.txt` — fictional text test file.
- `test_samples/sample_image.png` — small synthetic PNG test image.

The test samples are safe, generated examples. Do not add private files, passwords, or encryption keys to a public repository.

## Requirements

- Python 3.8 or later
- `cryptography` library

Install the dependency:

```bash
python -m pip install cryptography
```

## How to run

Open a terminal in the project folder.

### Encrypt a file

```bash
python file_protection_utility.py encrypt test_samples/sample_text.txt sample_text.txt.enc
```

Enter a password when prompted. The password is entered with a hidden prompt and is not saved in the source code or encrypted file.

### Decrypt a file

```bash
python file_protection_utility.py decrypt sample_text.txt.enc restored_text.txt
```

Enter the same password used for encryption.

### Test the image

```bash
python file_protection_utility.py encrypt test_samples/sample_image.png sample_image.png.enc
python file_protection_utility.py decrypt sample_image.png.enc restored_image.png
```

The utility refuses to overwrite an existing output file. Choose a new output filename or move the old output before running again.

## How it works

1. Generates a new cryptographically random 16-byte salt for each encryption.
2. Derives a 32-byte key using PBKDF2HMAC with SHA-256 and 600,000 iterations.
3. Encodes the derived key in URL-safe Base64 form as required by Fernet.
4. Encrypts the file bytes using Fernet authenticated encryption.
5. Stores the file format marker, salt, and Fernet token in the encrypted file.
6. During decryption, reads the stored salt and derives the same key from the entered password.
7. Fernet verifies the token. If the password is wrong or the encrypted data is damaged, `InvalidToken` is caught, a clear error is shown, and no output file is created.

Encrypted file layout:

```text
[7-byte format marker][16-byte random salt][Fernet encrypted token]
```

No password or derived key is stored in the program or file. Keep your password safe: if it is lost, the encrypted file cannot be recovered by this utility.

## SHA-256 integrity test

The original and restored files should have identical SHA-256 hashes. Example commands:

**Windows PowerShell:**

```powershell
Get-FileHash test_samples/sample_text.txt -Algorithm SHA256
Get-FileHash restored_text.txt -Algorithm SHA256
Get-FileHash test_samples/sample_image.png -Algorithm SHA256
Get-FileHash restored_image.png -Algorithm SHA256
```

**macOS / Linux / Git Bash:**

```bash
sha256sum test_samples/sample_text.txt restored_text.txt
sha256sum test_samples/sample_image.png restored_image.png
```

### Original sample hashes

| File | SHA-256 |
|---|---|
| `sample_text.txt` | `3cf8e740928c46beb55b22002e33adc1e04eb577e9570629594162171e59ca61` |
| `sample_image.png` | `71b6c0ffab8712f6899793a0b559a686252fe6475847fd6b14690f203df9f7bf` |

After decrypting each sample, compare the original and restored hash. Each pair must match exactly. The exact hashes of the restored files will be the same as the corresponding original hashes.

## Wrong-password test

Try decrypting an encrypted file with an incorrect password. Expected message:

```text
Decryption failed: wrong password or damaged encrypted file.
```

The program decrypts into memory first and creates the output file only after Fernet authentication succeeds. Therefore, a wrong password does not create a partial or empty output file.

## Security note

This is an educational utility, not a substitute for a professionally reviewed backup or data-protection workflow. Keep separate backups of important files. Never upload private documents or passwords to a public repository.
