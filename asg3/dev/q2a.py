# Assignment 3, Question 2a
# Implement your answer here

# ask the user for the number of position shift and the plaintext message
shift = int(input("Please enter the number of position shift: "))
message = input("Please enter the plaintext message: ")

# encrypt letter by letter: every letter moves back in the alphabet by shift
# non letter characters stay unchanged and the case is kept
encrypted = ""
for ch in message:
    if "a" <= ch <= "z":
        encrypted = encrypted + chr((ord(ch) - ord("a") - shift) % 26 + ord("a"))
    elif "A" <= ch <= "Z":
        encrypted = encrypted + chr((ord(ch) - ord("A") - shift) % 26 + ord("A"))
    else:
        encrypted = encrypted + ch

print("The encrypted message is: " + encrypted)
