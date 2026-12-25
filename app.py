import streamlit as st
import os

# Precisamos garantir que a página inicia no topo
st.set_page_config(page_title="Busca Semântica", page_icon="🕵️‍♂️")

from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_community.vectorstores import Chroma

CHROMA_DB_DIR = "./chroma_db"

# Usar decorator cache_resource para o modelo ser carregado apenas 1x na memória
@st.cache_resource
def load_db():
    if not os.path.exists(CHROMA_DB_DIR):
        return None
    # A HuggingFaceEmbeddings local não requer chaves de API
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    return Chroma(persist_directory=CHROMA_DB_DIR, embedding_function=embeddings)

st.title("🕵️‍♂️ Motor de Busca Semântica IA")
st.markdown("Faça perguntas em formato natural para buscar na nossa Base de Conhecimento especializada em LangChain.")

with st.spinner("Conectando ao banco vetorial e carregando modelo de embeddings..."):
    vectordb = load_db()

if vectordb is None:
    st.error("⚠️ Banco Vetorial não encontrado! Por favor, antes de rodar a interface, execute o script de ingestão (`python ingest.py`) no terminal para preencher a base.")
    st.stop()

query = st.text_input("Sua pergunta:", placeholder="Ex: O que é o modelo LLM e como extrair documentos?")

if st.button("Buscar"):
    if not query.strip():
        st.warning("Por favor, digite alguma coisa.")
    else:
        with st.spinner("Calculando similaridade semântica..."):
            resultados = vectordb.similarity_search_with_score(query, k=3)
        
        st.subheader(f"Top {len(resultados)} Resultados Encontrados")
        
        for i, (doc, score) in enumerate(resultados, 1):
            with st.expander(f"Resultado {i} | Similiaridade (Distância): {score:.4f}", expanded=True):
                st.write(doc.page_content)
                html_url = f"<br><small><b>Origem:</b> <a href='{doc.metadata.get('source')}'>{doc.metadata.get('source')}</a></small>"
                st.markdown(html_url, unsafe_allow_html=True)
