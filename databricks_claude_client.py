"""
Databricks Serving Endpoint Client for Claude/LLM Models
This module demonstrates how to call Databricks serving endpoints with API authentication.
"""

import requests
import os
from typing import Dict, Any, Optional


class DatabricksServingClient:
    """Client for calling Databricks serving endpoints."""
    
    def __init__(self, workspace_url: str, api_token: str):
        """
        Initialize the Databricks serving client.
        
        Args:
            workspace_url: Your Databricks workspace URL (e.g., "https://your-workspace.cloud.databricks.com")
            api_token: Your Databricks personal access token
        """
        self.workspace_url = workspace_url.rstrip('/')
        self.api_token = api_token
        self.headers = {
            "Authorization": f"Bearer {api_token}",
            "Content-Type": "application/json"
        }
    
    def call_endpoint(self, 
                     endpoint_name: str, 
                     prompt: str,
                     max_tokens: int = 1000,
                     temperature: float = 0.7,
                     **kwargs) -> Dict[str, Any]:
        """
        Call a Databricks serving endpoint.
        
        Args:
            endpoint_name: Name of the serving endpoint (e.g., "databricks-gpt-5-1-codex-max")
            prompt: The prompt to send to the model
            max_tokens: Maximum tokens in response
            temperature: Temperature for response generation
            **kwargs: Additional parameters to pass to the endpoint
            
        Returns:
            Dict containing the response from the model
        """
        url = f"{self.workspace_url}/serving-endpoints/{endpoint_name}/invocations"
        
        # Prepare the payload - adjust based on your endpoint's expected format
        payload = {
            "prompt": prompt,
            "max_tokens": max_tokens,
            "temperature": temperature,
            **kwargs
        }
        
        try:
            response = requests.post(url, json=payload, headers=self.headers)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            print(f"Error calling endpoint: {e}")
            if hasattr(e.response, 'text'):
                print(f"Response: {e.response.text}")
            raise
    
    def call_claude_endpoint(self,
                            endpoint_name: str,
                            messages: list,
                            max_tokens: int = 1000,
                            temperature: float = 0.7) -> Dict[str, Any]:
        """
        Call a Claude-formatted endpoint (Databricks format).
        Tries individual endpoint first, then Responses API if needed.
        
        Args:
            endpoint_name: Name of the serving endpoint
            messages: List of message dicts with 'role' and 'content'
            max_tokens: Maximum tokens in response
            temperature: Temperature for response generation
            
        Returns:
            Dict containing the response from the model
        """
        # Convert messages to prompt
        if len(messages) == 1 and messages[0].get('role') == 'user':
            prompt = messages[0]['content']
        else:
            prompt = "\n\n".join([f"{m.get('role', 'user')}: {m['content']}" for m in messages])
        
        url = f"{self.workspace_url}/serving-endpoints/{endpoint_name}/invocations"

        attempt_payloads = [
            ("dataframe_records_prompt", {
                "dataframe_records": [
                    {
                        "prompt": prompt,
                        "max_tokens": max_tokens,
                        "temperature": temperature
                    }
                ]
            }),
            ("dataframe_records_messages", {
                "dataframe_records": [
                    {
                        "messages": messages,
                        "max_tokens": max_tokens,
                        "temperature": temperature
                    }
                ]
            }),
            ("messages_top_level", {
                "messages": messages,
                "max_tokens": max_tokens,
                "temperature": temperature
            }),
            ("inputs_prompt_list", {
                "inputs": [prompt]
            }),
            ("input_prompt", {
                "input": prompt
            })
        ]

        last_exception = None
        for label, payload in attempt_payloads:
            print(f"Trying individual endpoint ({label}): {url}")
            print(f"Payload: {payload}")
            try:
                response = requests.post(url, json=payload, headers=self.headers)
                response.raise_for_status()
                print(f"✓ Success with {label}")
                return response.json()
            except requests.exceptions.RequestException as e:
                last_exception = e
                error_text = e.response.text if hasattr(e, 'response') and e.response else str(e)
                if "Responses API" in error_text:
                    print("Individual endpoint requires Responses API, trying that...")
                    break

        # Try Responses API if required
        url = f"{self.workspace_url}/serving-endpoints/responses"
        payload = {
            "model": endpoint_name,
            "messages": messages,
            "max_tokens": max_tokens,
            "temperature": temperature
        }

        print(f"Trying Responses API: {url}")
        print(f"Payload: {payload}")

        try:
            response = requests.post(url, json=payload, headers=self.headers)
            response.raise_for_status()
            print("✓ Success with Responses API")
            return response.json()
        except requests.exceptions.RequestException as e2:
            error_msg = f"All formats failed. Last error: {e2}"
            if hasattr(e2, 'response') and e2.response is not None:
                error_msg += f"\nStatus: {e2.response.status_code}"
                error_msg += f"\nResponse: {e2.response.text}"
            print(error_msg)
            raise Exception(error_msg)


# Example usage
if __name__ == "__main__":
    # Load from environment variables for security
    DATABRICKS_WORKSPACE_URL = os.getenv("DATABRICKS_WORKSPACE_URL", "https://your-workspace.cloud.databricks.com")
    DATABRICKS_API_TOKEN = os.getenv("DATABRICKS_API_TOKEN", "your-token-here")
    
    # Initialize client
    client = DatabricksServingClient(
        workspace_url=DATABRICKS_WORKSPACE_URL,
        api_token=DATABRICKS_API_TOKEN
    )
    
    # Example 1: Simple prompt-based call
    print("Example 1: Simple prompt")
    try:
        response = client.call_endpoint(
            endpoint_name="databricks-gpt-5-1",  # Replace with your endpoint name
            prompt="Explain quantum computing in simple terms.",
            max_tokens=500,
            temperature=0.7
        )
        print(response)
    except Exception as e:
        print(f"Failed: {e}")
    
    # Example 2: Claude Messages API format
    print("\nExample 2: Claude Messages API")
    try:
        response = client.call_claude_endpoint(
            endpoint_name="databricks-gpt-5-1-codex-max",  # Replace with your Claude endpoint
            messages=[
                {"role": "user", "content": "Write a Python function to calculate fibonacci numbers."}
            ],
            max_tokens=1000,
            temperature=0.3
        )
        print(response)
    except Exception as e:
        print(f"Failed: {e}")
