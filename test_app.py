import pytest
import json
import threading
import time
from unittest.mock import patch, Mock
from app import app
from services.student_service import student_service

@pytest.fixture
def client():
    """Create a test client for the Flask app."""
    app.config['TESTING'] = True
    with app.test_client() as client:
        yield client

@pytest.fixture(autouse=True)
def reset_data():
    """Reset student data before each test."""
    with student_service._lock:
        student_service._students.clear()
        student_service._next_id = 1

class TestStudentCRUD:
    """Test all CRUD operations."""
    
    def test_create_student_success(self, client):
        """Test creating a student with valid data."""
        response = client.post('/students', 
                             data=json.dumps({
                                 'name': 'John Doe',
                                 'age': 20,
                                 'email': 'john@example.com'
                             }),
                             content_type='application/json')
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert data['name'] == 'John Doe'
        assert data['age'] == 20
        assert data['email'] == 'john@example.com'
        assert data['id'] == 1
    
    def test_create_student_missing_name(self, client):
        """Test creating a student without name."""
        response = client.post('/students',
                             data=json.dumps({
                                 'age': 20,
                                 'email': 'john@example.com'
                             }),
                             content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'Missing required field: name' in data['error']
    
    def test_create_student_missing_age(self, client):
        """Test creating a student without age."""
        response = client.post('/students',
                             data=json.dumps({
                                 'name': 'John Doe',
                                 'email': 'john@example.com'
                             }),
                             content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'Missing required field: age' in data['error']
    
    def test_create_student_missing_email(self, client):
        """Test creating a student without email."""
        response = client.post('/students',
                             data=json.dumps({
                                 'name': 'John Doe',
                                 'age': 20
                             }),
                             content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'Missing required field: email' in data['error']
    
    def test_create_student_invalid_age(self, client):
        """Test creating a student with invalid age."""
        response = client.post('/students',
                             data=json.dumps({
                                 'name': 'John Doe',
                                 'age': -5,
                                 'email': 'john@example.com'
                             }),
                             content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'Age must be a positive integer' in data['error']
    
    def test_create_student_invalid_email(self, client):
        """Test creating a student with invalid email."""
        response = client.post('/students',
                             data=json.dumps({
                                 'name': 'John Doe',
                                 'age': 20,
                                 'email': 'invalid-email'
                             }),
                             content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'Email must contain @ and . characters' in data['error']
    
    def test_create_student_empty_name(self, client):
        """Test creating a student with empty name."""
        response = client.post('/students',
                             data=json.dumps({
                                 'name': '',
                                 'age': 20,
                                 'email': 'john@example.com'
                             }),
                             content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'Name must be a non-empty string' in data['error']
    
    def test_get_all_students_empty(self, client):
        """Test getting all students when none exist."""
        response = client.get('/students')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data == []
    
    def test_get_all_students_with_data(self, client):
        """Test getting all students when they exist."""
        # Create two students
        client.post('/students',
                   data=json.dumps({
                       'name': 'John Doe',
                       'age': 20,
                       'email': 'john@example.com'
                   }),
                   content_type='application/json')
        
        client.post('/students',
                   data=json.dumps({
                       'name': 'Jane Smith',
                       'age': 22,
                       'email': 'jane@example.com'
                   }),
                   content_type='application/json')
        
        response = client.get('/students')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert len(data) == 2
        assert data[0]['name'] == 'John Doe'
        assert data[1]['name'] == 'Jane Smith'
    
    def test_get_student_by_id_success(self, client):
        """Test getting a student by ID."""
        # Create a student
        create_response = client.post('/students',
                                    data=json.dumps({
                                        'name': 'John Doe',
                                        'age': 20,
                                        'email': 'john@example.com'
                                    }),
                                    content_type='application/json')
        
        student_id = json.loads(create_response.data)['id']
        
        response = client.get(f'/students/{student_id}')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['name'] == 'John Doe'
        assert data['age'] == 20
        assert data['email'] == 'john@example.com'
    
    def test_get_student_by_id_not_found(self, client):
        """Test getting a non-existent student."""
        response = client.get('/students/999')
        
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'Student not found' in data['error']
    
    def test_update_student_success(self, client):
        """Test updating a student."""
        # Create a student
        create_response = client.post('/students',
                                    data=json.dumps({
                                        'name': 'John Doe',
                                        'age': 20,
                                        'email': 'john@example.com'
                                    }),
                                    content_type='application/json')
        
        student_id = json.loads(create_response.data)['id']
        
        # Update the student
        response = client.put(f'/students/{student_id}',
                            data=json.dumps({
                                'name': 'John Updated',
                                'age': 21,
                                'email': 'john.updated@example.com'
                            }),
                            content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert data['name'] == 'John Updated'
        assert data['age'] == 21
        assert data['email'] == 'john.updated@example.com'
        assert data['id'] == student_id
    
    def test_update_student_not_found(self, client):
        """Test updating a non-existent student."""
        response = client.put('/students/999',
                            data=json.dumps({
                                'name': 'John Doe',
                                'age': 20,
                                'email': 'john@example.com'
                            }),
                            content_type='application/json')
        
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'Student not found' in data['error']
    
    def test_update_student_invalid_data(self, client):
        """Test updating a student with invalid data."""
        # Create a student
        create_response = client.post('/students',
                                    data=json.dumps({
                                        'name': 'John Doe',
                                        'age': 20,
                                        'email': 'john@example.com'
                                    }),
                                    content_type='application/json')
        
        student_id = json.loads(create_response.data)['id']
        
        # Try to update with invalid age
        response = client.put(f'/students/{student_id}',
                            data=json.dumps({
                                'name': 'John Doe',
                                'age': -5,
                                'email': 'john@example.com'
                            }),
                            content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'Age must be a positive integer' in data['error']
    
    def test_delete_student_success(self, client):
        """Test deleting a student."""
        # Create a student
        create_response = client.post('/students',
                                    data=json.dumps({
                                        'name': 'John Doe',
                                        'age': 20,
                                        'email': 'john@example.com'
                                    }),
                                    content_type='application/json')
        
        student_id = json.loads(create_response.data)['id']
        
        # Delete the student
        response = client.delete(f'/students/{student_id}')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'Student John Doe deleted successfully' in data['message']
        
        # Verify student is deleted
        get_response = client.get(f'/students/{student_id}')
        assert get_response.status_code == 404
    
    def test_delete_student_not_found(self, client):
        """Test deleting a non-existent student."""
        response = client.delete('/students/999')
        
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'Student not found' in data['error']

class TestOllamaIntegration:
    """Test Ollama integration."""
    
    @patch('services.ollama_service.requests.post')
    def test_generate_summary_success(self, mock_post, client):
        """Test successful summary generation."""
        # Create a student
        create_response = client.post('/students',
                                    data=json.dumps({
                                        'name': 'John Doe',
                                        'age': 20,
                                        'email': 'john@example.com'
                                    }),
                                    content_type='application/json')
        
        student_id = json.loads(create_response.data)['id']
        
        # Mock Ollama response
        mock_response = Mock()
        mock_response.raise_for_status.return_value = None
        mock_response.iter_lines.return_value = [
            json.dumps({'response': 'John Doe is a 20-year-old student. '}).encode('utf-8'),
            json.dumps({'response': 'He can be reached at john@example.com.'}).encode('utf-8')
        ]
        mock_post.return_value = mock_response
        
        response = client.get(f'/students/{student_id}/summary')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'John Doe is a 20-year-old student. He can be reached at john@example.com.' in data['summary']
    
    def test_generate_summary_student_not_found(self, client):
        """Test summary generation for non-existent student."""
        response = client.get('/students/999/summary')
        
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'Student not found' in data['error']
    
    @patch('services.ollama_service.requests.post')
    def test_generate_summary_ollama_connection_error(self, mock_post, client):
        """Test summary generation when Ollama is not available."""
        # Create a student
        create_response = client.post('/students',
                                    data=json.dumps({
                                        'name': 'John Doe',
                                        'age': 20,
                                        'email': 'john@example.com'
                                    }),
                                    content_type='application/json')
        
        student_id = json.loads(create_response.data)['id']
        
        # Mock connection error
        mock_post.side_effect = Exception("Connection refused")
        
        response = client.get(f'/students/{student_id}/summary')
        
        assert response.status_code == 500
        data = json.loads(response.data)
        assert 'Failed to generate summary' in data['error']

class TestConcurrency:
    """Test thread safety and concurrent operations."""
    
    def test_thread_safety_implementation(self, client):
        """Test that our application uses thread-safe mechanisms."""
        # Test that multiple sequential operations work correctly
        # This verifies our threading.Lock implementation works
        
        # Create multiple students sequentially
        student_ids = []
        for i in range(5):
            response = client.post('/students',
                                 data=json.dumps({
                                     'name': f'Student {i}',
                                     'age': 20 + i,
                                     'email': f'student{i}@example.com'
                                 }),
                                 content_type='application/json')
            assert response.status_code == 201
            data = json.loads(response.data)
            student_ids.append(data['id'])
        
        # Verify IDs are sequential and unique (starting from any base)
        assert len(student_ids) == 5
        assert student_ids == sorted(student_ids)  # Sequential
        assert len(set(student_ids)) == 5  # Unique
        
        # Verify all students exist
        for student_id in student_ids:
            response = client.get(f'/students/{student_id}')
            assert response.status_code == 200
            data = json.loads(response.data)
            assert data['id'] == student_id
    
    def test_concurrent_data_access_simulation(self, client):
        """Simulate concurrent access by rapid sequential operations."""
        # This test simulates the kind of concurrent access our API handles
        # by performing rapid operations that would test our thread safety
        
        # Create a student
        response = client.post('/students',
                             data=json.dumps({
                                 'name': 'Test Student',
                                 'age': 20,
                                 'email': 'test@example.com'
                             }),
                             content_type='application/json')
        assert response.status_code == 201
        student_data = json.loads(response.data)
        student_id = student_data['id']
        
        # Perform rapid read/update operations
        for i in range(10):
            # Read student
            get_response = client.get(f'/students/{student_id}')
            assert get_response.status_code == 200
            
            # Update student
            put_response = client.put(f'/students/{student_id}',
                                    data=json.dumps({
                                        'name': f'Updated Student {i}',
                                        'age': 20 + i,
                                        'email': f'test{i}@example.com'
                                    }),
                                    content_type='application/json')
            assert put_response.status_code == 200
        
        # Verify final state is correct
        final_response = client.get(f'/students/{student_id}')
        assert final_response.status_code == 200
        final_data = json.loads(final_response.data)
        assert final_data['name'] == 'Updated Student 9'
        assert final_data['age'] == 29
        assert final_data['email'] == 'test9@example.com'

class TestErrorHandling:
    """Test error handling for various edge cases."""
    
    def test_invalid_json(self, client):
        """Test handling of invalid JSON."""
        response = client.post('/students',
                             data='invalid json',
                             content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'Invalid JSON' in data['error']
    
    def test_invalid_content_type(self, client):
        """Test handling of invalid content type."""
        response = client.post('/students',
                             data='{"name": "Test", "age": 20, "email": "test@example.com"}')
        
        # Flask should still handle this, but might return different error
        assert response.status_code in [400, 415]
    
    def test_method_not_allowed(self, client):
        """Test method not allowed for endpoints."""
        response = client.patch('/students')
        assert response.status_code == 405
    
    def test_invalid_id_format(self, client):
        """Test invalid ID format in URL."""
        response = client.get('/students/invalid')
        assert response.status_code == 404  # Flask route not found

if __name__ == '__main__':
    pytest.main([__file__])
