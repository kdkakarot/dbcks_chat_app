# Databricks Claude Web App

This web application demonstrates how to integrate Databricks serving endpoints (including Claude models) into a web interface.

## Setup Instructions

### 1. Get Your Databricks API Token

1. Go to your Databricks workspace
2. Click on your profile (top right corner)
3. Select **User Settings**
4. Navigate to **Access Tokens** or **Developer** > **Access Tokens**
5. Click **Generate New Token**
6. Give it a name (e.g., "Web App Access") and optionally set an expiration
7. Click **Generate**
8. **Copy the token immediately** (you won't be able to see it again!)

### 2. Configure Environment Variables

1. Copy `.env.example` to `.env`:
   ```bash
   copy .env.example .env
   ```

2. Edit `.env` and fill in your values:
   - `DATABRICKS_WORKSPACE_URL`: Your Databricks workspace URL (from the browser address bar)
   - `DATABRICKS_API_TOKEN`: The token you generated in step 1
   - `DATABRICKS_ENDPOINT_NAME`: The endpoint name from your screenshot (e.g., `databricks-gpt-5-1-codex-max`)

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the Application

```bash
python web_app.py
```

The app will start at `http://localhost:5000`

## Available Endpoints (from your screenshot)

Based on your Databricks portal, you have these serving endpoints available:
- `databricks-gpt-5-2`
- `databricks-gpt-5-1-codex-max`
- `databricks-gpt-5-1-codex-mini`
- `databricks-gpt-5-1`
- `databricks-gpt-oss-120b`
- `databricks-gpt-oss-20b`
- `databricks-qwen3-next-inst-a3b-instruct`
- `databricks-llama-4-maverick`
- `databricks-gemma-3-12b`

## API Format

The Databricks serving endpoint expects requests in this format:

```python
import requests

url = f"{workspace_url}/serving-endpoints/{endpoint_name}/invocations"
headers = {
    "Authorization": f"Bearer {api_token}",
    "Content-Type": "application/json"
}
payload = {
    "messages": [
        {"role": "user", "content": "Your prompt here"}
    ],
    "max_tokens": 1000,
    "temperature": 0.7
}

response = requests.post(url, json=payload, headers=headers)
```

## Files

- `databricks_claude_client.py`: Python client for calling Databricks endpoints
- `web_app.py`: Flask web server
- `templates/index.html`: Web UI
- `.env.example`: Example environment configuration
- `requirements.txt`: Python dependencies

## Security Notes

⚠️ **Important**: 
- Never commit your `.env` file or API tokens to version control
- Keep your API token secure - it provides full access to your Databricks workspace
- Consider using token with limited permissions for production
- Add `.env` to your `.gitignore` file

## Troubleshooting

If you get authentication errors:
- Verify your API token is correct
- Check that your workspace URL is correct (should not end with a slash)
- Ensure the token hasn't expired

If you get endpoint errors:
- Verify the endpoint name matches exactly what's in your Databricks portal
- Check that the endpoint is in "Ready" state
- Review the endpoint's expected input format in Databricks
