#!/usr/bin/env python3
"""
Demo script to showcase the Inventory Management System
This script demonstrates the key features without requiring user interaction
"""

import requests
import json
import time

def demo_api_endpoints():
    """Demonstrate API endpoints functionality"""
    base_url = "http://localhost:5000"
    
    print("Inventory Management System Demo")
    print("=" * 50)
    
    # Test health endpoint
    print("\n1. Testing Health Check...")
    try:
        response = requests.get(f"{base_url}/health")
        if response.status_code == 200:
            data = response.json()
            print(f"API is healthy - Inventory count: {data['inventory_count']}")
        else:
            print("Health check failed")
            return
    except requests.exceptions.ConnectionError:
        print("Cannot connect to API. Make sure Flask app is running!")
        return
    
    # Get all inventory
    print("\n2. Getting all inventory items...")
    response = requests.get(f"{base_url}/inventory")
    if response.status_code == 200:
        data = response.json()
        print(f"Found {data['count']} items in inventory")
        for item in data['data']:
            print(f"   - {item['product_name']} by {item['brands']} (${item['price']})")
    
    # Add a new item
    print("\n3. Adding a new inventory item...")
    new_item = {
        "product_name": "Demo Granola Bars",
        "brands": "Demo Brand",
        "price": 3.99,
        "stock_quantity": 15,
        "category": "Snacks",
        "barcode": "123456789012",
        "ingredients_text": "Oats, honey, nuts",
        "nutrition_grade": "B"
    }
    
    response = requests.post(f"{base_url}/inventory", json=new_item)
    if response.status_code == 201:
        data = response.json()
        item_id = data['data']['id']
        print(f"Added new item with ID: {item_id}")
        
        # Update the item
        print("\n4. Updating the item...")
        update_data = {
            "price": 4.49,
            "stock_quantity": 20
        }
        
        response = requests.patch(f"{base_url}/inventory/{item_id}", json=update_data)
        if response.status_code == 200:
            data = response.json()
            print(f"Updated item - New price: ${data['data']['price']}, Stock: {data['data']['stock_quantity']}")
        
        # Get specific item
        print("\n5. Getting specific item details...")
        response = requests.get(f"{base_url}/inventory/{item_id}")
        if response.status_code == 200:
            data = response.json()
            item = data['data']
            print(f"Item details:")
            print(f"   Name: {item['product_name']}")
            print(f"   Brand: {item['brands']}")
            print(f"   Price: ${item['price']}")
            print(f"   Stock: {item['stock_quantity']}")
            print(f"   Category: {item['category']}")
        
        # Delete the item
        print("\n6. Deleting the demo item...")
        response = requests.delete(f"{base_url}/inventory/{item_id}")
        if response.status_code == 200:
            print("Demo item deleted successfully")
    
    # Test external API integration
    print("\n7. Testing external API integration...")
    external_data = {
        "barcode": "025293000000",  # Silk Almond Milk barcode
        "auto_add": False
    }
    
    response = requests.post(f"{base_url}/inventory/fetch-external", json=external_data)
    if response.status_code == 200:
        data = response.json()
        product = data['data']
        print(f"Fetched external product:")
        print(f"   Name: {product['product_name']}")
        print(f"   Brand: {product['brands']}")
        print(f"   Barcode: {product['barcode']}")
        print(f"   Category: {product['category']}")
        print(f"   Nutrition Grade: {product['nutrition_grade']}")
    else:
        print(f"External API test failed: {response.json().get('message', 'Unknown error')}")
    
    print("\nDemo completed successfully!")
    print("\nTo use the CLI interface, run: python cli.py")
    print("To start the API server, run: python app.py")

if __name__ == "__main__":
    demo_api_endpoints()
