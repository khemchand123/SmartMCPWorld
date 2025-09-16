import express from "express";
import { searchAgent } from "./agents/searchAgent.js";

const app = express();
app.use(express.json());

app.post("/api/search", async (req, res) => {
  try {
    const userMessage = req.body.message;
    if (!userMessage) {
      return res.status(400).json({ error: "Missing 'message'" });
    }

    const response = await searchAgent.run(userMessage);

    res.json({
      reply: response.output,
      traceId: response.traceId
    });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

app.listen(3000, () =>
  console.log("🚀 Mastra MCP API running at http://localhost:3000/api/search")
);
