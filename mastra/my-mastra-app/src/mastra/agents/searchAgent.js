import { Agent } from "@mastra/core";
import { mastraMcpTools } from "../mcpClient.js";

/**
 * Search agent that leverages MCP-exposed tools (Elasticsearch, etc.)
 */
export const searchAgent = new Agent({
  name: "search-agent",
  instructions: "You are a search assistant. Use the MCP tools when helpful.",
  tools: mastraMcpTools
});
