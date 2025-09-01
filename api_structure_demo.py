



"""
LangGraph API Structure Demonstration

This script demonstrates the API structure and available endpoints
without waiting for long-running research tasks.
"""

import requests
import json
import time

# Configuration
BASE_URL = "http://localhost:8123"
ASSISTANT_ID = "fe096781-5601-53d2-b2f6-0d3403f7e9ca"

def test_api_connectivity():
    """Test API connectivity and get basic info."""
    print("🔌 Testing API Connectivity")
    print("-" * 40)
    
    try:
        # Test health endpoint
        response = requests.get(f"{BASE_URL}/ok", timeout=5)
        if response.status_code == 200:
            print("✅ API health check passed")
        else:
            print(f"⚠️  API health check returned: {response.status_code}")
        
        # Test info endpoint
        response = requests.get(f"{BASE_URL}/info", timeout=5)
        if response.status_code == 200:
            info = response.json()
            print(f"✅ API info: {info.get('title', 'Unknown')} v{info.get('version', 'Unknown')}")
        
        return True
    except Exception as e:
        print(f"❌ API connectivity error: {e}")
        return False

def demonstrate_api_endpoints():
    """Demonstrate available API endpoints."""
    print("\n📋 Available API Endpoints")
    print("-" * 40)
    
    try:
        # Get OpenAPI spec
        response = requests.get(f"{BASE_URL}/openapi.json", timeout=10)
        if response.status_code == 200:
            spec = response.json()
            paths = spec.get("paths", {})
            
            print(f"📚 Total endpoints: {len(paths)}")
            
            # Group endpoints by category
            categories = {
                "Assistants": [p for p in paths.keys() if "/assistants" in p],
                "Threads": [p for p in paths.keys() if "/threads" in p],
                "Runs": [p for p in paths.keys() if "/runs" in p],
                "System": [p for p in paths.keys() if p in ["/info", "/ok", "/metrics"]]
            }
            
            for category, endpoints in categories.items():
                if endpoints:
                    print(f"\n📁 {category}:")
                    for endpoint in endpoints[:5]:  # Show first 5 of each category
                        print(f"   {endpoint}")
                    if len(endpoints) > 5:
                        print(f"   ... and {len(endpoints) - 5} more")
            
            return True
    except Exception as e:
        print(f"❌ Error getting API spec: {e}")
        return False

def demonstrate_assistant_operations():
    """Demonstrate assistant-related operations."""
    print("\n🤖 Assistant Operations")
    print("-" * 40)
    
    try:
        # List assistants
        response = requests.post(f"{BASE_URL}/assistants/search", json={})
        if response.status_code == 200:
            assistants = response.json()
            print(f"✅ Found {len(assistants)} assistant(s):")
            
            for assistant in assistants:
                print(f"   📋 {assistant.get('name', 'Unknown')}")
                print(f"      ID: {assistant.get('assistant_id', 'Unknown')}")
                print(f"      Graph: {assistant.get('graph_id', 'Unknown')}")
                print(f"      Version: {assistant.get('version', 'Unknown')}")
                print()
        
        # Create a new assistant (demo)
        print("📝 Creating demo assistant...")
        assistant_data = {
            "name": "demo-research-assistant",
            "description": "Demo assistant for testing",
            "config": {}
        }
        
        response = requests.post(f"{BASE_URL}/assistants", json=assistant_data)
        if response.status_code == 200:
            new_assistant = response.json()
            print(f"✅ Created assistant: {new_assistant.get('assistant_id')}")
        else:
            print(f"⚠️  Assistant creation returned: {response.status_code}")
        
        return True
    except Exception as e:
        print(f"❌ Assistant operations error: {e}")
        return False

def demonstrate_thread_operations():
    """Demonstrate thread-related operations."""
    print("\n🧵 Thread Operations")
    print("-" * 40)
    
    try:
        # Create a thread
        thread_data = {
            "metadata": {
                "type": "demo",
                "created_by": "api_demo",
                "timestamp": time.time()
            }
        }
        
        response = requests.post(f"{BASE_URL}/threads", json=thread_data)
        if response.status_code == 200:
            thread_info = response.json()
            thread_id = thread_info["thread_id"]
            print(f"✅ Created thread: {thread_id}")
            
            # Get thread state
            response = requests.get(f"{BASE_URL}/threads/{thread_id}/state")
            if response.status_code == 200:
                state = response.json()
                print(f"✅ Thread state: {list(state.keys())}")
            
            # List threads
            response = requests.post(f"{BASE_URL}/threads/search", json={})
            if response.status_code == 200:
                threads = response.json()
                print(f"✅ Total threads: {len(threads)}")
            
            return thread_id
        else:
            print(f"⚠️  Thread creation returned: {response.status_code}")
            return None
    except Exception as e:
        print(f"❌ Thread operations error: {e}")
        return None

