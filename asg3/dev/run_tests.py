# One-click automated self-tests for asg3.
# Run from the asg3 folder with:  python dev/run_tests.py
# Every question script is fed its inputs through stdin (like piping in bash)
# and the printed output / written files are compared with expected values.

import os
import subprocess
import sys

DEV = os.path.dirname(os.path.abspath(__file__))
ASG3 = os.path.dirname(DEV)
TMP = os.path.join(DEV, "tmp_test")
PYTHON = sys.executable

failures = []


def check(name, ok, detail=""):
    if ok:
        print("PASS  " + name)
    else:
        print("FAIL  " + name)
        print("      -> " + detail)
        failures.append(name)


def run(script, stdin_text):
    proc = subprocess.run([PYTHON, script], input=stdin_text,
                          capture_output=True, text=True, encoding="utf-8")
    return proc


# reference implementation used only by the tests (same rule as the assignment:
# with shift 4 a plaintext E becomes a ciphertext A)
def cipher_of(text, shift):
    out = ""
    for ch in text:
        if "a" <= ch <= "z":
            out = out + chr((ord(ch) - ord("a") - shift) % 26 + ord("a"))
        elif "A" <= ch <= "Z":
            out = out + chr((ord(ch) - ord("A") - shift) % 26 + ord("A"))
        else:
            out = out + ch
    return out


SAMPLE = "The quick brown fox jumps over the lazy dog."
CIPHER = "Pda mqeyg xnksj bkt fqilo kran pda hwvu zkc."

os.makedirs(TMP, exist_ok=True)

# ---------- Q1 ----------
q1_file = os.path.join(TMP, "q1_sample.txt")
content = "Hello, World! 123\nPython rocks... ABC abc Z\n"
with open(q1_file, "w", encoding="utf-8") as f:
    f.write(content)

proc = run(os.path.join(DEV, "q1.py"), q1_file + "\n")
expected = ["The frequency of English alphabet:"]
low = content.lower()
for letter in "abcdefghijklmnopqrstuvwxyz":
    expected.append(letter + ": " + str(low.count(letter)))
out = proc.stdout.replace("\r\n", "\n")
if out.startswith("Please enter the path of the text file: "):
    out = out[len("Please enter the path of the text file: "):]
got = "\n".join(expected) + "\n"
check("Q1 all 26 letter counts (mixed case, digits, punctuation)",
      proc.returncode == 0 and out == got,
      "returncode=" + str(proc.returncode) + " stdout=" + repr(proc.stdout))

# ---------- Q2a ----------
proc = run(os.path.join(DEV, "q2a.py"), "4\n" + SAMPLE + "\n")
expected_out = ("Please enter the number of position shift: "
                "Please enter the plaintext message: "
                "The encrypted message is: " + CIPHER + "\n")
check("Q2a assignment sample: shift 4 gives the exact expected ciphertext",
      proc.returncode == 0 and proc.stdout == expected_out,
      "stdout=" + repr(proc.stdout))

# case is kept: ABC -> WXY
proc = run(os.path.join(DEV, "q2a.py"), "4\nABC abc Z\n")
check("Q2a case kept (ABC abc Z -> WXY wxy V)",
      proc.stdout.endswith("The encrypted message is: WXY wxy V\n"),
      "stdout=" + repr(proc.stdout))

# non letters stay unchanged
plain = "Hello, World! 123"
proc = run(os.path.join(DEV, "q2a.py"), "4\n" + plain + "\n")
check("Q2a non letters kept (digits, punctuation, spaces)",
      proc.stdout.endswith("The encrypted message is: " + cipher_of(plain, 4) + "\n"),
      "stdout=" + repr(proc.stdout))

# big shift wraps around: 30 behaves like 4
p30 = run(os.path.join(DEV, "q2a.py"), "30\n" + SAMPLE + "\n")
p04 = run(os.path.join(DEV, "q2a.py"), "4\n" + SAMPLE + "\n")
check("Q2a big shift wrap (shift 30 == shift 4)",
      p30.stdout == p04.stdout
      and p30.stdout.endswith("The encrypted message is: " + CIPHER + "\n"),
      "stdout30=" + repr(p30.stdout) + " stdout4=" + repr(p04.stdout))

# ---------- Q2c ----------
proc = run(os.path.join(DEV, "q2c.py"), "4\n" + CIPHER + "\n")
expected_out = ("Please enter the number of position shift: "
                "Please enter the encrypted message: "
                "The decrypted message is: " + SAMPLE + "\n")
check("Q2c decrypt of the sample ciphertext restores the original sentence",
      proc.returncode == 0 and proc.stdout == expected_out,
      "stdout=" + repr(proc.stdout))

# ---------- Q2b and Q2d (file roundtrip) ----------
plain_file = os.path.join(TMP, "plain.txt")
cipher_file = os.path.join(TMP, "cipher.txt")
decrypted_file = os.path.join(TMP, "decrypted.txt")
text = SAMPLE + "\nABC abc Z 123,?! xXxY\n"
with open(plain_file, "w", encoding="utf-8") as f:
    f.write(text)

proc = run(os.path.join(DEV, "q2b.py"),
           "4\n" + plain_file + "\n" + cipher_file + "\n")
prompts_b = ("Please enter the number of position shift: "
             "Please enter the path of the input plaintext file: "
             "Please enter the path of the output encrypted file: ")
with open(cipher_file, encoding="utf-8") as f:
    cipher_content = f.read()
check("Q2b output file content equals the expected ciphertext",
      proc.returncode == 0 and cipher_content == cipher_of(text, 4),
      "file=" + repr(cipher_content))
check("Q2b prints no extra output (prompts only)",
      proc.stdout == prompts_b,
      "stdout=" + repr(proc.stdout))

proc = run(os.path.join(DEV, "q2d.py"),
           "4\n" + cipher_file + "\n" + decrypted_file + "\n")
prompts_d = ("Please enter the number of position shift: "
             "Please enter the path of the input encrypted file: "
             "Please enter the path of the output decrypted file: ")
with open(decrypted_file, encoding="utf-8") as f:
    decrypted_content = f.read()
check("Q2d roundtrip: decrypted file equals the original plaintext",
      proc.returncode == 0 and decrypted_content == text,
      "file=" + repr(decrypted_content))
check("Q2d prints no extra output (prompts only)",
      proc.stdout == prompts_d,
      "stdout=" + repr(proc.stdout))

print("")
if failures:
    print(str(len(failures)) + " test(s) FAILED: " + ", ".join(failures))
    sys.exit(1)
print("All tests PASSED.")
