import os
from initialization import initialization

pdf = [f for f in os.listdir('PDF') if f.lower().endswith('.pdf')]

for f in pdf:
    # print(f"PDF/{f}")
    initialization(f"PDF/{f}")