import os
from dotenv import load_dotenv
load_dotenv()

from langchain_core.runnables import RunnablePassthrough, RunnableLambda
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_chroma import Chroma
from operator import itemgetter
import glob
import gradio as gr

# 🔑 Set API key
os.environ["OPENAI_API_KEY"] = os.getenv("OPENAI_API_KEY")

# 📂 Extract PDF files
pdf_files = glob.glob("./Data_Sources/*.pdf")

# 🔎 Embedding Model
openai_embed_model = OpenAIEmbeddings(model="text-embedding-3-small")

# 🔗 Load Chroma vector DB
chroma_db = Chroma(
    embedding_function=openai_embed_model,
    collection_name="Pdf_docs",
    persist_directory="./vector_db"
)

# 📖 Create retriever with optional filtering
def retriever_with_filter(pdf_names=None):
    if pdf_names:
        if isinstance(pdf_names, str):
            pdf_names = [pdf_names]
        return chroma_db.as_retriever(
            search_type="similarity",
            search_kwargs={"k": 3, "filter": {"name": {"$in": pdf_names}}}
        )
    else:
        return chroma_db.as_retriever(search_type="similarity", search_kwargs={"k": 3})

# 📝 Prompt template
prompt_template = """
You are an assistant who is expert in question-answer tasks.
Answer the following question from the context provided only.
If you don't find the answer in the context, don't make up things! Just say: "I don't know the answer".
Keep the answer detailed and well formatted based on the information from the context.
Highlight the keywords if there are any.

context:
{context}

question:
{question}

answer:
"""
prompt = ChatPromptTemplate.from_template(prompt_template)

# 🤖 LLM
chatgpt = ChatOpenAI(model_name="gpt-4o-mini", temperature=0)

# 🧩 Build RAG chain
def answer_question_with_sources(pdf_names=None):
    retriever = retriever_with_filter(pdf_names)

    def format_docs(docs):
        return " ".join([doc.page_content for doc in docs])

    chain = (
        {"context": (itemgetter("context") | RunnableLambda(format_docs)),
         "question": itemgetter("question")}
        | prompt
        | chatgpt
        | StrOutputParser()
    )

    rag_chain_source = (
        {
            "context": itemgetter("question") | retriever,
            "question": itemgetter("question")
        }
        | RunnablePassthrough.assign(response=chain)
    )

    return rag_chain_source

# 📊 Format output for Gradio
def qa_app(question, selected_pdfs):
    pdf_names = None if not selected_pdfs or "All" in selected_pdfs else selected_pdfs
    rag_chain = answer_question_with_sources(pdf_names)
    result = rag_chain.invoke({"question": question})

    sources_md = ""
    for i, source in enumerate(result["context"], 1):
        metadata = source.metadata
        filtered_metadata = {
            "name": metadata.get("name", ""),
            "page": metadata.get("page", ""),
            "total_pages": metadata.get("total_pages", ""),
            "author": metadata.get("author", ""),
        }
        sources_md += f"""
<div class="source-card">
  <h4>Source {i}</h4>
  <p><strong>Document:</strong> {filtered_metadata['name']}</p>
  <p><strong>Page:</strong> {filtered_metadata['page']} of {filtered_metadata['total_pages']}</p>
  <div class="content-preview">{source.page_content[:400]}{'...' if len(source.page_content) > 400 else ''}</div>
</div>
"""

    final_output = f"""
<div class="question-section">
  <h3>Question</h3>
  <p>{result['question']}</p>
</div>

<div class="answer-section">
  <h3>Answer</h3>
  <div class="answer-content">{result['response']}</div>
</div>

<div class="sources-section">
  <h3>Sources</h3>
  <div class="sources-grid">{sources_md}</div>
</div>
"""
    return final_output

# ⚡ Handle PDF selection logic
def handle_pdf_selection(selected):
    if "All" in selected and len(selected) > 1:
        # If "All" is selected along with other options, remove "All"
        return [s for s in selected if s != "All"]
    elif not any(item == "All" for item in selected) and len(selected) > 0:
        # If specific PDFs are selected, ensure "All" is not included
        return selected
    elif not selected:
        # If nothing is selected, default to "All"
        return ["All"]
    return selected

# 🎨 Build Gradio UI with minimalistic design
pdf_names = ["All"] + [os.path.basename(pdf) for pdf in pdf_files]

