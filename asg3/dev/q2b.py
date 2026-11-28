# Assignment 3, Question 2b
# Implement your answer here

# ask the user for the shift, the input file and the output file
shift = int(input("Please enter the number of position shift: "))
in_path = input("Please enter the path of the input plaintext file: ")
out_path = input("Please enter the path of the output encrypted file: ")

# read the plaintext file
text = open(in_path, encoding="utf-8").read()

# encrypt letter by letter: every letter moves back in the alphabet by shift
# non letter characters stay unchanged and the case is kept
encrypted = ""
for ch in text:
    if "a" <= ch <= "z":
        encrypted = encrypted + chr((ord(ch) - ord("a") - shift) % 26 + ord("a"))
    elif "A" <= ch <= "Z":
        encrypted = encrypted + chr((ord(ch) - ord("A") - shift) % 26 + ord("A"))
    else:
        encrypted = encrypted + ch

# write the encrypted text into the output file
result = open(out_path, "w", encoding="utf-8")
result.write(encrypted)
result.close()
