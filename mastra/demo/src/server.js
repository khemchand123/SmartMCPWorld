require("dotenv").config();
const express = require("express");
const { searchAgent } = require("./agents/searchAgent");

const app = express();
app.use(express.json());

// Agent API
app.post("/agent", async (req, res) => {
  try {
    const { input } = req.body;
    const response = await searchAgent.run(input);
    res.json({ output: response.output, intermediateSteps: response.steps });
  } catch (err) {
    console.error(err);
    res.status(500).json({ error: err.message });
  }
});

// Fake MCP endpoint (for testing)
app.post("/search", (req, res) => {
  const { query } = req.body;
  res.json({ results: [`fake result for: ${query}`] });
});

const PORT = 4001;
app.listen(PORT, () => {
  console.log(`✅ Mastra + MCP demo running at http://localhost:${PORT}`);
});
