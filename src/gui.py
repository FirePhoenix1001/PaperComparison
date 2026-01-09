import customtkinter as ctk
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import os
import subprocess
import winreg
import threading
import logic_adapter

# ==========================================
# 1. 彈出式輔助視窗 (定義在主程式上方)
# ==========================================

class EnvVarWindow(ctk.CTkToplevel):
    """ 環境變數設定視窗 """
    def __init__(self, parent, on_save_callback):
        super().__init__(parent)
        self.title("🌐 設定環境變數 API Key")
        self.geometry("500x250")
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()
        self.focus_set()
        self.on_save_callback = on_save_callback

        ctk.CTkLabel(self, text="設定系統環境變數 (GEMINI_API_KEY)", font=("微軟正黑體", 16, "bold")).pack(pady=(20, 10))
        ctk.CTkLabel(self, text="留空並儲存即可「完全刪除」此變數。", font=("微軟正黑體", 12), text_color="gray").pack(pady=(0, 20))

        input_frame = ctk.CTkFrame(self, fg_color="transparent")
        input_frame.pack(fill="x", padx=20)

        self.is_hidden = True
        current_env = os.environ.get("GEMINI_API_KEY") or ""

        self.key_entry = ctk.CTkEntry(input_frame, width=350, placeholder_text="請貼上 API Key", show="•")
        self.key_entry.pack(side="left", fill="x", expand=True, padx=5)
        self.key_entry.insert(0, current_env)

        self.eye_btn = ctk.CTkButton(input_frame, text="👁", width=40, fg_color="#555555", command=self.toggle_visibility)
        self.eye_btn.pack(side="left", padx=5)

        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=30)
        ctk.CTkButton(btn_frame, text="確認設定", width=120, command=self.save_env).pack(side="right", padx=5)
        ctk.CTkButton(btn_frame, text="取消", width=80, fg_color="gray", command=self.destroy).pack(side="right", padx=5)

    def toggle_visibility(self):
        self.is_hidden = not self.is_hidden
        self.key_entry.configure(show="•" if self.is_hidden else "")
        self.eye_btn.configure(fg_color="#555555" if self.is_hidden else "#2CC985")

    def save_env(self):
        key = self.key_entry.get().strip()
        if not key:
            if "GEMINI_API_KEY" in os.environ: del os.environ["GEMINI_API_KEY"]
            try: subprocess.run(r'REG DELETE "HKCU\Environment" /V GEMINI_API_KEY /F', shell=True, capture_output=True)
            except: pass
            messagebox.showinfo("提示", "已清除環境變數。")
        else:
            os.environ["GEMINI_API_KEY"] = key
            try: subprocess.run(f'setx GEMINI_API_KEY "{key}"', shell=True, capture_output=True)
            except: pass
        self.on_save_callback()
        self.destroy()

class APIKeyRow(ctk.CTkFrame):
    """ 單一列 Key 管理元件 (含眼睛按鈕) """
    def __init__(self, parent, name_val="", key_val="", delete_command=None):
        super().__init__(parent, fg_color="transparent")
        self.pack(fill="x", pady=2)
        
        self.name_entry = ctk.CTkEntry(self, width=110, placeholder_text="名稱")
        self.name_entry.pack(side="left", padx=(0, 5))
        if name_val: self.name_entry.insert(0, name_val)
            
        self.is_hidden = True
        self.key_entry = ctk.CTkEntry(self, width=260, placeholder_text="API Key", show="•")
        self.key_entry.pack(side="left", fill="x", expand=True, padx=5)
        if key_val: self.key_entry.insert(0, key_val)

        self.eye_btn = ctk.CTkButton(self, text="👁", width=35, fg_color="#555555", command=self.toggle_visibility)
        self.eye_btn.pack(side="left", padx=2)
            
        ctk.CTkButton(self, text="❌", width=35, fg_color="#FF5555", command=lambda: delete_command(self)).pack(side="right")

    def toggle_visibility(self):
        self.is_hidden = not self.is_hidden
        self.key_entry.configure(show="•" if self.is_hidden else "")
        self.eye_btn.configure(fg_color="#555555" if self.is_hidden else "#2CC985")

