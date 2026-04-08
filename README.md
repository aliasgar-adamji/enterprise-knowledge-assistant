# 🚀 Enterprise Knowledge Base Q & A Assistant (RAG with Amazon Bedrock)

An AI-powered **Enterprise Knowledge Assistant** that enables users to query internal documents such as product catalogs, manuals, and company data using natural language.

Built using **Amazon Bedrock + Knowledge Bases + Streamlit**, this project demonstrates a complete **Retrieval-Augmented Generation (RAG)** pipeline deployed on AWS.

---

## 📌 Project Overview

This application allows organizations to:

* 🔍 Query internal documents using natural language
* 📄 Retrieve context-aware answers from PDFs (S3 data source)
* 🤖 Generate intelligent responses using foundation models
* 🔗 Provide source-backed answers (grounded responses)

---

## 🏗️ Architecture

1. Documents uploaded to **Amazon S3**
2. Indexed using **Amazon Bedrock Knowledge Base**
3. Stored in **OpenSearch Serverless (Vector DB)**
4. Queried via **Bedrock RetrieveAndGenerate API**
5. Displayed through **Streamlit UI**

---

## ⚙️ Tech Stack

* **Frontend**: Streamlit
* **Backend**: Python
* **Cloud**: AWS

  * Amazon Bedrock
  * Knowledge Bases
  * OpenSearch Serverless
  * Amazon S3
* **Model**: Amazon Nova / Claude (configurable)

---

## 📁 Project Structure

```
enterprise_knowledge_amazon_bedrock/
│
├── app.py                  # Main Streamlit app
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables (NOT committed)
├── .env.example           # Sample environment config
├── .gitignore             # Ignored files
├── Zoom Power_compressed.pdf  # Sample knowledge base document
└── README                 
```

---

## 🔐 Environment Setup

Create a `.env` file using:

```bash
cp .env.example .env
```

Fill in:

```
AWS_REGION=us-east-1
KNOWLEDGE_BASE_ID=your-kb-id
MODEL_ARN=your-model-arn
AWS_ACCESS_KEY_ID=your-access-key
AWS_SECRET_ACCESS_KEY=your-secret-key
```

---

## ▶️ Run Locally

```bash
# Create virtual environment
python3 -m venv venv

# Activate
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run app
streamlit run app.py
```

---

## ☁️ Deployment (AWS EC2)

```bash
streamlit run app.py --server.port 8501 --server.address 0.0.0.0
```

Access via:

```
http://<your-ec2-public-ip>:8501
```
## Currently running on :
http://44.211.97.62:8501/
---

## 🧠 Key Features

* ✅ Retrieval-Augmented Generation (RAG)
* ✅ Context-aware responses from enterprise data
* ✅ Secure AWS integration
* ✅ Scalable architecture (S3 + OpenSearch)
* ✅ Real-time query interface

---

## ⚠️ Security Notes

* `.env` is excluded from version control
* Never expose AWS credentials publicly
* Use IAM roles for production deployment

---

## 📊 Use Cases

* Enterprise document search
* Product catalog assistant
* Internal knowledge chatbot
* Customer support automation

---

## 🚀 Future Enhancements

* 🌐 Custom domain + HTTPS
* 📊 Logging & monitoring (CloudWatch)
* 🧠 Multi-document querying
* 🗂️ Support for multiple data sources

---

## 👨‍💻 Author

**Aliasgar Alihusain Adamji**
Data Science | AI | ML | Cloud (AWS)

---

## ⭐ If you like this project

Give it a ⭐ on GitHub and feel free to fork & contribute!

---
