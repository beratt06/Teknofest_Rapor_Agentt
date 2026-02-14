# doc_manager.py - TEKNOFEST Profesyonel Formatlama Sistemi
from google.oauth2 import service_account
from googleapiclient.discovery import build
import re

SCOPES = ['https://www.googleapis.com/auth/documents']
SERVICE_ACCOUNT_FILE = 'service_account.json'

# TEKNOFEST Kurumsal Renk Paleti (RGB 0-1 aralığında)
COLORS = {
    # Ana renkler
    'teknofest_blue': {'red': 0.0, 'green': 0.32, 'blue': 0.65},      # Kurumsal mavi
    'dark_blue': {'red': 0.05, 'green': 0.15, 'blue': 0.35},          # Koyu mavi başlıklar
    'navy': {'red': 0.0, 'green': 0.2, 'blue': 0.4},                  # Lacivert alt başlıklar
    
    # Tablo renkleri
    'table_header': {'red': 0.15, 'green': 0.3, 'blue': 0.55},        # Tablo başlık
    'table_alt_row': {'red': 0.94, 'green': 0.96, 'blue': 0.98},      # Alternatif satır
    
    # Genel renkler
    'white': {'red': 1.0, 'green': 1.0, 'blue': 1.0},
    'black': {'red': 0.0, 'green': 0.0, 'blue': 0.0},
    'gray': {'red': 0.3, 'green': 0.3, 'blue': 0.3},
    'light_gray': {'red': 0.95, 'green': 0.95, 'blue': 0.95},
    
    # Kod bloğu renkleri
    'code_bg': {'red': 0.96, 'green': 0.97, 'blue': 0.98},            # Açık gri-mavi
    'code_text': {'red': 0.2, 'green': 0.2, 'blue': 0.3},             # Koyu gri
}

# Font ayarları
FONTS = {
    'heading': 'Arial',
    'body': 'Times New Roman',
    'code': 'Consolas'
}


def get_service():
    """Google Docs API servisini başlatır."""
    creds = service_account.Credentials.from_service_account_file(
        SERVICE_ACCOUNT_FILE, scopes=SCOPES)
    return build('docs', 'v1', credentials=creds)


def replace_text_in_doc(document_id, placeholder, new_text):
    """
    Placeholder'ı profesyonel formatlanmış içerikle değiştirir.
    Markdown tabloları gerçek Google Docs tablolarına dönüştürür.
    """
    service = get_service()
    
    # 1. Markdown tablolarını ayır ve işle
    text_parts, tables = extract_markdown_tables(new_text)
    
    # Tablosuz metni temizle
    clean_text = clean_markdown_artifacts(text_parts)
    
    # 2. Önce metin değişikliği yap
    requests = [{
        'replaceAllText': {
            'containsText': {
                'text': placeholder,
                'matchCase': True
            },
            'replaceText': clean_text,
        }
    }]
    
    try:
        service.documents().batchUpdate(
            documentId=document_id,
            body={'requests': requests}
        ).execute()
        
        # 3. Tabloları ekle
        if tables:
            insert_real_tables(service, document_id, tables)
        
        # 4. Formatlamayı uygula
        apply_professional_formatting(service, document_id)
        
        print(f"   Docs Güncellendi: {placeholder}")
        if tables:
            print(f"   {len(tables)} adet gerçek tablo oluşturuldu")
        return True
        
    except Exception as e:
        print(f"   Docs Hatası ({placeholder}): {e}")
        import traceback
        traceback.print_exc()
        return False


