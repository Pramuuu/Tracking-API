# Sample Tracking API

A comprehensive backend API system for managing biological sample logistics between hospitals and labs. Built with FastAPI, SQLAlchemy, and PostgreSQL.

## 🚀 Features

### Core Requirements ✅
- **Add new sample** - Create and schedule sample pickups
- **Mark sample collected** - Update sample status when collected by agents
- **Fetch samples for an agent** - Get assigned samples for specific agents
- **Authentication** - JWT-based authentication with role-based access control

### Additional Features 🎯
- **Delay Reporting** - Agents can report delays with reasons and estimated time
- **Hospital Management** - Complete hospital registration and management
- **Sample Statistics** - Real-time statistics and reporting
- **Collection Tracking** - Full lifecycle tracking from scheduling to delivery
- **Role-based Access Control** - Admin, Agent, and Hospital Staff roles

## 🏗️ Architecture

### Database Schema
- **Users** - Authentication and role management
- **Hospitals** - Hospital information and contact details
- **Samples** - Sample details with status tracking
- **SampleCollections** - Collection and delivery tracking
- **DelayReports** - Delay reporting and resolution

### API Structure
```
/api/v1/
├── /auth/          # Authentication endpoints
├── /samples/       # Sample management
├── /collections/   # Collection tracking
├── /delays/        # Delay reporting
└── /hospitals/     # Hospital management
```

## 🛠️ Technology Stack

- **Framework**: FastAPI
- **Database**: PostgreSQL with SQLAlchemy ORM
- **Authentication**: JWT with bcrypt password hashing
- **Validation**: Pydantic models
- **Documentation**: Auto-generated OpenAPI/Swagger docs
- **Migrations**: Alembic

## 📋 Prerequisites

- Python 3.8+
- PostgreSQL
- pip

## 🚀 Installation & Setup

### 1. Clone the Repository
```bash
git clone <repository-url>
cd sample-tracking-api
```

### 2. Create Virtual Environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Environment Configuration
```bash
cp env.example .env
# Edit .env with your database and JWT settings
```

### 5. Database Setup
```bash
# Create PostgreSQL database
createdb sample_tracking

# Run migrations (if using Alembic)
alembic upgrade head
```

### 6. Run the Application
```bash
# Development
uvicorn app.main:app --reload

# Production
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

## 📚 API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## 🔐 Authentication

### User Roles
1. **Admin** - Full access to all endpoints
2. **Agent** - Sample collection and delivery operations
3. **Hospital Staff** - Sample creation and hospital management

### Getting Started
1. Register a user: `POST /api/v1/auth/register`
2. Login: `POST /api/v1/auth/login`
3. Use the returned JWT token in Authorization header: `Bearer <token>`

## 📖 API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login and get JWT token
- `GET /api/v1/auth/me` - Get current user info

### Samples
- `POST /api/v1/samples/` - Add new sample
- `GET /api/v1/samples/` - Get all samples
- `GET /api/v1/samples/{id}` - Get specific sample
- `PUT /api/v1/samples/{id}` - Update sample
- `GET /api/v1/samples/agent/me/samples` - Get agent's samples
- `GET /api/v1/samples/statistics/overview` - Get sample statistics

### Collections
- `POST /api/v1/collections/mark-collected` - Mark sample as collected
- `POST /api/v1/collections/mark-delivered` - Mark sample as delivered
- `GET /api/v1/collections/agent/me` - Get agent's collections

### Delays
- `POST /api/v1/delays/report` - Report a delay
- `GET /api/v1/delays/active` - Get active delays
- `POST /api/v1/delays/{id}/resolve` - Resolve delay

### Hospitals
- `POST /api/v1/hospitals/` - Create new hospital
- `GET /api/v1/hospitals/` - Get all hospitals
- `GET /api/v1/hospitals/{id}` - Get specific hospital

## 🧪 Testing

### Sample API Usage

#### 1. Register an Admin User
```bash
curl -X POST "http://localhost:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "admin@example.com",
    "username": "admin",
    "password": "admin123",
    "full_name": "Admin User",
    "role": "admin"
  }'
```

#### 2. Login and Get Token
```bash
curl -X POST "http://localhost:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=admin&password=admin123"
```

#### 3. Create a Hospital
```bash
curl -X POST "http://localhost:8000/api/v1/hospitals/" \
  -H "Authorization: Bearer <your-token>" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "City General Hospital",
    "address": "123 Main St, City",
    "contact_person": "Dr. Smith",
    "contact_phone": "+1234567890",
    "contact_email": "contact@cityhospital.com"
  }'
```

#### 4. Add a Sample
```bash
curl -X POST "http://localhost:8000/api/v1/samples/" \
  -H "Authorization: Bearer <your-token>" \
  -H "Content-Type: application/json" \
  -d '{
    "patient_name": "John Doe",
    "sample_type": "Blood",
    "priority": "normal",
    "scheduled_pickup_time": "2024-01-15T10:00:00Z",
    "hospital_id": 1
  }'
```

## 🔧 Configuration

### Environment Variables
- `DATABASE_URL` - PostgreSQL connection string
- `SECRET_KEY` - JWT secret key
- `ALGORITHM` - JWT algorithm (default: HS256)
- `ACCESS_TOKEN_EXPIRE_MINUTES` - Token expiration time

### Database Configuration
The system uses PostgreSQL with the following default configuration:
- Database: `sample_tracking`
- Host: `localhost`
- Port: `5432`

## 📊 Sample Status Flow

1. **SCHEDULED** - Sample is created and scheduled for pickup
2. **IN_TRANSIT** - Agent is en route to collect
3. **COLLECTED** - Sample has been collected by agent
4. **DELIVERED** - Sample delivered to lab
5. **DELAYED** - Collection/delivery delayed
6. **CANCELLED** - Sample collection cancelled

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License.

## 🆘 Support

For support and questions, please open an issue in the repository. 