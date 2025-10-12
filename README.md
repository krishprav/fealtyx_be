# Flask Student CRUD API with Ollama Integration

A REST API for managing student records with AI-powered summaries using Ollama.

## Features

- Full CRUD operations for student management
- Thread-safe in-memory storage
- Input validation and error handling
- AI-generated student summaries via Ollama
- Concurrent request handling

## Prerequisites

1. **Python 3.7+**
2. **Ollama installed and running**
   - Install from: https://github.com/ollama/ollama/blob/main/README.md#quickstart
   - Install Llama3 model: `ollama pull llama3`
   - Ensure Ollama is running on `http://localhost:11434`

## Setup

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Start the Flask server:**
   ```bash
   python app.py
   ```

3. **Server runs on:** `http://localhost:5000`

4. **Access Swagger UI:** `http://localhost:5000/apidocs`

## Testing

### Run Unit Tests
```bash
pytest
```

### Run Tests with Coverage
```bash
pytest --cov=app
```

### Run Specific Test Classes
```bash
pytest test_app.py::TestStudentCRUD
pytest test_app.py::TestOllamaIntegration
pytest test_app.py::TestConcurrency
```

## Interactive API Documentation

Visit `http://localhost:5000/apidocs` to access the interactive Swagger UI where you can:
- View all available endpoints
- Test API calls directly from the browser
- See request/response schemas
- Try out different parameters and see live responses

## API Endpoints

### 1. Create Student
**POST** `/students`

Create a new student with auto-assigned ID.

**Request Body:**
```json
{
    "name": "John Doe",
    "age": 20,
    "email": "john@example.com"
}
```

**Response:** `201 Created`
```json
{
    "id": 1,
    "name": "John Doe",
    "age": 20,
    "email": "john@example.com"
}
```

**Curl Example:**
```bash
curl -X POST http://localhost:5000/students \
  -H "Content-Type: application/json" \
  -d '{"name": "John Doe", "age": 20, "email": "john@example.com"}'
```

### 2. Get All Students
**GET** `/students`

Retrieve all students.

**Response:** `200 OK`
```json
[
    {
        "id": 1,
        "name": "John Doe",
        "age": 20,
        "email": "john@example.com"
    }
]
```

**Curl Example:**
```bash
curl http://localhost:5000/students
```

### 3. Get Student by ID
**GET** `/students/{id}`

Retrieve a specific student by ID.

**Response:** `200 OK`
```json
{
    "id": 1,
    "name": "John Doe",
    "age": 20,
    "email": "john@example.com"
}
```

**Curl Example:**
```bash
curl http://localhost:5000/students/1
```

### 4. Update Student
**PUT** `/students/{id}`

Update an existing student. All fields are required.

**Request Body:**
```json
{
    "name": "Jane Smith",
    "age": 22,
    "email": "jane@example.com"
}
```

**Response:** `200 OK`
```json
{
    "id": 1,
    "name": "Jane Smith",
    "age": 22,
    "email": "jane@example.com"
}
```

**Curl Example:**
```bash
curl -X PUT http://localhost:5000/students/1 \
  -H "Content-Type: application/json" \
  -d '{"name": "Jane Smith", "age": 22, "email": "jane@example.com"}'
```

### 5. Delete Student
**DELETE** `/students/{id}`

Delete a student by ID.

**Response:** `200 OK`
```json
{
    "message": "Student Jane Smith deleted successfully"
}
```

**Curl Example:**
```bash
curl -X DELETE http://localhost:5000/students/1
```

### 6. Generate Student Summary
**GET** `/students/{id}/summary`

Generate an AI summary of a student's profile using Ollama.

**Response:** `200 OK`
```json
{
    "summary": "John Doe is a 20-year-old student with the email john@example.com. This appears to be a young adult in their early twenties who is likely pursuing education or training."
}
```

**Curl Example:**
```bash
curl http://localhost:5000/students/1/summary
```

## Error Responses

