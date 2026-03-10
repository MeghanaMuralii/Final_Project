"""
Test the improved chatbot responses
"""

import requests
import json

def test_chatbot():
    """Test various chatbot responses."""
    
    base_url = "http://127.0.0.1:5000"
    
    test_messages = [
        "hello",
        "I have trouble sleeping",
        "I feel stressed all the time",
        "What exercise should I do?",
        "Tell me about healthy eating",
        "I need health advice",
        "how can I relax",
        "I'm always tired",
        "what's a good workout routine",
        "help with anxiety"
    ]
    
    print("🤖 Testing Improved Chatbot Responses...")
    print("=" * 50)
    
    for message in test_messages:
        try:
            response = requests.post(
                f"{base_url}/chat",
                json={"message": message},
                headers={"Content-Type": "application/json"}
            )
            
            if response.status_code == 200:
                data = response.json()
                reply = data.get("reply", "No response")
                
                print(f"💬 User: {message}")
                print(f"🤖 Bot: {reply}")
                print("-" * 50)
            else:
                print(f"❌ Error for '{message}': {response.status_code}")
                
        except Exception as e:
            print(f"❌ Connection error: {e}")
            print("Make sure the Flask app is running on http://127.0.0.1:5000")
            break
    
    print("\n✅ Chatbot test completed!")
    print("📝 The chatbot should now provide helpful health responses without mentioning technical difficulties!")

if __name__ == '__main__':
    test_chatbot()
