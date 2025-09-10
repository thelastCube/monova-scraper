import requests
import aiohttp
import asyncio
import json
import os
import random
from typing import List, Dict
from models import Product, VariantStock, StoreStock

try:
    from fake_useragent import UserAgent
    ua = UserAgent()
    USE_FAKE_UA = True
except ImportError:
    USE_FAKE_UA = False

CATEGORY_MAPPING = {
    "men": "9672",
    "women": "9673", 
    "kids": "9674",
    "baby": "9675"
}

CLOTHING_TYPE_MAPPING = {
    'women': {
        'outerwear': '11518',
        'tops': '11519',
        'shirts-and-blouses': '95866',
        'sweaters': '95865',
        'bottoms': '11521',
        'dresses': '11520',
        'loungewear': '11523',
        'innerwear': '11522',
        'accessories': '11525',
        'sport-utility-wear': '11526',
        'linen': '114868',
        'airism': '114869',
        'heattech': '108629',
        'maternity-wear': '42316',
        'special-collaboration': '106276'
    },
    'men': {
        'outerwear': '11676',
        'tops': '11677',
        'shirts-and-polo-shirts': '95868',
        'sweaters-and-knitwear': '95867',
        'bottoms': '11678',
        'loungewear': '11680',
        'innerwear': '11679',
        'accessories': '11681',
        'sport-utility-wear': '11682',
        'linen': '114887',
        'airism': '114890',
        'heattech': '105097',
        'special-collaboration': '106277'
    },
    'kids': {
        'outerwear': '11785',
        'tops': '11786',
        'bottoms': '11788',
        'dresses-and-jumpsuits': '11787',
        'sport-utility-wear': '16002',
        'innerwear': '11789',
        'loungewear': '11790',
        'accessories': '11791',
        'heattech': '105106',
        'airism': '121683',
        'special-collaboration': '106278'
    },
    'baby': {
        'newborn': '41180',
        'toddler': '11855',
        'lifewear-collection': '90116'
    }
}

BASE_URL = "https://www.uniqlo.com/in/api/commerce/v3/en"
CACHE_DIR = "cache"

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101 Firefox/120.0",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10.15; rv:120.0) Gecko/20100101 Firefox/120.0"
]

def get_headers():
    user_agent = ua.random if USE_FAKE_UA else random.choice(USER_AGENTS)
    return {
        'User-Agent': user_agent,
        'Accept': 'application/json, text/plain, */*',
        'Accept-Language': 'en-US,en;q=0.9',
        'Referer': 'https://www.uniqlo.com/in/en/',
        'Origin': 'https://www.uniqlo.com'
    }

def ensure_cache_dir():
    if not os.path.exists(CACHE_DIR):
        os.makedirs(CACHE_DIR)

def get_cache_file_path(category: str, clothing_type: str = None) -> str:
    if clothing_type:
        return os.path.join(CACHE_DIR, f"{category}_{clothing_type}_products.json")
    return os.path.join(CACHE_DIR, f"{category}_products.json")

