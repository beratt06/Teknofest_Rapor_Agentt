SABLON_HARITASI = {
    "{{YONETICI_OZETI}}": """
        Bölüm 1. Yönetici Özeti: 
        Projenin ele aldığı dil işleme problemi nedir? (Örn: Türkçe metin özetleme, Soru-Cevap). 
        Çözüm için hangi model veya mimari (Transformer, RAG, Fine-tuning) kullanıldı? 
        Projenin nihai başarısı ve özgün değeri nedir?
    """,
    
    "{{PROJE_YONETIMI}}": """
        Bölüm 2. Proje Yönetimi: 
        Takım organizasyon şeması. 
        İş paketleri (Veri toplama, Veri temizleme, Model eğitimi, Arayüz geliştirme). 
        Zaman çizelgesi ve risk yönetimi (Örn: Veri setinin yetersiz kalması riski).
    """,
    
    "{{GEREKSINIMLER}}": """
        Bölüm 3. Proje Gereksinimleri:
        Donanımsal: Model eğitimi ve çıkarım (Inference) için gereken GPU (CUDA çekirdekleri), VRAM ve RAM ihtiyacı.
        Yazılımsal: Kullanılan kütüphaneler (PyTorch, TensorFlow, Transformers, LangChain), Veri tabanları (Vector DB: Chroma/Pinecone).
        Veri Gereksinimleri: Kullanılan veri setinin kaynağı, büyüklüğü ve lisans durumu.
    """,
    
    "{{TASARIM_MIMARI}}": """
        Bölüm 4. Tasarım Çözümü ve Sistem Mimarisi:
        Sistemin uçtan uca akışı (Pipeline).
        Veri Ön İşleme -> Embedding (Vektörleştirme) -> Retrieval (Erişim) -> Generation (Üretim) aşamaları.
        Microservis mimarisi (API ve Model servisi ilişkisi).
        Akış diyagramlarıyla mimarinin anlatımı.
    """,
    
    "{{ALGORITMALAR}}": """
        Bölüm 4.7. Kullanılan Algoritmalar ve Yöntemler:
        Transformer mimarisi ve Dikkat (Attention) mekanizmasının matematiksel temeli.
        RAG (Retrieval-Augmented Generation) kullanıldıysa Kosinüs Benzerliği (Cosine Similarity) formülleri.
        Fine-tuning teknikleri (LoRA, QLoRA) veya Prompt Engineering stratejileri.
        Kullanılan Tokenizer yapısı ve kelime vektör temsilleri.
    """,
    
    "{{ARAYUZLER}}": """
        Bölüm 4.4. Kullanıcı Arayüzü ve Deneyimi:
        Kullanıcının sisteme metin girdiği ve çıktı aldığı ekran tasarımları.
        Chatbot arayüzü, Dashboard veya analiz panelleri.
        Kullanım senaryoları (Use-cases).
    """,
    
    "{{PSEUDO_KOD}}": """
        Bölüm 5.3. Temel Algoritmaların Sözde Kodu (Pseudo Code):
        Metin ön işleme (Preprocessing) adımları.
        Vektör veritabanında arama yapma (Retrieve) mantığı.
        LLM'e prompt gönderme ve cevap üretme döngüsü.
        Adım adım algoritmik akışın gösterimi.
    """,
    
    "{{SONUCLAR}}": """
        Bölüm 5.6. Test Sonuçları ve Performans Değerlendirmesi:
        Modelin başarı metrikleri (Doğruluk, F1-Score, BLEU, ROUGE skorları).
        Sistemin cevap verme süresi (Latency).
        Halüsinasyon oranı veya doğruluk testleri.
        Projenin kısıtları ve gelecekte yapılacak geliştirmeler.
    """
}

PDF_PATH = "./eski_raporlar"
DATA_PATH = "./Proje_verileri"  
MODEL_NAME = "gpt-oss:120b-cloud"  
DB_PATH = "./chroma_db"         