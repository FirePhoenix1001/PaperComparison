from google import genai
from google.genai import types

from tenacity import retry, stop_after_attempt, wait_exponential, retry_if_exception_type
from google.genai import errors

client = genai.Client()

model_name='gemini-2.5-flash'


@retry(
    stop=stop_after_attempt(5),
    wait=wait_exponential(multiplier=1, min=4, max=60),
    retry=retry_if_exception_type(errors.ServerError),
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
    except errors.ServerError as e:
        print(f"伺服器忙碌 (503)，正在嘗試重新連線... {e}")
        raise e  # 丟出錯誤讓 @retry 捕獲並觸發重試

@retry(
    stop=stop_after_attempt(5),
    wait=wait_exponential(multiplier=1, min=4, max=60),
    retry=retry_if_exception_type(errors.ServerError),
    reraise=True
)
def compare_gemini(prompt):
    try:
        response = client.models.generate_content(
            model=model_name,
            contents=[prompt]   
        )
        return response.text
    except errors.ServerError as e:
        print(f"伺服器忙碌 (503)，正在嘗試重新連線... {e}")
        raise e

