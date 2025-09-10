#!/usr/bin/env python3
"""
Test script to verify the UNIQLO Stock Checker setup
"""

import sys
import os
import json
from pathlib import Path

def test_imports():
    """Test if all required modules can be imported"""
    print("Testing imports...")
    try:
        import fastapi
        import uvicorn
        import requests
        import aiohttp
        import pydantic
        print("✓ All required packages are installed")
        return True
    except ImportError as e:
        print(f"✗ Missing package: {e}")
        return False

def test_file_structure():
    """Test if all required files exist"""
    print("\nTesting file structure...")
    required_files = [
        "main.py",
        "scraper.py", 
        "models.py",
        "static/index.html",
        "requirements.txt"
    ]
    
    all_exist = True
    for file_path in required_files:
        if os.path.exists(file_path):
            print(f"✓ {file_path}")
        else:
            print(f"✗ {file_path} - Missing!")
            all_exist = False
    
    return all_exist

def test_sample_data():
    """Test if sample JSON files are valid"""
    print("\nTesting sample data...")
    sample_files = [
        "sample_json/taxonomy.json",
        "sample_json/limited_men.json", 
        "sample_json/stores.json"
    ]
    
    all_valid = True
    for file_path in sample_files:
        if os.path.exists(file_path):
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    json.load(f)
                print(f"✓ {file_path} - Valid JSON")
            except json.JSONDecodeError as e:
                print(f"✗ {file_path} - Invalid JSON: {e}")
                all_valid = False
        else:
            print(f"✓ {file_path} - Optional file, not found")
    
    return all_valid

def test_models():
    """Test if Pydantic models work correctly"""
    print("\nTesting data models...")
    try:
        from models import Product, StoreStock, VariantStock
        
        # Test Product model
        product_data = {
            "l1Id": "123456",
            "name": "Test Product",
            "colors": [{"displayCode": "09", "name": "BLACK"}],
            "sizes": [{"displayCode": "M", "name": "Medium"}],
            "plds": [{"displayCode": "000", "name": "-"}],
            "mainImageUrl": "https://example.com/image.jpg"
        }
        product = Product(**product_data)
        print("✓ Product model works")
        
        # Test StoreStock model
        store_data = {
            "storeName": "Test Store",
            "status": "Available"
        }
        store_stock = StoreStock(**store_data)
        print("✓ StoreStock model works")
        
        # Test VariantStock model
        variant_data = {
            "color": "Black",
            "size": "Medium", 
            "stockInfo": [store_stock]
        }
        variant_stock = VariantStock(**variant_data)
        print("✓ VariantStock model works")
        
        return True
        
    except Exception as e:
        print(f"✗ Model test failed: {e}")
        return False

def test_cache_directory():
    """Test cache directory creation"""
    print("\nTesting cache functionality...")
    try:
        from scraper import ensure_cache_dir
        ensure_cache_dir()
        
        if os.path.exists("cache") and os.path.isdir("cache"):
            print("✓ Cache directory created successfully")
            return True
        else:
            print("✗ Cache directory creation failed")
            return False
    except Exception as e:
        print(f"✗ Cache test failed: {e}")
        return False

def main():
    """Run all tests"""
    print("UNIQLO Stock Checker - Setup Test")
    print("=" * 40)
    
    tests = [
        test_imports,
        test_file_structure,
        test_sample_data,
        test_models,
        test_cache_directory
    ]
    
    results = []
    for test in tests:
        results.append(test())
    
    print("\n" + "=" * 40)
    print("Test Results:")
    
    passed = sum(results)
    total = len(results)
    
    if passed == total:
        print(f"✓ All {total} tests passed!")
        print("\nYour setup is ready. Run 'python run.py' to start the server.")
    else:
        print(f"✗ {total - passed} out of {total} tests failed.")
        print("\nPlease fix the issues above before running the application.")
    
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)