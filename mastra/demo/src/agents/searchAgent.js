const { Agent } = require("@mastra/core/agent");
const OpenAI = require("@mastra/openai");
const { elasticMcpTool } = require("../tools/elasticMcpTool");

const { OpenAIChatModel } = OpenAI;

const model = new OpenAIChatModel({
  model: "gpt-4o-mini",
  apiKey: process.env.OPENAI_API_KEY
});

const searchAgent = new Agent({
  name: "search-agent",
  instructions: "You are a helpful assistant. Use the elasticSearch tool when needed.",
  model,
  tools: { elasticSearch: elasticMcpTool }
});

module.exports = { searchAgent };
