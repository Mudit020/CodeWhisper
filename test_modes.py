#!/usr/bin/env python3
"""
Test script to verify both online and offline modes are working
"""

from online_mode import OnlineMode
from offline_mode import OfflineMode
import pytest

def test_online_mode():
    """Test online mode with API key"""
    print("Testing Online Mode...")
    online = OnlineMode()
    
    # Check API status
    status = online.get_api_status()
    print(f"API Status: {status}")
    
    if not status.get('has_api_key'):
        pytest.skip("No API key configured for online mode")
    
    print("✓ API key found")
    # Test with a simple query
    query = "What is Python?"
    print(f"Testing query: {query}")
    
    answer = online.get_answer(query)
    print(f"✓ Online mode working - Got response: {answer[:100]}...")
    assert isinstance(answer, str) and len(answer.strip()) > 0

def test_offline_mode():
    """Test offline mode"""
    print("\nTesting Offline Mode...")
    offline = OfflineMode()
    
    try:
        # Initialize offline mode
        offline.initialize()
        print("✓ Offline mode initialized")
        
        # Test with a simple query
        query = "how to create a git repository"
        print(f"Testing query: {query}")
        
        answer = offline.get_answer(query)
        print(f"✓ Offline mode working - Got response: {answer[:100]}...")
        assert isinstance(answer, str) and len(answer.strip()) > 0
        
    except Exception as e:
        pytest.fail(f"Offline mode failed: {e}")

def main():
    """Run all tests"""
    print("🤖 Testing AI Code Helper Modes")
    print("=" * 40)
    
    # Run tests and capture results for script output
    online_ok = True
    offline_ok = True
    try:
        test_online_mode()
    except Exception as e:
        online_ok = False
        print(f"\n✗ Online mode test failed: {e}")
    try:
        test_offline_mode()
    except Exception as e:
        offline_ok = False
        print(f"\n✗ Offline mode test failed: {e}")
    
    print("\n" + "=" * 40)
    print("Test Results:")
    print(f"Online Mode: {'✓ Working' if online_ok else '✗ Failed'}")
    print(f"Offline Mode: {'✓ Working' if offline_ok else '✗ Failed'}")
    
    if online_ok and offline_ok:
        print("\n🎉 Both modes are working correctly!")
        print("You can now run: python main.py")
    else:
        print("\n⚠ Some issues found. Check the output above.")

if __name__ == "__main__":
    main()
