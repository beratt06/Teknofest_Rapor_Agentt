# rag_engine.py
import os
from langchain_community.document_loaders import PyPDFLoader, DirectoryLoader, TextLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from config import PDF_PATH, DATA_PATH, DB_PATH

# Embedding modeli: Metinleri sayıya çeviren ücretsiz model.
embedding_function = HuggingFaceEmbeddings(model_name="intfloat/e5-base-v2")

def veritabani_olustur():
    """
    Tüm PDF ve TXT dosyalarını okur, vektörleştirir ve kaydeder.
    """
    print("--- Veri Yükleme Başladı ---")
    documents = []

    # 1. PDF'leri Oku (Eski Raporlar)
    if os.path.exists(PDF_PATH):
        pdf_loader = DirectoryLoader(PDF_PATH, glob="*.pdf", loader_cls=PyPDFLoader)
        documents.extend(pdf_loader.load())

    # 2. TXT'leri Oku (Senin Notların)
    if os.path.exists(DATA_PATH):
        txt_loader = DirectoryLoader(DATA_PATH, glob="*.txt", loader_cls=TextLoader)
        documents.extend(txt_loader.load())

    if not documents:
        print("Hata: Yüklenecek dosya bulunamadı.")
        return

    # 3. Metni Böl (Chunking)
    # Büyük metinleri böleriz ki LLM'in kafası karışmasın ve arama daha hassas olsun.
    text_splitter = RecursiveCharacterTextSplitter(chunk_size=1200, chunk_overlap=400)
    splits = text_splitter.split_documents(documents)

    # 4. Kaydet
    # Mevcut DB varsa üstüne yazar veya yeniler.
    Chroma.from_documents(
        documents=splits, 
        embedding=embedding_function, 
        persist_directory=DB_PATH
    )
    print(f"--- Başarılı: {len(splits)} parça bilgi hafızaya alındı ---")

def bilgi_getir(soru, k=4):
    """
    Sorulan soruya en benzer metin parçalarını getirir.
    """
    db = Chroma(persist_directory=DB_PATH, embedding_function=embedding_function)
    docs = db.similarity_search(soru, k=k)
    
    # Gelen parçaları birleştirip tek bir metin yapıyoruz
    return "\n\n".join([doc.page_content for doc in docs])