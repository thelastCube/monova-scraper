# Real-Time Store Inventory Fetcher

A well-engineered system that fetches real-time inventory data from apparel brands. Currently supports UNIQLO with real-world API integration with a clean UI, caching and async requests for performance.

## 🚀 Quick Start

### Prerequisites
- Python 3.8+
- pip package manager

### Install the tool

```bash
# Clone the repo
git clone https://github.com/thelastCube/monova-scraper && cd monova-scraper

# Set up a python virutal environment
python -m venv venv

# Run the virutal env
source venv/bin/activate

# Install the prerequisite libraries
pip install -r requirements.txt
```

Making a python virtual env is optional but highly recommended to avoid version conflicts


### Run the tool

```bash
# Run the backend
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Access Points
- **Main Landing**: http://localhost:8000 (Multi-brand interface)
- **UNIQLO Interface**: http://localhost:8000/uniqlo (UNIQLO-specific UI)
- **H&M Interface**: http://localhost:8000/hm (H&M interface - coming soon)
- **API Docs**: http://localhost:8000/docs (Interactive API documentation)
- **Health Check**: http://localhost:8000/health (System status)

## 📡 API Docs

### 1. Get Product Catalog
```http
GET /catalog/{category}?clothingType={type}
```

**Parameters:**
- `category` (required): `men`, `women`, `kids`, `baby`
- `clothingType` (optional): Filter by specific clothing type

**Example Request:**
```bash
curl "http://localhost:8000/catalog/men?clothingType=tops"
```

**Response:**
```json
[
  {
    "l1Id": "467354",
    "name": "Heattech Crew Neck Long Sleeve T-Shirt",
    "colors": [{"displayCode": "09", "name": "BLACK"}],
    "sizes": [{"displayCode": "S", "name": "S"}],
    "plds": [{"displayCode": "000", "name": "-"}],
    "mainImageUrl": "https://uniqlo.scene7.com/..."
  }
]
```

### 2. Get Stock Information
```http
GET /stock/{l1_id}?location={location}
```

**Parameters:**
- `l1_id` (required): Product identifier from catalog
- `location` (required): Store location keyword (e.g., "delhi", "mumbai")

**Example Request:**
```bash
curl "http://localhost:8000/stock/467354?location=delhi"
```

**Response:**
```json
[
  {
    "color": "BLACK",
    "size": "M",
    "stockInfo": [
      {
        "storeName": "Connaught Place, Delhi",
        "status": "Available"
      },
      {
        "storeName": "DLF Saket, Delhi", 
        "status": "Low stock"
      }
    ]
  }
]
```

### 3. Bulk Stock Check
```http
POST /stock/bulk
```

**Request Body:**
```json
{
  "l1_ids": ["467354", "469983", "470189"],
  "location": "delhi"
}
```

**Response:**
```json
{
  "467354": [
    {
      "color": "BLACK",
      "size": "M", 
      "stockInfo": [...]
    }
  ],
  "469983": [...],
  "470189": [...]
}
```

### 4. Health Check
```http
GET /health
```

**Response:**
```json
{
  "status": "healthy"
}
```

## 🧪 Unit Tests

### Run All Tests
```bash
pytest tests/ -v
```

### Test Coverage
- **30 unit tests** covering core functionality
- **Models**: Pydantic validation and serialization
- **Scraper**: Caching, headers, product search
- **API**: Endpoint functions and error handling

### Individual Test Suites
```bash
# Test data models
pytest tests/test_models.py -v

# Test scraping logic  
pytest tests/test_scraper.py -v

# Test API endpoints
pytest tests/test_main_simple.py -v
```

Unit tests were written with the help of AI.


## 🏗️ Architecture Overview

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Frontend UI   │    │  FastAPI API    │    │  UNIQLO Scraper │
│                 │    │                 │    │                 │
│ • Product Grid  │◄──►│ • Controller    │◄──►│ • Fetch Catalog │
│ • Stock Checker │    │ • Caching Data  │    │ • Stock Lookup  │
│ • Store Select  │    │ • Data Models   │    │                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
                                │
                                ▼
                       ┌─────────────────┐
                       │  File Cache     │
                       │                 │
                       │ • Product Data  │
                       │ • Stock Info    │
                       │ • JSON Storage  │
                       └─────────────────┘
```

### Current Components

1. **Controller** (`main.py`) ➜ FastAPI endpoints for catalog, stock data, and bulk operations
2. **Scraper** (`scraper.py`) ➜ UNIQLO-specific data fetching with anti-detection
3. **Models** (`models.py`) ➜ Pydantic data models for type safety
4. **Multi-Brand UI** (`static/`) ➜ Landing page + brand-specific interfaces (UNIQLO ready, H&M in progress)
5. **Cache** (`cache/`) ➜ File-based caching with TTL management


## 🔮 Future Roadmap

### Short Term
1. **Adapt Brand Adapter Pattern** ➜ Abstract interface for multi-brand support
2. **Introduce a Service Layer** ➜ Containing business logic, between the API and the scraper
3. **Database Integration** ➜ Switching to a SQLite database
4. **API Standardization** ➜ Standardized APIs for multiple brand support

### Mid Term 
1. **Introduce a Task Queue** ➜ Decoupling long running scraping 
2. **Build Adapters for Multiple Brands** ➜ H&M, Zara adapters
3. **Enhanced Caching** ➜ Multi-layer cache with invalidation
4. **Containerization** ➜ Docker setup for easy deployment

### Long Term
1. **Advanced Anti-Detection** ➜ Proxy rotation and management
2. **CI/CD & Cloud Deployment** ➜ Automating the Deployment Process
3. **Truly Real-time Updates** ➜ WebSocket notifications for stock changes



### File Structure
```
├── main.py              # FastAPI controllers and routing
├── models.py            # Pydantic data models  
├── scraper.py           # UNIQLO integration logic
├── static/              # Multi-brand web UI
│   ├── index.html       # Main landing page
│   ├── uniqlo.html      # UNIQLO interface
│   └── hm.html          # H&M interface (WIP)
├── tests/               # Comprehensive test suite
├── cache/               # Runtime cache storage
└── requirements.txt     # Python dependencies
```

---

Made by Chai