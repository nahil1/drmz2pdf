# drmz2pdf

A command-line tool that converts DRMZ files to standard PDF. DRMZ is a container format used for DRM-protected documents. This tool strips the protection and writes a usable PDF.

## Requirements

- Python 3.6 or later

## Usage

```
python drmz2pdf.py <input.drmz> [output.pdf]
```

If no output path is given, the output file is written alongside the input with the `.drmz` extension replaced by `.pdf`.

## How the conversion works

A DRMZ file has a simple structure: a small header followed by an encrypted payload. The tool reads the header, extracts the offset where the payload begins, reads the encrypted data, decrypts it, and writes the result as a PDF.

### File layout

| Offset | Size | Contents |
|--------|------|----------|
| 0x00 | 8 bytes | Magic signature `{DRMPDK}` |
| 0x08 | 4 bytes | Unknown (reserved, ignored) |
| 0x0C | 4 bytes | Data offset (32-bit little-endian) |
| data_offset | variable | Encrypted PDF data |

The data offset field tells the reader where the encrypted payload starts. Everything from that offset to the end of the file is the ciphertext.

### Decryption

The encrypted payload is XORed with a fixed 32-byte key. The key repeats cyclically: byte 0 of the key encrypts byte 0 of the data, byte 1 encrypts byte 1, and so on. When the key runs out at byte 31, it wraps back to byte 0.

Because XOR is its own inverse, the same operation decrypts the data as encrypts it. The tool reads each byte from the encrypted payload, XORs it against the corresponding key byte (key position = data index mod 32), and writes the result to the output file.

After decryption, the output is a valid PDF file. The PDF header (`%PDF-`) should be the first bytes of the decrypted data.

### Validation

Before processing, the tool reads the first 8 bytes of the input file and checks that they match the DRMZ magic signature. If they don't match, it exits with an error rather than producing garbage output.
