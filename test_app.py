import pytest
import json
import requests
from unittest.mock import patch, Mock
import sys
import os

# Add the current directory to Python path to import app
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import app, inventory_db, fetch_product_from_api

@pytest.fixture
def client():
    """Create a test client for the Flask app"""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

@pytest.fixture
def sample_item():
    """Sample inventory item for testing"""
    return {
        "product_name": "Test Product",
        "brands": "Test Brand",
        "barcode": "123456789",
        "price": 9.99,
        "stock_quantity": 10,
        "category": "Test Category",
        "ingredients_text": "Test ingredients",
        "nutrition_grade": "A"
    }

class TestInventoryAPI:
    """Test cases for inventory API endpoints"""
    
    def test_get_all_inventory(self, client):
        """Test GET /inventory endpoint"""
        response = client.get('/inventory')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['status'] == 'success'
        assert 'data' in data
        assert 'count' in data
        assert isinstance(data['data'], list)
    
    def test_get_inventory_item_success(self, client):
        """Test GET /inventory/<id> with valid ID"""
        # Use the first item from the mock database
        item_id = inventory_db[0]['id']
        response = client.get(f'/inventory/{item_id}')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['status'] == 'success'
        assert data['data']['id'] == item_id
    
    def test_get_inventory_item_not_found(self, client):
        """Test GET /inventory/<id> with invalid ID"""
        response = client.get('/inventory/nonexistent-id')
        assert response.status_code == 404
        
        data = json.loads(response.data)
        assert data['status'] == 'error'
        assert 'not found' in data['message'].lower()
    
    def test_add_inventory_item_success(self, client, sample_item):
        """Test POST /inventory with valid data"""
        response = client.post('/inventory', 
                             data=json.dumps(sample_item),
                             content_type='application/json')
        assert response.status_code == 201
        
        data = json.loads(response.data)
        assert data['status'] == 'success'
        assert data['data']['product_name'] == sample_item['product_name']
        assert 'id' in data['data']
    
    def test_add_inventory_item_missing_required_field(self, client):
        """Test POST /inventory with missing required field"""
        incomplete_item = {
            "product_name": "Test Product",
            # Missing price and stock_quantity
        }
        
        response = client.post('/inventory',
                             data=json.dumps(incomplete_item),
                             content_type='application/json')
        assert response.status_code == 400
        
        data = json.loads(response.data)
        assert data['status'] == 'error'
        assert 'Missing required field' in data['message']
    
    def test_update_inventory_item_success(self, client):
        """Test PATCH /inventory/<id> with valid data"""
        # Use the first item from the mock database
        item_id = inventory_db[0]['id']
        update_data = {
            "price": 15.99,
            "stock_quantity": 25
        }
        
        response = client.patch(f'/inventory/{item_id}',
                              data=json.dumps(update_data),
                              content_type='application/json')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['status'] == 'success'
        assert data['data']['price'] == 15.99
        assert data['data']['stock_quantity'] == 25
    
    def test_update_inventory_item_not_found(self, client):
        """Test PATCH /inventory/<id> with invalid ID"""
        update_data = {"price": 15.99}
        
        response = client.patch('/inventory/nonexistent-id',
                              data=json.dumps(update_data),
                              content_type='application/json')
        assert response.status_code == 404
        
        data = json.loads(response.data)
        assert data['status'] == 'error'
        assert 'not found' in data['message'].lower()
    
    def test_delete_inventory_item_success(self, client):
        """Test DELETE /inventory/<id> with valid ID"""
        # Create a temporary item to delete
        temp_item = {
            "product_name": "Temp Item",
            "price": 1.99,
            "stock_quantity": 1
        }
        
        # Add the item
        add_response = client.post('/inventory',
                                  data=json.dumps(temp_item),
                                  content_type='application/json')
        add_data = json.loads(add_response.data)
        item_id = add_data['data']['id']
        
        # Delete the item
        response = client.delete(f'/inventory/{item_id}')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['status'] == 'success'
        
        # Verify item is deleted
        get_response = client.get(f'/inventory/{item_id}')
        assert get_response.status_code == 404
    
    def test_delete_inventory_item_not_found(self, client):
        """Test DELETE /inventory/<id> with invalid ID"""
        response = client.delete('/inventory/nonexistent-id')
        assert response.status_code == 404
        
        data = json.loads(response.data)
        assert data['status'] == 'error'
        assert 'not found' in data['message'].lower()
    
    def test_health_check(self, client):
        """Test GET /health endpoint"""
        response = client.get('/health')
        assert response.status_code == 200
        
        data = json.loads(response.data)
        assert data['status'] == 'healthy'
        assert 'timestamp' in data
        assert 'inventory_count' in data

