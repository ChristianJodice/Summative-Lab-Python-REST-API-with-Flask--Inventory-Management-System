from flask import Flask, request, jsonify
import requests
import json
from datetime import datetime
import uuid

app = Flask(__name__)

# Mock database - array to simulate storage
inventory_db = [
    {
        "id": "1",
        "product_name": "Organic Almond Milk",
        "brands": "Silk",
        "barcode": "025293000000",
        "price": 4.99,
        "stock_quantity": 50,
        "category": "Beverages",
        "ingredients_text": "Filtered water, almonds, cane sugar, sea salt, locust bean gum, sunflower lecithin, gellan gum, vitamin A palmitate, vitamin D2, vitamin E",
        "nutrition_grade": "A",
        "created_at": "2024-01-15T10:30:00Z",
        "updated_at": "2024-01-15T10:30:00Z"
    },
    {
        "id": "2",
        "product_name": "Whole Wheat Bread",
        "brands": "Dave's Killer Bread",
        "barcode": "123456789012",
        "price": 5.49,
        "stock_quantity": 25,
        "category": "Bakery",
        "ingredients_text": "Organic whole wheat flour, water, organic cane sugar, organic sunflower seeds, organic sesame seeds, sea salt, organic cultured wheat flour",
        "nutrition_grade": "B",
        "created_at": "2024-01-15T11:00:00Z",
        "updated_at": "2024-01-15T11:00:00Z"
    }
]

def fetch_product_from_api(barcode=None, product_name=None):
    """
    Fetch product details from OpenFoodFacts API
    """
    try:
        if barcode:
            url = f"https://world.openfoodfacts.org/api/v0/product/{barcode}.json"
        elif product_name:
            # Search by product name
            search_url = f"https://world.openfoodfacts.org/cgi/search.pl?search_terms={product_name}&search_simple=1&action=process&json=1"
            response = requests.get(search_url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                if data.get('products') and len(data['products']) > 0:
                    # Get the first product's barcode and fetch full details
                    first_product = data['products'][0]
                    barcode = first_product.get('code')
                    if barcode:
                        url = f"https://world.openfoodfacts.org/api/v0/product/{barcode}.json"
                    else:
                        return None
                else:
                    return None
            else:
                return None
        else:
            return None
        
        response = requests.get(url, timeout=10)
        
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 1 and data.get('product'):
                product = data['product']
                return {
                    "product_name": product.get('product_name', 'Unknown Product'),
                    "brands": product.get('brands', 'Unknown Brand'),
                    "barcode": product.get('code', ''),
                    "category": product.get('categories', 'Unknown Category'),
                    "ingredients_text": product.get('ingredients_text', 'No ingredients listed'),
                    "nutrition_grade": product.get('nutrition_grades', 'Unknown'),
                    "image_url": product.get('image_url', ''),
                    "nutrition_facts": product.get('nutriments', {})
                }
        return None
    except Exception as e:
        print(f"Error fetching from API: {e}")
        return None

@app.route('/inventory', methods=['GET'])
def get_all_inventory():
    """Fetch all inventory items"""
    return jsonify({
        "status": "success",
        "count": len(inventory_db),
        "data": inventory_db
    })

@app.route('/inventory/<id>', methods=['GET'])
def get_inventory_item(id):
    """Fetch a single inventory item by ID"""
    item = next((item for item in inventory_db if item['id'] == id), None)
    if item:
        return jsonify({
            "status": "success",
            "data": item
        })
    else:
        return jsonify({
            "status": "error",
            "message": "Item not found"
        }), 404

@app.route('/inventory', methods=['POST'])
def add_inventory_item():
    """Add a new inventory item"""
    try:
        data = request.get_json()
        
        # Validate required fields
        required_fields = ['product_name', 'price', 'stock_quantity']
        for field in required_fields:
            if field not in data:
                return jsonify({
                    "status": "error",
                    "message": f"Missing required field: {field}"
                }), 400
        
        # Generate unique ID
        new_id = str(uuid.uuid4())
        current_time = datetime.now().isoformat() + "Z"
        
        new_item = {
            "id": new_id,
            "product_name": data['product_name'],
            "brands": data.get('brands', 'Unknown Brand'),
            "barcode": data.get('barcode', ''),
            "price": float(data['price']),
            "stock_quantity": int(data['stock_quantity']),
            "category": data.get('category', 'Unknown Category'),
            "ingredients_text": data.get('ingredients_text', ''),
            "nutrition_grade": data.get('nutrition_grade', 'Unknown'),
            "created_at": current_time,
            "updated_at": current_time
        }
        
        inventory_db.append(new_item)
        
        return jsonify({
            "status": "success",
            "message": "Item added successfully",
            "data": new_item
        }), 201
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": f"Error adding item: {str(e)}"
        }), 500

