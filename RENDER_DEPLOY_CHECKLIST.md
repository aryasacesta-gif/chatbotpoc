# 🚀 Render Deployment Checklist

Follow these steps in order to deploy your RAG Chatbot to Render.

---

## ✅ Step 1: Set Up Qdrant Cloud (5 minutes)

You need a hosted vector database for production.

### Actions:

1. **Go to**: https://cloud.qdrant.io/
2. **Sign up** with your email or GitHub account
3. **Create a new cluster**:

   - Click "Create Cluster"
   - **Name**: `rag-chatbot-cluster`
   - **Region**: Choose closest to you (e.g., `aws-us-east-1`)
   - **Plan**: Select **Free** (1GB storage, perfect for POC)
   - Click "Create"

4. **Get your credentials** (SAVE THESE!):
   - **Cluster URL**: Click on your cluster → Copy the URL
     - Format: `https://xyz-abc-def.aws.cloud.qdrant.io:6333`
   - **API Key**: Go to "API Keys" tab → Copy the key
     - Format: `qdrant_api_key_xxxxxxxxxxxxx`

### ✏️ Write them down here:

```
QDRANT_URL=https://_____________________________.aws.cloud.qdrant.io:6333
QDRANT_API_KEY=qdrant_api_key_____________________________________
```

---

## ✅ Step 2: Fix GitHub Repository (2 minutes)

Your code needs to be on GitHub for Render to deploy it.

### Option A: Create a New Repository

1. **Go to**: https://github.com/new
2. **Repository name**: `rag-chatbot-poc`
3. **Visibility**: Public or Private (your choice)
4. **DO NOT** initialize with README (you already have one)
5. Click "Create repository"

6. **Update your local repo**:

```bash
# Remove old remote
git remote remove origin

# Add new remote (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/rag-chatbot-poc.git

# Push to GitHub
git branch -M main
git push -u origin main
```

### Option B: Use Existing Repository

If you want to use `https://github.com/Sacesta/rogarya`:

```bash
# Make sure you're authenticated
git push origin main
```

If it fails, you may need to:

- Check if the repository exists
- Verify you have write access
- Authenticate with GitHub CLI: `gh auth login`

---

## ✅ Step 3: Deploy to Render (3 minutes)

Now let's deploy your app!

### Actions:

1. **Go to**: https://dashboard.render.com/
2. **Sign up/Login** with your GitHub account
3. **Click "New +"** (top right) → Select **"Blueprint"**
4. **Connect Repository**:

   - Click "Connect account" if needed
   - Find your repository: `rag-chatbot-poc` (or `rogarya`)
   - Click "Connect"

5. **Render will auto-detect** your `render.yaml` file
6. **Review the service**:

   - Service name: `rag-chatbot`
   - Environment: `python`
   - Build command: `pip install -r requirements.txt`
   - Start command: `gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app`

7. **Click "Apply"** to create the service

---

## ✅ Step 4: Configure Environment Variables (2 minutes)

Your app needs these secrets to work.

### Actions:

1. **After deployment starts**, click on your service name
2. **Go to "Environment"** tab (left sidebar)
3. **Add these variables** (click "Add Environment Variable" for each):

| Key               | Value                              | Where to get it                              |
| ----------------- | ---------------------------------- | -------------------------------------------- |
| `OPENAI_API_KEY`  | `sk-proj-...`                      | Your OpenAI API key from platform.openai.com |
| `QDRANT_URL`      | `https://xyz.cloud.qdrant.io:6333` | From Step 1 (Qdrant Cloud)                   |
| `QDRANT_API_KEY`  | `qdrant_api_key_...`               | From Step 1 (Qdrant Cloud)                   |
| `COLLECTION_NAME` | `document_chunks`                  | Already set in render.yaml (optional)        |

4. **Click "Save Changes"**
5. Render will **automatically redeploy** with the new variables

---

