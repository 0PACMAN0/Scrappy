import os
import requests
from dotenv import load_dotenv

load_dotenv()

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    print("GOOGLE_API_KEY not found")
    exit(1)

url = f"https://generativelanguage.googleapis.com/v1beta/models?key={api_key}"

try:
    response = requests.get(url)
    response.raise_for_status()
    data = response.json()
    
    print("Available models:")
    if 'models' in data:
        for model in data['models']:
            print(model['name'])
    else:
        print("No models found in response:", data)

except Exception as e:
    print(f"Error listing models: {e}")
    if hasattr(e, 'response') and e.response is not None:
        print(e.response.text)
