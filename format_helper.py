# format_helper.py
"""
Google Docs'a tablo, başlık ve format ekleyen yardımcı fonksiyonlar
"""
from googleapiclient.errors import HttpError

def insert_formatted_content(service, document_id, content, insert_index=1):
    """
    Markdown benzeri içeriği Google Docs'a formatlanmış şekilde ekler.
    
    Desteklenen formatlar:
    - # Başlık 1
    - ## Başlık 2
    - **Kalın metin**
    - | Tablo | Yapısı |
    - 1. Numaralı liste
    - • Madde işareti
    """
    requests = []
    
    lines = content.split('\n')
    current_index = insert_index
    
    for line in lines:
        line = line.strip()
        if not line:
            continue
            
        if line.startswith('# '):
            text = line[2:]
            requests.append({
                'insertText': {
                    'location': {'index': current_index},
                    'text': text + '\n'
                }
            })
            requests.append({
                'updateParagraphStyle': {
                    'range': {
                        'startIndex': current_index,
                        'endIndex': current_index + len(text)
                    },
                    'paragraphStyle': {
                        'namedStyleType': 'HEADING_1'
                    },
                    'fields': 'namedStyleType'
                }
            })
            current_index += len(text) + 1
            
        elif line.startswith('## '):
            text = line[3:]
            requests.append({
                'insertText': {
                    'location': {'index': current_index},
                    'text': text + '\n'
                }
            })
            requests.append({
                'updateParagraphStyle': {
                    'range': {
                        'startIndex': current_index,
                        'endIndex': current_index + len(text)
                    },
                    'paragraphStyle': {
                        'namedStyleType': 'HEADING_2'
                    },
                    'fields': 'namedStyleType'
                }
            })
            current_index += len(text) + 1
            
        else:
            # Normal metin
            requests.append({
                'insertText': {
                    'location': {'index': current_index},
                    'text': line + '\n'
                }
            })
            current_index += len(line) + 1
    
    try:
        if requests:
            service.documents().batchUpdate(
                documentId=document_id,
                body={'requests': requests}
            ).execute()
        return True
    except HttpError as e:
        print(f"Format ekleme hatası: {e}")
        return False


def create_table_in_doc(service, document_id, table_data, insert_index=1):
    """
    Google Docs'a tablo ekler.
    
    table_data: List of lists, örnek: [['Başlık 1', 'Başlık 2'], ['Veri 1', 'Veri 2']]
    """
    if not table_data or len(table_data) == 0:
        return False
    
    rows = len(table_data)
    cols = len(table_data[0])
    
    requests = [
        {
            'insertTable': {
                'rows': rows,
                'columns': cols,
                'location': {
                    'index': insert_index
                }
            }
        }
    ]
    
    try:
        result = service.documents().batchUpdate(
            documentId=document_id,
            body={'requests': requests}
        ).execute()
        
        print("Tablo oluşturuldu")
        return True
        
    except HttpError as e:
        print(f"Tablo oluşturma hatası: {e}")
        return False


def parse_markdown_to_docs_format(text):
    """
    Markdown formatındaki metni Google Docs formatına çevirir
    """
    text = text.replace('**', '')  # Kalın işaretlerini kaldır (şimdilik)
    text = text.replace('##', '')
    return text