css = """
:root {
  --primary: #6366f1;
  --primary-light: #818cf8;
  --secondary: #f8fafc;
  --text: #1e293b;
  --text-light: #64748b;
  --border: #e2e8f0;
  --card-bg: #ffffff;
  --accent: #10b981;
}

body {
  background-color: #f9fafb;
  font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
  color: var(--text);
}

.gr-block {
  border-radius: 12px;
  border: 1px solid var(--border);
  box-shadow: 0 1px 3px rgba(0,0,0,0.05);
}

.dark .gr-block {
  background: var(--card-bg);
}

h2 {
  font-weight: 700;
  letter-spacing: -0.025em;
}

.answer-section h3, .question-section h3, .sources-section h3 {
  color: var(--primary);
  font-weight: 600;
  margin-bottom: 0.5em;
  font-size: 1.2em;
}

.question-section {
  padding: 1.5em;
  background: var(--card-bg);
  border-radius: 12px;
  margin-bottom: 1.5em;
  border-left: 4px solid var(--primary);
}

.answer-section {
  padding: 1.5em;
  background: var(--card-bg);
  border-radius: 12px;
  margin-bottom: 1.5em;
  border-left: 4px solid var(--accent);
}

.answer-content {
  line-height: 1.6;
}

.sources-section {
  padding: 1.5em;
  background: var(--card-bg);
  border-radius: 12px;
  margin-bottom: 1.5em;
}

.sources-grid {
  display: flex;
  flex-direction: column;
  gap: 1em;
}

.source-card {
  padding: 1em;
  background: var(--secondary);
  border-radius: 8px;
  border: 1px solid var(--border);
  transition: all 0.2s ease;
}

.source-card:hover {
  box-shadow: 0 4px 6px rgba(0,0,0,0.05);
  transform: translateY(-2px);
}

.source-card h4 {
  margin: 0 0 0.5em 0;
  color: var(--primary);
  font-weight: 600;
}

.source-card p {
  margin: 0.25em 0;
  font-size: 0.9em;
  color: var(--text-light);
}

.content-preview {
  margin-top: 0.5em;
  padding: 0.75em;
  background: white;
  border-radius: 6px;
  font-size: 0.85em;
  color: var(--text);
  border: 1px solid var(--border);
}

.gr-button {
  background: var(--primary) !important;
  color: white !important;
  border-radius: 8px !important;
  border: none !important;
  padding: 0.75em 1.5em !important;
  font-weight: 500 !important;
  transition: all 0.2s ease !important;
}

.gr-button:hover {
  background: var(--primary-light) !important;
  transform: translateY(-1px);
  box-shadow: 0 4px 12px rgba(99, 102, 241, 0.2) !important;
}

.gr-textbox textarea {
  border-radius: 8px !important;
  padding: 1em !important;
  border: 1px solid var(--border) !important;
}

.gr-checkbox-group {
  padding: 1em !important;
}

.gr-checkbox-group label {
  padding: 0.5em !important;
  border-radius: 6px !important;
  margin: 0.25em !important;
  border: 1px solid var(--border) !important;
}

.gr-checkbox-group label:hover {
  background: var(--secondary) !important;
}

.gr-checkbox-group label span {
  font-size: 0.9em !important;
}

.container {
  max-width: 1000px;
  margin: 0 auto;
  padding: 2em 1em;
}

.header {
  text-align: center;
  margin-bottom: 2em;
}

.header h1 {
  font-weight: 900;
  font-size: 3em;
  background: linear-gradient(135deg, var(--primary), var(--accent));
  -webkit-background-clip: text;
  -webkit-text-fill-color: transparent;
  margin-bottom: 0.25em;
}

.header p {
  color: var(--text-light);
  font-size: 1.2em;
  max-width: 650px;
  margin: 0 auto;
}
"""

with gr.Blocks(css=css, theme=gr.themes.Default()) as demo:
    gr.HTML("""
    <div class="header">
        <h1>PDF AnswerBot</h1>
        <p>PDF AnswerBot lets you upload and query multiple PDF documents. Ask questions and get AI-powered answers from either all your PDFs or only the ones you select.</p>
    </div>
    """)
    
    with gr.Row():
        with gr.Column(scale=3):
            question_box = gr.Textbox(
                label="",
                placeholder="What would you like to know from your documents?",
                lines=2,
                elem_classes=["query-input"]
            )
            
            with gr.Row():
                ask_btn = gr.Button("Ask Question", variant="primary")
                clear_btn = gr.Button("Clear")
            
            gr.HTML("<h3 style='margin-bottom: 1em;'>Select Documents</h3>")
            pdf_selector = gr.CheckboxGroup(
                choices=pdf_names,
                value=["All"],
                label="",
                elem_classes=["pdf-selector"]
            )
            
        with gr.Column(scale=7):
            answer_box = gr.HTML(elem_classes=["output-panel"])
    
    # Event handlers
    ask_btn.click(
        fn=qa_app,
        inputs=[question_box, pdf_selector],
        outputs=answer_box
    )
    
    clear_btn.click(
        fn=lambda: ("", ""),
        inputs=[],
        outputs=[question_box, answer_box]
    )
    
    pdf_selector.change(
        fn=handle_pdf_selection,
        inputs=pdf_selector,
        outputs=pdf_selector
    )

if __name__ == "__main__":
    demo.launch(share=True, server_name="0.0.0.0")
