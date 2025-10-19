# 🚀 MCP Chatbot Railway Deployment Guide

## 📋 **Deployment Architecture**

The MCP Chatbot consists of two separate services that need to be deployed on Railway:

### **Service 1: MCP Backend (Python FastAPI)**
- **Port**: 8001
- **Dockerfile**: `Dockerfile`
- **Railway Config**: `railway.json`
- **Health Check**: `/health`

### **Service 2: MCP Frontend (Node.js Express)**
- **Port**: 3000
- **Dockerfile**: `Dockerfile.frontend`
- **Railway Config**: `railway.frontend.json`
- **Health Check**: `/`

## 🔧 **Railway Deployment Steps**

### **Step 1: Deploy MCP Backend**

1. **Create New Railway Project**:
   ```bash
   # Install Railway CLI
   npm install -g @railway/cli
   
   # Login to Railway
   railway login
   
   # Create new project
   railway new
   ```

2. **Deploy Backend Service**:
   ```bash
   # Navigate to mcp-chatbot directory
   cd mcp-chatbot
   
   # Deploy backend
   railway up --service mcp-backend
   ```

3. **Set Environment Variables** (Railway Dashboard):
   ```bash
   # Copy from env-production-complete.txt
   GROQ_API_KEY=your_groq_api_key_here
   GEMINI_API_KEY=your_gemini_api_key_here
   NOTION_TOKEN=your_notion_token_here
   WEATHER_API_KEY=your_weather_api_key_here
   NEWS_API_KEY=your_news_api_key_here
   SPOTIFY_EMAIL=your_spotify_email
   SPOTIFY_PASSWORD=your_spotify_password
   GOOGLE_CLIENT_ID=your_google_client_id
   GOOGLE_CLIENT_SECRET=your_google_client_secret
   SESSION_SECRET=your_very_secure_session_secret_here_minimum_32_characters
   JWT_SECRET=your_very_secure_jwt_secret_here_minimum_32_characters
   PORT=8001
   NODE_ENV=production
   FRONTEND_URL=https://synapse-frontend.vercel.app
   MCP_FRONTEND_URL=https://your-mcp-frontend.railway.app
   DATABASE_URL=sqlite:///./test.db
   MCP_CONFIG_PATH=/app/servers_config.json
   DISPLAY=:99
   GOOGLE_REDIRECT_URI=https://your-mcp-backend.railway.app/oauth2callback
   GMAIL_REDIRECT_URI=https://your-mcp-backend.railway.app/callback
   ```

### **Step 2: Deploy MCP Frontend**

1. **Create Second Railway Service**:
   ```bash
   # Add new service to existing project
   railway service create mcp-frontend
   ```

2. **Deploy Frontend Service**:
   ```bash
   # Deploy frontend
   railway up --service mcp-frontend
   ```

3. **Set Environment Variables** (Railway Dashboard):
   ```bash
   PORT=3000
   NODE_ENV=production
   ```

## 🔗 **Service Communication**

### **Internal Communication**:
- Frontend → Backend: `https://your-mcp-backend.railway.app`
- Backend → MCP Servers: Local processes
- Backend → External APIs: Direct HTTP calls

### **External Communication**:
- Synapse Frontend → MCP Backend: `https://your-mcp-backend.railway.app`
- Synapse Frontend → MCP Frontend: `https://your-mcp-frontend.railway.app`

## 📊 **Health Monitoring**

### **Backend Health Check**:
```bash
curl https://your-mcp-backend.railway.app/health
```

### **Frontend Health Check**:
```bash
curl https://your-mcp-frontend.railway.app/
```

## 🔒 **Security Configuration**

### **CORS Settings**:
- Backend allows: `https://synapse-frontend.vercel.app`
- Frontend allows: `https://synapse-frontend.vercel.app`

### **Environment Variables**:
- All sensitive data externalized
- No hardcoded secrets in code
- Secure cookie configuration

## 🐳 **Docker Configuration**

### **Backend Features**:
- Multi-stage build for optimization
- Xvfb for headless browser support
- Non-root user for security
- Health checks configured
- Volume mounts for persistence

### **Frontend Features**:
- Alpine Linux for minimal size
- Non-root user for security
- Health checks configured
- Production optimizations

## 📈 **Scaling Considerations**

### **Railway Free Tier Limits**:
- 500 hours/month per service
- 1GB RAM per service
- 1GB disk space per service

### **Production Recommendations**:
- Monitor resource usage
- Consider upgrading for high traffic
- Use Railway's auto-scaling features

## 🔧 **Troubleshooting**

### **Common Issues**:

1. **Backend Won't Start**:
   - Check environment variables
   - Verify Playwright installation
   - Check Xvfb configuration

2. **Frontend Can't Connect to Backend**:
   - Verify CORS configuration
   - Check Railway service URLs
   - Ensure backend is healthy

3. **Browser Automation Fails**:
   - Verify DISPLAY environment variable
   - Check Xvfb is running
   - Ensure Playwright browsers installed

### **Logs and Debugging**:
```bash
# View Railway logs
railway logs --service mcp-backend
railway logs --service mcp-frontend

# Connect to running container
railway shell --service mcp-backend
```

## ✅ **Deployment Checklist**

- [ ] Backend service deployed and healthy
- [ ] Frontend service deployed and healthy
- [ ] All environment variables set
- [ ] CORS configuration updated
- [ ] Health checks passing
- [ ] External services can connect
- [ ] Browser automation working
- [ ] MCP servers functioning
- [ ] API endpoints responding

## 🎯 **Next Steps**

1. **Test Integration**: Verify MCP chatbot works with Synapse frontend
2. **Monitor Performance**: Check Railway metrics and logs
3. **Scale as Needed**: Upgrade Railway plan if required
4. **Set Up Monitoring**: Configure alerts for service health

**Your MCP Chatbot is now ready for production deployment on Railway! 🚀**
