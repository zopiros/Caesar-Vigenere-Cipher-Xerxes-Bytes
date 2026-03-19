#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════╗
║         Cipher Tool — Xerxes Bytes                   ║
║     Caesar Cipher  +  Vigenere Cipher                ║
║       Educational Cryptography Tool                  ║
╚══════════════════════════════════════════════════════╝

USAGE:
  python3 cipher_tool.py                          # منو تعاملی
  python3 cipher_tool.py --caesar -e -s 13        # ROT13 encrypt
  python3 cipher_tool.py --caesar -d -s 3         # Caesar decrypt
  python3 cipher_tool.py --vigenere -e -k SECRET  # Vigenere encrypt
  python3 cipher_tool.py --vigenere -d -k SECRET  # Vigenere decrypt
  python3 cipher_tool.py --crack                  # Brute force Caesar
"""

import argparse
import sys
import string


# ─── رنگ‌بندی ترمینال ───────────────────────────────────────────────────────
class Color:
    GREEN   = "\033[92m"
    RED     = "\033[91m"
    YELLOW  = "\033[93m"
    CYAN    = "\033[96m"
    MAGENTA = "\033[95m"
    BLUE    = "\033[94m"
    BOLD    = "\033[1m"
    RESET   = "\033[0m"


# ─── فرکانس حروف انگلیسی (برای crack) ──────────────────────────────────────
# منبع: تحلیل میلیون‌ها متن انگلیسی
ENGLISH_FREQ = {
    'e': 12.70, 't': 9.06, 'a': 8.17, 'o': 7.51, 'i': 6.97,
    'n': 6.75, 's': 6.33, 'h': 6.09, 'r': 5.99, 'd': 4.25,
    'l': 4.03, 'c': 2.78, 'u': 2.76, 'm': 2.41, 'w': 2.36,
    'f': 2.23, 'g': 2.02, 'y': 1.97, 'p': 1.93, 'b': 1.49,
    'v': 0.98, 'k': 0.77, 'j': 0.15, 'x': 0.15, 'q': 0.10,
    'z': 0.07
}


def banner():
    print(f"""
{Color.CYAN}{Color.BOLD}
   ██████╗██╗██████╗ ██╗  ██╗███████╗██████╗
  ██╔════╝██║██╔══██╗██║  ██║██╔════╝██╔══██╗
  ██║     ██║██████╔╝███████║█████╗  ██████╔╝
  ██║     ██║██╔═══╝ ██╔══██║██╔══╝  ██╔══██╗
  ╚██████╗██║██║     ██║  ██║███████╗██║  ██║
   ╚═════╝╚═╝╚═╝     ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝
{Color.RESET}
{Color.YELLOW}           Xerxes Bytes — Cipher Tool v1.0{Color.RESET}
{Color.CYAN}        Caesar Cipher  ·  Vigenere Cipher{Color.RESET}
""")


# ══════════════════════════════════════════════════════
#   بخش اول: CAESAR CIPHER
# ══════════════════════════════════════════════════════

def caesar_encrypt(text: str, shift: int) -> str:
    """
    رمزگذاری Caesar

    اصل کار:
    - هر حرف رو در الفبا به اندازه shift جابجا می‌کنیم
    - مثال با shift=3:  A→D,  B→E,  Z→C
    - فرمول: (index + shift) % 26

    تاریخ: Julius Caesar از این روش برای پیام‌های نظامی استفاده می‌کرد
    امنیت: صفر — فقط ۲۵ حالت ممکن وجود داره!
    """
    result = []
    shift  = shift % 26  # normalize

    for char in text:
        if char.isalpha():
            # تشخیص uppercase/lowercase
            base = ord('A') if char.isupper() else ord('a')
            # جابجایی در الفبا با wrap-around
            encrypted = chr((ord(char) - base + shift) % 26 + base)
            result.append(encrypted)
        else:
            # کاراکترهای غیرحرفی دست نخورده می‌مانند
            result.append(char)

    return "".join(result)


def caesar_decrypt(text: str, shift: int) -> str:
    """
    رمزگشایی Caesar — فقط کافیه shift رو معکوس کنیم
    decrypt(shift) = encrypt(26 - shift)
    """
    return caesar_encrypt(text, 26 - (shift % 26))


def caesar_brute_force(ciphertext: str) -> list:
    """
    Brute Force حمله به Caesar Cipher

    چون فقط ۲۵ shift ممکنه وجود داشته باشه،
    همه رو امتحان می‌کنیم و با فرکانس حروف انگلیسی مقایسه می‌کنیم.

    روش Chi-squared:
    - فرکانس هر حرف در متن رمزگشایی‌شده رو محاسبه می‌کنیم
    - با فرکانس استاندارد انگلیسی مقایسه می‌کنیم
    - کمترین chi-squared = نزدیک‌ترین به انگلیسی = بهترین shift
    """
    results = []

    for shift in range(1, 26):
        decrypted = caesar_decrypt(ciphertext, shift)

        # محاسبه فرکانس حروف در متن رمزگشایی‌شده
        letters_only = [c.lower() for c in decrypted if c.isalpha()]
        total = len(letters_only)

        if total == 0:
            results.append((shift, decrypted, float('inf')))
            continue

        # Chi-squared score
        chi_sq = 0.0
        freq_count = {}
        for c in letters_only:
            freq_count[c] = freq_count.get(c, 0) + 1

        for letter, expected_pct in ENGLISH_FREQ.items():
            observed = freq_count.get(letter, 0)
            expected = (expected_pct / 100) * total
            if expected > 0:
                chi_sq += ((observed - expected) ** 2) / expected

        results.append((shift, decrypted, chi_sq))

    # مرتب‌سازی بر اساس chi-squared (کمتر = بهتر)
    results.sort(key=lambda x: x[2])
    return results


# ══════════════════════════════════════════════════════
#   بخش دوم: VIGENERE CIPHER
# ══════════════════════════════════════════════════════

def vigenere_encrypt(text: str, key: str) -> str:
    """
    رمزگذاری Vigenere

    اصل کار:
    - مثل Caesar ولی به جای یه shift ثابت، از یه کلمه کلید استفاده می‌کنه
    - هر حرف کلید یه shift متفاوت ایجاد می‌کنه
    - کلید به اندازه متن تکرار می‌شه (polyalphabetic)

    مثال: key="CAT" → shifts=[2,0,19,2,0,19,...]
    C=2, A=0, T=19

    تاریخ: در قرن ۱۶ توسط Blaise de Vigenère معرفی شد
    برای ۳۰۰ سال «رمز شکست‌ناپذیر» نامیده می‌شد
    در ۱۸۶۳ توسط Kasiski شکسته شد
    """
    key     = key.upper()
    key     = "".join(c for c in key if c.isalpha())

    if not key:
        raise ValueError("Key must contain at least one letter!")

    result    = []
    key_index = 0  # فقط برای حروف، نه فضا/علائم

    for char in text:
        if char.isalpha():
            base      = ord('A') if char.isupper() else ord('a')
            key_char  = key[key_index % len(key)]
            shift     = ord(key_char) - ord('A')
            encrypted = chr((ord(char) - base + shift) % 26 + base)
            result.append(encrypted)
            key_index += 1
        else:
            result.append(char)

    return "".join(result)


def vigenere_decrypt(text: str, key: str) -> str:
    """
    رمزگشایی Vigenere
    همون encrypt ولی shift رو معکوس می‌کنیم: (26 - shift) % 26
    """
    key     = key.upper()
    key     = "".join(c for c in key if c.isalpha())

    if not key:
        raise ValueError("Key must contain at least one letter!")

    result    = []
    key_index = 0

    for char in text:
        if char.isalpha():
            base      = ord('A') if char.isupper() else ord('a')
            key_char  = key[key_index % len(key)]
            shift     = ord(key_char) - ord('A')
            decrypted = chr((ord(char) - base - shift + 26) % 26 + base)
            result.append(decrypted)
            key_index += 1
        else:
            result.append(char)

    return "".join(result)


def vigenere_crack_keylen(ciphertext: str, max_keylen: int = 20) -> list:
    """
    تخمین طول کلید Vigenere با روش Index of Coincidence (IC)

    اصل:
    - اگه هر n-امین حرف رو جدا کنیم (n = طول کلید)،
      همه باهم با یه shift یکسان رمزگذاری شدن = توزیع مثل انگلیسی
    - IC برای انگلیسی ≈ 0.065
    - IC برای متن تصادفی ≈ 0.038
    """
    letters = [c.lower() for c in ciphertext if c.isalpha()]
    scores  = []

    for keylen in range(2, max_keylen + 1):
        ic_sum = 0.0
        for i in range(keylen):
            # هر n-امین حرف رو جدا کن
            group = letters[i::keylen]
            n = len(group)
            if n < 2:
                continue
            freq = {}
            for c in group:
                freq[c] = freq.get(c, 0) + 1
            # فرمول IC
            ic = sum(f * (f - 1) for f in freq.values()) / (n * (n - 1))
            ic_sum += ic

        avg_ic = ic_sum / keylen if keylen > 0 else 0
        scores.append((keylen, avg_ic))

    # مرتب‌سازی بر اساس نزدیکی به 0.065
    scores.sort(key=lambda x: abs(x[1] - 0.065))
    return scores[:5]


def vigenere_crack_key(ciphertext: str, keylen: int) -> str:
    """
    پیدا کردن کلید Vigenere با فرکانس‌یابی

    برای هر موقعیت کلید:
    - حروف متناظر رو جدا می‌کنیم
    - بهترین shift (Caesar) رو با chi-squared پیدا می‌کنیم
    - اون shift = حرف کلید در اون موقعیت
    """
    letters = [c.lower() for c in ciphertext if c.isalpha()]
    key     = []

    for i in range(keylen):
        group = letters[i::keylen]
        # برای این گروه، بهترین Caesar shift رو پیدا کن
        best_shift = 0
        best_chi   = float('inf')

        for shift in range(26):
            decrypted = caesar_decrypt("".join(group), shift)
            freq      = {}
            for c in decrypted:
                freq[c] = freq.get(c, 0) + 1

            total  = len(decrypted)
            chi_sq = 0.0
            for letter, expected_pct in ENGLISH_FREQ.items():
                observed = freq.get(letter, 0)
                expected = (expected_pct / 100) * total
                if expected > 0:
                    chi_sq += ((observed - expected) ** 2) / expected

            if chi_sq < best_chi:
                best_chi   = chi_sq
                best_shift = shift

        key.append(chr(best_shift + ord('A')))

    return "".join(key)


# ══════════════════════════════════════════════════════
#   بخش سوم: نمایش تبدیل حروف
# ══════════════════════════════════════════════════════

def show_caesar_table(shift: int):
    """نمایش جدول تبدیل Caesar"""
    print(f"\n  {Color.BOLD}Caesar Cipher Table (shift={shift}):{Color.RESET}")
    print(f"\n  Plain : ", end="")
    for c in string.ascii_uppercase:
        print(f"{Color.CYAN}{c}{Color.RESET}", end=" ")
    print(f"\n  Cipher: ", end="")
    for c in string.ascii_uppercase:
        enc = chr((ord(c) - ord('A') + shift) % 26 + ord('A'))
        print(f"{Color.YELLOW}{enc}{Color.RESET}", end=" ")
    print()


def show_vigenere_square(key: str, sample_text: str = "HELLO"):
    """نمایش Vigenere square برای نمونه"""
    key = key.upper()
    key = "".join(c for c in key if c.isalpha())
    print(f"\n  {Color.BOLD}Vigenere Encryption Steps (key={key}):{Color.RESET}\n")

    sample = sample_text.upper()[:10]
    key_index = 0

    print(f"  {'Plain':<10} {'Key':<6} {'Shift':<8} {'Cipher':<10}")
    print(f"  {'─'*35}")

    for char in sample:
        if char.isalpha():
            k     = key[key_index % len(key)]
            shift = ord(k) - ord('A')
            enc   = chr((ord(char) - ord('A') + shift) % 26 + ord('A'))
            print(
                f"  {Color.CYAN}{char:<10}{Color.RESET}"
                f"{Color.MAGENTA}{k:<6}{Color.RESET}"
                f"{Color.YELLOW}+{shift:<7}{Color.RESET}"
                f"{Color.GREEN}{enc:<10}{Color.RESET}"
            )
            key_index += 1
    print()


# ══════════════════════════════════════════════════════
#   بخش چهارم: منو تعاملی
# ══════════════════════════════════════════════════════

def interactive_caesar():
    print(f"\n{Color.CYAN}{'─'*50}{Color.RESET}")
    print(f"{Color.BOLD}  CAESAR CIPHER{Color.RESET}")
    print(f"{Color.CYAN}{'─'*50}{Color.RESET}\n")

    print(f"  {Color.GREEN}1{Color.RESET}  Encrypt")
    print(f"  {Color.YELLOW}2{Color.RESET}  Decrypt")
    print(f"  {Color.RED}3{Color.RESET}  Crack (brute force all 25 shifts)")
    print(f"  {Color.CYAN}4{Color.RESET}  Show cipher table\n")

    choice = input("  Choice: ").strip()

    if choice == "4":
        try:
            shift = int(input("  Shift (1-25): ").strip())
        except ValueError:
            shift = 3
        show_caesar_table(shift)
        return

    text = input("\n  Enter text: ").strip()
    if not text:
        print(f"  {Color.RED}Empty input.{Color.RESET}")
        return

    if choice == "3":
        print(f"\n  {Color.BOLD}Brute Force Results (sorted by likelihood):{Color.RESET}\n")
        results = caesar_brute_force(text)

        print(f"  {'Rank':<6} {'Shift':<8} {'Chi²':<10} {'Decrypted'}")
        print(f"  {'─'*65}")

        for rank, (shift, decrypted, chi_sq) in enumerate(results[:10], 1):
            preview = decrypted[:40] + ("..." if len(decrypted) > 40 else "")
            color   = Color.GREEN if rank == 1 else Color.RESET
            print(
                f"  {color}{rank:<6}{shift:<8}{chi_sq:<10.2f}{preview}{Color.RESET}"
            )

        print(f"\n  {Color.GREEN}Most likely: shift={results[0][0]}{Color.RESET}")
        print(f"  {Color.GREEN}Plaintext  : {results[0][1]}{Color.RESET}\n")
        return

    try:
        shift = int(input("  Shift (1-25): ").strip())
    except ValueError:
        print(f"  {Color.RED}Invalid shift.{Color.RESET}")
        return

    if choice == "1":
        result = caesar_encrypt(text, shift)
        label  = "Encrypted"
    else:
        result = caesar_decrypt(text, shift)
        label  = "Decrypted"

    show_caesar_table(shift)
    print(f"  Input    : {Color.CYAN}{text}{Color.RESET}")
    print(f"  Shift    : {Color.YELLOW}{shift}{Color.RESET}")
    print(f"  {label:<9}: {Color.GREEN}{result}{Color.RESET}\n")


def interactive_vigenere():
    print(f"\n{Color.CYAN}{'─'*50}{Color.RESET}")
    print(f"{Color.BOLD}  VIGENERE CIPHER{Color.RESET}")
    print(f"{Color.CYAN}{'─'*50}{Color.RESET}\n")

    print(f"  {Color.GREEN}1{Color.RESET}  Encrypt")
    print(f"  {Color.YELLOW}2{Color.RESET}  Decrypt")
    print(f"  {Color.RED}3{Color.RESET}  Crack (frequency analysis)")
    print(f"  {Color.CYAN}4{Color.RESET}  Show encryption steps\n")

    choice = input("  Choice: ").strip()

    text = input("\n  Enter text: ").strip()
    if not text:
        print(f"  {Color.RED}Empty input.{Color.RESET}")
        return

    if choice == "3":
        print(f"\n  {Color.BOLD}Step 1 — Estimating key length (Index of Coincidence):{Color.RESET}\n")
        keylens = vigenere_crack_keylen(text)

        print(f"  {'Rank':<6} {'Key Length':<12} {'IC Score':<12} {'Distance from 0.065'}")
        print(f"  {'─'*50}")
        for rank, (kl, ic) in enumerate(keylens, 1):
            dist  = abs(ic - 0.065)
            color = Color.GREEN if rank == 1 else Color.RESET
            print(f"  {color}{rank:<6}{kl:<12}{ic:<12.4f}{dist:.4f}{Color.RESET}")

        best_keylen = keylens[0][0]
        print(f"\n  {Color.GREEN}Most likely key length: {best_keylen}{Color.RESET}")

        print(f"\n  {Color.BOLD}Step 2 — Finding key using frequency analysis:{Color.RESET}")
        cracked_key = vigenere_crack_key(text, best_keylen)
        print(f"  {Color.GREEN}Estimated key: {cracked_key}{Color.RESET}")

        print(f"\n  {Color.BOLD}Step 3 — Decrypted text:{Color.RESET}")
        decrypted = vigenere_decrypt(text, cracked_key)
        print(f"  {Color.GREEN}{decrypted[:200]}{Color.RESET}\n")
        return

    key = input("  Key (letters only): ").strip()
    if not key:
        print(f"  {Color.RED}Empty key.{Color.RESET}")
        return

    if choice == "4":
        show_vigenere_square(key, text)
        return

    try:
        if choice == "1":
            result = vigenere_encrypt(text, key)
            label  = "Encrypted"
        else:
            result = vigenere_decrypt(text, key)
            label  = "Decrypted"
    except ValueError as e:
        print(f"  {Color.RED}Error: {e}{Color.RESET}")
        return

    show_vigenere_square(key, text)
    print(f"  Input    : {Color.CYAN}{text}{Color.RESET}")
    print(f"  Key      : {Color.MAGENTA}{key.upper()}{Color.RESET}")
    print(f"  {label:<9}: {Color.GREEN}{result}{Color.RESET}\n")


def main_menu():
    print(f"\n{Color.CYAN}{'─'*50}{Color.RESET}")
    print(f"  {Color.BOLD}Choose a cipher:{Color.RESET}\n")
    print(f"  {Color.GREEN}1{Color.RESET}  Caesar Cipher")
    print(f"  {Color.CYAN}2{Color.RESET}  Vigenere Cipher")
    print(f"  {Color.RED}0{Color.RESET}  Exit")
    print(f"{Color.CYAN}{'─'*50}{Color.RESET}\n")

    choice = input("  Choice: ").strip()

    if choice == "1":
        interactive_caesar()
    elif choice == "2":
        interactive_vigenere()
    elif choice == "0":
        print(f"\n  {Color.CYAN}Goodbye — keep learning cryptography!{Color.RESET}\n")
        sys.exit(0)
    else:
        print(f"  {Color.RED}Invalid choice.{Color.RESET}")


def main():
    banner()

    parser = argparse.ArgumentParser(
        description="Caesar + Vigenere Cipher Tool — Xerxes Bytes"
    )
    parser.add_argument("--caesar",   action="store_true", help="Use Caesar cipher")
    parser.add_argument("--vigenere", action="store_true", help="Use Vigenere cipher")
    parser.add_argument("--crack",    action="store_true", help="Crack Caesar (brute force)")
    parser.add_argument("-e", "--encrypt", action="store_true", help="Encrypt mode")
    parser.add_argument("-d", "--decrypt", action="store_true", help="Decrypt mode")
    parser.add_argument("-s", "--shift",   type=int, default=3,  help="Caesar shift (default: 3)")
    parser.add_argument("-k", "--key",     type=str,             help="Vigenere key")
    parser.add_argument("-t", "--text",    type=str,             help="Input text")

    args = parser.parse_args()

    # ─── حالت CLI مستقیم ──────────────────────────────────────────────────────
    if args.caesar or args.vigenere or args.crack:

        text = args.text or input(f"  {Color.YELLOW}Enter text: {Color.RESET}").strip()

        if args.crack:
            print(f"\n  {Color.BOLD}Brute Force Caesar:{Color.RESET}\n")
            results = caesar_brute_force(text)
            for rank, (shift, dec, chi) in enumerate(results[:5], 1):
                print(f"  {rank}. shift={shift:<4} → {Color.GREEN}{dec[:50]}{Color.RESET}")
            return

        if args.caesar:
            if args.encrypt:
                result = caesar_encrypt(text, args.shift)
                print(f"\n  {Color.GREEN}Encrypted: {result}{Color.RESET}\n")
            elif args.decrypt:
                result = caesar_decrypt(text, args.shift)
                print(f"\n  {Color.GREEN}Decrypted: {result}{Color.RESET}\n")
            else:
                print(f"  {Color.RED}Use -e or -d{Color.RESET}")

        elif args.vigenere:
            if not args.key:
                print(f"  {Color.RED}Vigenere requires --key{Color.RESET}")
                return
            if args.encrypt:
                result = vigenere_encrypt(text, args.key)
                print(f"\n  {Color.GREEN}Encrypted: {result}{Color.RESET}\n")
            elif args.decrypt:
                result = vigenere_decrypt(text, args.key)
                print(f"\n  {Color.GREEN}Decrypted: {result}{Color.RESET}\n")
            else:
                print(f"  {Color.RED}Use -e or -d{Color.RESET}")
    else:
        # ─── منو تعاملی ───────────────────────────────────────────────────────
        main_menu()


if __name__ == "__main__":
    main()
