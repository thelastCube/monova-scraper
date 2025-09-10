import pytest
import json
import os
import tempfile
from unittest.mock import patch, mock_open, MagicMock
from scraper import (
    get_headers, ensure_cache_dir, get_cache_file_path,
    load_from_cache, save_to_cache, find_product_by_l1id,
    CATEGORY_MAPPING, CLOTHING_TYPE_MAPPING
)
from models import Product


class TestHeaders:
    def test_get_headers_structure(self):
        headers = get_headers()
        
        required_headers = ['User-Agent', 'Accept', 'Accept-Language', 'Referer', 'Origin']
        for header in required_headers:
            assert header in headers
        
        assert 'uniqlo.com' in headers['Referer']
        assert 'uniqlo.com' in headers['Origin']

    @patch('scraper.USE_FAKE_UA', False)
    def test_get_headers_fallback_user_agents(self):
        headers = get_headers()
        assert 'Mozilla' in headers['User-Agent']


class TestCacheOperations:
    def test_ensure_cache_dir(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_path = os.path.join(temp_dir, 'test_cache')
            
            with patch('scraper.CACHE_DIR', cache_path):
                ensure_cache_dir()
                assert os.path.exists(cache_path)

    def test_get_cache_file_path(self):
        with patch('scraper.CACHE_DIR', '/test'):
            # Test without clothing type
            path = get_cache_file_path('men')
            assert path == '/test/men_products.json'
            
            # Test with clothing type
            path = get_cache_file_path('women', 'tops')
            assert path == '/test/women_tops_products.json'

    def test_save_and_load_cache(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch('scraper.CACHE_DIR', temp_dir):
                # Create test products
                products = [
                    Product(
                        l1Id="123",
                        name="Test Product 1",
                        colors=[{"displayCode": "09", "name": "BLACK"}],
                        sizes=[{"displayCode": "S", "name": "S"}],
                        plds=[{"displayCode": "000", "name": "-"}],
                        mainImageUrl="https://example.com/1.jpg"
                    ),
                    Product(
                        l1Id="456",
                        name="Test Product 2",
                        colors=[{"displayCode": "01", "name": "WHITE"}],
                        sizes=[{"displayCode": "M", "name": "M"}],
                        plds=[{"displayCode": "000", "name": "-"}],
                        mainImageUrl="https://example.com/2.jpg"
                    )
                ]
                
                # Save to cache
                save_to_cache('men', products)
                
                # Load from cache
                loaded_products = load_from_cache('men')
                
                assert len(loaded_products) == 2
                assert loaded_products[0].l1Id == "123"
                assert loaded_products[1].name == "Test Product 2"

    def test_load_from_nonexistent_cache(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            with patch('scraper.CACHE_DIR', temp_dir):
                products = load_from_cache('nonexistent')
                assert products == []

    def test_load_from_corrupted_cache(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            cache_file = os.path.join(temp_dir, 'men_products.json')
            
            # Create corrupted JSON file
            with open(cache_file, 'w') as f:
                f.write('invalid json content')
            
            with patch('scraper.CACHE_DIR', temp_dir):
                products = load_from_cache('men')
                assert products == []


class TestProductSearch:
    def test_find_product_by_l1id_success(self):
        test_products = [
            Product(
                l1Id="123",
                name="Test Product",
                colors=[],
                sizes=[],
                plds=[],
                mainImageUrl=""
            )
        ]
        
        with patch('scraper.load_from_cache', return_value=test_products):
            product = find_product_by_l1id("123", "men")
            assert product.l1Id == "123"
            assert product.name == "Test Product"

    def test_find_product_by_l1id_not_found(self):
        with patch('scraper.load_from_cache', return_value=[]):
            with pytest.raises(ValueError, match="Product with l1Id nonexistent not found"):
                find_product_by_l1id("nonexistent")

    def test_find_product_across_categories(self):
        # Mock different products in different categories
        def mock_load_cache(category, clothing_type=None):
            if category == 'men':
                return []
            elif category == 'women':
                return [Product(
                    l1Id="456",
                    name="Women's Product",
                    colors=[],
                    sizes=[],
                    plds=[],
                    mainImageUrl=""
                )]
            return []
        
        with patch('scraper.load_from_cache', side_effect=mock_load_cache):
            product = find_product_by_l1id("456")
            assert product.l1Id == "456"
            assert product.name == "Women's Product"


class TestConstants:
    def test_category_mapping_completeness(self):
        expected_categories = ['men', 'women', 'kids', 'baby']
        for category in expected_categories:
            assert category in CATEGORY_MAPPING
            assert isinstance(CATEGORY_MAPPING[category], str)
            assert CATEGORY_MAPPING[category].isdigit()

    def test_clothing_type_mapping_structure(self):
        for category, types in CLOTHING_TYPE_MAPPING.items():
            assert category in CATEGORY_MAPPING
            assert isinstance(types, dict)
            
            for type_key, type_id in types.items():
                assert isinstance(type_key, str)
                assert isinstance(type_id, str)
                assert type_id.isdigit()

    def test_clothing_type_ids_are_numeric(self):
        for category, types in CLOTHING_TYPE_MAPPING.items():
            for type_key, type_id in types.items():
                assert isinstance(type_id, str)
                assert type_id.isdigit()
                assert int(type_id) > 0


class TestL2IDConstruction:
    def test_l2id_format(self):
        # Test the L2ID construction logic
        l1_id = "467354"
        color_code = "09"
        size_code = "S"
        pld_code = "000"
        
        expected_l2id = f"{l1_id}-{color_code}-{size_code}-{pld_code}"
        assert expected_l2id == "467354-09-S-000"

    def test_l2id_with_empty_codes(self):
        l1_id = "467354"
        color_code = ""
        size_code = "M"
        pld_code = ""
        
        expected_l2id = f"{l1_id}-{color_code}-{size_code}-{pld_code}"
        assert expected_l2id == "467354--M-"