def extract_markdown_tables(text):
    """
    Metinden Markdown tablolarını ayırır.
    Returns: (temiz_metin, [tablo_verileri])
    """
    tables = []
    lines = text.split('\n')
    
    clean_lines = []
    table_buffer = []
    in_table = False
    table_title = ""
    
    for i, line in enumerate(lines):
        stripped = line.strip()
        
        # Tablo başlığı tespiti: "Tablo X.Y:" 
        if re.match(r'^Tablo\s+\d+\.\d+[:\s]', stripped):
            table_title = stripped
            clean_lines.append(line)  # Başlığı koru
            continue
        
        # Markdown tablo satırı tespiti
        if stripped.startswith('|') and stripped.endswith('|') and stripped.count('|') >= 3:
            in_table = True
            table_buffer.append(stripped)
            continue
        
        # Tablo bitti
        if in_table and (not stripped.startswith('|') or not stripped):
            if table_buffer:
                table_data = parse_markdown_table(table_buffer)
                if table_data:
                    tables.append({
                        'title': table_title,
                        'data': table_data,
                        'insert_marker': f'[TABLO_{len(tables)}]'
                    })
                    clean_lines.append(f'[TABLO_{len(tables)-1}]')  # Marker ekle
            table_buffer = []
            in_table = False
            table_title = ""
            if stripped:
                clean_lines.append(line)
            continue
        
        if not in_table:
            clean_lines.append(line)
    
    # Son tablo kontrolü
    if table_buffer:
        table_data = parse_markdown_table(table_buffer)
        if table_data:
            tables.append({
                'title': table_title,
                'data': table_data,
                'insert_marker': f'[TABLO_{len(tables)}]'
            })
            clean_lines.append(f'[TABLO_{len(tables)-1}]')
    
    return '\n'.join(clean_lines), tables


def parse_markdown_table(lines):
    """
    Markdown tablo satırlarını veri listesine çevirir.
    """
    table_data = []
    
    for line in lines:
        # Ayraç satırını atla (|---|---|)
        if re.match(r'^\|[\s\-:]+\|$', line.replace('|', '|').strip()):
            continue
        if '---' in line or '___' in line:
            continue
            
        # Hücreleri ayır
        cells = [cell.strip() for cell in line.split('|')]
        # Baş ve sondaki boş elemanları kaldır
        cells = [c for c in cells if c]
        
        if cells:
            table_data.append(cells)
    
    return table_data if len(table_data) >= 2 else None


def insert_real_tables(service, document_id, tables):
    """
    Gerçek Google Docs tabloları oluşturur.
    """
    for table_info in tables:
        try:
            marker = table_info['insert_marker']
            table_data = table_info['data']
            
            if not table_data:
                continue
            
            # Marker'ın yerini bul
            doc = service.documents().get(documentId=document_id).execute()
            content = doc.get('body', {}).get('content', [])
            
            marker_index = None
            marker_end = None
            
            for elem in content:
                if 'paragraph' in elem:
                    for text_elem in elem['paragraph'].get('elements', []):
                        text_run = text_elem.get('textRun', {})
                        if marker in text_run.get('content', ''):
                            marker_index = text_elem.get('startIndex')
                            marker_end = text_elem.get('endIndex')
                            break
                if marker_index:
                    break
            
            if not marker_index:
                continue
            
            rows = len(table_data)
            cols = max(len(row) for row in table_data)
            
            # 1. Marker'ı sil
            delete_request = [{
                'deleteContentRange': {
                    'range': {
                        'startIndex': marker_index,
                        'endIndex': marker_end
                    }
                }
            }]
            
            service.documents().batchUpdate(
                documentId=document_id,
                body={'requests': delete_request}
            ).execute()
            
            # 2. Tablo oluştur
            insert_request = [{
                'insertTable': {
                    'rows': rows,
                    'columns': cols,
                    'location': {'index': marker_index}
                }
            }]
            
            service.documents().batchUpdate(
                documentId=document_id,
                body={'requests': insert_request}
            ).execute()
            
            # 3. Tablo hücrelerine veri yaz
            doc = service.documents().get(documentId=document_id).execute()
            content = doc.get('body', {}).get('content', [])
            
            # Yeni eklenen tabloyu bul
            for elem in content:
                if 'table' in elem:
                    table_start = elem.get('startIndex', 0)
                    if table_start >= marker_index - 5:  # Yaklaşık konum
                        fill_table_cells(service, document_id, elem, table_data)
                        break
            
        except Exception as e:
            print(f"   Tablo ekleme hatası: {e}")
            continue


