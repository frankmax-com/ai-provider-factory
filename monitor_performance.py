#!/usr/bin/env python3
"""
AI Provider Agent - Performance Monitor
=====================================

Real-time monitoring of resource usage, API performance, and provider health.
"""

import asyncio
import aiohttp
import time
import json
import subprocess
import sys
from datetime import datetime
from typing import Dict, List
import signal

class AIProviderMonitor:
    """Real-time performance monitoring for AI Provider Agent"""
    
    def __init__(self, service_url: str = "http://localhost:8080"):
        self.service_url = service_url
        self.monitoring = True
        self.session = None
        
    async def __aenter__(self):
        self.session = aiohttp.ClientSession()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if self.session:
            await self.session.close()
    
    def signal_handler(self, signum, frame):
        """Handle Ctrl+C gracefully"""
        print("\n🛑 Stopping monitor...")
        self.monitoring = False
    
    async def get_docker_stats(self) -> Dict[str, Dict]:
        """Get Docker container resource usage"""
        try:
            result = subprocess.run([
                "docker", "stats", "--no-stream", "--format",
                "{{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.MemPerc}}\t{{.NetIO}}\t{{.BlockIO}}"
            ], capture_output=True, text=True, timeout=10)
            
            stats = {}
            for line in result.stdout.strip().split('\n'):
                if line and '\t' in line:
                    parts = line.split('\t')
                    if len(parts) >= 6:
                        container = parts[0]
                        if 'ai-provider' in container or 'redis' in container:
                            stats[container] = {
                                "cpu_percent": parts[1],
                                "memory_usage": parts[2],
                                "memory_percent": parts[3],
                                "network_io": parts[4],
                                "block_io": parts[5]
                            }
            return stats
        except Exception as e:
            return {"error": str(e)}
    
    async def get_service_metrics(self) -> Dict:
        """Get AI service internal metrics"""
        try:
            async with self.session.get(f"{self.service_url}/usage") as response:
                if response.status == 200:
                    return await response.json()
                else:
                    return {"error": f"HTTP {response.status}"}
        except Exception as e:
            return {"error": str(e)}
    
    async def test_response_time(self) -> Dict:
        """Test current response time"""
        start_time = time.time()
        try:
            async with self.session.post(
                f"{self.service_url}/chat",
                json={
                    "message": "Quick response test",
                    "task_type": "conversation",
                    "max_tokens": 50,
                    "agent_id": "monitor"
                }
            ) as response:
                response_time = time.time() - start_time
                
                if response.status == 200:
                    data = await response.json()
                    return {
                        "response_time": response_time,
                        "provider": data.get("provider", "unknown"),
                        "model": data.get("model", "unknown"),
                        "tokens": data.get("tokens_used", 0),
                        "cached": data.get("cached", False),
                        "success": True
                    }
                else:
                    return {
                        "response_time": response_time,
                        "error": f"HTTP {response.status}",
                        "success": False
                    }
        except Exception as e:
            return {
                "response_time": time.time() - start_time,
                "error": str(e),
                "success": False
            }
    
    def format_memory(self, mem_str: str) -> str:
        """Format memory usage for display"""
        try:
            if '/' in mem_str:
                used, total = mem_str.split(' / ')
                return f"{used:>8} / {total:<8}"
            return mem_str
        except:
            return mem_str
    
    async def monitor_loop(self):
        """Main monitoring loop"""
        print("🔍 AI Provider Agent - Performance Monitor")
        print("=" * 80)
        print("📊 Monitoring resource usage, response times, and provider health")
        print("Press Ctrl+C to stop monitoring\n")
        
        iteration = 0
        while self.monitoring:
            try:
                iteration += 1
                timestamp = datetime.now().strftime("%H:%M:%S")
                
                # Get metrics concurrently
                docker_stats, service_metrics, response_test = await asyncio.gather(
                    self.get_docker_stats(),
                    self.get_service_metrics(),
                    self.test_response_time(),
                    return_exceptions=True
                )
                
                # Clear screen every 20 iterations for fresh display
                if iteration % 20 == 1:
                    subprocess.run(["cls" if sys.platform == "win32" else "clear"], shell=True)
                    print("🔍 AI Provider Agent - Performance Monitor")
                    print("=" * 80)
                
                print(f"\n⏰ {timestamp} (Update #{iteration})")
                print("-" * 80)
                
                # Docker container stats
                if isinstance(docker_stats, dict) and "error" not in docker_stats:
                    print("🐳 CONTAINER RESOURCE USAGE:")
                    for container, stats in docker_stats.items():
                        mem_usage = self.format_memory(stats["memory_usage"])
                        print(f"   {container[:25]:<25} | CPU: {stats['cpu_percent']:>6} | RAM: {mem_usage} ({stats['memory_percent']:>6})")
                else:
                    print(f"🐳 CONTAINER STATS: ❌ {docker_stats.get('error', 'Unable to fetch')}")
                
                # Response time test
                print(f"\n⚡ RESPONSE TIME TEST:")
                if isinstance(response_test, dict):
                    if response_test.get("success", False):
                        cached_icon = "💾" if response_test.get("cached", False) else "🔄"
                        print(f"   {cached_icon} {response_test['response_time']:.3f}s | {response_test['provider']}/{response_test['model']} | {response_test['tokens']} tokens")
                    else:
                        print(f"   ❌ {response_test.get('response_time', 0):.3f}s | Error: {response_test.get('error', 'Unknown')}")
                else:
                    print(f"   ❌ Response test failed")
                
                # Service metrics
                print(f"\n📈 SERVICE METRICS:")
                if isinstance(service_metrics, dict) and "error" not in service_metrics:
                    total_providers = service_metrics.get("total_providers", 0)
                    cache_size = service_metrics.get("cache_size", 0)
                    
                    print(f"   🔌 Active Providers: {total_providers}")
                    print(f"   💾 Cache Size: {cache_size} entries")
                    
                    # Daily usage if available
                    daily_usage = service_metrics.get("daily_usage", {})
                    if daily_usage:
                        total_requests = sum(daily_usage.values())
                        print(f"   📊 Daily Requests: {total_requests}")
                        
                        # Top providers by usage
                        sorted_usage = sorted(daily_usage.items(), key=lambda x: x[1], reverse=True)
                        for provider, usage in sorted_usage[:3]:
                            provider_name = provider.split('_')[0] if '_' in provider else provider
                            print(f"      • {provider_name}: {usage}")
                else:
                    print(f"   ❌ Service metrics: {service_metrics.get('error', 'Unable to fetch')}")
                
                # Health indicators
                health_indicators = []
                
                # Check if containers are using too much memory
                if isinstance(docker_stats, dict):
                    for container, stats in docker_stats.items():
                        try:
                            mem_percent = float(stats["memory_percent"].rstrip('%'))
                            if mem_percent > 80:
                                health_indicators.append(f"⚠️  {container} memory usage high: {mem_percent:.1f}%")
                        except:
                            pass
                
                # Check response time
                if isinstance(response_test, dict):
                    if response_test.get("success", False):
                        if response_test["response_time"] > 5.0:
                            health_indicators.append(f"⚠️  High response time: {response_test['response_time']:.2f}s")
                    else:
                        health_indicators.append("🔴 API requests failing")
                
                if health_indicators:
                    print(f"\n⚠️  HEALTH ALERTS:")
                    for alert in health_indicators:
                        print(f"   {alert}")
                else:
                    print(f"\n✅ SYSTEM HEALTH: All systems operating normally")
                
                print("-" * 80)
                
                # Wait for next update
                await asyncio.sleep(5)
                
            except KeyboardInterrupt:
                break
            except Exception as e:
                print(f"❌ Monitor error: {e}")
                await asyncio.sleep(5)
        
        print("\n🛑 Monitoring stopped.")

async def main():
    """Main monitoring execution"""
    service_url = "http://localhost:8080"
    if len(sys.argv) > 1:
        service_url = sys.argv[1]
    
    # Setup signal handler for graceful shutdown
    monitor = AIProviderMonitor(service_url)
    signal.signal(signal.SIGINT, monitor.signal_handler)
    
    async with monitor:
        await monitor.monitor_loop()

if __name__ == "__main__":
    asyncio.run(main())