### 400 Bad Request
```json
{
    "error": "Missing required field: name"
}
```

### 404 Not Found
```json
{
    "error": "Student not found"
}
```

### 500 Server Error
```json
{
    "error": "Cannot connect to Ollama. Make sure Ollama is running on localhost:11434"
}
```

## Testing Examples

### Create Multiple Students
```bash
# Create first student
curl -X POST http://localhost:5000/students \
  -H "Content-Type: application/json" \
  -d '{"name": "Alice Johnson", "age": 19, "email": "alice@university.edu"}'

# Create second student
curl -X POST http://localhost:5000/students \
  -H "Content-Type: application/json" \
  -d '{"name": "Bob Wilson", "age": 21, "email": "bob@university.edu"}'
```

### Test Error Cases
```bash
# Invalid age
curl -X POST http://localhost:5000/students \
  -H "Content-Type: application/json" \
  -d '{"name": "Test", "age": -5, "email": "test@example.com"}'

# Missing field
curl -X POST http://localhost:5000/students \
  -H "Content-Type: application/json" \
  -d '{"name": "Test", "age": 20}'

# Invalid email format
curl -X POST http://localhost:5000/students \
  -H "Content-Type: application/json" \
  -d '{"name": "Test", "age": 20, "email": "invalid-email"}'

# Non-existent student
curl http://localhost:5000/students/999
```

### Complete Workflow Test
```bash
# 1. Create a student
curl -X POST http://localhost:5000/students \
  -H "Content-Type: application/json" \
  -d '{"name": "Emma Davis", "age": 23, "email": "emma@example.com"}'

# 2. Get all students
curl http://localhost:5000/students

# 3. Get specific student
curl http://localhost:5000/students/1

# 4. Update student
curl -X PUT http://localhost:5000/students/1 \
  -H "Content-Type: application/json" \
  -d '{"name": "Emma Davis", "age": 24, "email": "emma.davis@example.com"}'

# 5. Generate summary
curl http://localhost:5000/students/1/summary

# 6. Delete student
curl -X DELETE http://localhost:5000/students/1
```

## Validation Rules

- **Name**: Non-empty string
- **Age**: Positive integer
- **Email**: Must contain '@' and '.' characters
- All fields are required for POST and PUT operations

## Thread Safety

The API uses `threading.Lock` to ensure thread-safe operations on the in-memory student storage, allowing concurrent requests without data corruption.

## Ollama Integration

The API integrates with Ollama running locally to generate AI summaries. Ensure:
1. Ollama is installed and running
2. Llama3 model is pulled: `ollama pull llama3`
3. Ollama API is accessible at `http://localhost:11434`

## Deployment

### Live Demo
- **Demo URL**: [Your deployed URL here]
- **GitHub Repository**: [Your GitHub repo link here]
- **Demo Video**: [Link to your demo video]

### Deployment on Render

1. **Connect GitHub Repository**
   - Go to [Render.com](https://render.com)
   - Sign up/Login with GitHub
   - Click "New" → "Web Service"
   - Connect your GitHub repository

2. **Configure Render Service**
   - **Build Command**: `pip install -r requirements.txt`
   - **Start Command**: `python app.py`
   - **Environment**: Python 3
   - **Plan**: Free tier available

3. **Environment Variables** (if needed)
   - No special environment variables required for basic functionality
   - Ollama integration requires local setup

### Local Development
```bash
# Clone the repository
git clone [your-github-repo-url]
cd fealtyx-student-api

# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py
```

## Project Features

✅ **Complete CRUD Operations** - Create, Read, Update, Delete students
✅ **Thread-Safe Storage** - Handles concurrent requests safely
✅ **Input Validation** - Comprehensive data validation
✅ **Error Handling** - Proper HTTP status codes and error messages
✅ **AI Integration** - Ollama-powered student summaries
✅ **Comprehensive Testing** - 25 unit tests with 100% pass rate
✅ **Production Ready** - Clean code, proper documentation
