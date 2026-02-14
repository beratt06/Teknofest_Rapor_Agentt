import os
from langchain_ollama import ChatOllama
from langchain_core.prompts import PromptTemplate
from rag_motoru import bilgi_getir
from doc_manager import replace_text_in_doc
from config import MODEL_NAME, SABLON_HARITASI, DATA_PATH

llm = ChatOllama(model=MODEL_NAME, temperature=0.15)


def proje_verilerini_oku():
    """Proje_verileri klasöründeki tüm txt dosyalarını okur."""
    content = ""
    if os.path.exists(DATA_PATH):
        for filename in sorted(os.listdir(DATA_PATH)):
            if filename.endswith(".txt"):
                try:
                    with open(os.path.join(DATA_PATH, filename), 'r', encoding='utf-8') as f:
                        content += f"\n{'='*60}\n{filename}\n{'='*60}\n" + f.read()
                except Exception as e:
                    print(f"Dosya okuma hatası ({filename}): {e}")
    return content


PROJE_CONTEXT = proje_verilerini_oku()


prompt_template = PromptTemplate(
    input_variables=["style_context", "user_context", "topic"],
    template="""
Sen, TEKNOFEST yarışmalarında 1.cilik ödülü almış projelerin raporlarını yazan, 
uluslararası yayın deneyimine sahip kıdemli bir Yapay Zeka araştırmacısısın.

Görevin: Aşağıdaki proje verilerini kullanarak, TEKNOFEST jürisini etkileyecek düzeyde 
akademik, profesyonel ve teknik açıdan kusursuz bir rapor bölümü yazmak.


REFERANS METİNLER (Eski Kazanan Raporlardan Alıntılar):
{style_context}


PROJE TEKNİK VERİLERİ:
{user_context}

YAZILACAK BÖLÜM: {topic}

AKADEMİK YAZIM STANDARTLARI:

1. DİL VE ÜSLUP KURALLARI:
   - Akademik Türkçe: "...gerçekleştirilmiştir", "...önerilmektedir"
   - Edilgen çatı ZORUNLU: "Sistem tasarlanmıştır" (BEN/BİZ kullanma)
   - Teknik terminoloji: Doğru ve tutarlı terim kullanımı
   - Kısa, yoğun, bilgi dolu cümleler
   - Her paragraf tek bir ana fikre odaklanmalı
   - Günlük konuşma dili, argo, kısaltma YASAK

2. YAPI VE HİYERARŞİ:
   - Ana Başlık: "1. BÖLÜM ADI" (Tamamı büyük harf, kalın)
   - Alt Başlık: "1.1 Alt Bölüm Adı" (İlk harfler büyük, kalın)
   - Alt-Alt Başlık: "1.1.1 Detay Başlığı" (Normal kalınlık)
   - Paragraflar arasında boş satır bırak
   - Her bölüm giriş cümlesiyle başlamalı

3. TABLO FORMATI:
   Tablolar şu formatta olmalı ve her tabloya referans verilmeli:
   
   Tablo X.Y: Tablo Başlığı
   | Sütun 1      | Sütun 2      | Sütun 3      |
   |--------------|--------------|--------------|
   | Veri 1       | Veri 2       | Veri 3       |
   | Veri 4       | Veri 5       | Veri 6       |
   
   Metin içinde: "Tablo 2.1'de görüldüğü üzere..."

4. SAYISAL VERİ VE METRİKLER:
   - Performans: "%92.5 doğruluk", "F1-Score: 0.89", "BLEU: 45.2"
   - Süre: "Ortalama yanıt süresi 1.2 saniye olarak ölçülmüştür"
   - Boyut: "Model boyutu 350MB, VRAM gereksinimi 4GB"
   - Veri: "Toplam 50.000 örnek, %80 eğitim, %20 test"
   - Karşılaştırma: "Baseline modele göre %15 iyileşme sağlanmıştır"

5. PSEUDO-KOD (SÖZDE KOD) FORMATI:
   Algoritma X.Y: Algoritma Adı
   Girdi: parametre1, parametre2
   Çıktı: sonuç
   
   1: Başla
   2:   metin <- Önİşleme(girdi)
   3:   vektör <- Embedding(metin)
   4:   Eğer benzerlik > eşik ise
   5:     sonuç <- Model.Üret(vektör)
   6:   Değilse
   7:     sonuç <- VarsayılanCevap()
   8:   Eğer_Sonu
   9:   Dön sonuç
   10: Bitir

6. ŞEKİL VE DİYAGRAM REFERANSLARI:
   - "Şekil 3.1'de sistem mimarisi gösterilmektedir"
   - "Akış diyagramı Şekil 4.2'de sunulmuştur"
   - Her şekil/tablo metin içinde referans verilmeli

7. TEKNİK TERMİNOLOJİ (NLP/LLM Projesi):
   Modeller: BERT, GPT, LLaMA, T5, RoBERTa, Transformer
   Teknikler: Fine-tuning, LoRA, QLoRA, Prompt Engineering
   Vektörler: Embedding, Word2Vec, Sentence-BERT, Cosine Similarity
   RAG: Retrieval-Augmented Generation, Vector Database
   Veritabanı: ChromaDB, Pinecone, FAISS, Milvus
   Metrikler: Accuracy, Precision, Recall, F1-Score, BLEU, ROUGE
   Framework: PyTorch, TensorFlow, Hugging Face, LangChain
   API: FastAPI, REST, gRPC, WebSocket
   Ön işleme: Tokenizasyon, Lemmatization, Stemming, NER

8. PARAGRAF YAPISI:
   Her paragraf şu yapıda olmalı:
   [Giriş Cümlesi] - Konuyu tanıt
   [Açıklama 1-2 cümle] - Teknik detayları ver
   [Kanıt/Veri] - Sayısal değer veya referans ekle
   [Sonuç Cümlesi] - Önemini vurgula
   
   Örnek:
   "Metin sınıflandırma modülü, BERT-base-Turkish modeli üzerine fine-tuning 
   uygulanarak geliştirilmiştir. Eğitim sürecinde 50.000 etiketli örnek 
   kullanılmış ve AdamW optimizer ile 3 epoch eğitim gerçekleştirilmiştir. 
   Elde edilen F1-Score değeri 0.91 olup, baseline modele kıyasla %12 
   iyileşme sağlanmıştır."

YASAKLAR VE UYARILAR:

ASLA YAPMA:
- "İşte rapor:", "Aşağıda...", "Sonuç olarak şunu yazabilirim" gibi girişler
- "Ben", "Biz", "Bizim takımımız" gibi 1. şahıs ifadeler
- Günlük konuşma dili veya informal ifadeler
- Gereksiz tekrar ve dolgu cümleler
- Belirsiz ifadeler ("yaklaşık", "civarında" yerine kesin sayı ver)
- Rapor dışı yorum veya tavsiye

MUTLAKA YAP:
- Somut sayısal veriler (metrikler, süreler, boyutlar)
- Tablo ve şekil referansları
- Teknik terminoloji kullanımı
- Akademik üslup (edilgen çatı)
- Net ve özlü anlatım
- Mantıksal akış ve bağlantılar

ŞİMDİ PROFESYONEL RAPOR BÖLÜMÜNÜ YAZ:

"""
)


