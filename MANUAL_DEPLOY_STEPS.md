# 🚀 Manual Deployment Guide

Follow these exact steps to deploy your project.

## 1. Push Your Code to GitHub

Since I've already updated the remote address for you, you just need to push the code.

Run this command in your terminal:

```bash
git push -u origin main
```

> **Note**: If it asks for a username/password:
>
> - **Username**: `aryasacesta-gif`
> - **Password**: Your GitHub Personal Access Token (NOT your login password).

---

## 2. Set Up Database (Qdrant Cloud)

Render cannot store your local files permanently, so you need a cloud database.

1. Go to **[cloud.qdrant.io](https://cloud.qdrant.io/)** and sign up (it's free).
2. Create a **Free Tier Cluster**.
3. **Copy these two secrets** (you will need them in Step 3):
   - **Cluster URL** (e.g., `https://xyz...qdrant.io:6333`)
   - **API Key**

---

## 3. Deploy on Render

1. Go to **[dashboard.render.com](https://dashboard.render.com/)**.
2. Click **New +** -> **Web Service**.
3. Connect your GitHub account and select the repo: `aryasacesta-gif/chatbotpoc`.
4. **Configure the Service**:
   - **Name**: `chatbot-poc` (or anything you like)
   - **Runtime**: `Python 3`
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `gunicorn -w 4 -k uvicorn.workers.UvicornWorker main:app`
5. **Add Environment Variables** (Scroll down to "Environment Variables"):
   - `OPENAI_API_KEY`: (Your actual OpenAI key)
   - `QDRANT_URL`: (The URL from Step 2)
   - `QDRANT_API_KEY`: (The Key from Step 2)
   - `COLLECTION_NAME`: `document_chunks`
6. Click **Create Web Service**.

---

## 4. Final: Ingest Documents

Once the app is "Live" on Render (you'll see a green checkmark):

1. Copy your new website URL (e.g., `https://chatbot-poc.onrender.com`).
2. Run this command in your local terminal to upload your documents to the cloud database:

```bash
curl -X POST https://YOUR-APP-URL.onrender.com/ingest
```

3. **Done!** You can now chat with your bot on the website.
