import os
from initialization import initialization
from compare_papers import compare_papers

data = [f for f in os.listdir('data') if f.lower().endswith('.txt')]
PDF = "input.pdf"
# summary1 = initialization(PDF)

with open("input.txt", "r", encoding="utf-8") as input_file:
    summary1 = input_file.read()

for f in data:
    with open(f"data/{f}", "r", encoding="utf-8") as file:
        response = compare_papers(summary1, file.read())
    with open(f"output.txt", "a", encoding="utf-8") as out_file:
        out_file.write(f"Comparison with {f}:\n")
        out_file.write(response + "\n\n")