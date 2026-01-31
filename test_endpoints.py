"""
Test script to check which Databricks endpoints are accessible
"""

import os
from dotenv import load_dotenv
from databricks_claude_client import DatabricksServingClient

load_dotenv()

client = DatabricksServingClient(
    workspace_url=os.getenv("DATABRICKS_WORKSPACE_URL"),
    api_token=os.getenv("DATABRICKS_API_TOKEN")
)

# List of endpoints from your screenshot
endpoints = [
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

print("Testing Databricks endpoints...\n")
print("=" * 80)

working_endpoints = []
failed_endpoints = []

for endpoint in endpoints:
    print(f"\nTesting: {endpoint}")
    print("-" * 80)
    
    try:
        response = client.call_claude_endpoint(
            endpoint_name=endpoint,
            messages=[{"role": "user", "content": "Say 'Hello' in one word."}],
            max_tokens=10,
            temperature=0.1
        )
        
        print(f"✓ SUCCESS - {endpoint}")
        print(f"Response: {response}")
        working_endpoints.append(endpoint)
        
    except Exception as e:
        error_str = str(e)
        print(f"✗ FAILED - {endpoint}")
        
        # Extract the key error info
        if "PERMISSION_DENIED" in error_str:
            print(f"  Reason: Permission denied / Rate limited")
        elif "BAD_REQUEST" in error_str and "credits" in error_str.lower():
            print(f"  Reason: No credits available")
        elif "404" in error_str or "NOT_FOUND" in error_str:
            print(f"  Reason: Endpoint not found")
        else:
            print(f"  Reason: {error_str[:150]}...")
        
        failed_endpoints.append(endpoint)

print("\n" + "=" * 80)
print("\nSUMMARY:")
print(f"✓ Working endpoints ({len(working_endpoints)}):")
for ep in working_endpoints:
    print(f"  - {ep}")

print(f"\n✗ Failed endpoints ({len(failed_endpoints)}):")
for ep in failed_endpoints:
    print(f"  - {ep}")

if working_endpoints:
    print(f"\n✓ RECOMMENDED: Use '{working_endpoints[0]}' in your .env file")
else:
    print("\n⚠ No working endpoints found. Please check:")
    print("  1. Payment has been processed")
    print("  2. Rate limits have reset (may take a few minutes)")
    print("  3. Your account has proper permissions")
