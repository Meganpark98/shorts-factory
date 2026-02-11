import os
import google.generativeai as genai
from dotenv import load_dotenv

# .env 파일 로드
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    print("Error: .env 파일에서 GEMINI_API_KEY를 찾을 수 없습니다.")
    exit()

try:
    genai.configure(api_key=api_key)
    
    print(f"Checking models with API Key: {api_key[:5]}...")
    print("\n--- Available GenerateContent Models ---")
    
    # 모델 리스트 조회
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(f"Model Name: {m.name}")
            
    print("\n----------------------------------------")

except Exception as e:
    print(f"\nError occurred: {e}")
    print("Tip: 'pip install google-generativeai' 가 필요할 수 있습니다.")