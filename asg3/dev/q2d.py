# Assignment 3, Question 2d
# Implement your answer here

# ask the user for the shift, the input file and the output file
shift = int(input("Please enter the number of position shift: "))
in_path = input("Please enter the path of the input encrypted file: ")
out_path = input("Please enter the path of the output decrypted file: ")

# read the encrypted file
text = open(in_path, encoding="utf-8").read()

# decrypt letter by letter: every letter moves forward in the alphabet by shift
# non letter characters stay unchanged and the case is kept
decrypted = ""
for ch in text:
    if "a" <= ch <= "z":
        decrypted = decrypted + chr((ord(ch) - ord("a") + shift) % 26 + ord("a"))
    elif "A" <= ch <= "Z":
        decrypted = decrypted + chr((ord(ch) - ord("A") + shift) % 26 + ord("A"))
    else:
        decrypted = decrypted + ch

# write the decrypted text into the output file
result = open(out_path, "w", encoding="utf-8")
result.write(decrypted)
result.close()
