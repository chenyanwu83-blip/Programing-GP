# Build the final notebook asg3/asg3.ipynb from the tested dev scripts.
# The notebook is only generated, never executed (it contains input() calls).

import os
import nbformat as nbf

DEV = os.path.dirname(os.path.abspath(__file__))
ASG3 = os.path.dirname(DEV)

SCRIPTS = ["q1.py", "q2a.py", "q2b.py", "q2c.py", "q2d.py"]

nb = nbf.v4.new_notebook()

# first cell: student information
nb.cells.append(nbf.v4.new_code_cell(
    "# Student Name: Type your name here\n"
    "# Student ID: Type your student ID here"))

# one code cell per question, copied character by character from dev scripts
for name in SCRIPTS:
    with open(os.path.join(DEV, name), encoding="utf-8") as f:
        source = f.read()
    nb.cells.append(nbf.v4.new_code_cell(source))

nbf.validate(nb)

out_path = os.path.join(ASG3, "asg3.ipynb")
with open(out_path, "w", encoding="utf-8") as f:
    nbf.write(nb, f)

print("notebook written and validated: " + out_path)
print("cells: " + str(len(nb.cells)))
