from pathlib import Path
import re
import chromadb

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_ollama import ChatOllama, OllamaEmbeddings
from langchain_chroma import Chroma


class HRPolicyRAG:

   

    def __init__(self):

        self.base_dir = Path(__file__).resolve().parent

        self.pdf_path = (
            self.base_dir / "pdfs" / "HR_Policy_Handbook.pdf"
        )

        self.db_path = self.base_dir / "chroma_db"

        self.collection_name = "hr_policy_handbook"

        self.llm = None
        self.embeddings = None
        self.db = None
        self.retriever = None


    

    def initialize(self):

        print("Initializing HR Policy RAG System...")

        self.llm = ChatOllama(
            model="llama3.2",
            temperature=0
        )

        self.embeddings = OllamaEmbeddings(
            model="nomic-embed-text"
        )

       
        if not self.pdf_path.exists():

            raise FileNotFoundError(
                f"PDF not found: {self.pdf_path}"
            )

        

        loader = PyPDFLoader(str(self.pdf_path))

        documents = loader.load()

        print("PDF loaded successfully!")

        print("Total PDF pages:", len(documents))


        
        for doc in documents:

            text = doc.page_content

            printed_page = None

            for line in text.splitlines():

                match = re.fullmatch(
                    r"\s*Page\s*[:\-]?\s*(\d+)\s*",
                    line,
                    re.IGNORECASE
                )

                if match:

                    printed_page = int(match.group(1))

                    break

            # Fallback: one cover page before printed page 1
            if printed_page is None:

                pdf_page_index = doc.metadata.get("page", 0)

                if pdf_page_index == 0:

                    printed_page = None

                else:

                    printed_page = pdf_page_index

            doc.metadata["printed_page"] = printed_page


       

        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=1000,
            chunk_overlap=200
        )

        chunks = text_splitter.split_documents(documents)

        print("Total chunks:", len(chunks))



        client = chromadb.PersistentClient(
            path=str(self.db_path)
        )

        # Delete previous collection to avoid duplicate data
        try:

            client.delete_collection(
                self.collection_name
            )

        except Exception:

            pass

        self.db = Chroma.from_documents(
            documents=chunks,
            embedding=self.embeddings,
            client=client,
            collection_name=self.collection_name
        )

        print("ChromaDB created successfully!")


       

        self.retriever = self.db.as_retriever(
            search_type="mmr",
            search_kwargs={
                "k": 4,
                "fetch_k": 12,
                "lambda_mult": 0.7
            }
        )

        print("HR Policy RAG System initialized successfully!")


    

    def rewrite_query(self, original_query):

        prompt = f"""
        Rewrite the user's question to improve document retrieval.

        Rules:
        - Preserve the original meaning.
        - Do not change names, dates, or numbers.
        - Do not add new information.
        - Return only the rewritten question.

        User question:
        {original_query}
        """

        response = self.llm.invoke(prompt)

        return response.content.strip()


    

    def rerank_documents(self, query, retrieved_docs):

        scored_docs = []

        seen = set()

        for doc in retrieved_docs:

            page = doc.metadata.get("printed_page")

            unique_key = (page, doc.page_content)

            if unique_key in seen:

                continue

            seen.add(unique_key)

            prompt = f"""
            You are a document relevance evaluator.

            Compare the user's question with the document content.

            Give a relevance score from 0 to 10.

            0 = Not relevant
            10 = Directly and highly relevant

            Return ONLY one integer score.

            User question:
            {query}

            Document content:
            {doc.page_content}
            """

            response = self.llm.invoke(prompt)

            match = re.search(
                r"(?<!\d)(10|[0-9])(?!\d)",
                response.content.strip()
            )

            if match:

                score = int(match.group(1))

                scored_docs.append((score, doc))

        scored_docs.sort(
            key=lambda item: item[0],
            reverse=True
        )

        return scored_docs


  

    def ask_question(self, original_query):

        if self.retriever is None:

            raise RuntimeError(
                "RAG system is not initialized."
            )

        original_query = original_query.strip()

        if not original_query:

            raise ValueError(
                "Please enter a question."
            )


        # Rewrite question
        rewritten_query = self.rewrite_query(
            original_query
        )


        # Retrieve documents
        retrieved_docs = self.retriever.invoke(
            rewritten_query
        )


        # Rerank documents
        reranked_results = self.rerank_documents(
            rewritten_query,
            retrieved_docs
        )


        

        filtered_results = [
            (score, doc)
            for score, doc in reranked_results
            if score >= 7
        ]

        # Fallback: highest-scoring document
        if not filtered_results and reranked_results:

            filtered_results = reranked_results[:1]


      
        if not filtered_results:

            return {
                "question": original_query,
                "answer": (
                    "The answer is not available "
                    "in the HR Policy Handbook."
                ),
                "source_pages": []
            }


       
        context = "\n\n".join(
            doc.page_content
            for score, doc in filtered_results
        )


       

        answer_prompt = f"""
        You are an HR Policy Handbook assistant.

        Answer the user's question using ONLY the
        information provided in the context.

        Rules:
        - Do not use outside knowledge.
        - Do not invent or assume information.
        - Do not mention page numbers.
        - If the context does not contain the answer,
          say that the answer is not available in the handbook.
        - Give a clear and direct answer.

        Context:
        {context}

        User question:
        {original_query}

        Answer:
        """

        response = self.llm.invoke(answer_prompt)

        answer = response.content.strip()



        source_pages = sorted({
            doc.metadata["printed_page"]
            for score, doc in filtered_results
            if doc.metadata.get("printed_page") is not None
        })


       

        return {
            "question": original_query,
            "answer": answer,
            "source_pages": source_pages
        }