def fill_table_cells(service, document_id, table_elem, table_data):
    """
    Tablo hücrelerini verilerle doldurur.
    """
    try:
        table = table_elem.get('table', {})
        table_rows = table.get('tableRows', [])
        
        cell_requests = []
        
        for row_idx, row_data in enumerate(table_data):
            if row_idx >= len(table_rows):
                break
                
            cells = table_rows[row_idx].get('tableCells', [])
            
            for col_idx, cell_text in enumerate(row_data):
                if col_idx >= len(cells):
                    break
                    
                cell = cells[col_idx]
                cell_content = cell.get('content', [])
                
                if cell_content:
                    # İlk paragrafın başlangıç indexini bul
                    for para in cell_content:
                        if 'paragraph' in para:
                            para_elems = para['paragraph'].get('elements', [])
                            if para_elems:
                                cell_start = para_elems[0].get('startIndex')
                                if cell_start:
                                    cell_requests.append({
                                        'insertText': {
                                            'location': {'index': cell_start},
                                            'text': str(cell_text)
                                        }
                                    })
                                break
        
        # Hücreleri doldur (ters sırada - index kayması önlemek için)
        if cell_requests:
            cell_requests.reverse()
            for req in cell_requests:
                try:
                    service.documents().batchUpdate(
                        documentId=document_id,
                        body={'requests': [req]}
                    ).execute()
                except:
                    pass
                    
    except Exception as e:
        print(f"   Hücre doldurma hatası: {e}")


