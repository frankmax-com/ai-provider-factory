import json
import os
import sys

# Add the src directory to the path
sys.path.append('./src')

from ai_provider_agent import ProviderType

def check_config_alignment():
    """Check alignment between config file and service provider types"""
    
    # Load config file
    with open('./config/ai_providers_config.json', 'r') as f:
        config = json.load(f)
    
    print("🔍 Config vs Service Provider Type Analysis")
    print("=" * 60)
    
    # Get all provider types from config
    config_providers = []
    for provider in config['providers']:
        provider_type = provider.get('type')
        enabled = provider.get('enabled', False)
        priority = provider.get('priority', 999)
        models = len(provider.get('models', []))
        config_providers.append({
            'type': provider_type,
            'enabled': enabled,
            'priority': priority,
            'models': models
        })
    
    # Get all provider types from service enum
    service_providers = [pt.value for pt in ProviderType]
    
    print(f"📋 Config File Providers: {len(config_providers)}")
    print(f"🔧 Service Enum Providers: {len(service_providers)}")
    print()
    
    # Check alignment
    aligned = []
    missing_in_service = []
    missing_in_config = []
    
    for cp in config_providers:
        if cp['type'] in service_providers:
            aligned.append(cp)
        else:
            missing_in_service.append(cp)
    
    for sp in service_providers:
        found = False
        for cp in config_providers:
            if cp['type'] == sp:
                found = True
                break
        if not found:
            missing_in_config.append(sp)
    
    print("✅ ALIGNED PROVIDERS:")
    for provider in sorted(aligned, key=lambda x: x['priority']):
        status = "🟢 ENABLED" if provider['enabled'] else "🔴 DISABLED"
        print(f"   {provider['type']:20} | Priority {provider['priority']:2} | {provider['models']:2} models | {status}")
    
    print(f"\n❌ IN CONFIG BUT NOT IN SERVICE ({len(missing_in_service)}):")
    for provider in missing_in_service:
        status = "🟢 ENABLED" if provider['enabled'] else "🔴 DISABLED"
        print(f"   {provider['type']:20} | Priority {provider['priority']:2} | {provider['models']:2} models | {status}")
    
    print(f"\n⚠️  IN SERVICE BUT NOT IN CONFIG ({len(missing_in_config)}):")
    for provider_type in missing_in_config:
        print(f"   {provider_type}")
    
    print(f"\n📊 SUMMARY:")
    print(f"   Aligned: {len(aligned)}")
    print(f"   Config only: {len(missing_in_service)}")
    print(f"   Service only: {len(missing_in_config)}")

if __name__ == "__main__":
    check_config_alignment()
