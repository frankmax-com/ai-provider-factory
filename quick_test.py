#!/usr/bin/env python3
"""
Quick AI Provider Test - Fast verification of all providers
===========================================================

Rapid testing script to verify AI providers are working correctly.
Used for quick deployment validation.
"""

import requests
import json
import time
import sys
from datetime import datetime

def test_provider_quick(base_url: str = "http://localhost:8080"):
    """Quick test of AI Provider Agent Service"""
    
    print("🚀 Quick AI Provider Test")
    print("=" * 50)
    
    # 1. Health Check
    print("1️⃣  Health Check...", end=" ")
    try:
        response = requests.get(f"{base_url}/health", timeout=10)
        if response.status_code == 200:
            print("✅ PASS")
        else:
            print(f"❌ FAIL (HTTP {response.status_code})")
            return False
    except Exception as e:
        print(f"❌ FAIL ({e})")
        return False
    
    # 2. Provider List
    print("2️⃣  Provider Check...", end=" ")
    try:
        response = requests.get(f"{base_url}/providers", timeout=10)
        if response.status_code == 200:
            providers = response.json()
            enabled_count = len([p for p in providers if p.get('enabled', False)])
            print(f"✅ PASS ({enabled_count} enabled)")
        else:
            print(f"❌ FAIL (HTTP {response.status_code})")
            return False
    except Exception as e:
        print(f"❌ FAIL ({e})")
        return False
    
    # 3. Quick Chat Test
    print("3️⃣  Chat Test...", end=" ")
    try:
        start_time = time.time()
        response = requests.post(
            f"{base_url}/chat",
            json={
                "message": "Hello, this is a quick test",
                "task_type": "conversation",
                "max_tokens": 50,
                "agent_id": "quick-test"
            },
            timeout=30
        )
        response_time = time.time() - start_time
        
        if response.status_code == 200:
            data = response.json()
            provider = data.get('provider', 'unknown')
            print(f"✅ PASS ({provider}, {response_time:.1f}s)")
        else:
            print(f"❌ FAIL (HTTP {response.status_code})")
            return False
    except Exception as e:
        print(f"❌ FAIL ({e})")
        return False
    
    # 4. Usage Stats
    print("4️⃣  Usage Stats...", end=" ")
    try:
        response = requests.get(f"{base_url}/usage", timeout=10)
        if response.status_code == 200:
            print("✅ PASS")
        else:
            print(f"❌ FAIL (HTTP {response.status_code})")
            return False
    except Exception as e:
        print(f"❌ FAIL ({e})")
        return False
    
    print("\n🎉 All quick tests passed!")
    return True

if __name__ == "__main__":
    service_url = "http://localhost:8080"
    if len(sys.argv) > 1:
        service_url = sys.argv[1]
    
    success = test_provider_quick(service_url)
    sys.exit(0 if success else 1)