## ✅ Step 5: Wait for Deployment (2-5 minutes)

### What's happening:

- Render is building your app
- Installing Python dependencies
- Starting the server

### Monitor progress:

1. Go to **"Logs"** tab to see real-time deployment logs
2. Wait for: `✅ Build successful` and `✅ Deploy live`
3. You'll get a URL like: `https://rag-chatbot-xyz.onrender.com`

---

## ✅ Step 6: Ingest Your Documents (1 minute)

Your app is live, but the database is empty!

### Actions:

1. **Copy your Render URL** (e.g., `https://rag-chatbot-xyz.onrender.com`)

2. **Run the ingest endpoint**:

```bash
curl -X POST https://rag-chatbot-xyz.onrender.com/ingest
```

Or open in browser:

```
https://rag-chatbot-xyz.onrender.com
```

Then click the **"Ingest Documents"** button in the UI.

3. **Wait for completion** (may take 1-2 minutes for first run)

---

## ✅ Step 7: Test Your Chatbot! 🎉

### Actions:

1. **Open your app**: `https://rag-chatbot-xyz.onrender.com`
2. **Ask a question** based on your documents
3. **Verify the response** includes sources

### Example questions (based on your documents):

- "What is the Solar System?"
- "Tell me about planets"
- "What documents do you have?"

---

## 🎉 Success Checklist

- [ ] Qdrant Cloud cluster created and running
- [ ] GitHub repository updated with latest code
- [ ] Render service deployed successfully
- [ ] All environment variables configured
- [ ] Documents ingested into Qdrant
- [ ] Chatbot responding to questions
- [ ] Sources are being cited correctly

---

## 🐛 Troubleshooting

### Issue: "Connection to Qdrant failed"

**Solution**:

- Check if `QDRANT_URL` includes the port `:6333`
- Verify `QDRANT_API_KEY` is correct
- Check Qdrant Cloud dashboard - cluster should be "Running"

### Issue: "OpenAI API error"

**Solution**:

- Verify `OPENAI_API_KEY` is correct (starts with `sk-proj-` or `sk-`)
- Check your OpenAI account has credits
- Go to platform.openai.com/account/billing

### Issue: "No documents found"

**Solution**:

- Run the `/ingest` endpoint first
- Check Render logs for ingestion errors
- Verify documents are in the `documents/` folder in your repo

### Issue: "Application Error" or 503

**Solution**:

- Check Render logs for errors
- Verify all environment variables are set
- Try redeploying: Settings → Manual Deploy → "Deploy latest commit"

### Issue: GitHub push failed

**Solution**:

```bash
# Authenticate with GitHub CLI
gh auth login

# Or use personal access token
git remote set-url origin https://YOUR_TOKEN@github.com/YOUR_USERNAME/rag-chatbot-poc.git
```

---

## 📊 Your Deployment Info

Fill this out as you go:

```
GitHub Repository: https://github.com/_______________/_______________
Render App URL: https://_______________-xyz.onrender.com
Qdrant Cluster: https://_______________-abc.aws.cloud.qdrant.io:6333

Deployment Date: _______________
Status: [ ] In Progress  [ ] Deployed  [ ] Live & Tested
```

---

## 🔄 Updating Your App

After initial deployment, to update your app:

```bash
# Make changes to your code
git add .
git commit -m "Your update message"
git push origin main
```

Render will **automatically redeploy** on every push to `main`!

---

## 💰 Cost Breakdown

- **Render Free Tier**: 750 hours/month (enough for 1 app running 24/7)
- **Qdrant Cloud Free**: 1GB storage (~100,000 document chunks)
- **OpenAI API**: Pay-per-use
  - Embeddings: ~$0.02 per 1M tokens
  - GPT-4o: ~$2.50 per 1M input tokens
  - Estimated cost: $1-5/month for moderate use

---

**Ready to deploy? Start with Step 1! 🚀**