class TestExternalAPI:
    """Test cases for external API integration"""
    
    @patch('requests.get')
    def test_fetch_product_from_api_by_barcode_success(self, mock_get):
        """Test fetching product by barcode with successful API response"""
        # Mock successful API response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "status": 1,
            "product": {
                "product_name": "Test Product",
                "brands": "Test Brand",
                "code": "123456789",
                "categories": "Test Category",
                "ingredients_text": "Test ingredients",
                "nutrition_grades": "A",
                "image_url": "http://example.com/image.jpg",
                "nutriments": {"energy": 100}
            }
        }
        mock_get.return_value = mock_response
        
        result = fetch_product_from_api(barcode="123456789")
        
        assert result is not None
        assert result['product_name'] == "Test Product"
        assert result['brands'] == "Test Brand"
        assert result['barcode'] == "123456789"
        assert result['category'] == "Test Category"
    
    @patch('requests.get')
    def test_fetch_product_from_api_by_barcode_not_found(self, mock_get):
        """Test fetching product by barcode with no results"""
        # Mock API response with no product
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "status": 0,
            "product": None
        }
        mock_get.return_value = mock_response
        
        result = fetch_product_from_api(barcode="nonexistent")
        
        assert result is None
    
    @patch('requests.get')
    def test_fetch_product_from_api_by_name_success(self, mock_get):
        """Test fetching product by name with successful API response"""
        # Mock search response
        search_response = Mock()
        search_response.status_code = 200
        search_response.json.return_value = {
            "products": [{"code": "123456789"}]
        }
        
        # Mock product details response
        product_response = Mock()
        product_response.status_code = 200
        product_response.json.return_value = {
            "status": 1,
            "product": {
                "product_name": "Test Product",
                "brands": "Test Brand",
                "code": "123456789",
                "categories": "Test Category",
                "ingredients_text": "Test ingredients",
                "nutrition_grades": "A"
            }
        }
        
        mock_get.side_effect = [search_response, product_response]
        
        result = fetch_product_from_api(product_name="Test Product")
        
        assert result is not None
        assert result['product_name'] == "Test Product"
        assert result['brands'] == "Test Brand"
    
    @patch('requests.get')
    def test_fetch_product_from_api_network_error(self, mock_get):
        """Test fetching product with network error"""
        mock_get.side_effect = requests.exceptions.RequestException("Network error")
        
        result = fetch_product_from_api(barcode="123456789")
        
        assert result is None
    
    def test_fetch_external_product_endpoint_success(self, client):
        """Test POST /inventory/fetch-external endpoint"""
        with patch('app.fetch_product_from_api') as mock_fetch:
            mock_fetch.return_value = {
                "product_name": "External Product",
                "brands": "External Brand",
                "barcode": "987654321",
                "category": "External Category",
                "ingredients_text": "External ingredients",
                "nutrition_grade": "B"
            }
            
            data = {
                "barcode": "987654321",
                "auto_add": False
            }
            
            response = client.post('/inventory/fetch-external',
                                  data=json.dumps(data),
                                  content_type='application/json')
            
            assert response.status_code == 200
            response_data = json.loads(response.data)
            assert response_data['status'] == 'success'
            assert response_data['data']['product_name'] == "External Product"
    
    def test_fetch_external_product_endpoint_missing_params(self, client):
        """Test POST /inventory/fetch-external with missing parameters"""
        data = {}  # No barcode or product_name
        
        response = client.post('/inventory/fetch-external',
                              data=json.dumps(data),
                              content_type='application/json')
        
        assert response.status_code == 400
        response_data = json.loads(response.data)
        assert response_data['status'] == 'error'
        assert 'barcode or product_name must be provided' in response_data['message']
    
    def test_fetch_external_product_endpoint_with_auto_add(self, client):
        """Test POST /inventory/fetch-external with auto_add=True"""
        with patch('app.fetch_product_from_api') as mock_fetch:
            mock_fetch.return_value = {
                "product_name": "Auto Add Product",
                "brands": "Auto Add Brand",
                "barcode": "111222333",
                "category": "Auto Add Category",
                "ingredients_text": "Auto add ingredients",
                "nutrition_grade": "C"
            }
            
            data = {
                "barcode": "111222333",
                "auto_add": True,
                "price": 12.99,
                "stock_quantity": 5
            }
            
            response = client.post('/inventory/fetch-external',
                                  data=json.dumps(data),
                                  content_type='application/json')
            
            assert response.status_code == 200
            response_data = json.loads(response.data)
            assert response_data['status'] == 'success'
            assert 'inventory_item' in response_data
            assert response_data['inventory_item']['price'] == 12.99
            assert response_data['inventory_item']['stock_quantity'] == 5

class TestCLI:
    """Test cases for CLI functionality"""
    
    def test_cli_initialization(self):
        """Test CLI class initialization"""
        from cli import InventoryCLI
        
        cli = InventoryCLI("http://test-server:5000")
        assert cli.base_url == "http://test-server:5000"
        assert cli.session is not None
    
    @patch('requests.Session.get')
    def test_cli_make_request_success(self, mock_get):
        """Test CLI _make_request method with successful response"""
        from cli import InventoryCLI
        
        # Mock successful response
        mock_response = Mock()
        mock_response.json.return_value = {"status": "success", "data": []}
        mock_response.raise_for_status.return_value = None
        mock_get.return_value = mock_response
        
        cli = InventoryCLI()
        result = cli._make_request("GET", "/test")
        
        assert result["status"] == "success"
        mock_get.assert_called_once()
    
    @patch('requests.Session.get')
    def test_cli_make_request_connection_error(self, mock_get):
        """Test CLI _make_request method with connection error"""
        from cli import InventoryCLI
        
        mock_get.side_effect = requests.exceptions.ConnectionError()
        
        cli = InventoryCLI()
        result = cli._make_request("GET", "/test")
        
        assert result["status"] == "error"
        assert "Cannot connect to server" in result["message"]

if __name__ == "__main__":
    pytest.main([__file__, "-v"])
