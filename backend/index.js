const express = require('express');
const cors = require('cors');
const dotenv = require('dotenv');
const http = require('http');

dotenv.config();

const app = express();
const server = http.createServer(app);

app.use(cors());
app.use(express.json());

app.get('/api/health', (req, res) => {
  res.json({
    status: 'healthy',
    timestamp: new Date().toISOString(),
    version: '1.0.0'
  });
});

const PORT = process.env.API_PORT || 3000;
server.listen(PORT, () => {
  console.log(`J.A.R.V.I.S. API running on port ${PORT}`);
});

module.exports = { app, server };