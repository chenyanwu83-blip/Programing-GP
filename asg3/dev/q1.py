# Assignment 3, Question 1
# Implement your answer here

# ask the user for the path of the text file
path = input("Please enter the path of the text file: ")

# read the whole file and change all letters to lower case
text = open(path, encoding="utf-8").read()
text = text.lower()

# print the frequency of every letter from a to z
print("The frequency of English alphabet:")
for letter in "abcdefghijklmnopqrstuvwxyz":
    count = text.count(letter)
    print(letter + ": " + str(count))
