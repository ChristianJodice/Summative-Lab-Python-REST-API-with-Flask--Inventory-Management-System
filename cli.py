#!/usr/bin/env python3
"""
CLI Interface for Inventory Management System
"""

import requests
import json
import sys
from typing import Dict, Any, Optional

class InventoryCLI:
    def __init__(self, base_url: str = "http://localhost:5000"):
        self.base_url = base_url
        self.session = requests.Session()
    
    def _make_request(self, method: str, endpoint: str, data: Optional[Dict] = None) -> Dict[str, Any]:
        """Make HTTP request to the API"""
        url = f"{self.base_url}{endpoint}"
        
        try:
            if method.upper() == "GET":
                response = self.session.get(url)
            elif method.upper() == "POST":
                response = self.session.post(url, json=data)
            elif method.upper() == "PATCH":
                response = self.session.patch(url, json=data)
            elif method.upper() == "DELETE":
                response = self.session.delete(url)
            else:
                raise ValueError(f"Unsupported HTTP method: {method}")
            
            response.raise_for_status()
            return response.json()
            
        except requests.exceptions.ConnectionError:
            return {"status": "error", "message": "Cannot connect to server. Make sure Flask app is running."}
        except requests.exceptions.HTTPError as e:
            try:
                error_data = response.json()
                return error_data
            except:
                return {"status": "error", "message": f"HTTP Error: {e}"}
        except Exception as e:
            return {"status": "error", "message": f"Request failed: {str(e)}"}
    
    def list_inventory(self):
        """Display all inventory items"""
        print("\n=== INVENTORY LIST ===")
        result = self._make_request("GET", "/inventory")
        
        if result.get("status") == "success":
            items = result.get("data", [])
            if not items:
                print("No items in inventory.")
                return
            
            print(f"Total items: {len(items)}\n")
            for item in items:
                print(f"ID: {item['id']}")
                print(f"Name: {item['product_name']}")
                print(f"Brand: {item['brands']}")
                print(f"Price: ${item['price']}")
                print(f"Stock: {item['stock_quantity']}")
                print(f"Category: {item['category']}")
                print(f"Barcode: {item['barcode']}")
                print("-" * 50)
        else:
            print(f"Error: {result.get('message', 'Unknown error')}")
    
    def view_item(self, item_id: str):
        """View details of a specific item"""
        print(f"\n=== ITEM DETAILS: {item_id} ===")
        result = self._make_request("GET", f"/inventory/{item_id}")
        
        if result.get("status") == "success":
            item = result.get("data", {})
            print(f"ID: {item['id']}")
            print(f"Name: {item['product_name']}")
            print(f"Brand: {item['brands']}")
            print(f"Price: ${item['price']}")
            print(f"Stock: {item['stock_quantity']}")
            print(f"Category: {item['category']}")
            print(f"Barcode: {item['barcode']}")
            print(f"Nutrition Grade: {item['nutrition_grade']}")
            print(f"Ingredients: {item['ingredients_text'][:100]}...")
            print(f"Created: {item['created_at']}")
            print(f"Updated: {item['updated_at']}")
        else:
            print(f"Error: {result.get('message', 'Unknown error')}")
    
    def add_item(self):
        """Add a new item to inventory"""
        print("\n=== ADD NEW ITEM ===")
        
        try:
            product_name = input("Product name: ").strip()
            if not product_name:
                print("Product name is required!")
                return
            
            price = float(input("Price: $"))
            stock_quantity = int(input("Stock quantity: "))
            brands = input("Brand (optional): ").strip()
            barcode = input("Barcode (optional): ").strip()
            category = input("Category (optional): ").strip()
            ingredients = input("Ingredients (optional): ").strip()
            nutrition_grade = input("Nutrition grade (optional): ").strip()
            
            data = {
                "product_name": product_name,
                "price": price,
                "stock_quantity": stock_quantity,
                "brands": brands or "Unknown Brand",
                "barcode": barcode,
                "category": category or "Unknown Category",
                "ingredients_text": ingredients,
                "nutrition_grade": nutrition_grade or "Unknown"
            }
            
            result = self._make_request("POST", "/inventory", data)
            
            if result.get("status") == "success":
                print(f"✅ Item added successfully!")
                print(f"ID: {result['data']['id']}")
            else:
                print(f"❌ Error: {result.get('message', 'Unknown error')}")
                
        except ValueError as e:
            print(f"❌ Invalid input: {e}")
        except KeyboardInterrupt:
            print("\nOperation cancelled.")
    
    def update_item(self, item_id: str):
        """Update an existing item"""
        print(f"\n=== UPDATE ITEM: {item_id} ===")
        
        # First, get current item details
        result = self._make_request("GET", f"/inventory/{item_id}")
        if result.get("status") != "success":
            print(f"❌ Error: {result.get('message', 'Item not found')}")
            return
        
        current_item = result.get("data", {})
        print("Current details:")
        print(f"Name: {current_item['product_name']}")
        print(f"Price: ${current_item['price']}")
        print(f"Stock: {current_item['stock_quantity']}")
        print(f"Brand: {current_item['brands']}")
        print(f"Category: {current_item['category']}")
        
        print("\nEnter new values (press Enter to keep current value):")
        
        try:
            data = {}
            
            new_name = input(f"Product name [{current_item['product_name']}]: ").strip()
            if new_name:
                data['product_name'] = new_name
            
            new_price = input(f"Price [${current_item['price']}]: ").strip()
            if new_price:
                data['price'] = float(new_price)
            
            new_stock = input(f"Stock quantity [{current_item['stock_quantity']}]: ").strip()
            if new_stock:
                data['stock_quantity'] = int(new_stock)
            
            new_brand = input(f"Brand [{current_item['brands']}]: ").strip()
            if new_brand:
                data['brands'] = new_brand
            
            new_category = input(f"Category [{current_item['category']}]: ").strip()
            if new_category:
                data['category'] = new_category
            
            if not data:
                print("No changes made.")
                return
            
            result = self._make_request("PATCH", f"/inventory/{item_id}", data)
            
            if result.get("status") == "success":
                print("✅ Item updated successfully!")
            else:
                print(f"❌ Error: {result.get('message', 'Unknown error')}")
                
        except ValueError as e:
            print(f"❌ Invalid input: {e}")
        except KeyboardInterrupt:
            print("\nOperation cancelled.")
    
    def delete_item(self, item_id: str):
        """Delete an item from inventory"""
        print(f"\n=== DELETE ITEM: {item_id} ===")
        
        # Confirm deletion
        confirm = input("Are you sure you want to delete this item? (yes/no): ").strip().lower()
        if confirm not in ['yes', 'y']:
            print("Deletion cancelled.")
            return
        
        result = self._make_request("DELETE", f"/inventory/{item_id}")
        
        if result.get("status") == "success":
            print("✅ Item deleted successfully!")
        else:
            print(f"❌ Error: {result.get('message', 'Unknown error')}")
    
    def fetch_external_product(self):
        """Fetch product from external API"""
        print("\n=== FETCH EXTERNAL PRODUCT ===")
        
        print("Search by:")
        print("1. Barcode")
        print("2. Product name")
        
        choice = input("Choose option (1 or 2): ").strip()
        
        data = {}
        
        if choice == "1":
            barcode = input("Enter barcode: ").strip()
            if not barcode:
                print("Barcode is required!")
                return
            data['barcode'] = barcode
        elif choice == "2":
            product_name = input("Enter product name: ").strip()
            if not product_name:
                print("Product name is required!")
                return
            data['product_name'] = product_name
        else:
            print("Invalid choice!")
            return
        
        # Ask if user wants to add to inventory
        auto_add = input("Add to inventory? (yes/no): ").strip().lower() in ['yes', 'y']
        data['auto_add'] = auto_add
        
        if auto_add:
            try:
                price = float(input("Price: $"))
                stock_quantity = int(input("Stock quantity: "))
                data['price'] = price
                data['stock_quantity'] = stock_quantity
            except ValueError:
                print("❌ Invalid price or stock quantity!")
                return
        
        result = self._make_request("POST", "/inventory/fetch-external", data)
        
        if result.get("status") == "success":
            print("✅ Product fetched successfully!")
            external_data = result.get("external_data") or result.get("data")
            print(f"Name: {external_data['product_name']}")
            print(f"Brand: {external_data['brands']}")
            print(f"Barcode: {external_data['barcode']}")
            print(f"Category: {external_data['category']}")
            print(f"Nutrition Grade: {external_data['nutrition_grade']}")
            
            if auto_add and 'inventory_item' in result:
                print(f"\n✅ Added to inventory with ID: {result['inventory_item']['id']}")
        else:
            print(f"❌ Error: {result.get('message', 'Unknown error')}")
    
    def health_check(self):
        """Check API health"""
        print("\n=== HEALTH CHECK ===")
        result = self._make_request("GET", "/health")
        
        if result.get("status") == "healthy":
            print("✅ API is healthy")
            print(f"Inventory count: {result.get('inventory_count', 0)}")
            print(f"Timestamp: {result.get('timestamp', 'Unknown')}")
        else:
            print(f"❌ API health check failed: {result.get('message', 'Unknown error')}")

