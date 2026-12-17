# HR-chatbot
HR Policy Handbook Assistant – RAG Chatbot
Project Overview
  The HR Policy Handbook Assistant is an AI-powered chatbot developed using Python and Retrieval-Augmented Generation (RAG). It helps employees easily access and understand company HR policies by asking questions in natural language.The chatbot retrieves relevant information from the HR Policy Handbook PDF and generates accurate, context-based answers using a locally running Large Language Model (LLM).It also provides source page references to help users identify the relevant information in the handbook.
Key Features
- HR Handbook Access: View and read the HR Policy Handbook through a web interface.
- Question & Answer: Ask questions related to company HR policies.
- Retrieval-Augmented Generation (RAG): Retrieves relevant document content before generating answers.
- Local LLM Integration: Uses Ollama with the Llama 3.2 model.
- Vector Database: Uses ChromaDB to store and retrieve document embeddings.
- Semantic Search: Finds relevant information based on the meaning of user questions.
- Source Page References: Displays relevant handbook page numbers with answers.
- Web Interface: User-friendly interface developed using HTML, CSS, and JavaScript.
Technologies Used

Python	-    Backend development
FastAPI	-    REST API development
LangChain-	 RAG pipeline development
Ollama	-    Local LLM integration
Llama -3.2 -	Text generation
NomicEmbed Text- Text embeddings
ChromaDB - Vector database
HTML	- UI design
CSS	 - User interface styling
JavaScript - Frontend interactions
System Architecture
  1. Document Loading: Loads the HR Policy Handbook PDF.
  2. Text Splitting: Splits the extracted document text into smaller chunks.
  3. Embedding Generation: Converts text chunks into numerical embeddings using Nomic Embed Text.
  4. Vector Storage: Stores embeddings in ChromaDB.
  5. Query Processing: Accepts employee questions through the chatbot interface.
  6. Information Retrieval: Retrieves relevant document chunks using semantic search.
  7. Answer Generation: Uses Llama 3.2 to generate answers based on the retrieved context.
  8. Response Display: Displays the generated answer along with source page references.
Project Requirements
  - Python 3.10 or above
  - Ollama
  - Visual Studio Code (recommended)
Installation and Setup
1. Clone the Repository
git clone https://github.com/YOUR_USERNAME/HR-Policy-RAG-Chatbot.git
2. Navigate to the Project Folder
cd HR-Policy-RAG-Chatbot
3. Create a Virtual Environment
python -m venv venv
4. Activate the Virtual Environment
For Windows:
venv\Scripts\activate
5. Install Dependencies
pip install -r requirements.txt
6. Install and Run Ollama
Download Ollama from:

https://ollama.com/

Pull the required models:
ollama pull llama3.2
ollama pull nomic-embed-text
7. Run the FastAPI Application
python -m uvicorn main:app --reload
8. Access the Application
Open the following URL in your browser:
http://127.0.0.1:8000
