from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_community.vectorstores import Chroma
from langchain.prompts import ChatPromptTemplate
from dotenv import load_dotenv

load_dotenv()

# ChromaDB লোড করো
embeddings   = OpenAIEmbeddings(model="text-embedding-3-small")
vectorstore  = Chroma(
    persist_directory="./chroma_db",
    embedding_function=embeddings
)
llm = ChatOpenAI(model="gpt-4o", temperature=0.3)


PROMPT_TEMPLATE = """
তুমি একটি professional customer support AI assistant।
শুধুমাত্র নিচে দেওয়া Context থেকে উত্তর দেবে।
Context এ উত্তর না থাকলে বলবে: "আমাদের একজন agent শীঘ্রই আপনার সাথে যোগাযোগ করবে।"
উত্তর বাংলায় এবং ভদ্রভাবে দেবে।

--- Context ---
{context}
---------------

Customer এর Email:
Subject: {subject}
Body: {body}

এখন customer কে একটি সহায়ক reply লেখো:
"""


def generate_reply(email: dict) -> dict:
    """Email নিয়ে RAG দিয়ে reply তৈরি করো"""

    query = f"{email['subject']} {email['body']}"

    # ChromaDB থেকে relevant chunks খোঁজো
    results = vectorstore.similarity_search_with_relevance_scores(query, k=5)

    # score ০.৬ এর উপরে শুধু রাখো
    filtered = [(doc, score) for doc, score in results if score >= 0.6]

    if not filtered:
        confidence = 0.0
        context    = "কোনো relevant তথ্য পাওয়া যায়নি।"
    else:
        confidence = sum(s for _, s in filtered) / len(filtered)
        context    = "\n\n".join(doc.page_content for doc, _ in filtered)

    # Prompt বানাও
    prompt   = ChatPromptTemplate.from_template(PROMPT_TEMPLATE)
    chain    = prompt | llm
    response = chain.invoke({
        "context": context,
        "subject": email["subject"],
        "body":    email["body"]
    })

    return {
        "reply":      response.content,
        "confidence": round(confidence, 2),
        "auto_send":  confidence >= 0.80
    }