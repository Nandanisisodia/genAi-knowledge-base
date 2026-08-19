from groq import Groq
import os
from dotenv import load_dotenv

load_dotenv()  # .env file se GROQ_API_KEY load karega

client = Groq(api_key=os.getenv("GROQ_API_KEY"))


def generate_answer(query: str, context_chunks: list) -> str:
    """Retrieved chunks ko context bana ke Groq LLM se answer generate karta hai"""
    
    context = "\n\n".join(context_chunks)
    
    prompt = f"""You are a helpful assistant. Answer the question using ONLY the context provided below.
If the answer is not in the context, say "I don't have enough information to answer this."

Context:
{context}

Question: {query}

Answer:"""

    response = client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0.3
    )
    
    return response.choices[0].message.content