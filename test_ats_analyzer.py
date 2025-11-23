#!/usr/bin/env python
"""
Test script for Advanced ATS Analyzer
Verifies Ollama connectivity and model availability
"""

import os
import sys
import requests

# Add backend to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

# Django setup
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
import django
django.setup()

from apps.cv_analysis.ats_advanced_service import AdvancedATSAnalyzer

def test_ollama_connection():
    """Test Ollama API connection"""
    print("🔍 Testing Ollama connection...")
    
    ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
    
    try:
        response = requests.get(f"{ollama_url}/api/tags", timeout=5)
        if response.status_code == 200:
            models = response.json().get('models', [])
            print(f"✅ Ollama is running at {ollama_url}")
            print(f"📦 Available models: {[m['name'] for m in models]}")
            return True
        else:
            print(f"❌ Ollama returned status {response.status_code}")
            return False
    except requests.exceptions.RequestException as e:
        print(f"❌ Cannot connect to Ollama: {e}")
        return False

def test_model_availability():
    """Test if required model is available"""
    print("\n🔍 Testing model availability...")
    
    ollama_url = os.getenv("OLLAMA_URL", "http://localhost:11434")
    model_name = os.getenv("OLLAMA_MODEL", "llama3.2:3b")
    
    try:
        response = requests.get(f"{ollama_url}/api/tags", timeout=5)
        models = response.json().get('models', [])
        model_names = [m['name'] for m in models]
        
        if model_name in model_names:
            print(f"✅ Model '{model_name}' is available")
            return True
        else:
            print(f"❌ Model '{model_name}' not found")
            print(f"   Available: {model_names}")
            print(f"\n   Download with: docker exec modular_platform_ollama ollama pull {model_name}")
            return False
    except Exception as e:
        print(f"❌ Error checking model: {e}")
        return False

def test_basic_analysis():
    """Test basic ATS analysis"""
    print("\n🔍 Testing basic ATS analysis...")
    
    sample_cv = """
    John Doe
    Email: john.doe@example.com
    Phone: +33 6 12 34 56 78
    LinkedIn: linkedin.com/in/johndoe
    
    PROFESSIONAL SUMMARY
    Experienced software engineer with 5+ years in full-stack development.
    
    EXPERIENCE
    Senior Developer at TechCorp (2020-2025)
    - Developed microservices architecture using Python and Docker
    - Improved system performance by 40%
    - Led a team of 5 developers
    
    EDUCATION
    Master in Computer Science, MIT (2018-2020)
    
    SKILLS
    Python, JavaScript, React, Docker, AWS, PostgreSQL, Git
    """
    
    try:
        analyzer = AdvancedATSAnalyzer()
        result = analyzer.analyze_ats_comprehensive(sample_cv)
        
        print(f"✅ Analysis completed!")
        print(f"   Overall Score: {result.get('overall_score', 0)}/100")
        
        metrics = result.get('metrics', {})
        print(f"   Metrics calculated: {len(metrics)}")
        
        for name, data in list(metrics.items())[:3]:
            print(f"   • {name}: {data.get('score', 0)}/100")
        
        return True
    except Exception as e:
        print(f"❌ Analysis failed: {e}")
        import traceback
        traceback.print_exc()
        return False

def test_llm_call():
    """Test direct LLM call"""
    print("\n🔍 Testing LLM call...")
    
    try:
        analyzer = AdvancedATSAnalyzer()
        messages = [
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Say 'Hello, ATS Checker!'"}
        ]
        
        response = analyzer.call_llama(messages)
        
        if response and len(response) > 0:
            print(f"✅ LLM responded: {response[:100]}...")
            return True
        else:
            print("❌ LLM returned empty response")
            return False
    except Exception as e:
        print(f"❌ LLM call failed: {e}")
        return False

def main():
    print("=" * 60)
    print("🧪 ADVANCED ATS ANALYZER - TEST SUITE")
    print("=" * 60)
    
    results = {
        "Ollama Connection": test_ollama_connection(),
        "Model Availability": test_model_availability(),
        "LLM Call": False,  # Will test only if Ollama is ready
        "Basic Analysis": False,
    }
    
    # Only test LLM if Ollama and model are ready
    if results["Ollama Connection"] and results["Model Availability"]:
        results["LLM Call"] = test_llm_call()
        results["Basic Analysis"] = test_basic_analysis()
    
    print("\n" + "=" * 60)
    print("📊 TEST RESULTS")
    print("=" * 60)
    
    for test_name, passed in results.items():
        status = "✅ PASS" if passed else "❌ FAIL"
        print(f"{status} - {test_name}")
    
    all_passed = all(results.values())
    
    if all_passed:
        print("\n🎉 All tests passed! ATS Analyzer is ready to use.")
        return 0
    else:
        print("\n⚠️  Some tests failed. Please check the errors above.")
        return 1

if __name__ == "__main__":
    sys.exit(main())