def demonstrate_run_structure():
    """Demonstrate run structure and payload format."""
    print("\n🏃 Run Structure Demonstration")
    print("-" * 40)
    
    # Show example run payload
    example_payload = {
        "assistant_id": ASSISTANT_ID,
        "input": {
            "messages": [
                {
                    "type": "human",
                    "content": "What is artificial intelligence?"
                }
            ],
            "initial_search_query_count": 3,
            "max_research_loops": 2,
            "reasoning_model": "gemini-2.5-pro"  # Updated to current model
        }
    }
    
    print("📝 Example Run Payload:")
    print(json.dumps(example_payload, indent=2))
    
    # Show expected response structure
    example_response = {
        "run_id": "019902a6-723b-7152-b801-0996accd452c",
        "thread_id": "f50a7270-15a3-4ec6-a817-4fb944efe6aa",
        "assistant_id": ASSISTANT_ID,
        "status": "completed",
        "metadata": {
            "created_at": "2024-01-01T00:00:00Z",
            "updated_at": "2024-01-01T00:05:00Z"
        },
        "kwargs": {},
        "multitask_strategy": "restart",
        "created_at": "2024-01-01T00:00:00Z",
        "updated_at": "2024-01-01T00:05:00Z"
    }
    
    print("\n📋 Example Run Response:")
    print(json.dumps(example_response, indent=2))
    
    return True

def demonstrate_configuration_options():
    """Demonstrate configuration options for research runs."""
    print("\n⚙️ Configuration Options")
    print("-" * 40)
    
    configurations = [
        {
            "name": "Quick Research",
            "config": {
                "initial_search_query_count": 2,
                "max_research_loops": 1,
                "reasoning_model": "gemini-2.5-pro"  # Updated to current model
            }
        },
        {
            "name": "Comprehensive Research", 
            "config": {
                "initial_search_query_count": 4,
                "max_research_loops": 3,
                "reasoning_model": "gemini-2.5-pro"  # Updated to current model
            }
        },
        {
            "name": "Deep Analysis",
            "config": {
                "initial_search_query_count": 5,
                "max_research_loops": 5,
                "reasoning_model": "gemini-2.5-pro"  # Updated to current model
            }
        }
    ]
    
    for config in configurations:
        print(f"\n🔍 {config['name']}:")
        print(f"   Initial Queries: {config['config']['initial_search_query_count']}")
        print(f"   Max Research Loops: {config['config']['max_research_loops']}")
        print(f"   Model: {config['config']['reasoning_model']}")
    
    return True

def show_api_documentation():
    """Show where to find API documentation."""
    print("\n📚 API Documentation")
    print("-" * 40)
    
    docs_url = f"{BASE_URL}/docs"
    print(f"🌐 Interactive API Docs: {docs_url}")
    print("📖 OpenAPI Specification: /openapi.json")
    print("🔍 Scalar API Reference: /docs")
    
    print("\n💡 Key Features:")
    print("   • RESTful API with comprehensive endpoints")
    print("   • Stateless and threaded run modes")
    print("   • Configurable research parameters")
    print("   • Real-time streaming support")
    print("   • Thread persistence and management")
    print("   • Assistant and graph management")
    
    return True

def main():
    """Main demonstration function."""
    print("🚀 LangGraph API Structure Demonstration")
    print("=" * 60)
    print(f"🌐 Service URL: {BASE_URL}")
    print(f"🤖 Default Assistant: {ASSISTANT_ID}")
    print()
    
    # Run demonstrations
    success = True
    
    success &= test_api_connectivity()
    success &= demonstrate_api_endpoints()
    success &= demonstrate_assistant_operations()
    thread_id = demonstrate_thread_operations()
    success &= demonstrate_run_structure()
    success &= demonstrate_configuration_options()
    success &= show_api_documentation()
    
    print("\n" + "=" * 60)
    if success:
        print("✅ All demonstrations completed successfully!")
    else:
        print("⚠️  Some demonstrations encountered issues")
    
    print("\n🎯 Next Steps:")
    print("   1. Visit the API docs at /docs for interactive exploration")
    print("   2. Use the provided payload examples in your applications")
    print("   3. Configure research parameters based on your needs")
    print("   4. Implement proper error handling for production use")
    print("   5. Consider using the LangGraph SDK for advanced features")

if __name__ == "__main__":
    main()



