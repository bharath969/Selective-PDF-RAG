# 📚 PDF AnswerBot

PDF AnswerBot lets you upload and query multiple PDF documents.\
Ask questions and get **AI-powered answers** from either **all your
PDFs** or only the ones you select.

---

## 🚀 Features

- Query across **multiple PDFs** or select individual documents.\
- Get **detailed, well-formatted answers** from the content.\
- Sources are displayed with **document name, page number, and preview
  text**.\
- Gradio app:Modern and **minimal UI with Gradio**.

---

## 🖼️ Screenshots

### ✅ Asking from All PDFs

![All PDFs](./All_pdfs.jpg)

### 📑 Asking from a Single PDF

![Single PDF](./Individual_pdf.jpg)
![Single PDF](./Individual_pdf_02.jpg)

---

## ⚡ Installation

```bash
git clone https://github.com/yourusername/pdf-answerbot.git
pip install -r requirements.txt
```

---

## ▶️ Usage

Run the app with:

```bash
python app.py
```

The app will launch at: **http://localhost:7860**

If you want to share it publicly:

```bash
python app.py --share=True
```

---

## 🛠️ Tech Stack

- [LangChain](https://www.langchain.com/)\
- [OpenAI API](https://platform.openai.com/)\
- [ChromaDB](https://www.trychroma.com/)\
- [Gradio](https://www.gradio.app/)

---

## 📌 Example Workflow

1.  Place your PDF files inside the **`./Data_Sources`** folder.\
2.  Select **All** or specific PDFs in the UI.\
3.  Ask your question in the text box.\
4.  Get a detailed answer + sources with metadata and preview text.

---

## ✨ Future Improvements

- Build a **FastAPI app** for deployment.\
- Support for **other document types** (Word, Excel).\
- Option to **summarize documents** automatically.\
- Export answers to **PDF/Word**.

---
