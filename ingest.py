from bs4 import SoupStrainer
from langchain_community.document_loaders import WebBaseLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

# Usaremos como tema algumas páginas de documentação do próprio LangChain
URLS_ALVO = [
    "https://docs.langchain.com/oss/python/langchain/overview",
    "https://docs.langchain.com/oss/python/langchain/knowledge-base",
    "https://docs.langchain.com/oss/python/deepagents/retrieval",
    "https://docs.langchain.com/oss/python/integrations/document_loaders",
    "https://docs.langchain.com/oss/python/integrations/splitters",
    "https://docs.langchain.com/oss/python/integrations/splitters/recursive_text_splitter",
]

CHROMA_DB_DIR = "./chroma_db"

def extrair_e_processar(urls):
    print("Iniciando extração de dados (Web Scraping)...")
    # Extrai apenas o corpo do artigo (sem menus) e falha se alguma página retornar erro HTTP
    loader = WebBaseLoader(
        urls,
        bs_kwargs={"parse_only": SoupStrainer(id="content")},
        raise_for_status=True,
    )
    docs = loader.load()
    vazias = [d.metadata.get("source") for d in docs if not d.page_content.strip()]
    if vazias:
        raise RuntimeError(f"Páginas sem conteúdo extraído: {vazias}")
    print(f"{len(docs)} páginas carregadas.\n")
    
    print("Iniciando pré-processamento e chunking...")
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=100,
        separators=["\n\n", "\n", " ", ""]
    )
    chunks = text_splitter.split_documents(docs)
    print(f"Total de chunks gerados: {len(chunks)}")
    return chunks

def indexar_documentos(chunks):
    print("\nCarregando modelo de embeddings (isso pode demorar na primeira vez para download)...")
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    print("\nCriando índice no ChromaDB e armazenando vetores...")
    # Limpa a coleção anterior para que novas execuções não acumulem duplicatas
    Chroma(persist_directory=CHROMA_DB_DIR, embedding_function=embeddings).delete_collection()

    # Cria o vector db a partir dos chunks. 'persist_directory' salva no disco local.
    vectordb = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=CHROMA_DB_DIR
    )
    print("Indexação concluída com sucesso! Banco vetorial salvo em", CHROMA_DB_DIR)

if __name__ == "__main__":
    docs_limpos = extrair_e_processar(URLS_ALVO)
    indexar_documentos(docs_limpos)
