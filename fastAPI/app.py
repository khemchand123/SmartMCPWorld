import os
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, BaseSettings
import boto3
import json
import asyncio
from typing import List, Dict, Any, Optional
import logging
from contextlib import asynccontextmanager
import uuid
from datetime import datetime

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Configuration class with environment variables
class Settings(BaseSettings):
    # AWS Configuration
    AWS_ACCESS_KEY_ID: str = "dummy_access_key"
    AWS_SECRET_ACCESS_KEY: str = "dummy_secret_key"
    AWS_REGION: str = "us-east-1"
    
    # Bedrock Configuration
    BEDROCK_MODEL_ID: str = "anthropic.claude-3-sonnet-20240229-v1:0"
    BEDROCK_MAX_TOKENS: int = 2000
    BEDROCK_TEMPERATURE: float = 0.1
    
    # MCP Configuration
    MCP_SERVER_URL: str = "http://localhost:3000"
    MCP_SERVER_TIMEOUT: int = 30
    MCP_API_KEY: str = "dummy_mcp_api_key"
    
    # Application Configuration
    APP_NAME: str = "AI Agent with Elasticsearch MCP"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"
    
    # Security
    API_KEY: str = "your_api_key_here"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Initialize settings
settings = Settings()

# Pydantic models for request/response
class QueryRequest(BaseModel):
    query: str
    session_id: Optional[str] = None
    use_tools: bool = True

class QueryResponse(BaseModel):
    response: str
    session_id: str
    indices_fetched: Optional[List[str]] = None
    tools_used: Optional[List[str]] = None
    timestamp: str

class HealthResponse(BaseModel):
    status: str
    message: str
    version: str
    timestamp: str
    services: Dict[str, str]

