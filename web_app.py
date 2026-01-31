"""
Flask Web App Example using Databricks Claude Endpoint
"""

from flask import Flask, render_template, request, jsonify
import os
from dotenv import load_dotenv
from databricks_claude_client import DatabricksServingClient

# Load environment variables from .env file
load_dotenv()

app = Flask(__name__)

# Initialize Databricks client
client = DatabricksServingClient(
    workspace_url=os.getenv("DATABRICKS_WORKSPACE_URL", ""),
    api_token=os.getenv("DATABRICKS_API_TOKEN", "")
)

# Configure which endpoint to use
ENDPOINT_NAME = os.getenv("DATABRICKS_ENDPOINT_NAME", "databricks-llama-4-maverick")


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/api/chat', methods=['POST'])
def chat():
    """Handle chat requests from the frontend."""
    data = request.json
    user_message = data.get('message', '')
    
    if not user_message:
        return jsonify({'error': 'No message provided'}), 400
    
    try:
        # Call the Databricks endpoint
        response = client.call_claude_endpoint(
            endpoint_name=ENDPOINT_NAME,
            messages=[
                {"role": "user", "content": user_message}
            ],
            max_tokens=1000,
            temperature=0.7
        )
        
        # Extract the response text from Databricks Responses API format
        # The response format is typically:
        # {"choices": [{"message": {"content": "..."}}]} or similar
        assistant_message = ""
        
        if 'choices' in response and len(response['choices']) > 0:
            choice = response['choices'][0]
            if 'message' in choice and 'content' in choice['message']:
                assistant_message = choice['message']['content']
            elif 'text' in choice:
                assistant_message = choice['text']
        elif 'content' in response:
            if isinstance(response['content'], list) and len(response['content']) > 0:
                assistant_message = response['content'][0].get('text', '')
            else:
                assistant_message = response['content']
        
        if not assistant_message:
            assistant_message = f"Received response but couldn't parse. Raw: {response}"
        
        return jsonify({
            'response': assistant_message,
            'raw_response': response  # Include full response for debugging
        })
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@app.route('/api/endpoints', methods=['GET'])
def list_endpoints():
    """List available endpoints."""
    available_endpoints = [
        "databricks-gpt-5-2",
        "databricks-gpt-5-1-codex-max",
        "databricks-gpt-5-1-codex-mini",
        "databricks-gpt-5-1",
        "databricks-gpt-oss-120b",
        "databricks-gpt-oss-20b",
        "databricks-qwen3-next-inst-a3b-instruct",
        "databricks-llama-4-maverick",
        "databricks-gemma-3-12b",
    ]
    return jsonify({'endpoints': available_endpoints})


if __name__ == '__main__':
    # Check if environment variables are set
    if not os.getenv("DATABRICKS_WORKSPACE_URL"):
        print("Warning: DATABRICKS_WORKSPACE_URL not set!")
    if not os.getenv("DATABRICKS_API_TOKEN"):
        print("Warning: DATABRICKS_API_TOKEN not set!")

    app.run(debug=True, port=5000)
