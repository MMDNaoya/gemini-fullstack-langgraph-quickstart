

"""
Gemini Fullstack LangGraph API Usage Examples

This script demonstrates how to use the LangGraph API service running on http://localhost:8123
for external API access. The service provides a research agent that can perform web research
using Google Search API and provide comprehensive answers with citations.
"""

import requests
import json
import uuid
from typing import Dict, Any, Optional

class LangGraphAPIClient:
    """Client for interacting with the LangGraph API service."""
    
    def __init__(self, base_url: str = "http://localhost:8123"):
        self.base_url = base_url
        self.assistant_id = "fe096781-5601-53d2-b2f6-0d3403f7e9ca"  # pro-search-agent
        
    def create_thread(self, initial_message: str, **kwargs) -> str:
        """Create a new thread for conversation."""
        thread_data = {
            "metadata": {"type": "research", "question": initial_message[:50]}
        }
        
        response = requests.post(
            f"{self.base_url}/threads",
            json=thread_data,
            headers={"Content-Type": "application/json"}
        )
        response.raise_for_status()
        
        thread_info = response.json()
        return thread_info["thread_id"]
    
    def create_stateless_run(self, 
                           question: str,
                           initial_search_query_count: int = 3,
                           max_research_loops: int = 2,
                           reasoning_model: str = "gemini-2.5-pro") -> Dict[str, Any]:
        """
        Create a stateless run of the research agent.
        
        Args:
            question: The research question to investigate
            initial_search_query_count: Number of initial search queries to generate
            max_research_loops: Maximum number of research refinement loops
            reasoning_model: Gemini model to use for reasoning (updated to gemini-2.5-pro)
            
        Returns:
            Dictionary containing the run results
        """
        run_data = {
            "assistant_id": self.assistant_id,
            "input": {
                "messages": [
                    {
                        "type": "human",
                        "content": question
                    }
                ],
                "initial_search_query_count": initial_search_query_count,
                "max_research_loops": max_research_loops,
                "reasoning_model": reasoning_model
            }
        }
        
        response = requests.post(
            f"{self.base_url}/runs",
            json=run_data,
            headers={"Content-Type": "application/json"}
        )
        response.raise_for_status()
        
        return response.json()
    
    def create_threaded_run(self,
                          thread_id: str,
                          question: str,
                          initial_search_query_count: int = 3,
                          max_research_loops: int = 2,
                          reasoning_model: str = "gemini-2.5-pro") -> str:
        """
        Create a run on a specific thread.
        
        Args:
            thread_id: ID of the thread to run on
            question: The research question to investigate
            initial_search_query_count: Number of initial search queries to generate
            max_research_loops: Maximum number of research refinement loops
            reasoning_model: Gemini model to use for reasoning (updated to gemini-2.5-pro)
            
        Returns:
            The run ID
        """
        run_data = {
            "assistant_id": self.assistant_id,
            "input": {
                "messages": [
                    {
                        "type": "human", 
                        "content": question
                    }
                ],
                "initial_search_query_count": initial_search_query_count,
                "max_research_loops": max_research_loops,
                "reasoning_model": reasoning_model
            }
        }
        
        response = requests.post(
            f"{self.base_url}/threads/{thread_id}/runs",
            json=run_data,
            headers={"Content-Type": "application/json"}
        )
        response.raise_for_status()
        
        run_info = response.json()
        return run_info["run_id"]
    
    def get_thread_state(self, thread_id: str) -> Dict[str, Any]:
        """Get the current state of a thread."""
        response = requests.get(f"{self.base_url}/threads/{thread_id}/state")
        response.raise_for_status()
        return response.json()
    
    def list_assistants(self) -> list:
        """List all available assistants."""
        response = requests.post(
            f"{self.base_url}/assistants/search",
            json={},
            headers={"Content-Type": "application/json"}
        )
        response.raise_for_status()
        return response.json()


def example_1_basic_research():
    """Example 1: Basic research using stateless run."""
    print("=== Example 1: Basic Research (Stateless) ===")
    
    client = LangGraphAPIClient()
    
    question = "What are the latest trends in renewable energy in 2024?"
    
    try:
        result = client.create_stateless_run(
            question=question,
            initial_search_query_count=2,
            max_research_loops=1
        )
        
        print(f"Question: {question}")
        print("Research completed successfully!")
        print(f"Result keys: {list(result.keys())}")
        
        # Extract and display the answer if available
        if "messages" in result and result["messages"]:
            for msg in result["messages"]:
                if msg.get("type") == "ai":
                    print(f"\nAI Response: {msg.get('content', 'No content')[:200]}...")
        
    except Exception as e:
        print(f"Error: {e}")


