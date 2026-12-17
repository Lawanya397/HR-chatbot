from pathlib import Path
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from rag import HRPolicyRAG




BASE_DIR = Path(__file__).resolve().parent

PDF_PATH = BASE_DIR / "pdfs" / "HR_Policy_Handbook.pdf"

STATIC_DIR = BASE_DIR / "static"



@asynccontextmanager
async def lifespan(app: FastAPI):

    print("Initializing HR Policy RAG System...")

    rag_system = HRPolicyRAG()

    rag_system.initialize()

    app.state.rag_system = rag_system

    print("HR Policy RAG System initialized successfully!")

    yield

    print("HR Policy Assistant shutting down...")



app = FastAPI(
    title="HR Policy Assistant",
    description="HR Policy Handbook PDF and RAG Chatbot API",
    version="1.0.0",
    lifespan=lifespan
)




app.mount(
    "/static",
    StaticFiles(directory=STATIC_DIR),
    name="static"
)



@app.get("/", include_in_schema=False)
def home():

    index_path = STATIC_DIR / "index.html"

    if not index_path.exists():
        raise HTTPException(
            status_code=404,
            detail="index.html not found"
        )

    return FileResponse(index_path)



@app.get("/handbook")
def display_handbook():

    if not PDF_PATH.exists():
        raise HTTPException(
            status_code=404,
            detail="HR Policy Handbook PDF not found"
        )

    return FileResponse(
        path=PDF_PATH,
        media_type="application/pdf",
        headers={
            "Content-Disposition": "inline; filename=HR_Policy_Handbook.pdf"
        }
    )



class QuestionRequest(BaseModel):

    question: str



class AnswerResponse(BaseModel):

    question: str

    answer: str

    source_pages: list[int]


@app.post("/ask", response_model=AnswerResponse)
def ask_question(
    request: Request,
    user_input: QuestionRequest
):

    try:

        question = user_input.question.strip()

        if not question:

            raise HTTPException(
                status_code=400,
                detail="Please enter a question."
            )

       
        rag_system = request.app.state.rag_system

       
        result = rag_system.ask_question(question)

        return result

    except HTTPException:

        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Error generating answer: {str(e)}"
        )



@app.get("/health")
def health_check(request: Request):

    rag_initialized = hasattr(
        request.app.state,
        "rag_system"
    )

    return {
        "status": "healthy",
        "rag_initialized": rag_initialized
    }
