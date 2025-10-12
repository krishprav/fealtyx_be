"""Student API routes."""

from flask import Blueprint, request, jsonify
from services.student_service import student_service
from services.ollama_service import ollama_service
from models.student import Student

# Create blueprint
student_bp = Blueprint('students', __name__, url_prefix='/students')


@student_bp.route('', methods=['POST'])
def create_student():
    """Create a new student.
    ---
    tags:
      - Students
    parameters:
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - name
            - age
            - email
          properties:
            name:
              type: string
              description: Student's full name
              example: "John Doe"
            age:
              type: integer
              description: Student's age (must be positive)
              example: 20
            email:
              type: string
              description: Student's email address
              example: "john@example.com"
    responses:
      201:
        description: Student created successfully
        schema:
          type: object
          properties:
            id:
              type: integer
              example: 1
            name:
              type: string
              example: "John Doe"
            age:
              type: integer
              example: 20
            email:
              type: string
              example: "john@example.com"
      400:
        description: Invalid input data
        schema:
          type: object
          properties:
            error:
              type: string
              example: "Missing required field: name"
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Request body must be JSON"}), 400
        
        student, error = student_service.create_student(data)
        if error:
            return jsonify({"error": error}), 400
        
        return jsonify(student.to_dict()), 201
    
    except Exception as e:
        return jsonify({"error": "Invalid JSON or server error"}), 400


@student_bp.route('', methods=['GET'])
def get_all_students():
    """Get all students.
    ---
    tags:
      - Students
    responses:
      200:
        description: List of all students
        schema:
          type: array
          items:
            type: object
            properties:
              id:
                type: integer
                example: 1
              name:
                type: string
                example: "John Doe"
              age:
                type: integer
                example: 20
              email:
                type: string
                example: "john@example.com"
    """
    students = student_service.get_all_students()
    return jsonify([student.to_dict() for student in students])


@student_bp.route('/<int:student_id>', methods=['GET'])
def get_student(student_id):
    """Get a student by ID.
    ---
    tags:
      - Students
    parameters:
      - in: path
        name: student_id
        type: integer
        required: true
        description: The student ID
        example: 1
    responses:
      200:
        description: Student found
        schema:
          type: object
          properties:
            id:
              type: integer
              example: 1
            name:
              type: string
              example: "John Doe"
            age:
              type: integer
              example: 20
            email:
              type: string
              example: "john@example.com"
      404:
        description: Student not found
        schema:
          type: object
          properties:
            error:
              type: string
              example: "Student not found"
    """
    student = student_service.get_student_by_id(student_id)
    if not student:
        return jsonify({"error": "Student not found"}), 404
    
    return jsonify(student.to_dict())


@student_bp.route('/<int:student_id>', methods=['PUT'])
def update_student(student_id):
    """Update a student by ID.
    ---
    tags:
      - Students
    parameters:
      - in: path
        name: student_id
        type: integer
        required: true
        description: The student ID
        example: 1
      - in: body
        name: body
        required: true
        schema:
          type: object
          required:
            - name
            - age
            - email
          properties:
            name:
              type: string
              description: Student's full name
              example: "Jane Smith"
            age:
              type: integer
              description: Student's age (must be positive)
              example: 22
            email:
              type: string
              description: Student's email address
              example: "jane@example.com"
    responses:
      200:
        description: Student updated successfully
        schema:
          type: object
          properties:
            id:
              type: integer
              example: 1
            name:
              type: string
              example: "Jane Smith"
            age:
              type: integer
              example: 22
            email:
              type: string
              example: "jane@example.com"
      404:
        description: Student not found
        schema:
          type: object
          properties:
            error:
              type: string
              example: "Student not found"
      400:
        description: Invalid input data
        schema:
          type: object
          properties:
            error:
              type: string
              example: "Missing required field: name"
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "Request body must be JSON"}), 400
        
        student, error = student_service.update_student(student_id, data)
        if error:
            return jsonify({"error": error}), 404 if error == "Student not found" else 400
        
        return jsonify(student.to_dict())
    
    except Exception as e:
        return jsonify({"error": "Invalid JSON or server error"}), 400


@student_bp.route('/<int:student_id>', methods=['DELETE'])
def delete_student(student_id):
    """Delete a student by ID.
    ---
    tags:
      - Students
    parameters:
      - in: path
        name: student_id
        type: integer
        required: true
        description: The student ID
        example: 1
    responses:
      200:
        description: Student deleted successfully
        schema:
          type: object
          properties:
            message:
              type: string
              example: "Student John Doe deleted successfully"
      404:
        description: Student not found
        schema:
          type: object
          properties:
            error:
              type: string
              example: "Student not found"
    """
    student, error = student_service.delete_student(student_id)
    if error:
        return jsonify({"error": error}), 404
    
    return jsonify({"message": f"Student {student.name} deleted successfully"})


@student_bp.route('/<int:student_id>/summary', methods=['GET'])
def generate_summary(student_id):
    """Generate AI summary for a student using Ollama.
    ---
    tags:
      - Students
    parameters:
      - in: path
        name: student_id
        type: integer
        required: true
        description: The student ID
        example: 1
    responses:
      200:
        description: AI summary generated successfully
        schema:
          type: object
          properties:
            summary:
              type: string
              example: "John Doe is a 20-year-old student with the email john@example.com. This appears to be a young adult in their early twenties who is likely pursuing education or training."
      404:
        description: Student not found
        schema:
          type: object
          properties:
            error:
              type: string
              example: "Student not found"
      500:
        description: Ollama connection error
        schema:
          type: object
          properties:
            error:
              type: string
              example: "Cannot connect to Ollama. Make sure Ollama is running on localhost:11434"
    """
    student = student_service.get_student_by_id(student_id)
    if not student:
        return jsonify({"error": "Student not found"}), 404
    
    summary, error = ollama_service.generate_student_summary(student)
    if error:
        return jsonify({"error": error}), 500
    
    return jsonify({"summary": summary})
