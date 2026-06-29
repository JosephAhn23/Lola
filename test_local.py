#!/usr/bin/env python3
"""
Test script to verify local setup works.
Run this to test the LLM, Redis, and memory before starting the UI.
"""

import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from local_setup import setup_local_environment, check_local_services, get_local_llm_client

print("\n" + "="*60)
print("🧪 Testing Local Travel Concierge Setup")
print("="*60 + "\n")

# 1. Setup
print("Step 1: Setting up local environment...")
setup_local_environment()
print("✅ Environment configured\n")

# 2. Check services
print("Step 2: Checking local services...")
if not check_local_services():
    print("\n❌ Services not ready. Cannot proceed with tests.")
    sys.exit(1)

# 3. Test LLM
print("\nStep 3: Testing Ollama LLM...")
try:
    client = get_local_llm_client()

    print("   Sending test prompt to Ollama...")
    response = client.chat.completions.create(
        model="gpt-oss:20b",
        messages=[
            {"role": "system", "content": "You are a helpful travel assistant."},
            {"role": "user", "content": "Recommend a quick weekend trip from Toronto."}
        ],
        temperature=0.7,
        max_tokens=200,
    )

    answer = response.choices[0].message.content
    print(f"✅ Ollama responded successfully!\n")
    print(f"   Response: {answer[:150]}...\n")

except Exception as e:
    print(f"❌ Ollama test failed: {e}\n")
    sys.exit(1)

# 4. Test Redis
print("Step 4: Testing Redis...")
try:
    import redis
    r = redis.Redis(host='localhost', port=6379, decode_responses=True)
    r.set('test_key', 'test_value')
    value = r.get('test_key')
    assert value == 'test_value', "Redis value mismatch"
    r.delete('test_key')
    print("✅ Redis is working!\n")
except Exception as e:
    print(f"❌ Redis test failed: {e}\n")
    sys.exit(1)

# 5. Summary
print("="*60)
print("✅ ALL TESTS PASSED!")
print("="*60)
print("\n🚀 You're ready to launch the local demo!")
print("\nRun this command:")
print("   uv run gradio_app_local.py\n")
print("Then open: http://localhost:7860\n")