# MCP Client (with dummy implementation)
class MCPClient:
    def __init__(self, server_url: str, api_key: str = None, timeout: int = 30):
        self.server_url = server_url
        self.api_key = api_key
        self.timeout = timeout
        self.connected = False
        self.session_id = None
    
    async def connect(self):
        """Connect to MCP server"""
        try:
            logger.info(f"Connecting to MCP server at {self.server_url}")
            
            # Simulate connection with retry logic
            max_retries = 3
            for attempt in range(max_retries):
                try:
                    # In real implementation, this would be actual MCP connection
                    # For now, simulate successful connection
                    await asyncio.sleep(0.1)  # Simulate network delay
                    
                    self.connected = True
                    self.session_id = str(uuid.uuid4())
                    logger.info(f"Successfully connected to MCP server. Session: {self.session_id}")
                    return True
                    
                except Exception as e:
                    logger.warning(f"Connection attempt {attempt + 1} failed: {e}")
                    if attempt == max_retries - 1:
                        raise
                    await asyncio.sleep(1)
            
        except Exception as e:
            logger.error(f"Failed to connect to MCP server: {e}")
            self.connected = False
            return False
    
    async def disconnect(self):
        """Disconnect from MCP server"""
        self.connected = False
        self.session_id = None
        logger.info("Disconnected from MCP server")
    
    async def list_tools(self) -> List[Dict[str, Any]]:
        """Get available tools from MCP server"""
        if not self.connected:
            await self.connect()
        
        # Mock response - replace with actual MCP call
        tools = [
            {
                "name": "get_elasticsearch_indices",
                "description": "Fetch all indices from Elasticsearch cluster with their metadata",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "include_system": {
                            "type": "boolean",
                            "description": "Include system indices",
                            "default": False
                        },
                        "pattern": {
                            "type": "string",
                            "description": "Pattern to filter indices",
                            "default": "*"
                        }
                    },
                    "required": []
                }
            },
            {
                "name": "search_elasticsearch",
                "description": "Search documents in Elasticsearch indices",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "index": {
                            "type": "string",
                            "description": "Index name to search"
                        },
                        "query": {
                            "type": "string",
                            "description": "Search query"
                        },
                        "size": {
                            "type": "integer",
                            "description": "Number of results to return",
                            "default": 10
                        }
                    },
                    "required": ["index", "query"]
                }
            },
            {
                "name": "get_index_mapping",
                "description": "Get the mapping/schema of an Elasticsearch index",
                "input_schema": {
                    "type": "object",
                    "properties": {
                        "index": {
                            "type": "string",
                            "description": "Index name"
                        }
                    },
                    "required": ["index"]
                }
            }
        ]
        
        logger.info(f"Retrieved {len(tools)} tools from MCP server")
        return tools
    
    async def call_tool(self, tool_name: str, arguments: Dict[str, Any] = None) -> Dict[str, Any]:
        """Call a tool via MCP"""
        if not self.connected:
            await self.connect()
        
        if arguments is None:
            arguments = {}
        
        logger.info(f"Calling MCP tool: {tool_name} with args: {arguments}")
        
        # Mock implementations - replace with actual MCP tool calls
        if tool_name == "get_elasticsearch_indices":
            include_system = arguments.get("include_system", False)
            pattern = arguments.get("pattern", "*")
            
            # Simulate different responses based on parameters
            indices = [
                "logs-2024-01", "logs-2024-02", "logs-2024-03",
                "users-index", "products-catalog", "analytics-data",
                "audit-logs", "session-data", "metrics-2024"
            ]
            
            if include_system:
                indices.extend([".kibana", ".security", ".monitoring"])
            
            # Apply pattern filtering (simple simulation)
            if pattern != "*":
                indices = [idx for idx in indices if pattern.replace("*", "") in idx]
            
            return {
                "success": True,
                "indices": indices,
                "total_count": len(indices),
                "timestamp": datetime.now().isoformat()
            }
            
        elif tool_name == "search_elasticsearch":
            index = arguments.get("index", "")
            query = arguments.get("query", "")
            size = arguments.get("size", 10)
            
            return {
                "success": True,
                "hits": {
                    "total": {"value": 42, "relation": "eq"},
                    "max_score": 1.0,
                    "hits": [
                        {
                            "_index": index,
                            "_id": f"doc_{i}",
                            "_score": 1.0,
                            "_source": {"message": f"Sample document {i} matching '{query}'"}
                        } for i in range(min(size, 5))
                    ]
                },
                "took": 12,
                "timed_out": False
            }
            
        elif tool_name == "get_index_mapping":
            index = arguments.get("index", "")
            
            return {
                "success": True,
                "mappings": {
                    index: {
                        "mappings": {
                            "properties": {
                                "timestamp": {"type": "date"},
                                "message": {"type": "text"},
                                "level": {"type": "keyword"},
                                "user_id": {"type": "keyword"}
                            }
                        }
                    }
                }
            }
        
        else:
            return {
                "success": False,
                "error": f"Unknown tool: {tool_name}",
                "available_tools": ["get_elasticsearch_indices", "search_elasticsearch", "get_index_mapping"]
            }