def apply_professional_formatting(service, document_id):
    """
    Dokümandaki metni profesyonel şekilde formatlar.
    """
    try:
        doc = service.documents().get(documentId=document_id).execute()
        content = doc.get('body', {}).get('content', [])
        
        format_requests = []
        
        for elem in content:
            if 'paragraph' not in elem:
                continue
                
            para = elem['paragraph']
            elements = para.get('elements', [])
            
            for text_elem in elements:
                text_run = text_elem.get('textRun', {})
                text_content = text_run.get('content', '')
                start_idx = text_elem.get('startIndex', 0)
                end_idx = text_elem.get('endIndex', 0)
                
                if not text_content.strip():
                    continue
                
                line = text_content.strip()
                
                # 1. ANA BAŞLIK: "1. BAŞLIK" formatı (tam büyük harf)
                if re.match(r'^\d+\.\s+[A-ZÇĞİÖŞÜ\s]+$', line):
                    format_requests.append({
                        'updateTextStyle': {
                            'range': {'startIndex': start_idx, 'endIndex': end_idx},
                            'textStyle': {
                                'bold': True,
                                'fontSize': {'magnitude': 14, 'unit': 'PT'},
                                'foregroundColor': {'color': {'rgbColor': COLORS['dark_blue']}}
                            },
                            'fields': 'bold,fontSize,foregroundColor'
                        }
                    })
                    format_requests.append({
                        'updateParagraphStyle': {
                            'range': {'startIndex': start_idx, 'endIndex': end_idx},
                            'paragraphStyle': {
                                'spaceAbove': {'magnitude': 12, 'unit': 'PT'},
                                'spaceBelow': {'magnitude': 6, 'unit': 'PT'}
                            },
                            'fields': 'spaceAbove,spaceBelow'
                        }
                    })
                
                # 2. ALT BAŞLIK: "1.1 Alt Başlık" veya "1.1.1 Alt Alt Başlık"
                elif re.match(r'^\d+\.\d+(\.\d+)?\s+[A-ZÇĞİÖŞÜa-zçğıöşü]', line):
                    format_requests.append({
                        'updateTextStyle': {
                            'range': {'startIndex': start_idx, 'endIndex': end_idx},
                            'textStyle': {
                                'bold': True,
                                'fontSize': {'magnitude': 12, 'unit': 'PT'},
                                'foregroundColor': {'color': {'rgbColor': COLORS['navy']}}
                            },
                            'fields': 'bold,fontSize,foregroundColor'
                        }
                    })
                    format_requests.append({
                        'updateParagraphStyle': {
                            'range': {'startIndex': start_idx, 'endIndex': end_idx},
                            'paragraphStyle': {
                                'spaceAbove': {'magnitude': 8, 'unit': 'PT'},
                                'spaceBelow': {'magnitude': 4, 'unit': 'PT'}
                            },
                            'fields': 'spaceAbove,spaceBelow'
                        }
                    })
                
                # 3. MADDE İŞARETLERİ: • veya - ile başlayan
                elif line.startswith('•') or (line.startswith('-') and not line.startswith('---')):
                    format_requests.append({
                        'updateParagraphStyle': {
                            'range': {'startIndex': start_idx, 'endIndex': end_idx},
                            'paragraphStyle': {
                                'indentFirstLine': {'magnitude': 18, 'unit': 'PT'},
                                'indentStart': {'magnitude': 36, 'unit': 'PT'}
                            },
                            'fields': 'indentFirstLine,indentStart'
                        }
                    })
                
                # 4. NUMARALI LİSTE: 1. 2. 3. ile başlayan (ama başlık olmayan)
                elif re.match(r'^\d+\.\s+[a-zçğıöşü]', line):
                    format_requests.append({
                        'updateParagraphStyle': {
                            'range': {'startIndex': start_idx, 'endIndex': end_idx},
                            'paragraphStyle': {
                                'indentFirstLine': {'magnitude': 18, 'unit': 'PT'},
                                'indentStart': {'magnitude': 36, 'unit': 'PT'}
                            },
                            'fields': 'indentFirstLine,indentStart'
                        }
                    })
                
                # 5. PSEUDO-KOD BLOKLARI - Profesyonel Görünüm
                if any(keyword in line for keyword in ['Başla', 'Bitir', 'Fonksiyon', 'Eğer', 'Değilse', 'Döngü', 'Dön', 'Girdi:', 'Çıktı:', 'Algoritma']):
                    format_requests.append({
                        'updateTextStyle': {
                            'range': {'startIndex': start_idx, 'endIndex': end_idx},
                            'textStyle': {
                                'weightedFontFamily': {'fontFamily': 'Consolas'},
                                'fontSize': {'magnitude': 10, 'unit': 'PT'},
                                'foregroundColor': {'color': {'rgbColor': COLORS['code_text']}},
                                'backgroundColor': {'color': {'rgbColor': COLORS['code_bg']}}
                            },
                            'fields': 'weightedFontFamily,fontSize,foregroundColor,backgroundColor'
                        }
                    })
                    format_requests.append({
                        'updateParagraphStyle': {
                            'range': {'startIndex': start_idx, 'endIndex': end_idx},
                            'paragraphStyle': {
                                'indentStart': {'magnitude': 36, 'unit': 'PT'},
                                'indentEnd': {'magnitude': 36, 'unit': 'PT'},
                                'lineSpacing': 115
                            },
                            'fields': 'indentStart,indentEnd,lineSpacing'
                        }
                    })
                
                # 6. TABLO BAŞLIĞI: "Tablo X.Y:" ile başlayan
                if re.match(r'^Tablo\s+\d+\.\d+[:\s]', line):
                    format_requests.append({
                        'updateTextStyle': {
                            'range': {'startIndex': start_idx, 'endIndex': end_idx},
                            'textStyle': {
                                'bold': True,
                                'italic': True,
                                'fontSize': {'magnitude': 10, 'unit': 'PT'}
                            },
                            'fields': 'bold,italic,fontSize'
                        }
                    })
                    format_requests.append({
                        'updateParagraphStyle': {
                            'range': {'startIndex': start_idx, 'endIndex': end_idx},
                            'paragraphStyle': {
                                'alignment': 'CENTER',
                                'spaceAbove': {'magnitude': 12, 'unit': 'PT'},
                                'spaceBelow': {'magnitude': 6, 'unit': 'PT'}
                            },
                            'fields': 'alignment,spaceAbove,spaceBelow'
                        }
                    })
                
                # 7. ŞEKİL BAŞLIĞI: "Şekil X.Y:" ile başlayan
                if re.match(r'^Şekil\s+\d+\.\d+[:\s]', line):
                    format_requests.append({
                        'updateTextStyle': {
                            'range': {'startIndex': start_idx, 'endIndex': end_idx},
                            'textStyle': {
                                'bold': True,
                                'italic': True,
                                'fontSize': {'magnitude': 10, 'unit': 'PT'}
                            },
                            'fields': 'bold,italic,fontSize'
                        }
                    })
                    format_requests.append({
                        'updateParagraphStyle': {
                            'range': {'startIndex': start_idx, 'endIndex': end_idx},
                            'paragraphStyle': {
                                'alignment': 'CENTER',
                                'spaceAbove': {'magnitude': 6, 'unit': 'PT'},
                                'spaceBelow': {'magnitude': 12, 'unit': 'PT'}
                            },
                            'fields': 'alignment,spaceAbove,spaceBelow'
                        }
                    })
                
                # 8. PERFORMANS METRİKLERİ: %, ms, saniye, skor içeren satırlar
                if re.search(r'\d+[.,]\d*%|\d+\s*ms|\d+[.,]\d*\s*saniye|F1[-\s]?[Ss]core|BLEU|ROUGE|Accuracy|Precision|Recall', line, re.IGNORECASE):
                    # Sadece sayısal değerleri kalın yap, tüm satırı değil
                    pass  # Bu daha kompleks, şimdilik atlıyoruz
        
        # Formatları parçalar halinde uygula
        if format_requests:
            batch_size = 50
            for i in range(0, len(format_requests), batch_size):
                batch = format_requests[i:i+batch_size]
                try:
                    service.documents().batchUpdate(
                        documentId=document_id,
                        body={'requests': batch}
                    ).execute()
                except Exception as e:
                    continue
        
        # Tabloları formatla
        format_tables(service, document_id)
        
    except Exception as e:
        print(f"   Formatlama hatası: {e}")