class AdvancedKeyWindow(ctk.CTkToplevel):
    def __init__(self, parent, current_text, on_save_callback):
        super().__init__(parent)
        self.title("⚙️ 進階 API Key 管理")
        self.geometry("620x500") 
        self.resizable(False, True)
        self.transient(parent)
        self.grab_set()
        self.on_save_callback = on_save_callback
        self.rows = [] 

        ctk.CTkLabel(self, text="🔑 API Key 清單管理", font=("微軟正黑體", 18, "bold")).pack(pady=(15, 5))
        self.scroll_frame = ctk.CTkScrollableFrame(self, label_text="API 列表")
        self.scroll_frame.pack(fill="both", expand=True, padx=20, pady=5)

        if current_text:
            for line in current_text.split('\n'):
                if ":" in line:
                    n, k = line.split(":", 1)
                    self.add_row(n.strip(), k.strip())
        else: self.add_row()

        btn_frame = ctk.CTkFrame(self, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=15)
        ctk.CTkButton(btn_frame, text="➕ 新增一組 API", fg_color="#2CC985", command=self.add_row).pack(side="left")
        ctk.CTkButton(btn_frame, text="確認儲存", width=100, command=self.save_and_close).pack(side="right", padx=5)

    def add_row(self, name="", key=""):
        row = APIKeyRow(self.scroll_frame, name, key, self.delete_row)
        self.rows.append(row)

    def delete_row(self, row_widget):
        row_widget.destroy()
        self.rows.remove(row_widget)

    def save_and_close(self):
        result_lines = []
        for row in self.rows:
            name, key = row.name_entry.get().strip(), row.key_entry.get().strip()
            if key: result_lines.append(f"{name}:{key}")
        self.on_save_callback("\n".join(result_lines))
        self.destroy()

# ==========================================
# 2. 主程式介面
# ==========================================

class GeminiSystemApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Gemini 論文分析系統 (專業版)")
        self.geometry("1100x950")
        self.full_api_key_string = ""

        # --- 1. 核心設定區 ---
        self.setup_settings_area()

        # --- 2. 分頁工作區 ---
        self.tabview = ctk.CTkTabview(self)
        self.tabview.pack(fill="both", expand=True, padx=20, pady=5)
        self.t_comp = self.tabview.add("1. 論文比對 (Comparison)")
        self.t_init = self.tabview.add("2. 初始化 (Initialization)")

        self.setup_comp_tab()
        self.setup_init_tab()

        # --- 3. 底部日誌區 ---
        self.setup_log_area()

    def setup_settings_area(self):
        self.settings_frame = ctk.CTkFrame(self)
        self.settings_frame.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(self.settings_frame, text="🔧 核心設定", font=("微軟正黑體", 16, "bold")).pack(pady=5)
        
        # API Key 標題與欄位
        key_bar = ctk.CTkFrame(self.settings_frame, fg_color="transparent")
        key_bar.pack(fill="x", padx=10, pady=2)
        ctk.CTkLabel(key_bar, text="API KEY:", font=("微軟正黑體", 13, "bold")).pack(side="left", padx=(0, 10))
        
        self.api_key_display = ctk.CTkEntry(key_bar)
        self.api_key_display.pack(side="left", fill="x", expand=True, padx=5)
        self._update_placeholder_status()
        self.api_key_display.configure(state="readonly")
        
        ctk.CTkButton(key_bar, text="⚙️ 多組 Key", width=100, command=self.open_adv).pack(side="left", padx=2)
        ctk.CTkButton(key_bar, text="🌐 設定環境變數", width=120, command=self.open_env).pack(side="left", padx=2)

        # 模型選擇區塊 (靠左排版)
        model_bar = ctk.CTkFrame(self.settings_frame, fg_color="transparent")
        model_bar.pack(fill="x", padx=10, pady=(5, 10))
        ctk.CTkLabel(model_bar, text="Gemini 模型:", font=("微軟正黑體", 13, "bold")).pack(side="left", padx=(0, 10))
        
        self.model_box = ctk.CTkComboBox(model_bar, values=["gemini-2.5-flash", "gemini-2.0-flash-exp", "gemini-1.5-pro"], width=220)
        self.model_box.set("gemini-2.5-flash")
        self.model_box.pack(side="left")

    def _update_placeholder_status(self):
        """ 檢查 Windows 登錄檔正本 """
        registry_exists = False
        try:
            reg_key = winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment", 0, winreg.KEY_READ)
            try:
                value, _ = winreg.QueryValueEx(reg_key, "GEMINI_API_KEY")
                if value: registry_exists = True
            except FileNotFoundError: pass
            winreg.CloseKey(reg_key)
        except: pass

        self.api_key_display.configure(state="normal")
        self.api_key_display.delete(0, "end")
        if self.full_api_key_string:
            count = len([k for k in self.full_api_key_string.split('\n') if k.strip()])
            self.api_key_display.insert(0, f"已載入 {count} 組多組 Key")
        elif registry_exists:
            self.api_key_display.configure(placeholder_text="已偵測到環境變數 (系統)")
        else:
            self.api_key_display.configure(placeholder_text="尚未設定")
        self.api_key_display.configure(state="readonly")

    def setup_comp_tab(self):
        self.t_comp.grid_columnconfigure(1, weight=1)
        
        self.target_v = tk.StringVar()
        self.db_v = tk.StringVar(value="data")

        ctk.CTkLabel(self.t_comp, text="目標論文 PDF:").grid(row=0, column=0, padx=10, pady=5, sticky="w")
        ctk.CTkEntry(self.t_comp, textvariable=self.target_v).grid(row=0, column=1, sticky="ew", padx=5)
        ctk.CTkButton(self.t_comp, text="瀏覽", width=60, command=lambda: self.target_v.set(filedialog.askopenfilename(filetypes=[("PDF", "*.pdf")]))).grid(row=0, column=2, padx=5)

        ctk.CTkLabel(self.t_comp, text="比對庫目錄:").grid(row=1, column=0, padx=10, pady=5, sticky="w")
        ctk.CTkEntry(self.t_comp, textvariable=self.db_v).grid(row=1, column=1, sticky="ew", padx=5)
        ctk.CTkButton(self.t_comp, text="瀏覽", width=60, command=lambda: self.db_v.set(filedialog.askdirectory())).grid(row=1, column=2, padx=5)

        self.btn_comp = ctk.CTkButton(self.t_comp, text="📊 開始分析比對", height=40, fg_color="#D35400", command=self.run_comp)
        self.btn_comp.grid(row=2, column=0, columnspan=3, pady=10)
        
        self.p1 = ctk.CTkProgressBar(self.t_comp)
        self.p1.grid(row=3, column=0, columnspan=3, padx=10, pady=5, sticky="ew")
        self.p1.set(0)

        # 📊 表格區：縮窄高度 (height=6) 以利下方日誌顯示
        table_frame = ctk.CTkFrame(self.t_comp)
        table_frame.grid(row=4, column=0, columnspan=3, padx=10, pady=5, sticky="nsew")
        self.t_comp.grid_rowconfigure(4, weight=0) # 限制權重

        style = ttk.Style()
        style.configure("Treeview", rowheight=28, font=("微軟正黑體", 10))
        self.tree = ttk.Treeview(table_frame, columns=("file", "score", "moti", "meth", "conc"), show='headings', height=6)
        self.tree.heading("file", text="檔案名稱"); self.tree.column("file", width=350)
        self.tree.heading("score", text="重疊率"); self.tree.column("score", width=80, anchor="center")
        self.tree.heading("moti", text="動機"); self.tree.column("moti", width=100, anchor="center")
        self.tree.heading("meth", text="方法"); self.tree.column("meth", width=100, anchor="center")
        self.tree.heading("conc", text="結論"); self.tree.column("conc", width=100, anchor="center")
        
        self.tree.pack(fill="both", expand=True, side="left")
        sb = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        sb.pack(fill="y", side="right")

        ctk.CTkButton(self.t_comp, text="🗑️ 清除表格數據", width=120, height=26, fg_color="#555555", 
                      command=lambda: [self.tree.delete(item) for item in self.tree.get_children()]).grid(row=5, column=2, padx=10, pady=2, sticky="e")

    def setup_init_tab(self):
        self.t_init.grid_columnconfigure(1, weight=1)
        self.init_src = tk.StringVar(value="PDF")
        self.init_dst = tk.StringVar(value="data")

        ctk.CTkLabel(self.t_init, text="PDF 來源目錄:").grid(row=0, column=0, padx=10, pady=10, sticky="w")
        ctk.CTkEntry(self.t_init, textvariable=self.init_src).grid(row=0, column=1, sticky="ew", padx=5)
        ctk.CTkButton(self.t_init, text="瀏覽", width=60, command=lambda: self.init_src.set(filedialog.askdirectory())).grid(row=0, column=2, padx=5)

        ctk.CTkLabel(self.t_init, text="JSON 輸出目錄:").grid(row=1, column=0, padx=10, pady=10, sticky="w")
        ctk.CTkEntry(self.t_init, textvariable=self.init_dst).grid(row=1, column=1, sticky="ew", padx=5)
        ctk.CTkButton(self.t_init, text="瀏覽", width=60, command=lambda: self.init_dst.set(filedialog.askdirectory())).grid(row=1, column=2, padx=5)

        self.btn_init = ctk.CTkButton(self.t_init, text="🚀 開始批次初始化 (PDF->JSON)", height=45, fg_color="#27AE60", command=self.run_init)
        self.btn_init.grid(row=2, column=0, columnspan=3, pady=15)

        self.p2 = ctk.CTkProgressBar(self.t_init)
        self.p2.grid(row=3, column=0, columnspan=3, padx=10, sticky="ew")
        self.p2.set(0)

    def setup_log_area(self):
        """ 日誌區高度增加為 250，確保內容清晰 """
        log_frame = ctk.CTkFrame(self, fg_color="transparent")
        log_frame.pack(fill="x", padx=20, pady=(5, 20))
        
        header = ctk.CTkFrame(log_frame, fg_color="transparent")
        header.pack(fill="x")
        ctk.CTkLabel(header, text="📜 系統日誌 (System Logs):", font=("微軟正黑體", 12, "bold")).pack(side="left")
        ctk.CTkButton(header, text="🗑️ 清空日誌", width=100, height=24, fg_color="#555555", command=self.clear_log).pack(side="right")
        
        self.log_area = ctk.CTkTextbox(log_frame, height=250, state="disabled", font=("Consolas", 11))
        self.log_area.pack(fill="x", pady=5)

    def run_init(self):
        self.btn_init.configure(state="disabled")
        threading.Thread(target=self._exec_init, daemon=True).start()

    def _exec_init(self):
        logic_adapter.process_initialization(
            self.init_src.get(), self.init_dst.get(), self.full_api_key_string, 
            self.model_box.get(), self.log, self.p2.set
        )
        self.btn_init.configure(state="normal")

    def run_comp(self):
        [self.tree.delete(item) for item in self.tree.get_children()]
        self.btn_comp.configure(state="disabled")
        threading.Thread(target=self._exec_comp, daemon=True).start()

    def _exec_comp(self):
        logic_adapter.process_comparison_gui(
            self.target_v.get(), self.db_v.get(), self.full_api_key_string, 
            self.model_box.get(), self.log, self.p1.set, self.add_to_table
        )
        self.btn_comp.configure(state="normal")

    def add_to_table(self, data):
        scores = data.get("segment_scores", {})
        self.tree.insert("", "end", values=(
            data.get("filename"),
            f"{data.get('overall_score', 0)*100:.1f}%",
            scores.get("motivation", "-"),
            scores.get("method", "-"),
            scores.get("conclusion", "-")
        ))

    def log(self, text):
        self.log_area.configure(state="normal")
        self.log_area.insert("end", f" {text}\n")
        self.log_area.see("end")
        self.log_area.configure(state="disabled")

    def clear_log(self):
        self.log_area.configure(state="normal")
        self.log_area.delete("1.0", "end")
        self.log_area.configure(state="disabled")

    def open_env(self): EnvVarWindow(self, self._update_placeholder_status)
    def open_adv(self): AdvancedKeyWindow(self, self.full_api_key_string, self.on_advanced_save)
    def on_advanced_save(self, text):
        self.full_api_key_string = text
        self._update_placeholder_status()