# AI Agent class
class AIAgent:
    def __init__(self, bedrock_client, mcp_client: MCPClient, config: Settings):
        self.bedrock_client = bedrock_client
        self.mcp_client = mcp_client
        self.config = config
        self.tools = []
        self.conversations = {}  # Store conversation history by session_id
        self.initialized = False
    
    async def initialize(self):
        """Initialize the agent and load available tools"""
        logger.info("Initializing AI Agent...")
        
        try:
            # Connect to MCP and get available tools
            await self.mcp_client.connect()
            self.tools = await self.mcp_client.list_tools()
            
            self.initialized = True
            logger.info(f"AI Agent initialized successfully with {len(self.tools)} tools")
            return True
            
        except Exception as e:
            logger.error(f"Failed to initialize AI Agent: {e}")
            self.initialized = False
            return False
    
    def _format_tools_for_bedrock(self) -> List[Dict[str, Any]]:
        """Format MCP tools for Bedrock function calling"""
        bedrock_tools = []
        
        for tool in self.tools:
            bedrock_tool = {
                "toolSpec": {
                    "name": tool["name"],
                    "description": tool["description"],
                    "inputSchema": {
                        "json": tool["input_schema"]
                    }
                }
            }
            bedrock_tools.append(bedrock_tool)
        
        return bedrock_tools
    
    async def process_query(self, query: str, session_id: str, use_tools: bool = True) -> Dict[str, Any]:
        """Process user query using Bedrock with MCP tools"""
        
        if not self.initialized:
            raise HTTPException(status_code=503, detail="AI Agent not initialized")
        
        # Get or create conversation history
        if session_id not in self.conversations:
            self.conversations[session_id] = []
        
        conversation = self.conversations[session_id]
        tools_used = []
        indices_fetched = None
        
        # Add user message
        conversation.append({
            "role": "user",
            "content": [{"text": query}]
        })
        
        # Prepare request for Bedrock
        request_body = {
            "modelId": self.config.BEDROCK_MODEL_ID,
            "messages": conversation,
            "inferenceConfig": {
                "maxTokens": self.config.BEDROCK_MAX_TOKENS,
                "temperature": self.config.BEDROCK_TEMPERATURE
            }
        }
        
        # Add tools if requested
        if use_tools and self.tools:
            request_body["toolConfig"] = {
                "tools": self._format_tools_for_bedrock()
            }
        
        try:
            # Call Bedrock
            logger.info(f"Calling Bedrock with model: {self.config.BEDROCK_MODEL_ID}")
            response = self.bedrock_client.converse(**request_body)
            
            # Process response
            output_message = response['output']['message']
            conversation.append(output_message)
            
            # Check if model wants to use tools
            if use_tools and 'content' in output_message:
                for content in output_message['content']:
                    if 'toolUse' in content:
                        # Handle tool use
                        tool_use = content['toolUse']
                        tool_name = tool_use['name']
                        tool_input = tool_use.get('input', {})
                        tool_use_id = tool_use['toolUseId']
                        
                        tools_used.append(tool_name)
                        
                        # Call MCP tool
                        logger.info(f"Using tool: {tool_name}")
                        tool_result = await self.mcp_client.call_tool(tool_name, tool_input)
                        
                        # Extract indices if tool was called
                        if tool_name == "get_elasticsearch_indices" and tool_result.get("success"):
                            indices_fetched = tool_result.get("indices", [])
                        
                        # Add tool result to conversation
                        conversation.append({
                            "role": "user",
                            "content": [{
                                "toolResult": {
                                    "toolUseId": tool_use_id,
                                    "content": [{"json": tool_result}]
                                }
                            }]
                        })
                        
                        # Call Bedrock again with tool result
                        request_body["messages"] = conversation
                        response = self.bedrock_client.converse(**request_body)
                        output_message = response['output']['message']
                        conversation.append(output_message)
            
            # Get final response text
            response_text = ""
            if 'content' in output_message:
                for content in output_message['content']:
                    if 'text' in content:
                        response_text += content['text']
            
            return {
                "response": response_text,
                "session_id": session_id,
                "indices_fetched": indices_fetched,
                "tools_used": tools_used,
                "timestamp": datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"Error calling Bedrock: {e}")
            
            # Fallback response
            fallback_response = f"I encountered an error while processing your request. However, I can tell you that I have access to {len(self.tools)} Elasticsearch tools."
            
            return {
                "response": fallback_response,
                "session_id": session_id,
                "indices_fetched": None,
                "tools_used": [],
                "timestamp": datetime.now().isoformat()
            }

