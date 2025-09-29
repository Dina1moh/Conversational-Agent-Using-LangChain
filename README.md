
# 🤖 **Conversational Agent Using LangChain **  

Welcome to the **Conversational Agent Using LangChain**!  
This application provides an intelligent assistant capable of:  
- Document analysis  
- Web search  
- Code execution  
- Knowledge retrieval (Wikipedia)  

The backend is built with **Flask** and integrates **LangChain**, **OpenAI API**, and other modular tools to deliver a professional chat experience.  

---

## **Table of Contents**  

1. [**Features**](#features)  
2. [**Requirements**](#requirements)  
3. [**Setup**](#setup)  
4. [**Environment Variables**](#environment-variables)  
5. [**API Endpoints**](#api-endpoints)  
6. [**Folder Structure**](#folder-structure)  
7. [**Usage Examples**](#usage-examples)  
8. [**Contributing**](#contributing)  

---

## **Features**  

- 📄 **Document Analysis** – Upload and query PDF, DOCX, TXT using RAG technology.  
- 🌐 **Web Search** – Integrated search via external APIs.  
- 🐍 **Code Execution** – Run Python code directly using REPL tool.  
- 📚 **Wikipedia Integration** – Retrieve knowledge from Wikipedia.  
- 💬 **Chat Interface** – Responsive UI with real-time messaging.  
- 📂 **File Management** – Secure upload & auto cleanup.  
- 📝 **Markdown Support** – Beautiful rendering of responses.  
- 🔒 **CORS Support** – Cross-domain request handling.  
- ⚡ **Error Handling** – User-friendly error messages.  

---

## **Requirements**  

- Python 3.9+  
- Flask  
- Flask-CORS  
- LangChain  
- ChromaDB  
- Cohere  
- OpenAI API  
- SerpAPI  
- Wikipedia API  
- Pydantic  

---

## **Setup**  

1. **Clone the repository**  
   ```bash
   git clone <repository-url>
   cd ai-assistant
   ```

2. **Create a virtual environment**  
   ```bash
   python -m venv venv
   source venv/bin/activate   # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**  
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application**  
   ```bash
   python routers.py
   ```

5. **Access the app**  
   Open your browser at: [http://localhost:5000](http://localhost:5000)  

---

## **Environment Variables**  

Create a `.env` file in the root folder with:  

```text
OPENAI_API_KEY=your_openai_api_key
OPENAI_API_BASE=your_openai_api_base
OPENAI_MODEL_NAME=your_model_name
COHERE_API_KEY=your_cohere_api_key
EMBEDDING_MODEL_ID=your_embedding_model
BING_SUBSCRIPTION_KEY=your_bing_api_key
```

---

## **API Endpoints**  

| Method | Endpoint              | Description                  |
|--------|-----------------------|------------------------------|
| GET    | `/`                   | Main interface (chat UI)     |
| POST   | `/query`              | Process user queries         |
| POST   | `/upload`             | Handle file uploads          |
| DELETE | `/delete_file/<id>`   | Remove uploaded file         |

---

## **Folder Structure**  

```bash
├── app.py                      # Main Flask application
├── routers.py                  # API routes and endpoints
├── schema.py                   # Pydantic models
├── assestant_agent.py          # AI agent setup
├── all_tools.py                # Base tools config
├── Tools_rag.py                # RAG document processing
├── Tools_search.py             # Web search tool
├── anothers_tools.py           # Extra tools (Python REPL, Wikipedia)
├── uploads/                    # Uploaded files storage
├── requirements.txt            # Dependencies
└── README.md                   # Documentation
```

---

## **Usage Examples**  

- **Document Analysis** → Upload PDF/DOCX/TXT then ask questions.  
- **Web Search** → Ask for current info, AI will fetch from the web.  
- **Code Execution** → Run Python snippets directly.  
- **Wikipedia Search** → Retrieve general knowledge.  

---

## **Contributing**  

1. Fork the repository  
2. Create a feature branch (`git checkout -b feature/amazing-feature`)  
3. Commit changes (`git commit -m 'Add amazing feature'`)  
4. Push branch (`git push origin feature/amazing-feature`)  
5. Open a Pull Request  
