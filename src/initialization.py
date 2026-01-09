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

import os
import re
import gemini  # 統一導入模組，確保全域變數 client 一致

def clean_json_text(text):
    """ 清洗 Markdown 標籤，保留純 JSON 字串 """
    if not text: return ""
    text = re.sub(r"^```[a-zA-Z]*\n", "", text.strip())
    text = re.sub(r"\n```$", "", text.strip())
    return text

def initialization(pdf_path):
    """ 
    執行 PDF 解析與摘要 
    """
    if not os.path.exists(pdf_path):
        raise FileNotFoundError(f"找不到 PDF 檔案: {pdf_path}")
        
    # 讀取檔案
    with open(pdf_path, "rb") as f:
        pdf_bytes = f.read()
    
    # 呼叫 gemini 模組內部的初始化函式
    response = gemini.initialization_gemini(prompt, pdf_bytes)
    
    return clean_json_text(response)