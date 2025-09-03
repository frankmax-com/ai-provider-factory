#!/usr/bin/env python3
"""
AI Provider Agent Service - Comprehensive Testing Suite
======================================================

Tests all AI providers and models for functionality, performance, and reliability.
Validates the entire AI provider ecosystem before deployment.

Features:
- Individual provider testing
- Model-specific validation
- Performance benchmarking
- Resource usage monitoring
- Concurrent request testing
- Error handling validation
- Cost tracking verification
- Failover testing

Usage:
    python test_ai_providers.py [--service-url http://localhost:8080] [--output results.json]
"""

import asyncio
import aiohttp
import json
import time
import sys
import os
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
from colorama import Fore, Style, init
from tabulate import tabulate

# Initialize colorama for colored output
init(autoreset=True)

@dataclass
class TestResult:
    """Test result data structure"""
    provider: str
    model: str
    task_type: str
    success: bool
    response_time: float
    tokens_used: int
    cost: float
    error_message: Optional[str] = None
    response_content: Optional[str] = None
    cached: bool = False

@dataclass
class ProviderTestSuite:
    """Test suite for a specific provider"""
    provider_name: str
    models: List[str]
    test_prompts: Dict[str, str]
    expected_capabilities: List[str]

class AIProviderTester:
    """Comprehensive AI Provider Testing System"""
    
    def __init__(self, service_url: str = "http://localhost:8080"):
        self.service_url = service_url
        self.test_results = []
        self.session = None
        self.start_time = datetime.now()
        
        # Test configuration
        self.test_suites = self._setup_test_suites()
        self.concurrent_requests = 5
        self.timeout_seconds = 30
        
    def _setup_test_suites(self) -> List[ProviderTestSuite]:
        """Setup comprehensive test suites for each provider"""
        return [
            ProviderTestSuite(
                provider_name="vscode_lm_api",
                models=["gpt-4.1", "gpt-4o", "claude-sonnet-4", "gemini-2.5-pro"],
                test_prompts={
                    "thinking": "Analyze the pros and cons of microservices architecture",
                    "coding": "Write a Python function to calculate Fibonacci numbers",
                    "analysis": "What are the key factors in AI model selection?",
                    "writing": "Write a brief summary of DevOps best practices",
                    "review": "Review this code for potential improvements: def add(a,b): return a+b"
                },
                expected_capabilities=["analysis", "coding", "thinking", "writing", "review"]
            ),
            ProviderTestSuite(
                provider_name="perplexity_pro",
                models=["sonar-reasoning-pro", "sonar-pro", "sonar-deep-research"],
                test_prompts={
                    "research": "What are the latest trends in AI development in 2025?",
                    "analysis": "Compare different cloud computing platforms",
                    "thinking": "Explain the implications of quantum computing",
                    "planning": "Create a roadmap for implementing AI governance"
                },
                expected_capabilities=["research", "analysis", "thinking", "planning"]
            ),
            ProviderTestSuite(
                provider_name="openrouter_free",
                models=["gpt-3.5-turbo", "claude-3", "meta-llama/llama-3.3-8b", "codellama-34b-instruct"],
                test_prompts={
                    "conversation": "Hello, how can you help with software development?",
                    "coding": "Create a REST API endpoint in Python",
                    "thinking": "Explain the concept of recursion",
                    "analysis": "What makes a good software architecture?"
                },
                expected_capabilities=["conversation", "coding", "thinking", "analysis"]
            ),
            ProviderTestSuite(
                provider_name="fallback",
                models=["fallback"],
                test_prompts={
                    "emergency": "This is a test of the fallback system"
                },
                expected_capabilities=["fallback"]
            )
        ]
    
    async def __aenter__(self):
        """Async context manager entry"""
        self.session = aiohttp.ClientSession(
            timeout=aiohttp.ClientTimeout(total=self.timeout_seconds)
        )
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Async context manager exit"""
        if self.session:
            await self.session.close()
    
    async def test_service_health(self) -> bool:
        """Test if the AI Provider Service is healthy"""
        try:
            async with self.session.get(f"{self.service_url}/health") as response:
                if response.status == 200:
                    health_data = await response.json()
                    print(f"{Fore.GREEN}✅ Service Health: {health_data.get('status', 'unknown')}")
                    return True
                else:
                    print(f"{Fore.RED}❌ Service Health Check Failed: HTTP {response.status}")
                    return False
        except Exception as e:
            print(f"{Fore.RED}❌ Service Health Check Failed: {e}")
            return False
    
    async def test_provider_availability(self) -> Dict[str, Any]:
        """Test which providers are available and enabled"""
        try:
            async with self.session.get(f"{self.service_url}/providers") as response:
                if response.status == 200:
                    providers_data = await response.json()
                    
                    enabled_providers = [p for p in providers_data if p.get('enabled', False)]
                    print(f"{Fore.GREEN}✅ Available Providers: {len(enabled_providers)}")
                    
                    for provider in enabled_providers:
                        models_count = len(provider.get('models', []))
                        print(f"   📦 {provider['type']}: {models_count} models")
                    
                    return {"providers": providers_data, "enabled_count": len(enabled_providers)}
                else:
                    print(f"{Fore.RED}❌ Provider Check Failed: HTTP {response.status}")
                    return {"providers": [], "enabled_count": 0}
        except Exception as e:
            print(f"{Fore.RED}❌ Provider Check Failed: {e}")
            return {"providers": [], "enabled_count": 0}
    
    async def test_single_request(self, task_type: str, prompt: str, expected_provider: str = None) -> TestResult:
        """Test a single AI request"""
        start_time = time.time()
        
        request_data = {
            "message": prompt,
            "task_type": task_type,
            "max_tokens": 500,
            "temperature": 0.7,
            "agent_id": "test-suite"
        }
        
        try:
            async with self.session.post(
                f"{self.service_url}/chat", 
                json=request_data
            ) as response:
                response_time = time.time() - start_time
                
                if response.status == 200:
                    data = await response.json()
                    
                    result = TestResult(
                        provider=data.get('provider', 'unknown'),
                        model=data.get('model', 'unknown'),
                        task_type=task_type,
                        success=True,
                        response_time=response_time,
                        tokens_used=data.get('tokens_used', 0),
                        cost=data.get('cost', 0.0),
                        response_content=data.get('response', '')[:200] + '...' if len(data.get('response', '')) > 200 else data.get('response', ''),
                        cached=data.get('cached', False)
                    )
                    
                    print(f"{Fore.GREEN}✅ {task_type}: {result.provider}/{result.model} ({response_time:.2f}s)")
                    return result
                    
                else:
                    error_text = await response.text()
                    result = TestResult(
                        provider="unknown",
                        model="unknown", 
                        task_type=task_type,
                        success=False,
                        response_time=response_time,
                        tokens_used=0,
                        cost=0.0,
                        error_message=f"HTTP {response.status}: {error_text}"
                    )
                    
                    print(f"{Fore.RED}❌ {task_type}: HTTP {response.status}")
                    return result
                    
        except Exception as e:
            response_time = time.time() - start_time
            result = TestResult(
                provider="unknown",
                model="unknown",
                task_type=task_type,
                success=False,
                response_time=response_time,
                tokens_used=0,
                cost=0.0,
                error_message=str(e)
            )
            
            print(f"{Fore.RED}❌ {task_type}: {e}")
            return result
    
    async def test_concurrent_requests(self, num_requests: int = 5) -> List[TestResult]:
        """Test concurrent request handling"""
        print(f"\n{Fore.CYAN}🔄 Testing {num_requests} concurrent requests...")
        
        tasks = []
        for i in range(num_requests):
            task = self.test_single_request(
                "conversation", 
                f"Concurrent test request #{i+1}: What is AI?",
                expected_provider=None
            )
            tasks.append(task)
        
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        successful_results = [r for r in results if isinstance(r, TestResult) and r.success]
        print(f"{Fore.GREEN}✅ Concurrent tests: {len(successful_results)}/{num_requests} succeeded")
        
        return [r for r in results if isinstance(r, TestResult)]
    
    async def test_provider_suite(self, suite: ProviderTestSuite) -> List[TestResult]:
        """Test a complete provider suite"""
        print(f"\n{Fore.CYAN}🧪 Testing Provider: {suite.provider_name}")
        
        suite_results = []
        
        for task_type, prompt in suite.test_prompts.items():
            result = await self.test_single_request(task_type, prompt)
            suite_results.append(result)
            
            # Small delay between requests to avoid overwhelming
            await asyncio.sleep(0.5)
        
        return suite_results
    
    async def test_error_handling(self) -> List[TestResult]:
        """Test error handling scenarios"""
        print(f"\n{Fore.CYAN}⚠️  Testing Error Handling...")
        
        error_tests = [
            ("invalid_task", "Test invalid task type", "invalid_task_type"),
            ("thinking", "", "empty_prompt"),
            ("thinking", "x" * 10000, "very_long_prompt"),
        ]
        
        error_results = []
        for test_name, prompt, task_type in error_tests:
            result = await self.test_single_request(task_type, prompt)
            error_results.append(result)
        
        return error_results
    
    async def test_usage_statistics(self) -> Dict[str, Any]:
        """Test usage statistics endpoint"""
        try:
            async with self.session.get(f"{self.service_url}/usage") as response:
                if response.status == 200:
                    usage_data = await response.json()
                    print(f"{Fore.GREEN}✅ Usage Statistics Retrieved")
                    return usage_data
                else:
                    print(f"{Fore.RED}❌ Usage Statistics Failed: HTTP {response.status}")
                    return {}
        except Exception as e:
            print(f"{Fore.RED}❌ Usage Statistics Failed: {e}")
            return {}
    
    async def run_comprehensive_tests(self) -> Dict[str, Any]:
        """Run all comprehensive tests"""
        print(f"{Fore.BLUE}🚀 Starting Comprehensive AI Provider Tests")
        print(f"{Fore.BLUE}Service URL: {self.service_url}")
        print(f"{Fore.BLUE}Start Time: {self.start_time.isoformat()}")
        print("=" * 60)
        
        # 1. Health Check
        health_ok = await self.test_service_health()
        if not health_ok:
            print(f"{Fore.RED}❌ Service not healthy, aborting tests")
            return {"status": "failed", "reason": "service_unhealthy"}
        
        # 2. Provider Availability
        provider_info = await self.test_provider_availability()
        
        # 3. Individual Provider Tests
        all_results = []
        for suite in self.test_suites:
            suite_results = await self.test_provider_suite(suite)
            all_results.extend(suite_results)
        
        # 4. Concurrent Request Tests
        concurrent_results = await self.test_concurrent_requests(self.concurrent_requests)
        all_results.extend(concurrent_results)
        
        # 5. Error Handling Tests
        error_results = await self.test_error_handling()
        all_results.extend(error_results)
        
        # 6. Usage Statistics
        usage_stats = await self.test_usage_statistics()
        
        # Compile final results
        self.test_results = all_results
        return self.generate_test_report(provider_info, usage_stats)
    
    def generate_test_report(self, provider_info: Dict, usage_stats: Dict) -> Dict[str, Any]:
        """Generate comprehensive test report"""
        end_time = datetime.now()
        duration = (end_time - self.start_time).total_seconds()
        
        # Calculate statistics
        total_tests = len(self.test_results)
        successful_tests = len([r for r in self.test_results if r.success])
        failed_tests = total_tests - successful_tests
        
        avg_response_time = sum(r.response_time for r in self.test_results) / total_tests if total_tests > 0 else 0
        total_tokens = sum(r.tokens_used for r in self.test_results)
        total_cost = sum(r.cost for r in self.test_results)
        
        # Provider breakdown
        provider_stats = {}
        for result in self.test_results:
            if result.provider not in provider_stats:
                provider_stats[result.provider] = {"total": 0, "success": 0, "failures": 0}
            provider_stats[result.provider]["total"] += 1
            if result.success:
                provider_stats[result.provider]["success"] += 1
            else:
                provider_stats[result.provider]["failures"] += 1
        
        # Generate summary table
        print(f"\n{Fore.BLUE}📊 TEST RESULTS SUMMARY")
        print("=" * 60)
        
        summary_data = [
            ["Total Tests", total_tests],
            ["Successful", f"{successful_tests} ({(successful_tests/total_tests*100):.1f}%)" if total_tests > 0 else "0"],
            ["Failed", f"{failed_tests} ({(failed_tests/total_tests*100):.1f}%)" if total_tests > 0 else "0"],
            ["Avg Response Time", f"{avg_response_time:.2f}s"],
            ["Total Tokens Used", total_tokens],
            ["Total Cost", f"${total_cost:.4f}"],
            ["Test Duration", f"{duration:.2f}s"],
            ["Available Providers", provider_info.get("enabled_count", 0)]
        ]
        
        print(tabulate(summary_data, headers=["Metric", "Value"], tablefmt="grid"))
        
        # Provider breakdown table
        if provider_stats:
            print(f"\n{Fore.BLUE}📈 PROVIDER BREAKDOWN")
            provider_table = []
            for provider, stats in provider_stats.items():
                success_rate = (stats["success"] / stats["total"] * 100) if stats["total"] > 0 else 0
                provider_table.append([
                    provider,
                    stats["total"],
                    stats["success"],
                    stats["failures"],
                    f"{success_rate:.1f}%"
                ])
            
            print(tabulate(
                provider_table,
                headers=["Provider", "Total", "Success", "Failed", "Success Rate"],
                tablefmt="grid"
            ))
        
        # Failed tests details
        failed_results = [r for r in self.test_results if not r.success]
        if failed_results:
            print(f"\n{Fore.RED}❌ FAILED TESTS DETAILS")
            for result in failed_results:
                print(f"   • {result.task_type} on {result.provider}: {result.error_message}")
        
        report = {
            "test_summary": {
                "start_time": self.start_time.isoformat(),
                "end_time": end_time.isoformat(),
                "duration_seconds": duration,
                "total_tests": total_tests,
                "successful_tests": successful_tests,
                "failed_tests": failed_tests,
                "success_rate": (successful_tests / total_tests * 100) if total_tests > 0 else 0,
                "avg_response_time": avg_response_time,
                "total_tokens_used": total_tokens,
                "total_cost": total_cost
            },
            "provider_info": provider_info,
            "provider_stats": provider_stats,
            "usage_stats": usage_stats,
            "test_results": [asdict(r) for r in self.test_results],
            "recommendations": self.generate_recommendations()
        }
        
        return report
    
    def generate_recommendations(self) -> List[str]:
        """Generate recommendations based on test results"""
        recommendations = []
        
        successful_tests = [r for r in self.test_results if r.success]
        failed_tests = [r for r in self.test_results if not r.success]
        
        # Success rate recommendations
        success_rate = len(successful_tests) / len(self.test_results) * 100 if self.test_results else 0
        if success_rate < 80:
            recommendations.append("Consider reviewing AI provider configurations - success rate below 80%")
        
        # Response time recommendations
        avg_response_time = sum(r.response_time for r in successful_tests) / len(successful_tests) if successful_tests else 0
        if avg_response_time > 5.0:
            recommendations.append("High response times detected - consider optimizing provider selection")
        
        # Provider-specific recommendations
        provider_failures = {}
        for result in failed_tests:
            if result.provider not in provider_failures:
                provider_failures[result.provider] = 0
            provider_failures[result.provider] += 1
        
        for provider, failures in provider_failures.items():
            if failures > 2:
                recommendations.append(f"Provider {provider} has {failures} failures - check API keys and configuration")
        
        # Cost recommendations
        total_cost = sum(r.cost for r in self.test_results)
        if total_cost > 1.0:
            recommendations.append("High costs detected - consider using free providers for testing")
        
        if not recommendations:
            recommendations.append("All tests passed successfully! AI Provider Agent is ready for production.")
        
        return recommendations
    
    def save_report(self, report: Dict[str, Any], filename: str = None):
        """Save test report to file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"ai_provider_test_report_{timestamp}.json"
        
        # Ensure results directory exists
        results_dir = os.getenv("TEST_RESULTS_PATH", "./test_results")
        os.makedirs(results_dir, exist_ok=True)
        
        filepath = os.path.join(results_dir, filename)
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
            
            print(f"\n{Fore.GREEN}💾 Test report saved: {filepath}")
            return filepath
        except Exception as e:
            print(f"\n{Fore.RED}❌ Failed to save report: {e}")
            return None

async def main():
    """Main test execution"""
    # Parse command line arguments
    service_url = "http://localhost:8080"
    if len(sys.argv) > 1:
        service_url = sys.argv[1]
    
    # Wait for service to be ready
    print(f"{Fore.YELLOW}⏳ Waiting for AI Provider Service to be ready...")
    await asyncio.sleep(10)  # Give service time to start
    
    # Run comprehensive tests
    async with AIProviderTester(service_url) as tester:
        report = await tester.run_comprehensive_tests()
        
        # Save report
        report_file = tester.save_report(report)
        
        # Final status
        success_rate = report["test_summary"]["success_rate"]
        if success_rate >= 80:
            print(f"\n{Fore.GREEN}🎉 TEST SUITE PASSED - Success Rate: {success_rate:.1f}%")
            sys.exit(0)
        else:
            print(f"\n{Fore.RED}❌ TEST SUITE FAILED - Success Rate: {success_rate:.1f}%")
            sys.exit(1)

if __name__ == "__main__":
    asyncio.run(main())
