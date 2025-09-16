const fetch = require("node-fetch");
const { Tool } = require("@mastra/core");

const elasticMcpTool = new Tool({
  name: "elasticSearch",
  description: "Query the MCP (Elasticsearch backend).",
  inputSchema: {
    type: "object",
    properties: { query: { type: "string" } },
    required: ["query"]
  },
  execute: async ({ query }) => {
    const res = await fetch(`${process.env.MCP_BASE_URL}/search`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query })
    });
    if (!res.ok) throw new Error(`MCP failed: ${res.status}`);
    return res.json();
  }
});

module.exports = { elasticMcpTool };
