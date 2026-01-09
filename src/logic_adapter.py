import os
import json
import gemini  # 確保共用同一個 client 實體
from initialization import initialization
from compare_papers import compare_papers

def process_initialization(pdf_dir, out_dir, api_key_content, model_name, log_func, progress_func):
    """
    對應 GUI 2. 初始化: 將 PDF 批次轉換為 JSON 摘要
    """
    try:
        # 1. 初始化底層 Gemini 設定
        log_func(f"🔑 正在初始化 Gemini API ({model_name})...")
        gemini.setup_gemini(api_key_content, model_name, log_func)

        if gemini.client is None:
            log_func("❌ 初始化失敗，請檢查 API Key。")
            return

        if not os.path.exists(out_dir):
            os.makedirs(out_dir)

        # 2. 獲取檔案清單
        pdf_files = [f for f in os.listdir(pdf_dir) if f.lower().endswith('.pdf')]
        total = len(pdf_files)
        
        if total == 0:
            log_func(f"⚠️ 在 {pdf_dir} 中找不到 PDF 檔案。")
            return

        progress_func(0)
        for i, f in enumerate(pdf_files):
            pdf_path = os.path.join(pdf_dir, f)
            base_name = os.path.splitext(f)[0]
            output_path = os.path.join(out_dir, f"{base_name}.json")

            if os.path.exists(output_path):
                log_func(f"⏭️ [跳過] {f} (摘要已存在)")
            else:
                log_func(f"🔄 [處理中] {f}...")
                try:
                    result_json = initialization(pdf_path)
                    with open(output_path, "w", encoding="utf-8") as file:
                        file.write(result_json)
                    log_func(f"✅ [完成] {f}")
                except Exception as e:
                    log_func(f"❌ [失敗] {f}: {e}")

            progress_func((i + 1) / total)
        
        log_func("\n🎉 初始化任務完成！")

    except Exception as e:
        log_func(f"🚨 發生嚴重錯誤: {e}")


def process_comparison_gui(target_pdf, db_dir, api_key_content, model_name, log_func, progress_func, table_func):
    """
    對應 GUI 1. 論文比對: 直接將結果填入表格，不產生額外檔案
    """
    try:
        # 1. 初始化底層 Gemini 設定
        log_func(f"🔑 正在啟動比對引擎 ({model_name})...")
        gemini.setup_gemini(api_key_content, model_name, log_func)

        if gemini.client is None:
            log_func("❌ 報錯：Gemini 尚未初始化，請檢查 Key。")
            return

        # 2. 即時分析目標論文 (依要求不產生快取檔)
        if not target_pdf or not os.path.exists(target_pdf):
            log_func("❌ 錯誤：請先選擇目標 PDF 檔案。")
            return

        log_func(f"🤖 正在分析目標論文: {os.path.basename(target_pdf)}...")
        try:
            target_summary = initialization(target_pdf)
        except Exception as e:
            log_func(f"❌ 無法解析目標論文: {e}")
            return

        # 3. 讀取資料庫中的摘要檔
        if not os.path.exists(db_dir):
            log_func(f"❌ 錯誤：找不到資料夾 {db_dir}")
            return

        data_files = [f for f in os.listdir(db_dir) if f.lower().endswith(('.json', '.txt'))]
        total = len(data_files)
        
        if total == 0:
            log_func(f"⚠️ {db_dir} 中沒有摘要檔，請先執行初始化。")
            return

        progress_func(0)
        log_func(f"📂 開始比對 {total} 份數據...")

        # 4. 迴圈比對任務
        for i, f in enumerate(data_files):
            log_func(f"⚔️ [{i+1}/{total}] 正在比對: {f}...")
            
            try:
                db_file_path = os.path.join(db_dir, f)
                with open(db_file_path, "r", encoding="utf-8") as file:
                    db_summary = file.read()
                
                # 執行 AI 比對並獲得 JSON 字串
                res_json_str = compare_papers(target_summary, db_summary)
                
                # 解析 JSON 並傳送給 GUI 表格 (table_func)
                try:
                    res_data = json.loads(res_json_str)
                    res_data["filename"] = f  # 補上檔名供表格顯示
                    table_func(res_data)      # 呼叫 GUI 裡的 add_to_table
                except Exception:
                    log_func(f"⚠️ {f} 的回傳格式非合法 JSON，已記錄於 Log。")
                    log_func(f"原始內容: {res_json_str[:100]}...")

            except Exception as e:
                log_func(f"❌ 檔案 {f} 處理出錯: {e}")

            progress_func((i + 1) / total)

        log_func("\n🎉 比對分析完成，請查看上方表格結果。")

    except Exception as e:
        log_func(f"🚨 比對過程發生崩潰: {e}")