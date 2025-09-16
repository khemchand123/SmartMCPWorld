"""
Fixed FastAPI with AI Agent using MCP client and AWS Bedrock
"""
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from mcp.client.streamable_http import streamablehttp_client
from strands.tools.mcp.mcp_client import MCPClient
import boto3
import json
import uuid
import os

app = FastAPI(title="AI Agent with MCP and Bedrock")

# Configuration
MCP_SERVER_URL = "http://54.227.251.28:8080/mcp"

# AWS Bedrock configuration
AWS_REGION = os.getenv("AWS_REGION", "us-east-1")
BEDROCK_MODEL_ID = os.getenv("BEDROCK_MODEL_ID", "anthropic.claude-3-sonnet-20240229-v1:0")

# Initialize Bedrock client
bedrock_client = boto3.client(
    "bedrock-runtime",
    region_name=AWS_REGION,
    # AWS credentials will be picked up from environment, IAM role, or AWS credentials file
)

class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    query: str
    response: str
    mcp_data: dict = None

class AIAgent:
    def __init__(self, mcp_url: str):
        self.mcp_url = mcp_url
        self.auth_header = "ApiKey aWJUT1Bwa0JzN2c4M0F0X3p3ZWg6ckduRUxHd2JyMWpFdU5BZUFBWEpEQQ=="
    
    def create_transport(self):
        """Create MCP transport with proper authentication"""
        return streamablehttp_client(
            self.mcp_url,
            {"Authorization": self.auth_header}
        )
    
    def call_mcp_list_indices(self, index_pattern: str = "*"):
        """Call MCP list_indices tool properly"""
        try:
            client = MCPClient(self.create_transport)
            with client:
                # Generate unique tool use ID
                tool_use_id = str(uuid.uuid4())
                
                # Call the list_indices tool
                result = client.call_tool_sync(
                    tool_use_id=tool_use_id,
                    name="list_indices",
                    arguments={"index_pattern": index_pattern}
                )
                return result
        except Exception as e:
            print(f"MCP call error: {e}")
            return None
    
    def get_available_tools(self):
        """Get list of available MCP tools"""
        try:
            client = MCPClient(self.create_transport)
            with client:
                tools = client.list_tools_sync()
                return [
                    {
                        "name": tool.tool_name,
                        "description": tool.mcp_tool.description
                    }
                    for tool in tools
                ]
        except Exception as e:
            print(f"Error getting tools: {e}")
            return []
    
    def call_bedrock_claude(self, messages: list, system_prompt: str = None) -> str:
        """Call AWS Bedrock Claude model"""
        try:
            # Prepare the request body for Claude
            body = {
                "anthropic_version": "bedrock-2023-05-31",
                "max_tokens": 4096,
                "temperature": 0.7,
                "messages": []
            }
            
            # Add system prompt if provided
            if system_prompt:
                body["system"] = system_prompt
            
            # Convert messages format for Claude
            for msg in messages:
                if msg["role"] in ["user", "assistant"]:
                    body["messages"].append({
                        "role": msg["role"],
                        "content": msg["content"]
                    })
            
            # Call Bedrock
            response = bedrock_client.invoke_model(
                modelId=BEDROCK_MODEL_ID,
                body=json.dumps(body),
                contentType="application/json"
            )
            
            # Parse response
            response_body = json.loads(response["body"].read())
            return response_body["content"][0]["text"]
            
        except Exception as e:
            print(f"Bedrock call error: {e}")
            raise e
    
    def process_query(self, query: str) -> QueryResponse:
        """Process query using AI with MCP tools"""
        
        # Get available tools from MCP server
        tools = self.get_available_tools()
        tools_description = json.dumps(tools, indent=2) if tools else "No tools available"
        
        # System prompt with MCP tools
        system_prompt = f"""You are an AI assistant with access to Elasticsearch via MCP tools.

Available MCP tools:
{tools_description}

For queries asking about Elasticsearch indices, you should use the list_indices tool.
When you need to list indices, respond with a JSON tool call in this format:
{{"tool": "list_indices", "arguments": {{"index_pattern": "*"}}}}

After I provide the results, give a helpful answer to the user."""

        # First LLM call - analyze query and decide if tool use is needed
        messages = [
            {"role": "user", "content": query}
        ]
        
        ai_response = self.call_bedrock_claude(messages, system_prompt)
        mcp_data = None
        
        # Check if AI wants to use a tool
        if "{" in ai_response and "tool" in ai_response and "list_indices" in ai_response:
            try:
                # Extract JSON from response
                start = ai_response.find("{")
                end = ai_response.rfind("}") + 1
                tool_call = json.loads(ai_response[start:end])
                
                # Call MCP tool based on the tool specified
                if tool_call.get("tool") == "list_indices":
                    index_pattern = tool_call.get("arguments", {}).get("index_pattern", "*")
                    mcp_data = self.call_mcp_list_indices(index_pattern)
                
                # Get final response with MCP results
                if mcp_data:
                    messages.append({"role": "assistant", "content": ai_response})
                    messages.append({
                        "role": "user", 
                        "content": f"MCP tool returned: {json.dumps(mcp_data)}\n\nPlease provide a final answer based on these results."
                    })
                    
                    ai_response = self.call_bedrock_claude(messages, system_prompt)
                    
            except (json.JSONDecodeError, KeyError) as e:
                print(f"Error parsing tool call: {e}")
        
        return QueryResponse(
            query=query,
            response=ai_response,
            mcp_data=mcp_data
        )

# Initialize agent
agent = AIAgent(MCP_SERVER_URL)

@app.post("/query", response_model=QueryResponse)
async def query_endpoint(request: QueryRequest):
    """
    Send a query to AI agent that uses MCP as a tool
    
    Example:
    ```
    curl -X POST http://localhost:8000/query \
      -H "Content-Type: application/json" \
      -d '{"query": "List all Elasticsearch indices"}'
    ```
    """
    try:
        result = agent.process_query(request.query)
        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/")
async def root():
    """Health check"""
    return {"status": "running", "mcp_server": MCP_SERVER_URL, "model": BEDROCK_MODEL_ID}

@app.get("/tools")
async def list_tools():
    """List available MCP tools"""
    tools = agent.get_available_tools()
    return {"tools": tools}

@app.get("/test-mcp")
async def test_mcp_direct():
    """Direct test of MCP connection"""
    try:
        indices = agent.call_mcp_list_indices("*")
        return {"status": "success", "indices": indices}
    except Exception as e:
        return {"status": "error", "error": str(e)}

@app.get("/test-bedrock")
async def test_bedrock():
    """Test Bedrock connection"""
    try:
        test_response = agent.call_bedrock_claude([
            {"role": "user", "content": "Hello, please respond with 'Bedrock is working!'"}
        ])
        return {"status": "success", "response": test_response}
    except Exception as e:
        return {"status": "error", "error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)