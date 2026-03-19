# 🔐 Cipher Tool — Xerxes Bytes

> A command-line implementation of Caesar and Vigenere classical ciphers with encryption, decryption, and automated cracking using frequency analysis.

Built and developed by **[Xerxes Bytes](https://github.com/zopiros)** — a student-driven cybersecurity group focused on scripting, vulnerability analysis, and hands-on security research.

---

## ⚡ Features

### Caesar Cipher
- Encrypt / decrypt with any shift (1–25)
- **ROT13** support (shift = 13)
- Visual cipher table showing every letter mapping
- **Brute force cracker** — tries all 25 shifts and ranks results by English frequency (Chi-squared analysis)

### Vigenere Cipher
- Encrypt / decrypt with any keyword
- Step-by-step encryption visualization
- **Automated cracker** using:
  - **Index of Coincidence** — estimates key length
  - **Frequency analysis** — recovers the key letter by letter

---

## 🛠️ Requirements

No external libraries — Python standard library only.

```bash
Python 3.6+
```

---

## 🚀 Usage

### Interactive menu (recommended)
```bash
python3 cipher_tool.py
```

### Caesar — direct CLI
```bash
# Encrypt with shift 3
python3 cipher_tool.py --caesar -e -s 3 -t "Hello World"

# Decrypt with shift 13 (ROT13)
python3 cipher_tool.py --caesar -d -s 13 -t "Uryyb Jbeyq"

# Crack unknown shift (brute force)
python3 cipher_tool.py --crack -t "Khoor Zruog"
```

### Vigenere — direct CLI
```bash
# Encrypt
python3 cipher_tool.py --vigenere -e -k SECRET -t "Hello World"

# Decrypt
python3 cipher_tool.py --vigenere -d -k SECRET -t "Zincs Pgvnu"
```

---

## 📋 Arguments

| Argument | Description |
|----------|-------------|
| `--caesar` | Use Caesar cipher |
| `--vigenere` | Use Vigenere cipher |
| `--crack` | Brute force Caesar cipher |
| `-e`, `--encrypt` | Encrypt mode |
| `-d`, `--decrypt` | Decrypt mode |
| `-s`, `--shift` | Caesar shift (default: 3) |
| `-k`, `--key` | Vigenere keyword |
| `-t`, `--text` | Input text |

---

## 📸 Example Output

### Caesar Brute Force
```
  Rank   Shift    Chi²       Decrypted
  ─────────────────────────────────────────────────────────────────
  1      3        12.44      Hello World — this is a secret message
  2      16       89.21      Uryyb Jbeyq — guvf vf n frperg zrffntr
  3      7        95.03      ...
```

### Vigenere Cracker
```
  Step 1 — Estimating key length (Index of Coincidence):

  Rank   Key Length   IC Score     Distance from 0.065
  ──────────────────────────────────────────────────
  1      6            0.0641       0.0009
  2      3            0.0598       0.0052

  Most likely key length: 6

  Step 2 — Finding key using frequency analysis:
  Estimated key: SECRET

  Step 3 — Decrypted text:
  Hello World this is a test message encrypted with vigenere
```

### Vigenere Encryption Steps
```
  Plain      Key    Shift    Cipher
  ───────────────────────────────────
  H          S      +18      Z
  E          E      +4       I
  L          C      +2       N
  L          R      +17      C
  O          E      +4       S
```

---

## 🧠 How It Works

### Caesar Cipher
Each letter is shifted by a fixed amount in the alphabet:
```
encrypt: C = (P + shift) mod 26
decrypt: P = (C - shift + 26) mod 26
```
**Security: Zero.** Only 25 possible keys — trivially broken by brute force.

### Vigenere Cipher
Uses a repeating keyword — each letter of the key defines a different Caesar shift:
```
encrypt: C[i] = (P[i] + K[i mod len(K)]) mod 26
decrypt: P[i] = (C[i] - K[i mod len(K)] + 26) mod 26
```
Called "le chiffre indéchiffrable" (the unbreakable cipher) for 300 years.
Broken in 1863 by Friedrich Kasiski using frequency analysis.

### Cracking Caesar — Chi-Squared Test
For each of the 25 possible shifts, we decrypt the text and compare letter frequencies to standard English:
```
χ² = Σ (observed - expected)² / expected
```
Lowest χ² score = closest to English = most likely correct shift.

### Cracking Vigenere — Index of Coincidence
```
IC = Σ f(c) × (f(c) - 1) / (n × (n-1))

English text IC ≈ 0.065
Random text IC ≈ 0.038
```
By testing different key lengths and measuring the IC of each group of letters, we find the key length that produces the most "English-like" distribution. Then we apply frequency analysis separately to each position.

---

## 🎯 What This Project Teaches

- **Substitution ciphers** — the foundation of classical cryptography
- **Frequency analysis** — how English letter distribution breaks simple ciphers
- **Index of Coincidence** — statistical test for detecting polyalphabetic ciphers
- **Chi-squared test** — measuring distance between frequency distributions
- **Why modern encryption (AES, RSA) is needed** — classical ciphers provide zero real security

---

## 👥 About Xerxes Bytes

**Xerxes Bytes** is a student cybersecurity group exploring offensive and defensive security through hands-on projects. We build open-source tools to learn scripting, penetration testing techniques, and vulnerability research in controlled environments.

🔗 GitHub: [github.com/zopiros](https://github.com/zopiros)

---

## 📄 License

MIT License — free to use, modify, and distribute with attribution.