def example_2_threaded_research():
    """Example 2: Research using thread for persistent state."""
    print("\n=== Example 2: Threaded Research ===")
    
    client = LangGraphAPIClient()
    
    # Create a thread
    thread_id = client.create_thread("What are the benefits of artificial intelligence in healthcare?")
    print(f"Created thread: {thread_id}")
    
    try:
        # Create a run on the thread
        run_id = client.create_threaded_run(
            thread_id=thread_id,
            question="What are the benefits of artificial intelligence in healthcare?",
            initial_search_query_count=3,
            max_research_loops=2
        )
        print(f"Created run: {run_id}")
        
        # Get thread state to see results
        state = client.get_thread_state(thread_id)
        print(f"Thread state keys: {list(state.keys())}")
        
        # Display messages if available
        if "values" in state and "messages" in state["values"]:
            for msg in state["values"]["messages"]:
                if msg.get("type") == "ai":
                    print(f"\nAI Response: {msg.get('content', 'No content')[:200]}...")
        
    except Exception as e:
        print(f"Error: {e}")


def example_3_custom_parameters():
    """Example 3: Research with custom parameters."""
    print("\n=== Example 3: Custom Parameters ===")
    
    client = LangGraphAPIClient()
    
    question = "What are the environmental impacts of electric vehicles?"
    
    try:
        result = client.create_stateless_run(
            question=question,
            initial_search_query_count=4,  # More queries for comprehensive research
            max_research_loops=3,          # More refinement loops
            reasoning_model="gemini-2.5-pro"  # Updated to current model
        )
        
        print(f"Question: {question}")
        print("Research with custom parameters completed!")
        
        # Display research metadata if available
        if "metadata" in result:
            print(f"Research metadata: {result['metadata']}")
        
    except Exception as e:
        print(f"Error: {e}")


def example_4_list_assistants():
    """Example 4: List available assistants."""
    print("\n=== Example 4: Available Assistants ===")
    
    client = LangGraphAPIClient()
    
    try:
        assistants = client.list_assistants()
        print(f"Found {len(assistants)} assistant(s):")
        
        for assistant in assistants:
            print(f"- {assistant.get('name', 'Unknown')} (ID: {assistant.get('assistant_id', 'Unknown')})")
            print(f"  Graph: {assistant.get('graph_id', 'Unknown')}")
            print(f"  Version: {assistant.get('version', 'Unknown')}")
            print()
        
    except Exception as e:
        print(f"Error: {e}")


def example_http_direct():
    """Example 5: Direct HTTP API calls without client class."""
    print("\n=== Example 5: Direct HTTP API Calls ===")
    
    base_url = "http://localhost:8123"
    
    # Direct stateless invoke
    invoke_data = {
        "assistant_id": "fe096781-5601-53d2-b2f6-0d3403f7e9ca",
        "input": {
            "messages": [
                {
                    "type": "human",
                    "content": "What is machine learning?"
                }
            ],
            "initial_search_query_count": 2,
            "max_research_loops": 1,
            "reasoning_model": "gemini-2.5-pro"  # Updated to current model
        }
    }
    
    try:
        response = requests.post(
            f"{base_url}/runs",
            json=invoke_data,
            headers={"Content-Type": "application/json"}
        )
        
        if response.status_code == 200:
            result = response.json()
            print("Direct HTTP invoke successful!")
            print(f"Response keys: {list(result.keys())}")
        else:
            print(f"HTTP Error: {response.status_code} - {response.text}")
            
    except Exception as e:
        print(f"Error: {e}")


def main():
    """Run all examples."""
    print("LangGraph API Usage Examples")
    print("=" * 50)
    print("Service URL: http://localhost:8123")
    print("Assistant: pro-search-agent (Research Agent)")
    print()
    
    # Run all examples
    example_1_basic_research()
    example_2_threaded_research()
    example_3_custom_parameters()
    example_4_list_assistants()
    example_http_direct()
    
    print("\n" + "=" * 50)
    print("All examples completed!")
    print("\nAPI Documentation available at: http://localhost:8123/docs")


if __name__ == "__main__":
    main()