async def raporu_yaz(doc_id: str):
    """TEKNOFEST Final Raporunu profesyonel şekilde oluşturur."""
    
    print(f"""

  TEKNOFEST FİNAL RAPORU OLUŞTURUCU v2.0
  Document ID: {doc_id}

""")
    
    if not PROJE_CONTEXT:
        print("HATA: 'Proje_verileri' klasörü boş!")
        return
    
    total_sections = len(SABLON_HARITASI)
    current_section = 0
    
    for placeholder, query in SABLON_HARITASI.items():
        current_section += 1
        
        print(f"""
--------------------------------------------------------------------------------
  [{current_section}/{total_sections}] {placeholder}
--------------------------------------------------------------------------------""")
        
        print(f"   Referans metinler alınıyor...")
        style_example = bilgi_getir(query, k=8)
        
        if not style_example:
            style_example = "Referans metin bulunamadı."
        
        # 2. LLM'e gönder
        chain = prompt_template | llm
        
        try:
            print(f"   İçerik üretiliyor (bu 30-90 saniye sürebilir)...")
            
            response = chain.invoke({
                "style_context": style_example,
                "user_context": PROJE_CONTEXT,
                "topic": query
            })
            
            generated_content = response.content.strip()
            
            # İçerik kalite kontrolü
            word_count = len(generated_content.split())
            
            print(f"   İstatistikler:")
            print(f"      Karakter: {len(generated_content)}")
            print(f"      Kelime: {word_count}")
            
            if word_count < 50:
                print(f"   UYARI: İçerik çok kısa!")
            elif word_count > 300:
                print(f"   Zengin içerik üretildi")
            
            print(f"   Google Docs'a yazılıyor ve formatlanıyor...")
            success = replace_text_in_doc(doc_id, placeholder, generated_content)
            
            if success:
                print(f"   TAMAMLANDI!")
            else:
                print(f"   YAZMA HATASI!")
            
        except Exception as e:
            print(f"   HATA: {e}")
            import traceback
            traceback.print_exc()

    print(f"""
  RAPOR TAMAMLANDI!
  Link: https://docs.google.com/document/d/{doc_id}/edit
""")