def load_from_cache(category: str, clothing_type: str = None) -> List[Product]:
    cache_file = get_cache_file_path(category, clothing_type)
    if os.path.exists(cache_file):
        try:
            with open(cache_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return [Product(**item) for item in data]
        except Exception:
            pass
    return []

def save_to_cache(category: str, products: List[Product], clothing_type: str = None):
    ensure_cache_dir()
    cache_file = get_cache_file_path(category, clothing_type)
    try:
        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump([product.dict(by_alias=True) for product in products], f, indent=2)
    except Exception as e:
        print(f"Cache save error: {e}")

def get_stock_cache_file_path(l1id: str, location: str) -> str:
    safe_location = location.replace(' ', '_').replace('/', '_')
    return os.path.join(CACHE_DIR, f"stock_{l1id}_{safe_location}.json")

def load_stock_from_cache(l1id: str, location: str) -> List[VariantStock]:
    cache_file = get_stock_cache_file_path(l1id, location)
    if os.path.exists(cache_file):
        try:
            import time
            cache_age = time.time() - os.path.getmtime(cache_file)
            if cache_age < 1800:  # 30 minutes
                with open(cache_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    return [VariantStock(**item) for item in data]
        except Exception:
            pass
    return []

def save_stock_to_cache(l1id: str, location: str, stock_data: List[VariantStock]):
    ensure_cache_dir()
    cache_file = get_stock_cache_file_path(l1id, location)
    try:
        with open(cache_file, 'w', encoding='utf-8') as f:
            json.dump([stock.dict(by_alias=True) for stock in stock_data], f, indent=2)
    except Exception as e:
        print(f"Stock cache save error: {e}")

async def fetch_product_catalog(category: str, clothing_type: str = None) -> List[Product]:
    cached_products = load_from_cache(category, clothing_type)
    if cached_products:
        return cached_products
    
    category_id = CATEGORY_MAPPING.get(category.lower())
    if not category_id:
        raise ValueError(f"Invalid category: {category}")
    
    path_param = category_id
    if clothing_type:
        clothing_type_id = CLOTHING_TYPE_MAPPING.get(category.lower(), {}).get(clothing_type)
        if clothing_type_id:
            path_param = f"{category_id},{clothing_type_id}"
        else:
            raise ValueError(f"Invalid clothing type '{clothing_type}' for category '{category}'")
    
    url = f"{BASE_URL}/products?path={path_param}&offset=0&limit=1000&isV2Review=true&imageRatio=3x4"
    session = requests.Session()
    
    try:
        headers = get_headers()
        
        # Establish session
        try:
            session.get("https://www.uniqlo.com/in/en/", headers=headers, timeout=10)
        except:
            pass
        
        import time
        time.sleep(random.uniform(0.5, 1.5))
        
        response = session.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        data = response.json()
        
        products = []
        items = data.get('result', {}).get('items', [])
        
        for item in items:
            try:
                main_image_url = ""
                if 'images' in item and 'main' in item['images'] and item['images']['main']:
                    main_image_url = item['images']['main'][0]['url']
                
                product = Product(
                    l1Id=item['l1Id'],
                    name=item['name'],
                    colors=item.get('colors', []),
                    sizes=item.get('sizes', []),
                    plds=item.get('plds', []),
                    mainImageUrl=main_image_url
                )
                products.append(product)
            except Exception:
                continue
        
        # Cache product images (if image_cache module exists)
        try:
            from image_cache import cache_product_images
            product_dicts = [product.dict() for product in products]
            await cache_product_images(product_dicts)
        except ImportError:
            pass  # Image caching is optional
        
        save_to_cache(category, products, clothing_type)
        return products
        
    except Exception as e:
        print(f"Error fetching catalog: {e}")
        return []
    finally:
        session.close()

def find_product_by_l1id(l1id: str, category: str = None) -> Product:
    if category:
        products = load_from_cache(category)
        for product in products:
            if product.l1Id == l1id:
                return product
    
    for cat in CATEGORY_MAPPING.keys():
        products = load_from_cache(cat)
        for product in products:
            if product.l1Id == l1id:
                return product
    
    raise ValueError(f"Product with l1Id {l1id} not found in cache")

async def fetch_single_variant_stock(session: aiohttp.ClientSession, l2id: str, location: str, color: str, size: str) -> VariantStock:
    url = f"{BASE_URL}/l2s/{l2id}/stores?keyword={location}&offset=0&limit=100"
    await asyncio.sleep(random.uniform(0.05, 0.2))  # Reduced delay for better performance
    
    max_retries = 3
    for attempt in range(max_retries):
        try:
            headers = get_headers()
            async with session.get(url, headers=headers) as response:
                if response.status == 200:
                    data = await response.json()
                    stores = data.get('result', {}).get('items', [])
                    
                    stock_info = []
                    for store in stores:
                        store_stock = StoreStock(
                            storeName=store.get('name', 'Unknown Store'),
                            status=store.get('status', 'Unknown')
                        )
                        stock_info.append(store_stock)
                    
                    return VariantStock(color=color, size=size, stockInfo=stock_info)
                elif response.status == 429:
                    await asyncio.sleep(random.uniform(1, 3))
                    continue
                else:
                    if attempt < max_retries - 1:
                        await asyncio.sleep(random.uniform(0.3, 0.8))  # Reduced retry delay
                        continue
                    return VariantStock(color=color, size=size, stockInfo=[])
                    
        except (asyncio.TimeoutError, Exception):
            if attempt < max_retries - 1:
                await asyncio.sleep(random.uniform(0.3, 0.8))  # Reduced retry delay
                continue
    
    return VariantStock(color=color, size=size, stockInfo=[])

async def fetch_stock_for_product(product: Product, location: str) -> List[VariantStock]:
    cached_stock = load_stock_from_cache(product.l1Id, location)
    if cached_stock:
        return cached_stock
    
    tasks = []
    timeout = aiohttp.ClientTimeout(total=30)
    connector = aiohttp.TCPConnector(limit=20, limit_per_host=10)
    
    async with aiohttp.ClientSession(timeout=timeout, connector=connector) as session:
        for color in product.colors:
            color_code = color.get('displayCode', '')
            color_name = color.get('name', 'Unknown Color')
            
            for size in product.sizes:
                size_code = size.get('displayCode', '')
                size_name = size.get('name', 'Unknown Size')
                
                for pld in product.plds:
                    pld_code = pld.get('displayCode', '')
                    l2id = f"{product.l1Id}-{color_code}-{size_code}-{pld_code}"
                    task = fetch_single_variant_stock(session, l2id, location, color_name, size_name)
                    tasks.append(task)
        
        if tasks:
            # Process in batches to avoid overwhelming the server
            batch_size = 20  # Increased batch size for better performance
            all_results = []
            
            for i in range(0, len(tasks), batch_size):
                batch = tasks[i:i + batch_size]
                batch_results = await asyncio.gather(*batch, return_exceptions=True)
                all_results.extend(batch_results)
                
                # Smaller delay between batches for better performance
                if i + batch_size < len(tasks):
                    await asyncio.sleep(0.3)
            
            valid_results = [r for r in all_results if isinstance(r, VariantStock) and r.stock_info]
            
            if valid_results:
                save_stock_to_cache(product.l1Id, location, valid_results)
            
            return valid_results
        else:
            return []