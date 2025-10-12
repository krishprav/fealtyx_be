"""Student data model and validation."""

from typing import Dict, Any, Optional
from dataclasses import dataclass
import re


@dataclass
class Student:
    """Student data model."""
    id: int
    name: str
    age: int
    email: str
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert student to dictionary."""
        return {
            'id': self.id,
            'name': self.name,
            'age': self.age,
            'email': self.email
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Student':
        """Create student from dictionary."""
        return cls(
            id=data['id'],
            name=data['name'],
            age=data['age'],
            email=data['email']
        )


class StudentValidator:
    """Student data validation."""
    
    @staticmethod
    def validate_student_data(data: Dict[str, Any]) -> Optional[str]:
        """Validate student data and return error message if invalid."""
        if not isinstance(data, dict):
            return "Request body must be JSON"
        
        # Check required fields
        required_fields = ['name', 'age', 'email']
        for field in required_fields:
            if field not in data:
                return f"Missing required field: {field}"
        
        # Validate name
        if not isinstance(data['name'], str) or not data['name'].strip():
            return "Name must be a non-empty string"
        
        # Validate age
        if not isinstance(data['age'], int) or data['age'] <= 0:
            return "Age must be a positive integer"
        
        # Validate email
        if not isinstance(data['email'], str):
            return "Email must be a string"
        
        email = data['email'].strip()
        if not StudentValidator._is_valid_email(email):
            return "Email must contain @ and . characters"
        
        return None
    
    @staticmethod
    def _is_valid_email(email: str) -> bool:
        """Basic email validation."""
        return '@' in email and '.' in email
    
    @staticmethod
    def sanitize_data(data: Dict[str, Any]) -> Dict[str, Any]:
        """Sanitize input data."""
        return {
            'name': data['name'].strip(),
            'age': data['age'],
            'email': data['email'].strip()
        }
