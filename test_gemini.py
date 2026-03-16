import sys
from google import genai

try:
    api_key = "AIzaSyDGSu5EodvHfZSjSQOK0LDaGfBTDvo6Bvo"
    client = genai.Client(api_key=api_key)
    print("✅ Initialized")
    
    models = ["gemini-1.5-flash", "gemini-1.5-pro", "gemini-1.0-pro"]
    for model_name in models:
        try:
            print(f"Testing {model_name}...")
            response = client.models.generate_content(
                model=model_name,
                contents="Say hello!"
            )
            if response and response.text:
                print(f"✅ Works with {model_name}: {response.text}")
                break
        except Exception as e:
            print(f"❌ Error with {model_name}: {e}")

except Exception as e:
    print(f"❌ Error during initialization: {e}")
    sys.exit(1)
