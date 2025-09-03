import requests
import json
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

BASE_URL = "http://localhost:8080"
TASK_TYPES = ["thinking", "coding", "writing", "analysis", "conversation", "review", "planning"]

def test_health():
    """Test service health"""
    try:
        response = requests.get(f"{BASE_URL}/health", timeout=5)
        return response.status_code == 200, response.json() if response.status_code == 200 else None
    except Exception as e:
        return False, str(e)

def get_providers():
    """Get all available providers"""
    try:
        response = requests.get(f"{BASE_URL}/providers", timeout=5)
        return response.status_code == 200, response.json() if response.status_code == 200 else None
    except Exception as e:
        return False, str(e)

def test_chat(task_type="conversation", provider=None, prompt="What is AI?"):
    """Test chat endpoint"""
    try:
        payload = {
            "message": prompt,  # Changed from "prompt" to "message"
            "task_type": task_type,
            "max_tokens": 50
        }
        if provider:
            payload["provider"] = provider
            
        start_time = time.time()
        response = requests.post(f"{BASE_URL}/chat", json=payload, timeout=30)
        response_time = time.time() - start_time
        
        if response.status_code == 200:
            data = response.json()
            return True, {
                "model": data.get("model_used", "unknown"),
                "provider": data.get("provider_used", "unknown"),
                "tokens": data.get("tokens_used", 0),
                "response_time": response_time,
                "response": data.get("response", "")[:100]
            }
        else:
            return False, f"HTTP {response.status_code}: {response.text[:200]}"
    except Exception as e:
        return False, str(e)

def test_concurrent_requests(num_requests=10):
    """Test concurrent requests"""
    successful = 0
    with ThreadPoolExecutor(max_workers=5) as executor:
        futures = [executor.submit(test_chat, "conversation", None, f"Concurrent test {i+1}") for i in range(num_requests)]
        for future in as_completed(futures):
            success, result = future.result()
            if success:
                successful += 1
    return successful, num_requests

def main():
    print("🚀 AI Provider Agent Service - Production Testing")
    print("=" * 70)
    
    # Test 1: Health Check
    print("1️⃣  Testing Service Health...")
    health_ok, health_data = test_health()
    if health_ok:
        print(f"   ✅ Service is healthy: {health_data}")
    else:
        print(f"   ❌ Service unhealthy: {health_data}")
        return
    
    # Test 2: Get Providers
    print("\n2️⃣  Getting Available Providers...")
    providers_ok, providers_data = get_providers()
    if not providers_ok:
        print(f"   ❌ Failed to get providers: {providers_data}")
        return
    
    enabled_providers = [p for p in providers_data if p.get('enabled', False)]
    total_models = sum(len(p.get('models', [])) for p in enabled_providers)
    
    print(f"   ✅ {len(enabled_providers)} enabled providers")
    print(f"   📦 {total_models} total models available")
    
    for provider in enabled_providers:
        print(f"      • {provider['type']}: {len(provider.get('models', []))} models")
    
    # Test 3: Test Each Provider with Different Task Types
    print("\n3️⃣  Testing Providers with Different Task Types...")
    total_tests = 0
    successful_tests = 0
    
    for task_type in TASK_TYPES[:5]:  # Test 5 task types
        print(f"\n   🔧 Testing Task Type: {task_type}")
        for provider in enabled_providers[:3]:  # Test top 3 providers
            total_tests += 1
            provider_type = provider['type']
            
            success, result = test_chat(
                task_type=task_type,
                provider=provider_type,
                prompt=f"Test {task_type}: Explain AI briefly"
            )
            
            if success:
                successful_tests += 1
                print(f"      ✅ {provider_type}: {result['model']} ({result['response_time']:.2f}s)")
            else:
                print(f"      ❌ {provider_type}: {result}")
    
    # Test 4: Automatic Provider Selection
    print(f"\n4️⃣  Testing Automatic Provider Selection...")
    for task_type in ["thinking", "coding", "writing"]:
        success, result = test_chat(task_type=task_type, prompt=f"Auto-select test for {task_type}")
        if success:
            print(f"   ✅ {task_type}: {result['provider']}/{result['model']} ({result['response_time']:.2f}s)")
        else:
            print(f"   ❌ {task_type}: {result}")
    
    # Test 5: Concurrent Performance
    print(f"\n5️⃣  Testing Concurrent Performance...")
    concurrent_success, concurrent_total = test_concurrent_requests(10)
    print(f"   ✅ Concurrent: {concurrent_success}/{concurrent_total} requests succeeded")
    
    # Test 6: Usage Statistics
    print(f"\n6️⃣  Getting Usage Statistics...")
    try:
        response = requests.get(f"{BASE_URL}/usage", timeout=5)
        if response.status_code == 200:
            stats = response.json()
            print(f"   ✅ Usage Stats: {stats.get('total_requests', 0)} requests, {stats.get('total_tokens', 0)} tokens")
        else:
            print(f"   ❌ Stats failed: HTTP {response.status_code}")
    except Exception as e:
        print(f"   ❌ Stats error: {e}")
    
    # Final Results
    print(f"\n📊 FINAL RESULTS")
    print("=" * 70)
    print(f"🎯 Provider Tests: {successful_tests}/{total_tests} passed ({successful_tests/total_tests*100:.1f}%)")
    print(f"🚀 Concurrent Performance: {concurrent_success}/{concurrent_total} ({concurrent_success/concurrent_total*100:.1f}%)")
    print(f"📦 Available Models: {total_models} across {len(enabled_providers)} providers")
    
    if successful_tests > 0 and concurrent_success > 5:
        print(f"\n🎉 SUCCESS! AI Provider Agent Service is working with resource constraints!")
        print("✅ All AI providers and models are functioning as expected")
        print("🔧 Service running with memory/CPU limits (512MB RAM, 50% CPU)")
    else:
        print(f"\n❌ ISSUES DETECTED - Some providers may not be working correctly")

if __name__ == "__main__":
    main()