def main():
    """Main CLI loop"""
    cli = InventoryCLI()
    
    print("🏪 Inventory Management System CLI")
    print("=" * 40)
    
    while True:
        print("\nOptions:")
        print("1. List all inventory")
        print("2. View item details")
        print("3. Add new item")
        print("4. Update item")
        print("5. Delete item")
        print("6. Fetch external product")
        print("7. Health check")
        print("8. Exit")
        
        try:
            choice = input("\nChoose an option (1-8): ").strip()
            
            if choice == "1":
                cli.list_inventory()
            elif choice == "2":
                item_id = input("Enter item ID: ").strip()
                if item_id:
                    cli.view_item(item_id)
                else:
                    print("Item ID is required!")
            elif choice == "3":
                cli.add_item()
            elif choice == "4":
                item_id = input("Enter item ID: ").strip()
                if item_id:
                    cli.update_item(item_id)
                else:
                    print("Item ID is required!")
            elif choice == "5":
                item_id = input("Enter item ID: ").strip()
                if item_id:
                    cli.delete_item(item_id)
                else:
                    print("Item ID is required!")
            elif choice == "6":
                cli.fetch_external_product()
            elif choice == "7":
                cli.health_check()
            elif choice == "8":
                print("Goodbye! 👋")
                break
            else:
                print("Invalid choice! Please choose 1-8.")
                
        except KeyboardInterrupt:
            print("\n\nGoodbye! 👋")
            break
        except Exception as e:
            print(f"❌ Unexpected error: {e}")

if __name__ == "__main__":
    main()
