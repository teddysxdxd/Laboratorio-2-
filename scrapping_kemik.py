import requests
from bs4 import BeautifulSoup
import json
import re

API_KEY = "9103e26b60184f4382ee3b40fb5a9f5f"
URL_KEMIK = "https://www.kemik.gt/ofertas"

def extraer_productos_kemik():
    print("🔍 Obteniendo HTML de Kemik...")
    
    params = {
        "url": URL_KEMIK,
        "country": "gt",
        "wait": 10000
    }
    
    headers = {"x-api-key": API_KEY}
    
    try:
        response = requests.get("https://api.scrapingant.com/v2/general", headers=headers, params=params)
        
        if response.status_code == 200:
            html = response.text
            
            # Guardar HTML completo para referencia
            with open("kemik_completo.html", "w", encoding="utf-8") as f:
                f.write(html)
            
            # Parsear con BeautifulSoup
            soup = BeautifulSoup(html, 'html.parser')
            
            # ESTRATEGIA: Buscar todos los elementos <a> que contienen información de producto
            productos = []
            
            # Buscar tarjetas de producto (suelen ser <a> con imagen, precio y nombre)
            todos_enlaces = soup.find_all('a', href=True)
            
            for enlace in todos_enlaces:
                # Verificar si este enlace parece ser un producto
                texto_enlace = enlace.get_text(strip=True)
                
                # Buscar patrón de precio Q seguido de números
                if 'Q' in texto_enlace and any(char.isdigit() for char in texto_enlace):
                    producto = {}
                    
                    # 1. Extraer nombre (primer texto antes del precio)
                    partes = texto_enlace.split('Q')
                    if len(partes) > 0:
                        nombre = partes[0].strip()
                        if nombre and len(nombre) > 10:  # Nombres de productos suelen ser largos
                            producto['nombre'] = nombre[:100]  # Limitar a 100 caracteres
                    
                    # 2. Extraer precio
                    precio_match = re.search(r'Q\s*(\d+[\.,]?\d*)', texto_enlace)
                    if precio_match:
                        producto['precio'] = f"Q{precio_match.group(1)}"
                    
                    # 3. URL del producto
                    if enlace.get('href'):
                        url = enlace['href']
                        if not url.startswith('http'):
                            url = "https://www.kemik.gt" + url
                        producto['url'] = url
                    
                    if producto.get('nombre') and producto.get('precio'):
                        productos.append(producto)
            
            # ESTRATEGIA 2: Buscar imágenes de productos y sus precios cercanos
            if not productos:
                print("   Estrategia 1 no encontró productos. Usando estrategia 2...")
                imagenes = soup.find_all('img', src=re.compile(r'cdn\.kemik\.gt/\d{4}'))
                
                for img in imagenes[:30]:  # Limitar a 30 productos
                    # Buscar el contenedor más cercano que tenga precio
                    contenedor = img.find_parent('a')
                    if contenedor:
                        texto_contenedor = contenedor.get_text(' ', strip=True)
                        
                        if 'Q' in texto_contenedor:
                            producto = {}
                            
                            # Nombre: texto antes del precio
                            partes = texto_contenedor.split('Q')
                            if partes:
                                producto['nombre'] = partes[0].strip()[:100]
                            
                            # Precio
                            precio_match = re.search(r'Q\s*(\d+[\.,]?\d*)', texto_contenedor)
                            if precio_match:
                                producto['precio'] = f"Q{precio_match.group(1)}"
                            
                            # URL
                            if contenedor.get('href'):
                                url = contenedor['href']
                                if not url.startswith('http'):
                                    url = "https://www.kemik.gt" + url
                                producto['url'] = url
                            
                            # Imagen
                            if img.get('src'):
                                producto['imagen'] = img['src']
                            
                            if producto.get('nombre') and producto.get('precio'):
                                productos.append(producto)
            
            # ESTRATEGIA 3: Último recurso - extraer cualquier texto con Q
            if not productos:
                print("   Estrategia 2 no funcionó. Extrayendo todos los precios Q...")
                textos_q = re.findall(r'Q\s*\d+[\.,]?\d*', html)
                print(f"   Se encontraron {len(textos_q)} precios Q en el HTML")
                print("   Guardando muestra para inspección...")
                
                with open("muestra_precios.txt", "w", encoding="utf-8") as f:
                    f.write("\n".join(textos_q[:50]))
                
                print("   Revisa 'muestra_precios.txt' para ver los precios encontrados")
                return
            
            # Mostrar resultados
            if productos:
                print(f"\n✅ {len(productos)} productos extraídos:\n")
                for i, prod in enumerate(productos[:10], 1):
                    print(f"{i}. {prod.get('nombre', 'N/A')}")
                    print(f"   💰 {prod.get('precio', 'N/A')}")
                    print(f"   🔗 {prod.get('url', 'Sin URL')[:80]}")
                    print()
                
                # Guardar en JSON
                with open("productos_kemik_final.json", "w", encoding="utf-8") as f:
                    json.dump(productos, f, indent=2, ensure_ascii=False)
                print(f"📁 {len(productos)} productos guardados en 'productos_kemik_final.json'")
            else:
                print("⚠️ No se pudieron extraer productos con ninguna estrategia.")
                print("   Revisa 'kemik_completo.html' para análisis manual")
        
        else:
            print(f"❌ Error {response.status_code}")
            
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == "__main__":
    extraer_productos_kemik()