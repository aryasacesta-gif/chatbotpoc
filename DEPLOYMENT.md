# 🚀 Deployment Guide - RAG Chatbot POC

This guide will help you deploy your RAG chatbot to **Render** (recommended) or other platforms.

---

## 📋 Prerequisites

Before deploying, ensure you have:

1. ✅ **GitHub Repository**: Your code is already connected to `https://github.com/Sacesta/rogarya`
2. ✅ **OpenAI API Key**: You'll need this for embeddings and LLM
3. ✅ **Qdrant Cloud Account**: For hosted vector database (free tier available)

---

## 🎯 Option 1: Deploy to Render (Recommended)

Render is the easiest option as your project already has `render.yaml` configured.

### **Step 1: Set Up Qdrant Cloud**

Since Render doesn't support Docker containers in the free tier, you'll need a hosted Qdrant instance:

1. Go to [Qdrant Cloud](https://cloud.qdrant.io/)
2. Sign up for a free account
3. Create a new cluster:
   - **Name**: `rag-chatbot-cluster`
   - **Region**: Choose closest to your users
   - **Plan**: Free tier (1GB)
4. Once created, note down:
   - **Cluster URL** (e.g., `https://xyz-abc.aws.cloud.qdrant.io:6333`)
   - **API Key** (found in cluster settings)

### **Step 2: Push Your Code to GitHub**

Make sure all your latest changes are committed and pushed:

```bash
git add .
git commit -m "Ready for deployment"
git push origin main
```

### **Step 3: Deploy to Render**

1. **Go to [Render Dashboard](https://dashboard.render.com/)**
2. **Sign up/Login** with your GitHub account
3. **Click "New +" → "Blueprint"**
4. **Connect your GitHub repository**: `Sacesta/rogarya`
5. **Render will auto-detect** your `render.yaml` file
6. **Configure Environment Variables**:

   Click on the service and add these environment variables:

   | Variable          | Value                              | Notes                      |
   | ----------------- | ---------------------------------- | -------------------------- |
   | `OPENAI_API_KEY`  | `sk-...`                           | Your OpenAI API key        |
   | `QDRANT_URL`      | `https://xyz.cloud.qdrant.io:6333` | From Qdrant Cloud          |
   | `QDRANT_API_KEY`  | `your-qdrant-key`                  | From Qdrant Cloud          |
   | `COLLECTION_NAME` | `document_chunks`                  | Already set in render.yaml |

7. **Click "Apply"** to start deployment

### **Step 4: Wait for Deployment**

- Render will build and deploy your app (takes 2-5 minutes)
- You'll get a URL like: `https://rag-chatbot-xyz.onrender.com`

### **Step 5: Ingest Documents**

Once deployed, you need to ingest your documents:

```bash
curl -X POST https://rag-chatbot-xyz.onrender.com/ingest
```

### **Step 6: Test Your Chatbot**

Visit your deployed URL and start chatting! 🎉

---

## 🎯 Option 2: Deploy to Railway

Railway is another great option with good Docker support.

### **Step 1: Install Railway CLI**

```bash
npm install -g @railway/cli
```

### **Step 2: Login and Initialize**

```bash
railway login
railway init
```

### **Step 3: Add Environment Variables**

```bash
railway variables set OPENAI_API_KEY=sk-...
railway variables set QDRANT_URL=https://xyz.cloud.qdrant.io:6333
railway variables set QDRANT_API_KEY=your-qdrant-key
railway variables set COLLECTION_NAME=document_chunks
```

### **Step 4: Deploy**

```bash
railway up
```

---

## 🎯 Option 3: Deploy to Heroku

### **Step 1: Install Heroku CLI**

Download from [Heroku CLI](https://devcenter.heroku.com/articles/heroku-cli)

### **Step 2: Login and Create App**

```bash
heroku login
heroku create rag-chatbot-poc
```

### **Step 3: Set Environment Variables**

```bash
heroku config:set OPENAI_API_KEY=sk-...
heroku config:set QDRANT_URL=https://xyz.cloud.qdrant.io:6333
heroku config:set QDRANT_API_KEY=your-qdrant-key
heroku config:set COLLECTION_NAME=document_chunks
```

### **Step 4: Deploy**

```bash
git push heroku main
```

---

## 🎯 Option 4: Deploy to Google Cloud Run

### **Step 1: Create Dockerfile**

Your project needs a Dockerfile (I can create this for you if needed).

### **Step 2: Build and Push**

```bash
gcloud builds submit --tag gcr.io/PROJECT_ID/rag-chatbot
```

### **Step 3: Deploy**

```bash
gcloud run deploy rag-chatbot \
  --image gcr.io/PROJECT_ID/rag-chatbot \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars OPENAI_API_KEY=sk-...,QDRANT_URL=...,QDRANT_API_KEY=...,COLLECTION_NAME=document_chunks
```

---

## 📝 Important Notes

### **Document Ingestion**

Your documents are currently stored locally in the `documents/` folder. For production:

1. **Option A**: Ingest documents once after deployment using the `/ingest` endpoint
2. **Option B**: Upload documents via an admin interface (requires additional development)
3. **Option C**: Store documents in cloud storage (S3, GCS) and modify the ingestion logic

### **Environment Variables Required**

| Variable          | Required      | Default                 | Description               |
| ----------------- | ------------- | ----------------------- | ------------------------- |
| `OPENAI_API_KEY`  | ✅ Yes        | -                       | Your OpenAI API key       |
| `QDRANT_URL`      | ✅ Yes        | `http://localhost:6333` | Qdrant instance URL       |
| `QDRANT_API_KEY`  | ⚠️ Cloud only | -                       | Required for Qdrant Cloud |
| `COLLECTION_NAME` | ❌ No         | `document_chunks`       | Vector collection name    |

### **Cost Considerations**

- **Render Free Tier**: 750 hours/month, sleeps after 15 min inactivity
- **Qdrant Cloud Free**: 1GB storage, sufficient for ~100K chunks
- **OpenAI API**: Pay per use (~$0.0001 per 1K tokens for embeddings)

### **Performance Tips**

1. **Cold Starts**: Free tier apps sleep after inactivity. First request may be slow.
2. **Caching**: Consider caching frequently asked questions
3. **Rate Limiting**: Add rate limiting to prevent API abuse

---

## 🔧 Troubleshooting

### **Issue: "Connection to Qdrant failed"**

- Check if `QDRANT_URL` and `QDRANT_API_KEY` are set correctly
- Verify Qdrant Cloud cluster is running
- Ensure URL includes port (`:6333`)

### **Issue: "OpenAI API error"**

- Verify your `OPENAI_API_KEY` is valid
- Check your OpenAI account has credits
- Ensure API key has proper permissions

### **Issue: "No documents found"**

- Run the `/ingest` endpoint first
- Check if documents are in the `documents/` folder
- Verify documents start with `TITLE: ...`

---

## 🎉 Next Steps

After deployment:

1. ✅ Test the `/ingest` endpoint
2. ✅ Test the `/chat` endpoint
3. ✅ Monitor logs for errors
4. ✅ Set up custom domain (optional)
5. ✅ Add authentication (optional)
6. ✅ Set up monitoring/analytics (optional)

---

## 📞 Support

If you encounter issues:

1. Check Render/Railway/Heroku logs
2. Verify all environment variables are set
3. Test locally first with `python main.py`
4. Check Qdrant Cloud dashboard for connection issues

---

**Happy Deploying! 🚀**
