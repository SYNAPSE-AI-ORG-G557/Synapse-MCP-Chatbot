# MCP Chatbot Deployment Guide

## 🚀 Deployment Architecture

Your MCP chatbot consists of two main components:

1. **Node.js Frontend Server** (`server.js`) - Port 3000
2. **Python MCP API Server** (`mcp_api_server.py`) - Port 8001

## 📋 Prerequisites

### Required API Keys:
- `GROQ_API_KEY` - For Groq LLM (primary)
- `GEMINI_API_KEY` - For Gemini LLM (fallback)
- `NOTION_TOKEN` - For Notion integration
- `GOOGLE_CLIENT_ID` & `GOOGLE_CLIENT_SECRET` - For Gmail integration

### Optional API Keys:
- `WEATHER_API_KEY` - Weather data (has default)
- `NEWS_API_KEY` - News data (has default)
- `SPOTIFY_EMAIL` & `SPOTIFY_PASSWORD` - Music features

## 🌐 CORS Configuration

### Updated CORS Origins:
```javascript
const allowedOrigins = [
  'http://localhost:4173',  // Synapse Frontend Development
  'http://localhost:3000',  // MCP Chatbot Development
  'https://synapse-frontend.vercel.app',  // Synapse Frontend Production
  'https://my-app.vercel.app',  // Your specific Vercel deployment
  'https://*.vercel.app',  // All Vercel preview deployments
];
```

## 🚂 Railway Deployment

### 1. Create Two Railway Services:

#### Service 1: MCP Chatbot Frontend (Node.js)
```bash
# Railway will auto-detect Node.js
# Make sure package.json is in root
```

#### Service 2: MCP API Server (Python)
```bash
# Railway will auto-detect Python
# Make sure requirements.txt is in root
```

### 2. Environment Variables for Railway:

#### Frontend Service (Node.js):
```bash
NODE_ENV=production
PORT=3000
FRONTEND_URL=https://synapse-frontend.vercel.app
MCP_FRONTEND_URL=https://my-app.vercel.app
```

#### Backend Service (Python):
```bash
GROQ_API_KEY=your_groq_api_key
GEMINI_API_KEY=your_gemini_api_key
NOTION_TOKEN=your_notion_token
GOOGLE_CLIENT_ID=your_google_client_id
GOOGLE_CLIENT_SECRET=your_google_client_secret
WEATHER_API_KEY=your_weather_api_key_here
NEWS_API_KEY=your_news_api_key_here
```

### 3. Railway Configuration:

#### For Node.js Service:
- **Build Command**: `npm install`
- **Start Command**: `npm start`
- **Port**: 3000

#### For Python Service:
- **Build Command**: `pip install -r requirements.txt`
- **Start Command**: `python mcp_api_server.py`
- **Port**: 8001

## 🔗 Frontend Integration

### Update Synapse Frontend Environment:
```bash
# In Synapse-Frontend/.env
VITE_MCP_API_URL=https://your-mcp-api.railway.app
VITE_MCP_FRONTEND_URL=https://your-mcp-frontend.railway.app
```

### Update Synapse Backend CORS:
```python
# In Synapse-Backend/app/main.py
allow_origins=[
    "http://localhost:4173",
    "http://localhost:3000",
    "https://synapse-frontend.vercel.app",
    "https://my-app.vercel.app",  # Your MCP frontend
    "https://*.vercel.app",
]
```

## 📁 File Structure for Deployment:

```
mcp-chatbot/
├── server.js                 # Node.js frontend server
├── mcp_api_server.py         # Python MCP API server
├── main.py                   # MCP core logic
├── package.json              # Node.js dependencies
├── requirements.txt          # Python dependencies
├── servers_config.json       # MCP server configuration
├── env-template.txt          # Environment variables template
└── DEPLOYMENT_GUIDE.md       # This file
```

## 🔧 Local Development:

### Start Frontend:
```bash
cd mcp-chatbot
npm install
npm start
# Runs on http://localhost:3000
```

### Start MCP API Server:
```bash
cd mcp-chatbot
pip install -r requirements.txt
python mcp_api_server.py
# Runs on http://localhost:8001
```

## 🌍 Production URLs:

After deployment, your services will be available at:
- **MCP Frontend**: `https://your-mcp-frontend.railway.app`
- **MCP API**: `https://your-mcp-api.railway.app`
- **Synapse Frontend**: `https://synapse-frontend.vercel.app`
- **Synapse Backend**: `https://synapse-backend.railway.app`

## 🔐 Security Notes:

1. **Never commit API keys** to version control
2. **Use Railway environment variables** for production secrets
3. **Enable HTTPS** for all production services
4. **Configure proper CORS** for cross-origin requests
5. **Use secure session management** for user authentication

## 🐛 Troubleshooting:

### Common Issues:
1. **CORS errors**: Check allowed origins in both servers
2. **API key errors**: Verify all required environment variables
3. **Port conflicts**: Ensure different ports for each service
4. **MCP server failures**: Check servers_config.json and dependencies

### Debug Commands:
```bash
# Check MCP API health
curl https://your-mcp-api.railway.app/health

# Check MCP API status
curl https://your-mcp-api.railway.app/status

# Check frontend health
curl https://your-mcp-frontend.railway.app/api/health
```

## 📞 Support:

If you encounter issues:
1. Check Railway logs for both services
2. Verify environment variables are set correctly
3. Test API endpoints individually
4. Check CORS configuration matches your frontend URLs

