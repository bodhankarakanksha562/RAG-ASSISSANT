# API Key Setup Guide

## Step 1: Get Your OpenAI API Key

1. **Go to OpenAI Platform**: Visit https://platform.openai.com/
2. **Sign up or Log in**: Create an account or sign in
3. **Navigate to API Keys**:
   - Click on your profile icon (top right)
   - Select "View API keys" or go directly to: https://platform.openai.com/account/api-keys
4. **Create a New API Key**:
   - Click "Create new secret key"
   - Give it a name (e.g., "RAG Assistant")
   - **IMPORTANT**: Copy the key immediately - you won't see it again!
   - It will look like: `sk-proj-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`

## Step 2: Add API Key to Your Project

### Option A: Edit .env File Directly

1. Open the `.env` file in your project root:
   ```
   C:\Users\akank\OneDrive\Desktop\rag_project\.env
   ```

2. Find this line:
   ```env
   OPENAI_API_KEY=your_openai_api_key_here
   ```

3. Replace `your_openai_api_key_here` with your actual key:
   ```env
   OPENAI_API_KEY=sk-proj-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```

4. **Save the file** (Ctrl+S)

### Option B: Use PowerShell (Windows)

```powershell
# Navigate to project directory
cd C:\Users\akank\OneDrive\Desktop\rag_project

# Edit .env file (replace YOUR_KEY_HERE with actual key)
(Get-Content .env) -replace 'OPENAI_API_KEY=your_openai_api_key_here', 'OPENAI_API_KEY=YOUR_KEY_HERE' | Set-Content .env
```

## Step 3: Verify Setup

1. **Restart your Flask server**:
   ```powershell
   cd C:\Users\akank\OneDrive\Desktop\rag_project
   .\venv311\Scripts\Activate.ps1
   python app.py
   ```

2. **Test in browser**: Go to http://localhost:5000/
   - Upload a document
   - Ask a question
   - If it works, you're all set!

## Step 4: Security Best Practices

### ✅ DO:
- ✅ Keep your `.env` file **private** (never commit to Git)
- ✅ Use different API keys for development and production
- ✅ Set usage limits in OpenAI dashboard
- ✅ Rotate keys periodically
- ✅ Use environment variables in production

### ❌ DON'T:
- ❌ Share your API key publicly
- ❌ Commit `.env` to version control (it's in `.gitignore`)
- ❌ Hardcode keys in your Python files
- ❌ Use the same key for multiple projects

## How It Works in Code

The application reads the API key from the `.env` file using `python-dotenv`:

```python
# In src/config.py
from dotenv import load_dotenv
import os

load_dotenv()  # Loads variables from .env file

openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
```

Then it's used in the RAG assistant:

```python
# In src/rag_assistant.py
from langchain_openai import OpenAI

self._llm = OpenAI(
    api_key=settings.openai_api_key,  # Uses key from .env
    model_name=settings.llm_model,
    temperature=0.2
)
```

## Troubleshooting

### Error: "Incorrect API key provided"
- **Solution**: Make sure you copied the entire key (starts with `sk-`)
- **Check**: No extra spaces before/after the key in `.env`
- **Verify**: Key is active in OpenAI dashboard

### Error: "You exceeded your current quota"
- **Solution**: Add billing information at https://platform.openai.com/account/billing
- **Check**: Usage limits in OpenAI dashboard

### Error: "Rate limit exceeded"
- **Solution**: Wait a few minutes or upgrade your OpenAI plan
- **Check**: Current usage in OpenAI dashboard

## Additional API Keys (Optional)

### Anthropic Claude (Alternative LLM)
If you want to use Claude instead of GPT:

1. Get key from: https://console.anthropic.com/
2. Add to `.env`:
   ```env
   ANTHROPIC_API_KEY=sk-ant-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```

### Hugging Face Token (For faster model downloads)
1. Get token from: https://huggingface.co/settings/tokens
2. Add to `.env`:
   ```env
   HF_TOKEN=hf_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```

## Current Configuration

Your current `.env` file structure:
```env
OPENAI_API_KEY=your_openai_api_key_here  ← Replace this!
CHROMA_DB_PATH=./data/chroma_db
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
LLM_MODEL=gpt-3.5-turbo
CHUNK_SIZE=500
CHUNK_OVERLAP=50
TOP_K_RETRIEVAL=5
CONFIDENCE_THRESHOLD=0.6
```

## Need Help?

- OpenAI API Docs: https://platform.openai.com/docs
- OpenAI Support: https://help.openai.com/
- Check server logs for detailed error messages
