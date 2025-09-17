import pytest
import json

class TestTrainAPI:
    def test_get_trains_empty(self, client):
        """Test getting trains when none exist"""
        response = client.get('/api/trains')
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['trains'] == []
    
    def test_create_train(self, client):
        """Test creating a new train"""
        train_data = {
            'train_number': 'TEST123',
            'name': 'Test Express Train',
            'train_type': 'EXPRESS',
            'priority': 'HIGH',
            'max_speed': 140
        }
        
        response = client.post('/api/trains', 
                             data=json.dumps(train_data),
                             content_type='application/json')
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['train_number'] == 'TEST123'
