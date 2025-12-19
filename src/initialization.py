import os
from gemini import initialization_gemini
prompt = r""""Please organize the content of this paper into the following JSON format：

{
  "motivation": "...",
  "method": "...",
  "contributions": [ "..." ],
  "experiments": {
    "setup": "...",
    "baseline": "...",
    "metrics": "...",
    "key_results": "..."
  },
  "conclusion": "..."
}

You must not fabricate, hallucinate, or infer any information from the paper.
For any field that is not explicitly stated in the paper, output null."""

def initialization(pdf_path):
  with open(pdf_path, "rb") as f:
    pdf = f.read()
  
  response = initialization_gemini(prompt, pdf)
  
  base_name = os.path.splitext(os.path.basename(pdf_path))[0]  
  with open(f"data/{base_name}.txt", "w", encoding="utf-8") as file:
    file.write(response)
    
  return response