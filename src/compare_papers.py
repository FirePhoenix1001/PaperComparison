from gemini import compare_gemini

template = """
<paper1>
{summary1}
</paper1>

<paper2>
{summary2}
</paper2>

You are an expert in academic comparative analysis for cryptography and computer science research papers.

I will provide two structured outlines...

Output format (JSON only):

{{
  "similarity_scores": {{
    "motivation": 0,
    "methodology": 0,
    "contributions": 0,
    "experiments": 0,
    "overall": 0
  }},
  "overlap": ["..."],
  "differences": ["..."],
  "summary": "..."
}}
"""

def compare_papers(summary1: str, summary2: str):
    prompt = template.format(summary1=summary1, summary2=summary2)
    response = compare_gemini(prompt)
    return response