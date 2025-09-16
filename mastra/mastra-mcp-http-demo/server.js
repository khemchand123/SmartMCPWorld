const express = require('express');
const { Agent } = require('@mastra/core'); // only this is needed
const OpenAI = require('@mastra/openai');
const { OpenAIChatModel } = OpenAI;

const model = new OpenAIChatModel({
  apiKey: process.env.OPENAI_API_KEY
});

const agent = new Agent({
  name: 'Assistant',
  instructions: 'You are a helpful assistant.',
  model
});

const app = express();
app.use(express.json());

app.get('/', async (req, res) => {
  try {
    const response = await agent.chat('Hello, how can I help you today?');
    res.json({ message: response });
  } catch (err) {
    res.status(500).json({ error: err.message });
  }
});

app.listen(3000, () => {
  console.log('Server running on http://localhost:3000');
});
