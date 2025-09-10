import pytest
from models import Product, VariantStock, StoreStock


class TestProduct:
    def test_product_creation(self):
        product_data = {
            "l1Id": "467354",
            "name": "Heattech Crew Neck Long Sleeve T-Shirt",
            "colors": [{"displayCode": "09", "name": "BLACK"}],
            "sizes": [{"displayCode": "S", "name": "S"}],
            "plds": [{"displayCode": "000", "name": "-"}],
            "mainImageUrl": "https://example.com/image.jpg"
        }
        product = Product(**product_data)
        
        assert product.l1Id == "467354"
        assert product.name == "Heattech Crew Neck Long Sleeve T-Shirt"
        assert len(product.colors) == 1
        assert product.colors[0]["name"] == "BLACK"

    def test_product_with_missing_optional_fields(self):
        product_data = {
            "l1Id": "467354",
            "name": "Test Product",
            "colors": [],
            "sizes": [],
            "plds": [],
            "mainImageUrl": ""
        }
        product = Product(**product_data)
        assert product.l1Id == "467354"
        assert product.colors == []

    def test_product_serialization(self):
        product_data = {
            "l1Id": "467354",
            "name": "Test Product",
            "colors": [{"displayCode": "09", "name": "BLACK"}],
            "sizes": [{"displayCode": "S", "name": "S"}],
            "plds": [{"displayCode": "000", "name": "-"}],
            "mainImageUrl": "https://example.com/image.jpg"
        }
        product = Product(**product_data)
        serialized = product.dict(by_alias=True)
        
        assert "mainImageUrl" in serialized
        assert serialized["mainImageUrl"] == "https://example.com/image.jpg"


class TestStoreStock:
    def test_store_stock_creation(self):
        store_data = {
            "storeName": "Connaught Place, Delhi",
            "status": "Available"
        }
        store_stock = StoreStock(**store_data)
        
        assert store_stock.storeName == "Connaught Place, Delhi"
        assert store_stock.status == "Available"

    def test_store_stock_with_different_statuses(self):
        statuses = ["Available", "Low stock", "Not available", "Unknown"]
        
        for status in statuses:
            store_data = {"storeName": "Test Store", "status": status}
            store_stock = StoreStock(**store_data)
            assert store_stock.status == status


class TestVariantStock:
    def test_variant_stock_creation(self):
        store_stock = StoreStock(storeName="Test Store", status="Available")
        variant_data = {
            "color": "BLACK",
            "size": "M",
            "stockInfo": [store_stock]
        }
        variant_stock = VariantStock(**variant_data)
        
        assert variant_stock.color == "BLACK"
        assert variant_stock.size == "M"
        assert len(variant_stock.stock_info) == 1
        assert variant_stock.stock_info[0].storeName == "Test Store"

    def test_variant_stock_with_multiple_stores(self):
        stores = [
            StoreStock(storeName="Store 1", status="Available"),
            StoreStock(storeName="Store 2", status="Low stock"),
            StoreStock(storeName="Store 3", status="Not available")
        ]
        
        variant_data = {
            "color": "RED",
            "size": "L",
            "stockInfo": stores
        }
        variant_stock = VariantStock(**variant_data)
        
        assert len(variant_stock.stock_info) == 3
        assert variant_stock.stock_info[1].status == "Low stock"

    def test_variant_stock_serialization(self):
        store_stock = StoreStock(storeName="Test Store", status="Available")
        variant_data = {
            "color": "BLUE",
            "size": "XL",
            "stockInfo": [store_stock]
        }
        variant_stock = VariantStock(**variant_data)
        serialized = variant_stock.dict(by_alias=True)
        
        assert "stockInfo" in serialized
        assert serialized["stockInfo"][0]["storeName"] == "Test Store"