import google.generativeai as genai
import sys

try:
    api_key = "AIzaSyDGSu5EodvHfZSjSQOK0LDaGfBTDvo6Bvo"
    genai.configure(api_key=api_key)
    print("✅ Configured")
    
    model = genai.GenerativeModel('gemini-pro')
    response = model.generate_content("Say hello!")
    
    if response and response.text:
        print(f"✅ Success: {response.text}")
    else:
        print("❌ No text in response")

except Exception as e:
    print(f"❌ Error: {e}")
    sys.exit(1)
