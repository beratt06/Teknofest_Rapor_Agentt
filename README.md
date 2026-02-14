pip install -r requirements.txt

# Teknofest Rapor Agent

## Proje Özeti
Bu proje, doküman yönetimi ve Retrieval-Augmented Generation (RAG) motoru ile rapor oluşturma süreçlerini kolaylaştırmak için geliştirilmiştir. Python tabanlıdır ve hem metin hem de eski rapor dosyalarını yönetir, arama ve formatlama işlemlerini otomatikleştirir.

## Kurulum
1. Python 3.8 veya üzeri bir sürüm kurulu olmalıdır.
2. Gerekli bağımlılıkları yüklemek için terminalde aşağıdaki komutu çalıştırın:

	pip install -r requirements.txt

## Dosya ve Klasörler
- `agent_logic.py`: Proje ana mantığı ve ajan fonksiyonları
- `config.py`: Konfigürasyon ayarları
- `doc_manager.py`: Doküman yönetimi fonksiyonları
- `format_helper.py`: Formatlama yardımcıları
- `main.py`: Uygulama başlangıç dosyası
- `rag_motoru.py`: RAG motoru ve arama işlemleri
- `requirements.txt`: Gerekli Python paketleri listesi
- `eski_raporlar/`: Önceki yıllara ait rapor ve sunum dosyaları
- `Proje_verileri/`: Proje ile ilgili metin dosyaları (amaç, ekip, gereksinimler, mimari, test sonuçları)

## Kullanım
Uygulamayı başlatmak için terminalde aşağıdaki komutu çalıştırın:

	python main.py

## Katkı Sağlama
Katkıda bulunmak için fork yapabilir veya pull request gönderebilirsiniz.

## Lisans
Bu proje MIT lisansı ile lisanslanmıştır.


## API Anahtarı ve Docs Kullanımı

### 1. API Key Alma
- Uygulamanın bazı fonksiyonları için harici servislerden (örneğin Google Docs API) anahtar (API key) gereklidir.
- API anahtarınızı almak için ilgili servisin web sitesine gidin ve hesabınızla giriş yapın.
- Gerekli izinleri verip yeni bir API anahtarı oluşturun.
- Oluşturduğunuz anahtarı `config.py` dosyasındaki ilgili alana ekleyin:

	API_KEY = "buraya kendi anahtarınızı yazın"

### 2. Docs'a Yazı Yazma ve Rapor Oluşturma
- Uygulama, dokümanları otomatik olarak Google Docs veya benzeri platformlara yazabilir.
- Rapor oluşturmak için, ilgili metin dosyalarını (Proje_verileri klasöründeki) güncelleyin veya yeni içerik ekleyin.
- main.py dosyasını çalıştırdığınızda, sistem bu dosyaları okuyup docs'a aktarır.
- Eğer docs üzerinde yeni bir doküman oluşturmak istiyorsanız, uygulama size gerekli yönlendirmeleri verecektir.

### 3. Ayarları Kontrol Etme
- `config.py` dosyasındaki tüm ayarları ve anahtarları eksiksiz doldurduğunuzdan emin olun.
- Gerekli dosya ve klasörlerin (Proje_verileri, eski_raporlar) mevcut olduğundan ve içeriklerinin güncel olduğundan emin olun.

### 4. Katkı ve Geliştirme
- Yeni bir doküman eklemek veya mevcut dokümanları güncellemek için docs platformunda gerekli izinlere sahip olmalısınız.
- Kodda değişiklik yapmak için fork ve pull request süreçlerini kullanabilirsiniz.

## İletişim
Herhangi bir sorun, öneri veya API anahtarı ile ilgili yardım için proje sahibi ile iletişime geçebilirsiniz.
