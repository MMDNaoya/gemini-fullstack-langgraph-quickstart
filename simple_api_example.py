


"""
Simple API Usage Example for LangGraph Research Agent

This script shows how to make direct API calls to the LangGraph service.
"""

import requests
import json

# API base URL
BASE_URL = "http://localhost:8123"

# Assistant ID for the research agent
ASSISTANT_ID = "fe096781-5601-53d2-b2f6-0d3403f7e9ca"

def make_research_request(question, initial_queries=3, max_loops=2):
    """
    Make a research request to the LangGraph API.
    
    Args:
        question: The research question
        initial_queries: Number of initial search queries
        max_loops: Maximum research refinement loops
    
    Returns:
        API response
    """
    url = f"{BASE_URL}/runs"
    
    payload = {
        "assistant_id": ASSISTANT_ID,
        "input": {
            "messages": [
                {
                    "type": "human",
                    "content": question
                }
            ],
            "initial_search_query_count": initial_queries,
            "max_research_loops": max_loops,
            "reasoning_model": "gemini-2.5-pro"  # Updated to current model
        }
    }
    
    headers = {
        "Content-Type": "application/json"
    }
    
    print(f"Making research request for: {question}")
    print(f"URL: {url}")
    print(f"Payload: {json.dumps(payload, indent=2)}")
    
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=120)
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ Request successful!")
            print(f"Response keys: {list(result.keys())}")
            
            # Extract and display the AI response
            if "messages" in result:
                for msg in result["messages"]:
                    if msg.get("type") == "ai":
                        content = msg.get("content", "")
                        print(f"\n🤖 AI Response:")
                        print(content[:500] + "..." if len(content) > 500 else content)
                        break
            
            return result
        else:
            print(f"❌ HTTP Error {response.status_code}: {response.text}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Network Error: {e}")
        return None

def list_assistants():
    """List all available assistants."""
    url = f"{BASE_URL}/assistants/search"
    
    try:
        response = requests.post(url, json={})
        
        if response.status_code == 200:
            assistants = response.json()
            print(f"📋 Found {len(assistants)} assistant(s):")
            
            for assistant in assistants:
                print(f"  - {assistant.get('name', 'Unknown')}")
                print(f"    ID: {assistant.get('assistant_id', 'Unknown')}")
                print(f"    Graph: {assistant.get('graph_id', 'Unknown')}")
                print()
            
            return assistants
        else:
            print(f"❌ Error listing assistants: {response.text}")
            return None
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Network Error: {e}")
        return None

def test_api_connection():
    """Test if the API is accessible."""
    try:
        # Test the docs endpoint
        response = requests.get(f"{BASE_URL}/docs", timeout=10)
        if response.status_code == 200:
            print("✅ API is accessible!")
            print(f"📚 API docs available at: {BASE_URL}/docs")
            return True
        else:
            print(f"❌ API returned status code: {response.status_code}")
            return False
            
    except requests.exceptions.RequestException as e:
        print(f"❌ Cannot connect to API at {BASE_URL}")
        print(f"   Error: {e}")
        return False

def main():
    """Main function to run the examples."""
    print("🚀 LangGraph API Simple Example")
    print("=" * 40)
    
    # Test API connection
    if not test_api_connection():
        print("\n❌ Please start the LangGraph service first:")
        print("   cd /workspace/gemini-fullstack-langgraph-quickstart/backend")
        print("   langgraph dev --port 8123")
        return
    
    print()
    
    # List assistants
    print("📋 Listing available assistants...")
    assistants = list_assistants()
    
    if assistants:
        print("\n🔬 Making research requests...")
        
        # Example 1: Simple research question
        print("\n" + "="*50)
        print("Example 1: Simple Research Question")
        print("="*50)
        
        result1 = make_research_request(
            "What is artificial intelligence?",
            initial_queries=2,
            max_loops=1
        )
        
        # Example 2: More complex research
        print("\n" + "="*50)
        print("Example 2: Complex Research Question")
        print("="*50)
        
        result2 = make_research_request(
            "What are the latest developments in quantum computing?",
            initial_queries=3,
            max_loops=2
        )
        
        # Example 3: Technical research
        print("\n" + "="*50)
        print("Example 3: Technical Research Question")
        print("="*50)
        
        result3 = make_research_request(
            "How do neural networks work in machine learning?",
            initial_queries=2,
            max_loops=1
        )
    
    print("\n" + "="*50)
    print("✅ All examples completed!")
    print("\n💡 Tips for using the API:")
    print("   - Use smaller initial_query_count for faster responses")
    print("   - Increase max_research_loops for more comprehensive research")
    print("   - Check the API docs at /docs for all available endpoints")
    print("   - The service uses Google Gemini for web research and reasoning")

if __name__ == "__main__":
    main()