# Global variables
mcp_client = None
ai_agent = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize services on startup"""
    global mcp_client, ai_agent
    
    logger.info("Starting up FastAPI application...")
    logger.info(f"Configuration - AWS Region: {settings.AWS_REGION}, Model: {settings.BEDROCK_MODEL_ID}")
    
    try:
        # Initialize AWS Bedrock client
        session = boto3.Session(
            aws_access_key_id=settings.AWS_ACCESS_KEY_ID,
            aws_secret_access_key=settings.AWS_SECRET_ACCESS_KEY,
            region_name=settings.AWS_REGION
        )
        
        bedrock_client = session.client('bedrock-runtime')
        logger.info("Bedrock client initialized")
        
        # Initialize MCP client
        mcp_client = MCPClient(
            server_url=settings.MCP_SERVER_URL,
            api_key=settings.MCP_API_KEY,
            timeout=settings.MCP_SERVER_TIMEOUT
        )
        logger.info("MCP client initialized")
        
        # Initialize AI Agent
        ai_agent = AIAgent(bedrock_client, mcp_client, settings)
        initialization_success = await ai_agent.initialize()
        
        if initialization_success:
            logger.info("AI Agent initialized successfully!")
        else:
            logger.warning("AI Agent initialization had issues, but continuing...")
        
    except Exception as e:
        logger.error(f"Failed to initialize services: {e}")
        logger.info("Continuing with limited functionality...")
    
    yield
    
    # Cleanup on shutdown
    logger.info("Shutting down...")
    if mcp_client:
        await mcp_client.disconnect()

# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description="FastAPI application with AI agent that can query Elasticsearch via MCP",
    version=settings.APP_VERSION,
    lifespan=lifespan
)

@app.get("/", response_model=HealthResponse)
async def root():
    """Health check endpoint"""
    global ai_agent, mcp_client
    
    services = {
        "ai_agent": "initialized" if ai_agent and ai_agent.initialized else "not_initialized",
        "mcp_client": "connected" if mcp_client and mcp_client.connected else "disconnected",
        "bedrock": "configured" if settings.AWS_ACCESS_KEY_ID != "dummy_access_key" else "dummy_config"
    }
    
    return HealthResponse(
        status="healthy",
        message=f"{settings.APP_NAME} is running",
        version=settings.APP_VERSION,
        timestamp=datetime.now().isoformat(),
        services=services
    )

@app.get("/config")
async def get_config():
    """Get current configuration (without sensitive data)"""
    return {
        "app_name": settings.APP_NAME,
        "app_version": settings.APP_VERSION,
        "aws_region": settings.AWS_REGION,
        "bedrock_model": settings.BEDROCK_MODEL_ID,
        "mcp_server_url": settings.MCP_SERVER_URL,
        "debug": settings.DEBUG,
        "tools_available": len(ai_agent.tools) if ai_agent else 0
    }

@app.get("/tools")
async def get_available_tools():
    """Get list of available tools from MCP"""
    global ai_agent
    
    if not ai_agent:
        raise HTTPException(status_code=503, detail="AI Agent not initialized")
    
    return {
        "tools": ai_agent.tools,
        "total_count": len(ai_agent.tools),
        "timestamp": datetime.now().isoformat()
    }

@app.post("/query", response_model=QueryResponse)
async def query_agent(request: QueryRequest):
    """Query the AI agent"""
    global ai_agent
    
    if not ai_agent:
        raise HTTPException(status_code=503, detail="AI Agent not initialized")
    
    # Generate session ID if not provided
    session_id = request.session_id or f"session_{uuid.uuid4().hex[:8]}"
    
    try:
        result = await ai_agent.process_query(
            query=request.query, 
            session_id=session_id,
            use_tools=request.use_tools
        )
        return QueryResponse(**result)
    
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/query/indices")
async def get_elasticsearch_indices(include_system: bool = False, pattern: str = "*"):
    """Direct endpoint to fetch Elasticsearch indices"""
    global mcp_client
    
    if not mcp_client:
        raise HTTPException(status_code=503, detail="MCP Client not initialized")
    
    try:
        result = await mcp_client.call_tool(
            "get_elasticsearch_indices",
            {"include_system": include_system, "pattern": pattern}
        )
        return result
    except Exception as e:
        logger.error(f"Error fetching indices: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/test/bedrock")
async def test_bedrock():
    """Test Bedrock connection"""
    global ai_agent
    
    if not ai_agent:
        raise HTTPException(status_code=503, detail="AI Agent not initialized")
    
    try:
        test_result = await ai_agent.process_query(
            "Hello, please respond with a simple greeting.",
            f"test_session_{uuid.uuid4().hex[:8]}",
            use_tools=False
        )
        return {
            "status": "success",
            "message": "Bedrock connection working",
            "response": test_result["response"]
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Bedrock connection failed: {str(e)}"
        }

# Error handlers
@app.exception_handler(404)
async def not_found_handler(request, exc):
    return {"error": "Endpoint not found", "status_code": 404}

@app.exception_handler(500)
async def internal_error_handler(request, exc):
    return {"error": "Internal server error", "status_code": 500}

# Run with: uvicorn app:app --reload --host 0.0.0.0 --port 8080
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app:app", 
        host="0.0.0.0", 
        port=8080, 
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower()
    )