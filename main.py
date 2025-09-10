from fastapi import FastAPI, HTTPException, Query
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from typing import List
import asyncio
from models import Product, VariantStock
from scraper import fetch_product_catalog, fetch_stock_for_product, find_product_by_l1id

app = FastAPI(title="Multi-Store Stock Checker", version="1.0.0")
app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
async def read_root():
    return FileResponse("static/index.html")

@app.get("/uniqlo")
async def uniqlo_page():
    return FileResponse("static/uniqlo.html")

@app.get("/hm")
async def hm_page():
    return FileResponse("static/hm.html")

@app.get("/catalog/{category}", response_model=List[Product])
async def get_catalog(category: str, clothingType: str = Query(None)):
    try:
        products = await fetch_product_catalog(category, clothingType)
        if not products:
            raise HTTPException(status_code=404, detail=f"No products found for category: {category}")
        return products
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching catalog: {str(e)}")

@app.get("/stock/{l1_id}", response_model=List[VariantStock])
async def get_stock(l1_id: str, location: str = Query(...)):
    try:
        product = find_product_by_l1id(l1_id)
        stock_info = await fetch_stock_for_product(product, location)
        
        if not stock_info:
            raise HTTPException(status_code=404, detail=f"No stock information found for product {l1_id} in {location}")
        
        return stock_info
        
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching stock: {str(e)}")

@app.post("/stock/bulk")
async def get_bulk_stock(request: dict):
    try:
        l1_ids = request.get("l1_ids", [])
        location = request.get("location")
        
        if not l1_ids or not location:
            raise HTTPException(status_code=400, detail="l1_ids and location are required")
        
        # Fetch stock for multiple products concurrently
        tasks = []
        for l1_id in l1_ids:
            try:
                product = find_product_by_l1id(l1_id)
                task = fetch_stock_for_product(product, location)
                tasks.append((l1_id, task))
            except ValueError:
                # Skip products that aren't found
                continue
        
        # Execute all tasks concurrently
        results = {}
        if tasks:
            task_results = await asyncio.gather(*[task for _, task in tasks], return_exceptions=True)
            
            for (l1_id, _), result in zip(tasks, task_results):
                if isinstance(result, Exception):
                    results[l1_id] = []
                else:
                    results[l1_id] = result
        
        return results
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching bulk stock: {str(e)}")

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)