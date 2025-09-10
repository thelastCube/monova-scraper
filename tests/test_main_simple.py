import pytest
from unittest.mock import patch, MagicMock
from main import app
from models import Product, VariantStock, StoreStock


class TestAppStructure:
    def test_app_exists(self):
        assert app is not None
        assert app.title == "Multi-Store Stock Checker"
        assert app.version == "1.0.0"

    def test_routes_exist(self):
        routes = [route.path for route in app.routes]
        expected_routes = ["/", "/uniqlo", "/hm", "/catalog/{category}", "/stock/{l1_id}", "/health"]
        
        for expected_route in expected_routes:
            route_exists = any(expected_route.replace("{", "").replace("}", "") in route.replace("{", "").replace("}", "") for route in routes)
            assert route_exists, f"Route {expected_route} not found in {routes}"


class TestEndpointFunctions:
    @patch('main.fetch_product_catalog')
    def test_get_catalog_function_success(self, mock_fetch):
        from main import get_catalog
        
        mock_products = [
            Product(
                l1Id="123",
                name="Test Product",
                colors=[{"displayCode": "09", "name": "BLACK"}],
                sizes=[{"displayCode": "S", "name": "S"}],
                plds=[{"displayCode": "000", "name": "-"}],
                mainImageUrl="https://example.com/image.jpg"
            )
        ]
        mock_fetch.return_value = mock_products
        
        import asyncio
        result = asyncio.run(get_catalog("men"))
        assert len(result) == 1
        assert result[0].l1Id == "123"

    @patch('main.fetch_product_catalog')
    def test_get_catalog_function_error(self, mock_fetch):
        from main import get_catalog
        from fastapi import HTTPException
        
        mock_fetch.side_effect = ValueError("Invalid category")
        
        import asyncio
        with pytest.raises(HTTPException) as exc_info:
            asyncio.run(get_catalog("invalid"))
        
        assert exc_info.value.status_code == 400

    @patch('main.find_product_by_l1id')
    @patch('main.fetch_stock_for_product')
    def test_get_stock_function_success(self, mock_fetch_stock, mock_find_product):
        from main import get_stock
        
        mock_product = Product(
            l1Id="123",
            name="Test Product",
            colors=[{"displayCode": "09", "name": "BLACK"}],
            sizes=[{"displayCode": "S", "name": "S"}],
            plds=[{"displayCode": "000", "name": "-"}],
            mainImageUrl="https://example.com/image.jpg"
        )
        mock_find_product.return_value = mock_product
        
        mock_stock = [
            VariantStock(
                color="BLACK",
                size="S",
                stockInfo=[
                    StoreStock(storeName="Test Store", status="Available")
                ]
            )
        ]
        mock_fetch_stock.return_value = mock_stock
        
        import asyncio
        result = asyncio.run(get_stock("123", "delhi"))
        assert len(result) == 1
        assert result[0].color == "BLACK"

    def test_health_check_function(self):
        from main import health_check
        
        import asyncio
        result = asyncio.run(health_check())
        assert result == {"status": "healthy"}


class TestImports:
    def test_required_imports(self):
        # Test that all required modules can be imported
        from main import app, get_catalog, get_stock, health_check
        from models import Product, VariantStock, StoreStock
        from scraper import fetch_product_catalog, find_product_by_l1id
        
        # Basic smoke test
        assert callable(get_catalog)
        assert callable(get_stock)
        assert callable(health_check)
        assert callable(fetch_product_catalog)
        assert callable(find_product_by_l1id)