def format_tables(service, document_id):
    """
    Dokümandaki tabloları TEKNOFEST standartlarında formatlar.
    - Başlık satırı: Kurumsal mavi arka plan, beyaz kalın yazı
    - Veri satırları: Zebra stili (alternatif açık mavi/beyaz)
    - Tüm hücreler: Padding ve border
    """
    try:
        doc = service.documents().get(documentId=document_id).execute()
        content = doc.get('body', {}).get('content', [])
        
        table_requests = []
        
        for elem in content:
            if 'table' not in elem:
                continue
            
            table = elem['table']
            table_start = elem.get('startIndex', 0)
            table_rows = table.get('tableRows', [])
            
            if not table_rows:
                continue
            
            num_cols = len(table_rows[0].get('tableCells', []))
            
            # Başlık satırı (ilk satır) - Kurumsal mavi arka plan
            for col_idx in range(num_cols):
                table_requests.append({
                    'updateTableCellStyle': {
                        'tableRange': {
                            'tableCellLocation': {
                                'tableStartLocation': {'index': table_start},
                                'rowIndex': 0,
                                'columnIndex': col_idx
                            },
                            'rowSpan': 1,
                            'columnSpan': 1
                        },
                        'tableCellStyle': {
                            'backgroundColor': {'color': {'rgbColor': COLORS['table_header']}},
                            'paddingTop': {'magnitude': 6, 'unit': 'PT'},
                            'paddingBottom': {'magnitude': 6, 'unit': 'PT'},
                            'paddingLeft': {'magnitude': 8, 'unit': 'PT'},
                            'paddingRight': {'magnitude': 8, 'unit': 'PT'}
                        },
                        'fields': 'backgroundColor,paddingTop,paddingBottom,paddingLeft,paddingRight'
                    }
                })
                table_requests.append({
                    'updateTableCellStyle': {
                        'tableRange': {
                            'tableCellLocation': {
                                'tableStartLocation': {'index': table_start},
                                'rowIndex': 0,
                                'columnIndex': col_idx
                            },
                            'rowSpan': 1,
                            'columnSpan': 1
                        },
                        'tableCellStyle': {
                            'backgroundColor': {'color': {'rgbColor': COLORS['dark_blue']}},
                            'paddingTop': {'magnitude': 5, 'unit': 'PT'},
                            'paddingBottom': {'magnitude': 5, 'unit': 'PT'},
                            'paddingLeft': {'magnitude': 5, 'unit': 'PT'},
                            'paddingRight': {'magnitude': 5, 'unit': 'PT'}
                        },
                        'fields': 'backgroundColor,paddingTop,paddingBottom,paddingLeft,paddingRight'
                    }
                })
            
            # Başlık satırındaki metinleri beyaz ve kalın yap
            first_row = table_rows[0]
            for cell in first_row.get('tableCells', []):
                for para in cell.get('content', []):
                    if 'paragraph' in para:
                        for text_elem in para['paragraph'].get('elements', []):
                            if 'textRun' in text_elem and text_elem.get('startIndex'):
                                table_requests.append({
                                    'updateTextStyle': {
                                        'range': {
                                            'startIndex': text_elem.get('startIndex'),
                                            'endIndex': text_elem.get('endIndex')
                                        },
                                        'textStyle': {
                                            'bold': True,
                                            'foregroundColor': {'color': {'rgbColor': COLORS['white']}},
                                            'fontSize': {'magnitude': 10, 'unit': 'PT'}
                                        },
                                        'fields': 'bold,foregroundColor,fontSize'
                                    }
                                })
            
            # Veri satırları - Zebra stili (açık mavi/beyaz)
            for row_idx in range(1, len(table_rows)):
                bg_color = COLORS['table_alt_row'] if row_idx % 2 == 0 else COLORS['white']
                
                for col_idx in range(num_cols):
                    table_requests.append({
                        'updateTableCellStyle': {
                            'tableRange': {
                                'tableCellLocation': {
                                    'tableStartLocation': {'index': table_start},
                                    'rowIndex': row_idx,
                                    'columnIndex': col_idx
                                },
                                'rowSpan': 1,
                                'columnSpan': 1
                            },
                            'tableCellStyle': {
                                'backgroundColor': {'color': {'rgbColor': bg_color}},
                                'paddingTop': {'magnitude': 4, 'unit': 'PT'},
                                'paddingBottom': {'magnitude': 4, 'unit': 'PT'},
                                'paddingLeft': {'magnitude': 6, 'unit': 'PT'},
                                'paddingRight': {'magnitude': 6, 'unit': 'PT'}
                            },
                            'fields': 'backgroundColor,paddingTop,paddingBottom,paddingLeft,paddingRight'
                        }
                    })
        
        # Tablo formatlarını uygula
        if table_requests:
            batch_size = 30
            for i in range(0, len(table_requests), batch_size):
                batch = table_requests[i:i+batch_size]
                try:
                    service.documents().batchUpdate(
                        documentId=document_id,
                        body={'requests': batch}
                    ).execute()
                except:
                    pass
                    
    except Exception as e:
        print(f"   Tablo formatlama hatası: {e}")


def clean_markdown_artifacts(text):
    """
    Markdown işaretlerini temizler.
    """
    # ** işaretlerini kaldır
    text = re.sub(r'\*\*(.+?)\*\*', r'\1', text)
    
    # ``` kod bloklarını temizle
    text = re.sub(r'```\w*\n?', '', text)
    
    # | tablo işaretlerini düzgün tut
    # Markdown tabloları Google Docs'ta düz metin olarak kalacak
    # Gerçek tablo için ayrı bir fonksiyon gerekir
    
    return text
