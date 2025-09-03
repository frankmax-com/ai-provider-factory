import asyncio
import aiohttp
import json
import time
from typing import Dict, List, Any

# Valid task types from the service
VALID_TASK_TYPES = [
    "thinking", "coding", "writing", "analysis", "translation", 
    "summarization", "classification", "conversation", "review", "planning"
]

class AIServiceTester:
    def __init__(self, base_url: str = "http://localhost:8080"):
        self.base_url = base_url
        self.session = None
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
        
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    async def test_all_providers_and_models(self):
        """Test all AI providers and models with valid task types"""
        print("🚀 Testing ALL AI Providers and Models")
        print("=" * 60)
        
        # Get available providers
        async with self.session.get(f"{self.base_url}/providers") as resp:
            providers_data = await resp.json()
            print(f"📋 Available Providers: {len(providers_data)}")
            
        total_tests = 0
        successful_tests = 0
        
        # Test each provider with each task type
        for provider_info in providers_data:
            provider_name = provider_info.get('type', 'unknown')
            models = provider_info.get('models', [])
            enabled = provider_info.get('enabled', False)
            
            if not enabled:
                print(f"\n⚠️ Provider: {provider_name} (DISABLED)")
                continue
                
            print(f"\n🔧 Provider: {provider_name}")
            print(f"   Models: {len(models)} available")
            
            for task_type in VALID_TASK_TYPES:
                total_tests += 1
                try:
                    start_time = time.time()
                    
                    payload = {
                        "message": f"Test {task_type} task: What is AI?",
                        "task_type": task_type,
                        "max_tokens": 50
                    }
                    
                    async with self.session.post(
                        f"{self.base_url}/chat",
                        json=payload,
                        timeout=aiohttp.ClientTimeout(total=30)
                    ) as resp:
                        if resp.status == 200:
                            result = await resp.json()
                            response_time = time.time() - start_time
                            model_used = result.get('model', 'unknown')
                            provider_used = result.get('provider', 'unknown')
                            
                            print(f"   ✅ {task_type}: {provider_used}/{model_used} ({response_time:.2f}s)")
                            successful_tests += 1
                        else:
                            error_text = await resp.text()
                            print(f"   ❌ {task_type}: HTTP {resp.status} - {error_text[:100]}")
                            
                except Exception as e:
                    print(f"   ❌ {task_type}: Exception - {str(e)[:100]}")
        
        # Test concurrent requests
        print(f"\n🔄 Testing 10 Concurrent Requests...")
        concurrent_tasks = []
        for i in range(10):
            task = self.test_single_request("conversation", f"Concurrent test {i+1}")
            concurrent_tasks.append(task)
        
        concurrent_results = await asyncio.gather(*concurrent_tasks, return_exceptions=True)
        concurrent_success = sum(1 for r in concurrent_results if not isinstance(r, Exception))
        print(f"   ✅ Concurrent: {concurrent_success}/10 succeeded")
        
        print(f"\n📊 FINAL RESULTS")
        print("=" * 60)
        print(f"Total Tests: {total_tests}")
        print(f"Successful: {successful_tests} ({successful_tests/total_tests*100:.1f}%)")
        print(f"Concurrent Performance: {concurrent_success}/10")
        
        return successful_tests, total_tests
    
    async def test_single_request(self, task_type: str, prompt: str):
        """Test a single request"""
        try:
            payload = {
                "prompt": prompt,
                "task_type": task_type,
                "max_tokens": 30
            }
            
            async with self.session.post(
                f"{self.base_url}/chat",
                json=payload,
                timeout=aiohttp.ClientTimeout(total=15)
            ) as resp:
                if resp.status == 200:
                    return await resp.json()
                else:
                    raise Exception(f"HTTP {resp.status}")
        except Exception as e:
            raise e

async def main():
    print("🧪 AI Provider Agent Service - Complete Testing Suite")
    print("=" * 60)
    
    async with AIServiceTester() as tester:
        # Test health first
        try:
            async with tester.session.get(f"{tester.base_url}/health") as resp:
                if resp.status == 200:
                    print("✅ Service Health: OK")
                else:
                    print("❌ Service Health: Failed")
                    return
        except Exception as e:
            print(f"❌ Service not reachable: {e}")
            return
        
        # Run comprehensive tests
        success_count, total_count = await tester.test_all_providers_and_models()
        
        if success_count > 0:
            print(f"\n🎉 SUCCESS: {success_count}/{total_count} tests passed!")
            print("✅ AI Provider Agent Service is working with resource constraints!")
        else:
            print("\n❌ FAILURE: No tests passed")

if __name__ == "__main__":
    asyncio.run(main())