@app.route('/inventory/<id>', methods=['PATCH'])
def update_inventory_item(id):
    """Update an existing inventory item"""
    try:
        item = next((item for item in inventory_db if item['id'] == id), None)
        if not item:
            return jsonify({
                "status": "error",
                "message": "Item not found"
            }), 404
        
        data = request.get_json()
        
        # Update fields if provided
        updatable_fields = ['product_name', 'brands', 'barcode', 'price', 'stock_quantity', 
                           'category', 'ingredients_text', 'nutrition_grade']
        
        for field in updatable_fields:
            if field in data:
                if field in ['price']:
                    item[field] = float(data[field])
                elif field in ['stock_quantity']:
                    item[field] = int(data[field])
                else:
                    item[field] = data[field]
        
        item['updated_at'] = datetime.now().isoformat() + "Z"
        
        return jsonify({
            "status": "success",
            "message": "Item updated successfully",
            "data": item
        })
        
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": f"Error updating item: {str(e)}"
        }), 500

@app.route('/inventory/<id>', methods=['DELETE'])
def delete_inventory_item(id):
    """Delete an inventory item"""
    global inventory_db
    item = next((item for item in inventory_db if item['id'] == id), None)
    if not item:
        return jsonify({
            "status": "error",
            "message": "Item not found"
        }), 404
    
    inventory_db = [item for item in inventory_db if item['id'] != id]
    
    return jsonify({
        "status": "success",
        "message": "Item deleted successfully"
    })

@app.route('/inventory/fetch-external', methods=['POST'])
def fetch_external_product():
    """Fetch product from external API and optionally add to inventory"""
    try:
        data = request.get_json()
        barcode = data.get('barcode')
        product_name = data.get('product_name')
        
        if not barcode and not product_name:
            return jsonify({
                "status": "error",
                "message": "Either barcode or product_name must be provided"
            }), 400
        
        # Fetch from external API
        external_product = fetch_product_from_api(barcode, product_name)
        
        if not external_product:
            return jsonify({
                "status": "error",
                "message": "Product not found in external API"
            }), 404
        
        # If auto_add is True, add to inventory
        if data.get('auto_add', False):
            new_id = str(uuid.uuid4())
            current_time = datetime.now().isoformat() + "Z"
            
            new_item = {
                "id": new_id,
                "product_name": external_product['product_name'],
                "brands": external_product['brands'],
                "barcode": external_product['barcode'],
                "price": data.get('price', 0.0),
                "stock_quantity": data.get('stock_quantity', 0),
                "category": external_product['category'],
                "ingredients_text": external_product['ingredients_text'],
                "nutrition_grade": external_product['nutrition_grade'],
                "created_at": current_time,
                "updated_at": current_time
            }
            
            inventory_db.append(new_item)
            
            return jsonify({
                "status": "success",
                "message": "Product fetched and added to inventory",
                "external_data": external_product,
                "inventory_item": new_item
            })
        else:
            return jsonify({
                "status": "success",
                "message": "Product fetched from external API",
                "data": external_product
            })
            
    except Exception as e:
        return jsonify({
            "status": "error",
            "message": f"Error fetching external product: {str(e)}"
        }), 500

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat() + "Z",
        "inventory_count": len(inventory_db)
    })

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
