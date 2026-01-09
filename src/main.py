import os
import json
import pandas as pd
from gemini import setup_gemini
from initialization import initialization
from compare_papers import compare_papers

# ================= 設定區 (手動填寫) =================
# 支援 "名稱:Key" 格式，或純 Key
MY_KEYS = """
"""
MODEL_NAME = "gemini-2.5-flash"

# 路徑設定
PDF_SOURCE_DIR = "PDF"    # 存放原始 PDF 的地方
DATA_DIR = "data"         # 存放生成摘要的地方
TARGET_PDF = "target.pdf" # 你要拿來跟別人比的那篇論文
RESULTS_DIR = "results" # 新增：存放比對結果的資料夾
# ===================================================

def run_batch_initialization():
    """批次將 PDF 轉成 JSON 摘要"""
    print("\n--- [階段 1] 開始初始化 PDF ---")
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)

    pdfs = [f for f in os.listdir(PDF_SOURCE_DIR) if f.lower().endswith('.pdf')]
    for i, f in enumerate(pdfs):
        pdf_path = os.path.join(PDF_SOURCE_DIR, f)
        out_path = os.path.join(DATA_DIR, f"{os.path.splitext(f)[0]}.json")
        
        if os.path.exists(out_path):
            print(f"[{i+1}/{len(pdfs)}] 跳過: {f} (已存在)")
            continue
            
        print(f"[{i+1}/{len(pdfs)}] 處理中: {f}...")
        try:
            res = initialization(pdf_path)
            with open(out_path, "w", encoding="utf-8") as file:
                file.write(res)
        except Exception as e:
            print(f"❌ 錯誤 {f}: {e}")

def run_batch_comparison():
    print("\n--- [階段 2] 開始論文比對 ---")
    
    # 1. 確保結果資料夾存在
    if not os.path.exists(RESULTS_DIR):
        os.makedirs(RESULTS_DIR)

    # 2. 處理 Target 摘要快取 (沿用你上一段的需求)
    target_cache_path = "target_cache.json"
    if os.path.exists(target_cache_path):
        with open(target_cache_path, "r", encoding="utf-8") as f:
            target_summary = f.read()
    else:
        print(f"🤖 正在分析目標論文: {TARGET_PDF}")
        target_summary = initialization(TARGET_PDF)
        with open(target_cache_path, "w", encoding="utf-8") as f:
            f.write(target_summary)

    # 3. 讀取待比對的資料
    data_files = [f for f in os.listdir(DATA_DIR) if f.lower().endswith(('.json', '.txt'))]
    all_rows = [] # 用於產生 Excel

    for i, f in enumerate(data_files):
        print(f"[{i+1}/{len(data_files)}] 正在比對: {f}")
        
        # 定義這一份比對結果要存放在哪裡
        result_json_path = os.path.join(RESULTS_DIR, f"compare_with_{f}")

        try:
            with open(os.path.join(DATA_DIR, f), "r", encoding="utf-8") as file:
                db_summary = file.read()
            
            # 呼叫 AI 比對
            res_json_str = compare_papers(target_summary, db_summary)
            
            # --- 【關鍵修改：完整保存 JSON 內容】 ---
            # 直接把 AI 回傳的清洗後字串存成檔案，這就是你要的「保存結果」
            with open(result_json_path, "w", encoding="utf-8") as out_f:
                out_f.write(res_json_str)
            # ---------------------------------------

            # 為了之後產生 Excel，我們還是要把內容轉成字典
            res_data = json.loads(res_json_str)
            
            row = {
                "Filename": f,
                "Overall Score": res_data.get("overall_score", 0),
                "Explanation": res_data.get("brief_explanation", ""),
            }
            # 展開各段落分數
            scores = res_data.get("segment_scores", {})
            if isinstance(scores, dict):
                row.update(scores)
            
            all_rows.append(row)

        except Exception as e:
            print(f"❌ 處理 {f} 時失敗: {e}")

    # 4. 產生 Excel
    if all_rows:
        df = pd.DataFrame(all_rows).sort_values(by="Overall Score", ascending=False)
        df.to_excel("final_comparison_report.xlsx", index=False)
        print(f"\n✨ 比對完成！")
        print(f"📁 原始 JSON 內容已保存在: {RESULTS_DIR}/")
        print(f"📊 彙整報表已儲存至: final_comparison_report.xlsx")
        
if __name__ == "__main1__":
    # 第一步：呼叫 setup_gemini (模擬 GUI 傳入 Key 和模型)
    setup_gemini(
        key_content=MY_KEYS, 
        model=MODEL_NAME, 
        log_callback=print # 直接讓 Gemini 把 log 印在終端機
    )

    # 第二步：執行你想要的功能
    # 你可以只跑其中一個，或是兩個都跑
    # run_batch_initialization()
    run_batch_comparison()
    
else:
    from gui import GeminiSystemApp
    app = GeminiSystemApp()
    app.mainloop()