#!/usr/bin/env python3
"""
Test script to debug Gemini AI API connectivity
"""

from google import genai

def test_gemini_api():
    print("🔍 Testing Gemini AI API...")
    
    try:
        # Initialize client
        client = genai.Client(api_key="AIzaSyDGSu5EodvHfZSjSQOK0LDaGfBTDvo6Bvo")
        print("✅ Client initialized successfully")
        
        # Test with different models
        models_to_test = [
            'gemini-1.5-flash',
            'gemini-pro',
            'gemini-1.0-pro',
            'gemini-pro-vision'
        ]
        
        test_message = "Hello, can you help me with sleep advice?"
        
        for model_name in models_to_test:
            print(f"\n🧪 Testing model: {model_name}")
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=test_message
                )
                
                if hasattr(response, 'text') and response.text:
                    print(f"✅ SUCCESS with {model_name}")
                    print(f"Response: {response.text[:100]}...")
                    return model_name
                else:
                    print(f"⚠️  No text response from {model_name}")
                    
            except Exception as e:
                print(f"❌ FAILED with {model_name}: {str(e)}")
        
        print(f"\n❌ All models failed")
        return None
        
    except Exception as e:
        print(f"❌ Critical error: {e}")
        return None

if __name__ == "__main__":
    test_gemini_api()
