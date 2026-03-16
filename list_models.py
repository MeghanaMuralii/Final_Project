from google import genai

try:
    api_key = "AIzaSyDGSu5EodvHfZSjSQOK0LDaGfBTDvo6Bvo"
    client = genai.Client(api_key=api_key)
    print("✅ Initialized")
    
    print("Listing models...")
    for model in client.models.list():
        print(f"- {model.name}")
        
    print("\nTesting first model...")
    # Try the first one if any
    first_model = next(client.models.list(), None)
    if first_model:
        response = client.models.generate_content(
            model=first_model.name,
            contents="Say hello!"
        )
        print(f"✅ Response from {first_model.name}: {response.text}")
    else:
        print("❌ No models found")

except Exception as e:
    print(f"❌ Error: {e}")
