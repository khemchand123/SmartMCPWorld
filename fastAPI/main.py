# from fastapi import FastAPI
# from pydantic import BaseModel
# from langchain_openai import ChatOpenAI
# from langchain.agents import initialize_agent, Tool

# # Your MCP tool function
# def mcp_tool(query: str) -> str:
#     # Here you'd wire up your MCP logic
#     return f"MCP handled query: {query}"

# # Wrap MCP as a LangChain Tool
# tools = [
#     Tool(
#         name="mcp",
#         func=mcp_tool,
#         description="Use MCP to handle domain-specific tasks"
#     )
# ]

# # LLM + Agent
# llm = ChatOpenAI(model="gpt-4o-mini", temperature=0, api_key=NULL)
# agent = initialize_agent(tools, llm, agent="zero-shot-react-description", verbose=True)

# # FastAPI app
# app = FastAPI()

# class Query(BaseModel):
#     input: str

# @app.post("/agent")
# def run_agent(query: Query):
#     try:
#         result = llm.invoke(query.input)
#         return {"response": result.content}
#     except Exception as e:
#         return {"error": str(e)}

# # @app.post("/agent")
# # def run_agent(query: Query):
# #     return {"response": f"MCP handled query: {query.input}"}


# import os
# from fastapi import FastAPI
# from pydantic import BaseModel
# from langchain_openai import ChatOpenAI
# from langchain.agents import Tool, AgentExecutor, create_openai_functions_agent
# from langchain import hub
# from dotenv import load_dotenv

# # Load .env if present
# load_dotenv()

# # Get API key
# OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
# if not OPENAI_API_KEY:
#     
#     # raise ValueError("OPENAI_API_KEY environment variable not set")

# # ---- Define MCP tool ----
# def mcp_tool(query: str) -> str:
#     return f"MCP handled query: {query}"

# tools = [
#     Tool(
#         name="mcp",
#         func=mcp_tool,
#         description="Use MCP to handle domain-specific tasks"
#     )
# ]

# # ---- LLM ----
# llm = ChatOpenAI(model="gpt-4o-mini", temperature=0, api_key=OPENAI_API_KEY)

# # ---- Agent ----
# # Use function-calling agent to avoid infinite loops
# prompt = hub.pull("hwchase17/openai-functions-agent")
# agent = create_openai_functions_agent(llm, tools, prompt)
# agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

# # ---- FastAPI ----
# app = FastAPI()

# class Query(BaseModel):
#     input: str

# @app.post("/agent")
# def run_agent(query: Query):
#     try:
#         result = agent_executor.invoke({"input": query.input})
#         return {"response": result["output"]}
#     except Exception as e:
#         return {"error": str(e)}

# @app.get("/")
# def root():
#     return {"status": "ok"}


import requests
import os
from fastapi import FastAPI
from pydantic import BaseModel
from langchain_openai import ChatOpenAI
from langchain.agents import initialize_agent, Tool

# Get API key
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
if not OPENAI_API_KEY:
    
    # raise ValueError("OPENAI_API_KEY environment variable not set")

# FastAPI app
app = FastAPI()

class Query(BaseModel):
    input: str

# Tool function: calls your deployed MCP
def call_mcp(query: str) -> str:
    try:
        # Example: hitting MCP endpoint that lists indices
        resp = requests.post(
            "http://35.244.59.108:8080/mcp/sse",
            json={"index_pattern": "*"},
            timeout=30
        )
        return resp.json().get("response", "No response from MCP")
    except Exception as e:
        return f"MCP call failed: {e}"

# Register tool
tools = [
    Tool(
        name="MCP",
        func=call_mcp,
        description="Use this tool to interact with the MCP server for Elasticsearch tasks like listing indices, searching, etc."
    )
]

# LLM + Agent
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0, api_key=OPENAI_API_KEY)
agent = initialize_agent(tools, llm, agent="zero-shot-react-description", verbose=True)

@app.post("/agent")
def run_agent(query: Query):
    try:
        result = agent.run(query.input)
        return {"response": result}
    except Exception as e:
        return {"error": str(e)}
