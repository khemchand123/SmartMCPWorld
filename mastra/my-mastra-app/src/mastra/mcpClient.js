import { MCPClient } from "@modelcontextprotocol/client";
import { tool } from "@mastra/core";
import { z } from "zod";

/**
 * Connect to MCP server (e.g. Elasticsearch MCP)
 * Assumes MCP is running locally on some port (e.g. 8081).
 */
const client = new MCPClient({
  url: "http://54.227.251.28:8080" // <-- change to your MCP server URL
});

await client.connect();

/**
 * Fetch tool definitions from MCP
 */
const mcpTools = await client.listTools();

/**
 * Wrap MCP tools in Mastra `tool(...)` wrappers
 */
export const mastraMcpTools = mcpTools.map((t) =>
  tool({
    name: t.name,
    description: t.description,
    // Here we use zod "passthrough" since schemas may vary
    input: z.record(z.any()),
    output: z.record(z.any()),
    execute: async (input) => {
      return await client.callTool(t.name, input);
    }
  })
);
