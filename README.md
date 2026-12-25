# 🕵️ Motor de Busca Semântica

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.55-FF4B4B?logo=streamlit&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)

Busca em linguagem natural sobre a documentação do [LangChain](https://docs.langchain.com). Em vez de procurar palavras exatas, o sistema compara o **significado** da pergunta com o dos textos indexados e devolve os trechos mais próximos, com o link da página de origem.

O modelo de embeddings roda localmente, sem chave de API. A internet é necessária apenas para coletar as páginas e baixar o modelo na primeira execução.

> O projeto **recupera** trechos da documentação; ele não gera respostas com um LLM.

🎓 Projeto de faculdade, desenvolvido para a disciplina de Tópicos Avançados em Inteligência Artificial.

## Sumário

- [Como funciona](#como-funciona)
- [Tecnologias](#tecnologias)
- [Como executar](#como-executar)
- [Como testar](#como-testar)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Personalização](#personalização)
- [Limitações](#limitações)

## Como funciona

```mermaid
flowchart LR
    subgraph Ingestão
        A[Páginas web] --> B[Extração do texto]
        B --> C[Divisão em trechos]
        C --> D[Embeddings]
    end
    D --> E[(ChromaDB)]
    subgraph Busca
        F[Pergunta] --> G[Embedding da pergunta]
        H[3 trechos mais próximos]
    end
    G --> E
    E --> H
```

1. **Coleta:** o `WebBaseLoader` baixa as páginas definidas em `ingest.py` e extrai só o corpo do artigo, sem os menus do site.
2. **Divisão:** o `RecursiveCharacterTextSplitter` cria trechos de até 1000 caracteres, com sobreposição de até 100 para preservar o contexto entre um trecho e outro.
3. **Embeddings:** o modelo `all-MiniLM-L6-v2` transforma cada trecho em um vetor de 384 dimensões.
4. **Armazenamento:** os vetores ficam no ChromaDB, na pasta `chroma_db/`. Cada ingestão substitui a anterior, sem acumular cópias.
5. **Busca:** a pergunta passa pelo mesmo modelo, e o ChromaDB devolve os 3 trechos de menor distância.

A pontuação exibida é uma **distância** (L2 ao quadrado, padrão do ChromaDB): quanto **menor**, mais parecido é o trecho.

## Tecnologias

| Tecnologia | Uso no projeto |
|---|---|
| [Python](https://www.python.org/) | Linguagem |
| [LangChain](https://docs.langchain.com) | Coleta, divisão dos textos e integração com o banco |
| [Beautiful Soup](https://www.crummy.com/software/BeautifulSoup/) | Extração do conteúdo HTML |
| [Sentence Transformers](https://www.sbert.net/) | Geração local dos embeddings |
| [ChromaDB](https://www.trychroma.com/) | Banco vetorial persistente |
| [Streamlit](https://streamlit.io/) | Interface web |
| [Docker](https://www.docker.com/) | Execução em contêiner |

## Como executar

### Com Docker

Requer Docker com o Compose.

```bash
docker compose up --build
```

Acesse **http://localhost:8501**. Na primeira execução, o contêiner baixa o modelo e faz a ingestão antes de abrir a interface. O banco e o modelo ficam em volumes e são reaproveitados depois.

Para usar outra porta, defina `PORT` em um arquivo `.env` (por exemplo, `PORT=8080`).

Para refazer a ingestão com o contêiner em execução:

```bash
docker compose exec app python ingest.py
docker compose restart app
```

### Sem Docker

Recomendado: Python 3.12, a mesma versão da imagem Docker.

```bash
# 1. Crie e ative o ambiente virtual
python -m venv venv
.\venv\Scripts\activate       # Windows
source venv/bin/activate      # Linux/macOS

# 2. Instale as dependências
pip install -r requirements.txt

# 3. Colete as páginas e crie o banco vetorial
python ingest.py

# 4. Abra a interface
streamlit run app.py
```

## Como testar

O projeto ainda não tem testes automatizados. Para verificar o funcionamento, faça uma busca pela interface ou pelo terminal:

```bash
python search.py "How do I split text into chunks?"
```

Com Docker:

```bash
docker compose exec app python search.py "How do I split text into chunks?"
```

O esperado são 3 trechos, cada um com sua distância e a URL de origem. Outras perguntas para experimentar:

- `What is a vector store?`
- `How do I load documents from a web page?`
- `How do I create an agent?`

## Estrutura do projeto

```text
.
├── app.py               # Interface web (Streamlit)
├── ingest.py            # Coleta, divisão e indexação das páginas
├── search.py            # Busca pelo terminal
├── requirements.txt     # Dependências Python
├── Dockerfile           # Imagem da aplicação
├── docker-compose.yml   # Serviço e volumes
└── chroma_db/           # Banco vetorial (gerado, fora do Git)
```

## Personalização

| O que mudar | Onde |
|---|---|
| Páginas indexadas | `URLS_ALVO` em `ingest.py` |
| Tamanho e sobreposição dos trechos | `chunk_size` e `chunk_overlap` em `ingest.py` |
| Quantidade de resultados | `k` em `app.py` e `search.py` |
| Modelo de embeddings | `model_name` em `ingest.py`, `app.py` e `search.py` |

Depois de mudar as páginas, os trechos ou o modelo, execute `python ingest.py` novamente. O modelo deve ser o mesmo nos três arquivos. Com Docker, reconstrua a imagem com `docker compose up --build -d` antes de refazer a ingestão.

A extração procura o elemento `id="content"`, usado pelo site do LangChain. Para indexar outros sites, ajuste o `SoupStrainer` em `ingest.py`.

## Limitações

- **Idioma:** a documentação indexada está em inglês e o modelo é voltado para esse idioma. Perguntas em português funcionam, mas com menor precisão.
- **Escopo:** a busca cobre apenas as páginas listadas em `ingest.py`.
- **Sem nota de corte:** sempre são exibidos 3 resultados, mesmo quando a pergunta foge do tema.
