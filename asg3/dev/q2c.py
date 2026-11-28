# Assignment 3, Question 2c
# Implement your answer here

# ask the user for the number of position shift and the encrypted message
shift = int(input("Please enter the number of position shift: "))
message = input("Please enter the encrypted message: ")

# decrypt letter by letter: every letter moves forward in the alphabet by shift
# non letter characters stay unchanged and the case is kept
decrypted = ""
for ch in message:
    if "a" <= ch <= "z":
        decrypted = decrypted + chr((ord(ch) - ord("a") + shift) % 26 + ord("a"))
    elif "A" <= ch <= "Z":
        decrypted = decrypted + chr((ord(ch) - ord("A") + shift) % 26 + ord("A"))
    else:
        decrypted = decrypted + ch

print("The decrypted message is: " + decrypted)
