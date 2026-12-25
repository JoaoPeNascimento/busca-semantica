import sys
import os
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

CHROMA_DB_DIR = "./chroma_db"

def buscar(query, k=3):
    if not os.path.exists(CHROMA_DB_DIR):
        print("Erro: O banco vetorial não foi encontrado. Rode o `ingest.py` primeiro.")
        return

    # Usar o mesmo modelo de embedding utilizado na indexação
    print("Carregando modelo de embeddings...")
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    # Carregar o banco vetorial existente
    print("Conectando ao banco de vetores ChromaDB...")
    vectordb = Chroma(persist_directory=CHROMA_DB_DIR, embedding_function=embeddings)
    
    print(f"\nRealizando busca para a query: '{query}'")
    # Realizar busca por similaridade. Retorna os documentos e suas pontuações (score)
    # No ChromaDB usando Langchain, um score menor geralmente significa maior similaridade (distância menor).
    resultados = vectordb.similarity_search_with_score(query, k=k)
    
    print(f"\n{'='*50}")
    print(f"Top {k} Resultados:")
    print(f"{'='*50}")
    
    for i, (doc, score) in enumerate(resultados, 1):
        print(f"--- Resultado {i} | Distância/Score: {score:.4f} ---")
        print(f"Trecho: {doc.page_content.strip()}")
        print(f"Origem (URL): {doc.metadata.get('source', 'Desconhecida')}")
        print("-" * 50)
        
if __name__ == "__main__":
    if len(sys.argv) > 1:
        query = " ".join(sys.argv[1:])
    else:
        query = "Como carregar páginas da web usando LangChain?"
        print("Nenhuma pergunta informada. Usando pergunta padrão.")
        
    buscar(query)
