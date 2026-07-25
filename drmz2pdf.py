#!/usr/bin/env python3
"""
DRMZ to PDF converter.
Converts Drumlin DRMZ-protected documents to standard PDF files.

Usage:
    python drmz2pdf.py <input.drmz> [output.pdf]
"""

import sys
import os

XOR_KEY = bytes([
    0xde, 0xda, 0xff, 0x1f, 0xfd, 0xed, 0xbd, 0xdc,
    0xd8, 0x0d, 0xcd, 0xde, 0xdd, 0x01, 0x11, 0x11,
    0x51, 0xac, 0xaf, 0xd1, 0x17, 0x11, 0x19, 0xf1,
    0x84, 0xf7, 0x24, 0xb5, 0x48, 0x43, 0x42, 0x19,
])

DRMZ_MAGIC = b'{DRMPDK}'


def xor_decrypt(data: bytes, key: bytes) -> bytes:
    key_len = len(key)
    return bytes(b ^ key[i % key_len] for i, b in enumerate(data))


def get_file_size(path: str) -> int:
    return os.path.getsize(path)


def convert(input_path: str, output_path: str) -> None:
    file_size = get_file_size(input_path)

    with open(input_path, 'rb') as f:
        magic = f.read(8)
        if magic != DRMZ_MAGIC:
            print(f'Error: not a valid DRMZ file (expected magic {DRMZ_MAGIC!r}, got {magic!r})')
            sys.exit(1)

        f.read(4)

        data_offset_bytes = f.read(4)
        data_offset = int.from_bytes(data_offset_bytes, 'little')

        data_size = file_size - data_offset
        f.seek(data_offset)
        encrypted_data = f.read(data_size)

    decrypted_data = xor_decrypt(encrypted_data, XOR_KEY)

    with open(output_path, 'wb') as f:
        f.write(decrypted_data)

    print(f'Done: file saved to {output_path}')


def main():
    if len(sys.argv) < 2:
        print(f'Usage: {sys.argv[0]} <input.drmz> [output.pdf]')
        sys.exit(1)

    input_path = sys.argv[1]

    if not os.path.isfile(input_path):
        print(f'Error: file not found: {input_path}')
        sys.exit(1)

    if len(sys.argv) >= 3:
        output_path = sys.argv[2]
    else:
        output_path = os.path.splitext(input_path)[0] + '.pdf'

    convert(input_path, output_path)


if __name__ == '__main__':
    main()
