#!/usr/bin/env python3
"""
Test script to verify the scraper works with improved headers
"""

import sys
import asyncio
from scraper import fetch_product_catalog, fetch_stock_for_product, get_headers

def test_headers():
    """Test header generation"""
    print("Testing header generation...")
    headers = get_headers()
    print(f"User-Agent: {headers['User-Agent']}")
    print(f"Accept: {headers['Accept']}")
    print(f"Referer: {headers['Referer']}")
    print("✓ Headers generated successfully")

def test_catalog_fetch():
    """Test fetching product catalog"""
    print("\nTesting catalog fetch...")
    try:
        products = fetch_product_catalog("men")
        if products:
            print(f"✓ Successfully fetched {len(products)} products")
            print(f"Sample product: {products[0].name}")
            return products[0]  # Return first product for stock testing
        else:
            print("✗ No products fetched")
            return None
    except Exception as e:
        print(f"✗ Error fetching catalog: {e}")
        return None

async def test_stock_fetch(product):
    """Test fetching stock for a product"""
    if not product:
        print("✗ No product to test stock fetch")
        return
    
    print(f"\nTesting stock fetch for: {product.name}")
    try:
        stock_info = await fetch_stock_for_product(product, "delhi")
        if stock_info:
            print(f"✓ Successfully fetched stock for {len(stock_info)} variants")
            for variant in stock_info[:3]:  # Show first 3 variants
                print(f"  - {variant.color} / {variant.size}: {len(variant.stock_info)} stores")
        else:
            print("✗ No stock information fetched")
    except Exception as e:
        print(f"✗ Error fetching stock: {e}")

async def main():
    """Run all tests"""
    print("UNIQLO Scraper Test with Improved Headers")
    print("=" * 50)
    
    test_headers()
    product = test_catalog_fetch()
    await test_stock_fetch(product)
    
    print("\n" + "=" * 50)
    print("Test completed!")

if __name__ == "__main__":
    asyncio.run(main())