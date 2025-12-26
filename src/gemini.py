from google import genai
from google.genai import types

import sys
from google.genai import errors
from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_result, retry_if_exception

client = genai.Client()


model_name='gemini-2.5-flash'


def should_retry(exception):
    if isinstance(exception, errors.ServerError):
        return True
    if isinstance(exception, errors.ClientError):
        # 這裡不處理 429，因為我們要在函數內直接 exit
        return False
    return False

@retry(
    stop=stop_after_attempt(5),
    wait=wait_exponential(multiplier=2, min=10, max=120),
    retry=retry_if_exception(should_retry),
    reraise=True
)
def initialization_gemini(prompt, pdf):
    try:
        response = client.models.generate_content(
            model=model_name,
            contents=[
                types.Part.from_bytes(
                    data=pdf,
                    mime_type='application/pdf',
                ),
                prompt
            ]
        )
        return response.text
    
    
    except errors.ClientError as e:
        # 效果 1：處理配額耗盡 (429)
        if "429" in str(e):
            print("\n" + "!"*60)
            print("【執行停止】今日 Gemini API 免費額度已用盡。")
            print("!"*60+"\n")
            sys.exit(0) 

        # 效果 2：處理 API Key 無效 (400)
        elif "API key not valid" in str(e):
            print("\n" + "X"*60)
            print("【執行失敗】您的 API Key 目前無效或已失效。")
            print("請至 Google AI Studio 檢查並更新您的 Key。")
            print("X"*60+"\n")
            sys.exit(0) # 一樣安靜結束，不噴 Traceback

        raise e 

    except errors.ServerError as e:
        print(f"📡 伺服器異常，重試中...")
        raise e


@retry(
    stop=stop_after_attempt(5),
    wait=wait_exponential(multiplier=2, min=10, max=120),
    retry=retry_if_exception(should_retry),
    reraise=True
)
def compare_gemini(prompt):
    try:
        response = client.models.generate_content(
            model=model_name,
            contents=[prompt]   
        )
        return response.text
    
    
    except errors.ClientError as e:
        # 效果 1：處理配額耗盡 (429)
        if "429" in str(e):
            print("\n" + "!"*60)
            print("【執行停止】今日 Gemini API 免費額度已用盡。")
            print("!"*60+"\n")
            sys.exit(0) 

        # 效果 2：處理 API Key 無效 (400)
        elif "API key not valid" in str(e):
            print("\n" + "X"*60)
            print("【執行失敗】您的 API Key 目前無效或已失效。")
            print("請至 Google AI Studio 檢查並更新您的 Key。")
            print("X"*60+"\n")
            sys.exit(0) # 一樣安靜結束，不噴 Traceback

        raise e 

    except errors.ServerError as e:
        print(f"📡 伺服器異常，重試中...")
        raise e