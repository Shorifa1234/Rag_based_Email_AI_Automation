from langchain_community.document_loaders import DirectoryLoader, TextFileLoader
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import Chroma
from dotenv import load_dotenv
import os

load_dotenv()

print("📚 Knowledge base লোড হচ্ছে...")

# knowledge_base folder থেকে সব .txt file লোড করো
loader = DirectoryLoader(
    "knowledge_base/",
    glob="**/*.txt",
    loader_cls=TextFileLoader
)
documents = loader.load()
print(f"✅ {len(documents)} টা document লোড হয়েছে")

# ছোট ছোট chunk এ ভাগ করো
splitter = RecursiveCharacterTextSplitter(
    chunk_size=300,
    chunk_overlap=50
)
chunks = splitter.split_documents(documents)
print(f"✅ {len(chunks)} টা chunk তৈরি হয়েছে")

# embed করে ChromaDB তে save করো
print("🔄 Embedding হচ্ছে...")
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
vectorstore = Chroma.from_documents(
    documents=chunks,
    embedding=embeddings,
    persist_directory="./chroma_db"
)
print("✅ Knowledge base তৈরি সম্পন্ন! chroma_db folder এ save হয়েছে।")