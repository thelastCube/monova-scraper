import pytest
import tempfile
import os
from unittest.mock import patch


@pytest.fixture
def temp_cache_dir():
    """Provide a temporary cache directory for tests"""
    with tempfile.TemporaryDirectory() as temp_dir:
        with patch('scraper.CACHE_DIR', temp_dir):
            yield temp_dir


@pytest.fixture
def sample_product_data():
    """Provide sample product data for tests"""
    return {
        "l1Id": "467354",
        "name": "Heattech Crew Neck Long Sleeve T-Shirt",
        "colors": [
            {"displayCode": "09", "name": "BLACK"},
            {"displayCode": "01", "name": "WHITE"}
        ],
        "sizes": [
            {"displayCode": "S", "name": "S"},
            {"displayCode": "M", "name": "M"},
            {"displayCode": "L", "name": "L"}
        ],
        "plds": [
            {"displayCode": "000", "name": "-"}
        ],
        "mainImageUrl": "https://example.com/image.jpg"
    }


@pytest.fixture
def sample_store_data():
    """Provide sample store data for tests"""
    return [
        {"storeName": "Connaught Place, Delhi", "status": "Available"},
        {"storeName": "DLF Saket, Delhi", "status": "Low stock"},
        {"storeName": "Ambience Mall, Gurgaon", "status": "Not available"}
    ]


@pytest.fixture
def mock_uniqlo_api_response():
    """Provide mock UNIQLO API response data"""
    return {
        "result": {
            "items": [
                {
                    "l1Id": "467354",
                    "name": "Heattech Crew Neck Long Sleeve T-Shirt",
                    "colors": [{"displayCode": "09", "name": "BLACK"}],
                    "sizes": [{"displayCode": "S", "name": "S"}],
                    "plds": [{"displayCode": "000", "name": "-"}],
                    "images": {
                        "main": [{"url": "https://example.com/image.jpg"}]
                    }
                },
                {
                    "l1Id": "467355",
                    "name": "Another Product",
                    "colors": [{"displayCode": "01", "name": "WHITE"}],
                    "sizes": [{"displayCode": "M", "name": "M"}],
                    "plds": [{"displayCode": "000", "name": "-"}],
                    "images": {
                        "main": [{"url": "https://example.com/image2.jpg"}]
                    }
                }
            ]
        }
    }


@pytest.fixture
def mock_stock_api_response():
    """Provide mock stock API response data"""
    return {
        "result": {
            "items": [
                {"name": "Connaught Place, Delhi", "status": "Available"},
                {"name": "DLF Saket, Delhi", "status": "Low stock"},
                {"name": "Ambience Mall, Gurgaon", "status": "Not available"}
            ]
        }
    }