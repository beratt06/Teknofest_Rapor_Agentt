# main.py
from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from rag_motoru import veritabani_olustur
from agent_logic import raporu_yaz

app = FastAPI(title="Teknofest Otonom Rapor", version="1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Her yerden gelen isteğe izin ver (Localhost için)
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class RaporIstegi(BaseModel):
    doc_id: str
    proje_adi: str = "Yeni Proje"

@app.get("/")
def home():
    return {"durum": "Aktif", "mesaj": "/docs adresine giderek sistemi test et."}

@app.post("/egit")
def sistemi_egit():
    """
    Yeni PDF veya notlar eklendiğinde bunu çalıştır.
    """
    try:
        veritabani_olustur()
        return {"mesaj": "Sistem eski raporları ve notları yeniden öğrendi."}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/yaz")
async def raporu_baslat(istek: RaporIstegi, background_tasks: BackgroundTasks):
    """
    Rapor yazma sürecini tetikler.
    """
    if not istek.doc_id:
        raise HTTPException(status_code=400, detail="Doc ID gerekli.")
    
    background_tasks.add_task(raporu_yaz, istek.doc_id)
    
    return {
        "mesaj": "Rapor yazarı işe başladı. Google Docs'u izleyebilirsin.",
        "doc_id": istek.doc_id
    }
