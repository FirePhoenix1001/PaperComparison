import os
from initialization import initialization

pdf = [f for f in os.listdir('PDF') if f.lower().endswith('.pdf')]

for f in pdf:
    # print(f"PDF/{f}")
    base_name = os.path.splitext(os.path.basename(f"PDF/{f}"))[0]
    response = initialization(f"PDF/{f}")  
    with open(f"data/{base_name}.txt", "w", encoding="utf-8") as file:
        file.write(response)