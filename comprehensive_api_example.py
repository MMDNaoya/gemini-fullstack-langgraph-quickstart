


"""
Comprehensive LangGraph API Usage Examples

This script demonstrates how to use the LangGraph API service for external access,
including how to create runs, get results, and work with threads.
"""

import requests
import json
import time
import uuid
from typing import Dict, Any, Optional

# Configuration
BASE_URL = "http://localhost:8123"
ASSISTANT_ID = "fe096781-5601-53d2-b2f6-0d3403f7e9ca"

class LangGraphResearchAPI:
    """Comprehensive client for the LangGraph Research API."""
    
    def __init__(self, base_url: str = BASE_URL):
        self.base_url = base_url
        self.assistant_id = ASSISTANT_ID
    
    def create_stateless_run(self, question: str, **config) -> Dict[str, Any]:
        """
        Create a stateless run (no persistence).
        
        Args:
            question: Research question
            config: Additional configuration options
                - initial_search_query_count: Number of initial queries (default: 3)
                - max_research_loops: Maximum refinement loops (default: 2)
                - reasoning_model: Gemini model to use (default: gemini-2.5-pro)
        
        Returns:
            Run information with run_id and thread_id
        """
        url = f"{self.base_url}/runs"
        
        payload = {
            "assistant_id": self.assistant_id,
            "input": {
                "messages": [
                    {
                        "type": "human",
                        "content": question
                    }
                ],
                "initial_search_query_count": config.get('initial_search_query_count', 3),
                "max_research_loops": config.get('max_research_loops', 2),
                "reasoning_model": config.get('reasoning_model', 'gemini-2.5-pro')  # Updated to current model
            }
        }
        
        response = requests.post(url, json=payload, headers={"Content-Type": "application/json"})
        response.raise_for_status()
        
        return response.json()
    
    def create_thread(self, metadata: Optional[Dict] = None) -> str:
        """Create a new thread for persistent conversations."""
        url = f"{self.base_url}/threads"
        
        payload = {"metadata": metadata or {}}
        
        response = requests.post(url, json=payload, headers={"Content-Type": "application/json"})
        response.raise_for_status()
        
        return response.json()["thread_id"]
    
    def create_threaded_run(self, thread_id: str, question: str, **config) -> str:
        """
        Create a run on a specific thread.
        
        Args:
            thread_id: ID of the thread
            question: Research question
            config: Additional configuration options
        
        Returns:
            Run ID
        """
        url = f"{self.base_url}/threads/{thread_id}/runs"
        
        payload = {
            "assistant_id": self.assistant_id,
            "input": {
                "messages": [
                    {
                        "type": "human",
                        "content": question
                    }
                ],
                "initial_search_query_count": config.get('initial_search_query_count', 3),
                "max_research_loops": config.get('max_research_loops', 2),
                "reasoning_model": config.get('reasoning_model', 'gemini-2.5-pro')  # Updated to current model
            }
        }
        
        response = requests.post(url, json=payload, headers={"Content-Type": "application/json"})
        response.raise_for_status()
        
        return response.json()["run_id"]
    
    def get_thread_state(self, thread_id: str) -> Dict[str, Any]:
        """Get the current state of a thread."""
        url = f"{self.base_url}/threads/{thread_id}/state"
        
        response = requests.get(url)
        response.raise_for_status()
        
        return response.json()
    
    def get_run_result(self, thread_id: str, timeout: int = 60) -> Dict[str, Any]:
        """
        Wait for and get the result of a run.
        
        Args:
            thread_id: Thread ID containing the run
            timeout: Maximum time to wait in seconds
        
        Returns:
            Thread state with the results
        """
        start_time = time.time()
        
        while time.time() - start_time < timeout:
            state = self.get_thread_state(thread_id)
            
            # Check if run is complete
            if "values" in state and "messages" in state["values"]:
                # Look for AI response
                for msg in state["values"]["messages"]:
                    if msg.get("type") == "ai":
                        return state
            
            time.sleep(2)  # Wait before checking again
        
        raise TimeoutError(f"Run did not complete within {timeout} seconds")
    
    def list_assistants(self) -> list:
        """List all available assistants."""
        url = f"{self.base_url}/assistants/search"
        
        response = requests.post(url, json={})
        response.raise_for_status()
        
        return response.json()
    
    def get_thread_messages(self, thread_id: str) -> list:
        """Extract messages from thread state."""
        state = self.get_thread_state(thread_id)
        return state.get("values", {}).get("messages", [])


def example_1_basic_research():
    """Example 1: Basic stateless research."""
    print("=== Example 1: Basic Stateless Research ===")
    
    api = LangGraphResearchAPI()
    
    try:
        # Create a stateless run
        result = api.create_stateless_run(
            "What is machine learning?",
            initial_search_query_count=2,
            max_research_loops=1
        )
        
        print(f"✅ Run created successfully")
        print(f"   Run ID: {result['run_id']}")
        print(f"   Thread ID: {result['thread_id']}")
        print(f"   Status: {result['status']}")
        
        # Get the results
        thread_state = api.get_thread_state(result['thread_id'])
        messages = api.get_thread_messages(result['thread_id'])
        
        print(f"\n📋 Results:")
        for msg in messages:
            if msg.get("type") == "ai":
                content = msg.get("content", "")
                print(f"🤖 AI Response:")
                print(content[:500] + "..." if len(content) > 500 else content)
                break
        
    except Exception as e:
        print(f"❌ Error: {e}")


