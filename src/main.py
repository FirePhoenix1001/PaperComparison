import os
from initialization import initialization
from compare_papers import compare_papers

data = [f for f in os.listdir('data') if f.lower().endswith('.txt')]
for f in os.listdir('.'):
    if f.lower().endswith('.pdf'):
        PDF = f
        break 

# summary1 = str(initialization(PDF))
# with open("input.txt", "w", encoding="utf-8") as input_file:
#     input_file.write(summary1)


with open("input.txt", "r", encoding="utf-8") as input_file:
    summary1 = input_file.read()

for f in data:
    if f == "The Ring-LWE problem in lattice-based cryptography： the case of twisted embeddings.txt":
        with open(f"data/{f}", "r", encoding="utf-8") as file:
            response = compare_papers(summary1, file.read())
        with open(f"output.txt", "a", encoding="utf-8") as out_file:
            out_file.write(f"Comparison with {f}:\n")
            out_file.write(response + "\n\n")