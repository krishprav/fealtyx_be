"""Student business logic service."""

import threading
from typing import Dict, List, Optional
from models.student import Student, StudentValidator


class StudentService:
    """Service for student business logic."""
    
    def __init__(self):
        self._students: Dict[int, Student] = {}
        self._next_id = 1
        self._lock = threading.Lock()
    
    def create_student(self, data: Dict[str, any]) -> tuple[Optional[Student], Optional[str]]:
        """Create a new student."""
        # Validate input
        error = StudentValidator.validate_student_data(data)
        if error:
            return None, error
        
        # Sanitize data
        sanitized_data = StudentValidator.sanitize_data(data)
        
        with self._lock:
            student = Student(
                id=self._next_id,
                name=sanitized_data['name'],
                age=sanitized_data['age'],
                email=sanitized_data['email']
            )
            self._students[self._next_id] = student
            self._next_id += 1
        
        return student, None
    
    def get_all_students(self) -> List[Student]:
        """Get all students."""
        with self._lock:
            return list(self._students.values())
    
    def get_student_by_id(self, student_id: int) -> Optional[Student]:
        """Get student by ID."""
        with self._lock:
            return self._students.get(student_id)
    
    def update_student(self, student_id: int, data: Dict[str, any]) -> tuple[Optional[Student], Optional[str]]:
        """Update a student."""
        # Validate input
        error = StudentValidator.validate_student_data(data)
        if error:
            return None, error
        
        # Sanitize data
        sanitized_data = StudentValidator.sanitize_data(data)
        
        with self._lock:
            if student_id not in self._students:
                return None, "Student not found"
            
            student = Student(
                id=student_id,
                name=sanitized_data['name'],
                age=sanitized_data['age'],
                email=sanitized_data['email']
            )
            self._students[student_id] = student
        
        return student, None
    
    def delete_student(self, student_id: int) -> tuple[Optional[Student], Optional[str]]:
        """Delete a student."""
        with self._lock:
            if student_id not in self._students:
                return None, "Student not found"
            
            student = self._students.pop(student_id)
        
        return student, None
    
    def student_exists(self, student_id: int) -> bool:
        """Check if student exists."""
        with self._lock:
            return student_id in self._students


# Global service instance
student_service = StudentService()
