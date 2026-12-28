import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_groq import ChatGroq

load_dotenv()

def get_llm():
    provider = os.getenv("LLM_PROVIDER", "groq").lower()

    if provider == "groq":
        return ChatGroq(
            model="openai/gpt-oss-120b",
            api_key=os.getenv("GROQ_API_KEY"),
            temperature=0
        )

    return ChatGoogleGenerativeAI(
        model="gemini-3.5-flash",
        temperature=0
    )

if __name__ == "__main__":
    llm = get_llm()
    response = llm.invoke("In one sentence, what is an Abstract Syntax Tree (AST)?")
    print(f"[{os.getenv('LLM_PROVIDER')}] -> {response.content}")