def example_2_threaded_research():
    """Example 2: Threaded research with persistence."""
    print("\n=== Example 2: Threaded Research ===")
    
    api = LangGraphResearchAPI()
    
    try:
        # Create a thread
        thread_id = api.create_thread({"type": "research", "topic": "AI Ethics"})
        print(f"✅ Thread created: {thread_id}")
        
        # Create a run on the thread
        run_id = api.create_threaded_run(
            thread_id,
            "What are the ethical considerations of AI?",
            initial_search_query_count=3,
            max_research_loops=2
        )
        print(f"✅ Run created: {run_id}")
        
        # Get the results
        thread_state = api.get_run_result(thread_id, timeout=120)
        messages = api.get_thread_messages(thread_id)
        
        print(f"\n📋 Thread Results:")
        for msg in messages:
            if msg.get("type") == "ai":
                content = msg.get("content", "")
                print(f"🤖 AI Response:")
                print(content[:600] + "..." if len(content) > 600 else content)
                break
        
        # Show thread metadata
        print(f"\n📊 Thread Information:")
        print(f"   Thread ID: {thread_id}")
        print(f"   Message Count: {len(messages)}")
        print(f"   Run Status: {thread_state.get('metadata', {}).get('status', 'unknown')}")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def example_3_multiple_questions():
    """Example 3: Multiple research questions."""
    print("\n=== Example 3: Multiple Research Questions ===")
    
    api = LangGraphResearchAPI()
    
    questions = [
        "What is blockchain technology?",
        "How does cryptocurrency work?",
        "What are the environmental impacts of Bitcoin mining?"
    ]
    
    try:
        results = []
        
        for i, question in enumerate(questions, 1):
            print(f"\n🔍 Question {i}: {question}")
            
            result = api.create_stateless_run(
                question,
                initial_search_query_count=2,
                max_research_loops=1
            )
            
            thread_state = api.get_thread_state(result['thread_id'])
            messages = api.get_thread_messages(result['thread_id'])
            
            # Extract AI response
            ai_response = None
            for msg in messages:
                if msg.get("type") == "ai":
                    ai_response = msg.get("content", "")
                    break
            
            results.append({
                "question": question,
                "thread_id": result['thread_id'],
                "response": ai_response
            })
            
            if ai_response:
                print(f"✅ Answer: {ai_response[:200]}...")
        
        # Summary
        print(f"\n📊 Summary:")
        print(f"   Total questions: {len(questions)}")
        print(f"   Successful responses: {len([r for r in results if r['response']])}")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def example_4_custom_configuration():
    """Example 4: Research with custom configuration."""
    print("\n=== Example 4: Custom Configuration ===")
    
    api = LangGraphResearchAPI()
    
    try:
        # Research with comprehensive parameters
        result = api.create_stateless_run(
            "What are the latest developments in renewable energy?",
            initial_search_query_count=4,  # More queries for comprehensive research
            max_research_loops=3,          # More refinement loops
            reasoning_model="gemini-2.5-pro"  # Updated to current model
        )
        
        print(f"✅ Comprehensive research run created")
        print(f"   Thread ID: {result['thread_id']}")
        
        # Get detailed results
        thread_state = api.get_thread_state(result['thread_id'])
        messages = api.get_thread_messages(result['thread_id'])
        
        print(f"\n📋 Research Results:")
        for msg in messages:
            if msg.get("type") == "ai":
                content = msg.get("content", "")
                print(f"🤖 AI Response:")
                print(content[:800] + "..." if len(content) > 800 else content)
                break
        
        # Show research metadata
        if "metadata" in thread_state:
            print(f"\n📊 Research Metadata:")
            print(f"   Keys: {list(thread_state['metadata'].keys())}")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def example_5_api_info():
    """Example 5: Get API information."""
    print("\n=== Example 5: API Information ===")
    
    api = LangGraphResearchAPI()
    
    try:
        # List assistants
        assistants = api.list_assistants()
        print(f"✅ Found {len(assistants)} assistant(s):")
        
        for assistant in assistants:
            print(f"   🤖 {assistant.get('name', 'Unknown')}")
            print(f"      ID: {assistant.get('assistant_id', 'Unknown')}")
            print(f"      Graph: {assistant.get('graph_id', 'Unknown')}")
            print(f"      Version: {assistant.get('version', 'Unknown')}")
            print()
        
        # Test API connectivity
        try:
            response = requests.get(f"{api.base_url}/ok", timeout=5)
            if response.status_code == 200:
                print("✅ API health check passed")
            else:
                print(f"⚠️  API health check returned: {response.status_code}")
        except Exception as e:
            print(f"⚠️  API health check failed: {e}")
        
    except Exception as e:
        print(f"❌ Error: {e}")


def main():
    """Run all examples."""
    print("🚀 Comprehensive LangGraph API Examples")
    print("=" * 60)
    print(f"🌐 Service URL: {BASE_URL}")
    print(f"🤖 Assistant: {ASSISTANT_ID}")
    print()
    
    # Run all examples
    example_1_basic_research()
    example_2_threaded_research()
    example_3_multiple_questions()
    example_4_custom_configuration()
    example_5_api_info()
    
    print("\n" + "=" * 60)
    print("✅ All examples completed!")
    print("\n📚 API Documentation: http://localhost:8123/docs")
    print("\n💡 Key Features:")
    print("   • Stateless runs for quick research")
    print("   • Threaded runs for persistent conversations")
    print("   • Configurable research parameters")
    print("   • Web search with Google Search API")
    print("   • Iterative research refinement")
    print("   • Citation-based answers")


if __name__ == "__main__":
    main()


