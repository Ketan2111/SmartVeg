<div align="center">

# 🌱 SmartVeg

### AI-Driven Smart Vegetable Waste Collection & Resource Recovery Management System

**Transforming Vegetable Waste into Sustainable Resources through Artificial Intelligence, Intelligent Logistics and Digital Innovation.**

![Next.js](https://img.shields.io/badge/Next.js-14-000000?style=for-the-badge&logo=nextdotjs)
![React](https://img.shields.io/badge/React-18-61DAFB?style=for-the-badge&logo=react&logoColor=black)
![TypeScript](https://img.shields.io/badge/TypeScript-3178C6?style=for-the-badge&logo=typescript&logoColor=white)
![Python](https://img.shields.io/badge/Python-3.11-3776AB?style=for-the-badge&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)
![MongoDB](https://img.shields.io/badge/MongoDB-47A248?style=for-the-badge&logo=mongodb&logoColor=white)
![PyTorch](https://img.shields.io/badge/PyTorch-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white)
![Firebase](https://img.shields.io/badge/Firebase-FFCA28?style=for-the-badge&logo=firebase&logoColor=black)
![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)
![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white)

---

**🌿 Sustainable Waste Management | 🤖 Artificial Intelligence | 🚚 Intelligent Logistics | 📊 Data Analytics**

[Overview](#-project-overview) •
[Features](#-key-features) •
[Architecture](#-system-architecture) •
[Installation](#-installation--setup) •
[API](#-api-documentation) •
[Deployment](#-deployment)

</div>

---

## 📌 Project Overview

**SmartVeg** is an AI-driven, full-stack waste management platform designed to transform the traditional vegetable waste collection process into an intelligent, transparent and sustainable digital ecosystem.

The platform connects vegetable market distributors, collection drivers, market administrators and processing facility operators through a centralized system that manages the complete lifecycle of vegetable waste — from initial waste submission to resource recovery.

By integrating Artificial Intelligence, Machine Learning, intelligent route optimization, real-time workflow tracking and data analytics, SmartVeg aims to reduce operational inefficiencies and support a circular economy.

Collected vegetable waste can be converted into valuable resources such as:

- Organic compost
- Biogas
- Organic fertilizers
- Other reusable organic resources

> **Our Vision:** Transform vegetable waste from an environmental challenge into a valuable resource through intelligent technology.

---

## 🚨 Problem Statement

Traditional vegetable waste management systems face several challenges:

- Lack of a centralized waste collection platform.
- Inefficient collection routes and transportation planning.
- Manual waste identification and classification.
- Limited transparency between distributors and processing facilities.
- Improper disposal of organic waste.
- Lack of reliable waste tracking and analytics.
- Inefficient utilization of recoverable organic resources.
- Difficulty in monitoring collection and processing operations.

SmartVeg addresses these challenges through an integrated digital platform powered by modern web technologies and artificial intelligence.

---

## 💡 Proposed Solution

SmartVeg provides an end-to-end waste management ecosystem that combines:

| Solution | Purpose |
| :--- | :--- |
| 🤖 AI Waste Classification | Assist in identifying vegetable waste through images |
| 🚚 Intelligent Route Optimization | Generate capacity-aware collection routes |
| 📍 Geographic Mapping | Visualize markets, collection points and facilities |
| 📊 Data Analytics | Monitor waste collection and processing performance |
| 🔐 Secure Authentication | Protect user accounts and role-specific operations |
| ♻️ Resource Recovery | Track the conversion of waste into useful resources |
| 💬 AI Chatbot | Provide intelligent assistance throughout the platform |
| 📋 Digital Workflow | Maintain a traceable waste management lifecycle |

---

## ✨ Key Features

### 🤖 1. AI-Powered Waste Classification

- Image-based vegetable waste classification.
- PyTorch-based image classification architecture.
- Image processing using OpenCV and Torchvision.
- Integration with waste submission workflows.
- Support for trained machine learning models.
- Clearly labelled demonstration mode when a trained model is unavailable.

### 🚚 2. Intelligent Route Optimization

- Capacitated Vehicle Routing Problem (CVRP).
- Google OR-Tools optimization engine.
- Vehicle capacity-aware waste collection planning.
- Optimized collection point sequencing.
- Integration with OSRM routing services.
- Interactive route visualization.
- Clearly labelled simulated routing when applicable.

### 📊 3. Advanced Analytics Dashboard

- Total waste submitted and collected.
- Waste processing statistics.
- Collection performance monitoring.
- Resource recovery analytics.
- Market-level waste insights.
- Interactive charts and visualizations.
- Database-driven dashboard statistics.
- Report generation and export.

### 📍 4. Interactive Geographic Mapping

- OpenStreetMap integration.
- React Leaflet interactive maps.
- Collection point visualization.
- Market and processing facility locations.
- Collection route visualization.
- Geographic support for logistics planning.

### 🔐 5. Secure Authentication & Authorization

- Firebase Authentication.
- Google Sign-In.
- Email and password registration.
- Native Firebase email verification.
- Backend Firebase ID-token validation.
- JWT access and refresh tokens.
- Argon2 password hashing.
- Role-Based Access Control (RBAC).
- Protected API endpoints.
- Secure session management.

### 💬 6. AI-Powered Chatbot

- Integrated floating AI assistant.
- OpenRouter API integration.
- Accessible throughout the application.
- Configurable Large Language Model.
- Assistance with waste management-related queries.
- Server-side API key protection.

### ♻️ 7. Resource Recovery Management

- Waste batch management.
- Processing facility management.
- Accepted and rejected waste tracking.
- Processing operation records.
- Recovered resource output tracking.
- Complete waste lifecycle traceability.

### 📸 8. Image Upload & Storage

- Waste image uploads.
- Cloudinary cloud storage integration.
- Local storage fallback for development.
- Image-based waste submission.
- Integration with AI classification.

### 🔔 9. Notifications & Audit Logging

- Application notifications.
- Waste request status tracking.
- Timestamp-based activity records.
- User action history.
- Administrative audit logs.
- Operational accountability.

---

## 👥 User Roles & Responsibilities

SmartVeg provides four dedicated user roles with separate responsibilities and access permissions.

| User Role | Responsibilities |
| :--- | :--- |
| 🏪 **Distributor** | Submit waste requests, upload waste images, provide estimated weight and track request status |
| 🚛 **Collection Driver** | View assigned routes, collect waste, record actual weight and confirm delivery |
| 🛡️ **Market Administrator** | Verify requests, manage drivers and vehicles, optimize routes, manage facilities and monitor analytics |
| 🏭 **Facility Operator** | Receive waste batches, record accepted and rejected quantities, process waste and record recovered resources |

### 🏪 Distributor Module

- User registration and authentication.
- Vegetable waste request submission.
- Waste image upload.
- Estimated waste quantity submission.
- Request status tracking.
- Waste submission history.

### 🚛 Collection Driver Module

- Assigned collection requests.
- Optimized collection routes.
- Interactive route maps.
- Pickup confirmation.
- Actual waste weight recording.
- Delivery confirmation.

### 🛡️ Administrator Module

- Administrative dashboard.
- Waste request verification and rejection.
- Distributor management.
- Driver and vehicle management.
- Market management.
- Collection route optimization.
- Processing facility management.
- Analytics and reports.
- Audit log monitoring.

### 🏭 Processing Facility Module

- Delivered waste batch management.
- Received waste quantity recording.
- Accepted and rejected waste tracking.
- Waste processing operations.
- Resource recovery records.
- Processing history.

---

## 🏗️ System Architecture

SmartVeg follows a modular full-stack architecture with separate frontend, backend, database and external service layers.

```mermaid
flowchart TD

    subgraph Users["Platform Users"]
        D["Distributor"]
        DR["Collection Driver"]
        A["Market Administrator"]
        F["Facility Operator"]
    end

    subgraph Frontend["Presentation Layer"]
        UI["Next.js 14 + React 18"]
        MAP["React Leaflet + OpenStreetMap"]
        CHART["Recharts Analytics"]
        STATE["Zustand State Management"]
    end

    subgraph Backend["Application Layer"]
        API["FastAPI REST API"]
        AUTH["Authentication and RBAC"]
        WF["Waste Workflow Engine"]
        AN["Analytics and Reporting"]
    end

    subgraph Intelligence["AI and Optimization Layer"]
        ML["PyTorch Waste Classification"]
        OR["Google OR-Tools CVRP"]
        OSRM["OSRM Routing"]
        LLM["OpenRouter AI Chatbot"]
    end

    subgraph Storage["Data and External Services"]
        DB[("MongoDB")]
        CLOUD["Cloudinary Storage"]
        FB["Firebase Authentication"]
    end

    D --> UI
    DR --> UI
    A --> UI
    F --> UI

    UI --> MAP
    UI --> CHART
    UI --> STATE
    UI --> API
    UI --> FB

    API --> AUTH
    API --> WF
    API --> AN

    AUTH --> FB
    AUTH --> DB
    WF --> DB
    AN --> DB

    API --> ML
    API --> OR
    OR --> OSRM
    API --> LLM
    API --> CLOUD
```

---

## 🔄 Waste Management Lifecycle

Every waste request follows a structured lifecycle that ensures transparency, accountability and operational consistency.

```mermaid
flowchart TD
    A["🏪 Waste Submitted"] --> B["🛡️ Administrator Verification"]

    B -->|Approved| C["📋 Driver Assigned"]
    B -->|Rejected| R["❌ Request Rejected"]

    C --> D["🚚 Waste Collected"]
    C -->|Pickup Failed| E["⚠️ Failed Pickup"]

    D --> F["🏭 Delivered to Facility"]
    F --> G["⚙️ Waste Processing"]
    G --> H["♻️ Processed"]

    H --> I["🌱 Recovered Resources"]
```

### Lifecycle Stages

| Stage | Description |
| :--- | :--- |
| **Submitted** | Distributor submits a vegetable waste request |
| **Verified** | Administrator reviews and approves the request |
| **Assigned** | Collection request is assigned to a driver |
| **Collected** | Driver collects waste and records actual weight |
| **Delivered** | Waste is delivered to a processing facility |
| **Processing** | Facility operator processes the waste |
| **Processed** | Processing is completed and recovered resources are recorded |

Every transition is validated by the backend and recorded with the acting user and timestamp.

Mandatory lifecycle stages cannot be skipped.

---

## 🧠 Artificial Intelligence & Machine Learning

SmartVeg integrates multiple intelligent technologies to support waste management operations.

### Image Classification Pipeline

```mermaid
flowchart LR
    A["Waste Image"] --> B["Image Upload"]
    B --> C["Image Preprocessing"]
    C --> D["PyTorch Classifier"]
    D --> E["Classification Result"]
    E --> F["Waste Management Workflow"]
```

| Technology | Application |
| :--- | :--- |
| PyTorch | Machine learning model execution |
| Torchvision | Image transformations and classification support |
| OpenCV | Image processing |
| NumPy | Numerical computations |
| Pandas | Data processing and analysis |
| Scikit-learn | Machine learning utilities |
| Google OR-Tools | Collection route optimization |
| OpenRouter | Large Language Model integration |

> **AI Transparency:** When a trained model is unavailable, SmartVeg operates in explicitly labelled demonstration mode. Demonstration predictions are never represented as trained-model results.

---

## 🚚 Route Optimization Engine

SmartVeg uses Google OR-Tools to solve the **Capacitated Vehicle Routing Problem (CVRP)**.

The optimization engine considers collection points, waste quantities and vehicle capacity constraints to generate feasible collection routes.

### Optimization Objectives

- Reduce unnecessary transportation.
- Improve collection efficiency.
- Respect vehicle capacity constraints.
- Improve collection point sequencing.
- Support efficient resource utilization.
- Reduce potential transportation-related environmental impact.

```mermaid
flowchart LR
    A["Verified Requests"] --> D["CVRP Optimizer"]
    B["Vehicle Capacity"] --> D
    C["Collection Locations"] --> D
    D --> E["Optimized Routes"]
    E --> F["Driver Dashboard"]
    F --> G["Waste Collection"]
```

OSRM can provide road-network routing information. When straight-line routing is used as a fallback, the response is explicitly labelled as simulated.

---

## 🛠️ Technology Stack

### Frontend

| Technology | Purpose |
| :--- | :--- |
| Next.js 14 | Full-stack React framework |
| React 18 | Component-based user interface |
| TypeScript | Type-safe application development |
| Tailwind CSS | Responsive UI styling |
| Framer Motion | Animations and interactive transitions |
| Lucide Icons | Application iconography |
| Recharts | Interactive data visualization |
| React Leaflet | Geographic maps |
| Zustand | Global state management |
| React Hook Form | Form management |
| Zod | Schema-based validation |

### Backend

| Technology | Purpose |
| :--- | :--- |
| Python 3.11 | Backend programming language |
| FastAPI | High-performance REST API framework |
| Pydantic v2 | Data validation and serialization |
| PyMongo | MongoDB database connectivity |
| Python-Jose | JWT token management |
| Passlib / Argon2 | Secure password hashing |
| Uvicorn | ASGI application server |
| Pytest | Automated backend testing |

### Database & Cloud Services

| Technology | Purpose |
| :--- | :--- |
| MongoDB | NoSQL document database |
| MongoDB Atlas | Cloud database hosting |
| Firebase | Authentication and email verification |
| Cloudinary | Cloud image storage |
| OpenRouter | AI chatbot integration |
| OpenStreetMap | Geographic map data |
| OSRM | Road-network routing |

### DevOps & Deployment

| Technology | Purpose |
| :--- | :--- |
| Git | Version control |
| GitHub | Source code management |
| Docker | Application containerization |
| Docker Compose | Multi-container orchestration |
| Vercel | Frontend deployment |
| Render | Backend deployment |

---

## 📂 Project Structure

```text
SmartVeg/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   │   └── routes/          # REST API endpoints
│   │   ├── core/                # Configuration and security
│   │   ├── models/              # MongoDB document models
│   │   ├── schemas/             # Pydantic validation schemas
│   │   ├── services/            # Business logic
│   │   ├── routing/             # CVRP and OSRM integration
│   │   ├── ai/                  # AI classification engine
│   │   ├── main.py              # FastAPI entry point
│   │   └── seed.py              # Demonstration data
│   │
│   ├── tests/                   # Automated tests
│   ├── requirements-dev.txt
│   ├── requirements-ml.txt
│   └── pyproject.toml
│
├── frontend/
│   ├── app/
│   │   ├── (public)/
│   │   ├── (auth)/
│   │   ├── distributor/
│   │   ├── driver/
│   │   ├── facility/
│   │   └── admin/
│   │
│   ├── components/              # Reusable UI components
│   ├── services/                # API integration
│   ├── store/                   # Zustand state management
│   ├── types/                   # TypeScript definitions
│   └── .env.local.example
│
├── docker-compose.yml
├── DEPLOYMENT.md
└── README.md
```

---

## ⚙️ Installation & Setup

### Prerequisites

Make sure the following software is installed:

- Python 3.11
- Node.js 18.17 or later
- npm
- MongoDB 7.0+ or MongoDB Atlas
- Git
- Docker Desktop (optional)

### 1. Clone the Repository

Clone this repository using its GitHub clone URL, then navigate into the project directory.

```bash
git clone <repository-url>
cd SmartVeg
```

### 2. Backend Setup

Navigate to the backend directory.

```bash
cd backend
```

Create a Python virtual environment.

```bash
python -m venv .venv
```

Activate the virtual environment.

**Windows:**

```bash
.venv\Scripts\activate
```

**Linux / macOS:**

```bash
source .venv/bin/activate
```

Install the lightweight development dependencies.

```bash
pip install -r requirements-dev.txt
```

For the optional full AI and optimization stack:

```bash
pip install -r requirements-ml.txt
```

Configure the backend environment variables before starting the application.

Optionally initialize demonstration data:

```bash
python -m app.seed
```

Start the FastAPI server.

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
```

The backend will be available at:

```text
http://localhost:8000
```

### 3. Frontend Setup

Open a new terminal.

```bash
cd frontend
npm install
```

Create the frontend environment configuration.

**Windows Command Prompt:**

```bash
copy .env.local.example .env.local
```

**Linux / macOS:**

```bash
cp .env.local.example .env.local
```

Configure the required environment variables and start the development server.

```bash
npm run dev -- --hostname 0.0.0.0 --port 3000
```

The frontend will be available at:

```text
http://localhost:3000
```

---

## 🐳 Docker Setup

SmartVeg supports Docker Compose for simplified local development.

Create a `.env` file in the repository root and configure the required backend settings.

Start the application:

```bash
docker compose up --build
```

Docker Compose starts the MongoDB database, backend API and frontend application, and initializes demonstration data.

| Service | URL |
| :--- | :--- |
| Frontend | http://localhost:3000 |
| Backend | http://localhost:8000 |
| Swagger Documentation | http://localhost:8000/docs |
| Health Check | http://localhost:8000/health |

To stop the containers:

```bash
docker compose down
```

---

## 🔑 Environment Variables

### Backend Configuration

Create a `.env` file in the repository root.

```env
# Database Configuration
MONGODB_URL=mongodb://localhost:27017/smartveg
MONGODB_DATABASE=smartveg

# Authentication
JWT_SECRET_KEY=replace_with_a_long_random_secret

# CORS Configuration
CORS_ORIGINS=http://localhost:3000

# File Storage
STORAGE_BACKEND=local

# AI Configuration
AI_DEMO_MODE=true

# OpenRouter AI Chatbot
OPENROUTER_API_KEY=your_openrouter_api_key
OPENROUTER_MODEL=openai/gpt-4o-mini

# Firebase Authentication
FIREBASE_PROJECT_ID=your_firebase_project_id
FIREBASE_SERVICE_ACCOUNT_JSON=your_service_account_json
```

### Frontend Configuration

Create a `.env.local` file inside the `frontend` directory.

```env
NEXT_PUBLIC_API_BASE_URL=http://localhost:8000/api

# Firebase Web Application Configuration
NEXT_PUBLIC_FIREBASE_API_KEY=your_firebase_api_key
NEXT_PUBLIC_FIREBASE_AUTH_DOMAIN=your_firebase_auth_domain
NEXT_PUBLIC_FIREBASE_PROJECT_ID=your_firebase_project_id
NEXT_PUBLIC_FIREBASE_STORAGE_BUCKET=your_storage_bucket
NEXT_PUBLIC_FIREBASE_MESSAGING_SENDER_ID=your_sender_id
NEXT_PUBLIC_FIREBASE_APP_ID=your_firebase_app_id
```

Refer to the following files for the complete and authoritative configuration:

- [`backend/app/core/config.py`](backend/app/core/config.py)
- [`frontend/.env.local.example`](frontend/.env.local.example)
- [`DEPLOYMENT.md`](DEPLOYMENT.md)

> [!IMPORTANT]
> Never commit `.env` files, database credentials, JWT secrets, OpenRouter API keys or Firebase service-account private keys to GitHub.

---

## 🔥 Firebase Authentication Setup

SmartVeg uses Firebase Authentication for Google Sign-In and email/password registration.

### Configuration Steps

1. Create a project in the [Firebase Console](https://console.firebase.google.com/).
2. Register a Firebase web application.
3. Enable the Email/Password authentication provider.
4. Enable the Google authentication provider.
5. Configure the authorized domains.
6. Add the Firebase web configuration to the frontend environment.
7. Generate a Firebase service-account private key.
8. Configure the complete service-account JSON in the backend environment.

### Email Verification Workflow

```mermaid
sequenceDiagram
    actor User
    participant Frontend
    participant Firebase
    participant Backend
    participant MongoDB

    User->>Frontend: Submit registration
    Frontend->>Firebase: Create Firebase account
    Frontend->>Backend: Submit registration profile
    Backend->>MongoDB: Store user profile
    Frontend->>Firebase: Request verification email
    Firebase-->>User: Send verification link
    User->>Firebase: Verify email address
    User->>Frontend: Sign in
    Frontend->>Firebase: Obtain ID token
    Frontend->>Backend: Submit ID token
    Backend->>Backend: Validate token and verified email
    Backend-->>Frontend: Issue SmartVeg authentication tokens
```

SmartVeg uses Firebase's native email verification links instead of SMTP-based numeric OTP verification.

---

## 📡 API Documentation

The SmartVeg backend provides approximately **68 REST API endpoints across 17 routers**.

Interactive API documentation is automatically generated by FastAPI.

### Swagger UI

```text
http://localhost:8000/docs
```

### API Base URL

```text
http://localhost:8000/api
```

### API Modules

| Module | Functionality |
| :--- | :--- |
| `auth` | Authentication and token management |
| `users` | User account management |
| `markets` | Vegetable market management |
| `distributors` | Distributor management |
| `waste-requests` | Waste request operations |
| `collections` | Waste collection management |
| `vehicles` | Vehicle management |
| `drivers` | Driver management |
| `routes` | Route optimization |
| `facilities` | Processing facility management |
| `processing` | Waste processing operations |
| `ai` | Artificial intelligence services |
| `uploads` | File and image uploads |
| `analytics` | Dashboard statistics |
| `notifications` | Application notifications |
| `audit-logs` | User activity and audit records |
| `reports` | Report generation |

Protected endpoints use Bearer token authentication.

```http
Authorization: Bearer <access_token>
```

---

## 🗄️ Database Architecture

SmartVeg uses MongoDB as its primary database to support flexible document-based data storage.

The database manages information related to:

- User accounts and roles.
- Vegetable markets.
- Distributors.
- Collection drivers.
- Vehicles.
- Waste requests.
- Collection routes.
- Processing facilities.
- Waste batches.
- Processing records.
- Notifications.
- Audit logs.

### Waste Quantity Tracking

SmartVeg maintains separate fields for each waste quantity measurement.

| Weight Type | Description |
| :--- | :--- |
| Estimated Weight | Quantity initially submitted by the distributor |
| Actual Weight | Quantity measured during collection |
| Received Weight | Quantity received by the facility |
| Accepted Weight | Quantity accepted for processing |
| Rejected Weight | Quantity rejected by the facility |
| Processed Weight | Quantity processed by the facility |

This approach ensures that historical measurements are preserved and no quantity silently overwrites another.

---

## 🧪 Testing

SmartVeg includes automated backend tests for critical application functionality.

### Backend Testing

```bash
cd backend
python -m pytest -q
```

The backend test suite covers:

- Authentication.
- Role-based permissions.
- Waste lifecycle operations.
- Workflow transition validation.

The tests use an isolated MongoDB mock and do not require a running MongoDB service.

### Frontend Testing

```bash
cd frontend
npm run build
npm run lint
```

These commands validate the frontend build and code quality.

---

## 🎮 Demonstration Accounts

SmartVeg includes clearly labelled simulated demonstration data for development and evaluation.

Initialize the demonstration dataset:

```bash
cd backend
python -m app.seed
```

### Demonstration Dataset

| Entity | Quantity |
| :--- | :---: |
| Distributors | 25 |
| Drivers | 5 |
| Vehicles | 3 |
| Processing Facilities | 2 |
| Vegetable Markets | 3 |
| Waste Requests | Approximately 59 |

### Demo Login Credentials

| Role | Email |
| :--- | :--- |
| Administrator | `admin@smartveg.dev` |
| Distributor | `distributor1@smartveg.dev` |
| Collection Driver | `driver1@smartveg.dev` |
| Facility Operator | `operator1@smartveg.dev` |

**Common Demo Password:**

```text
Password123!
```

> [!WARNING]
> These credentials are intended exclusively for local demonstration and testing. Do not enable publicly known demonstration credentials in a production environment.

---

## 🚀 Deployment

SmartVeg supports independent frontend and backend cloud deployment.

```mermaid
flowchart LR
    U["Users"] --> V["Vercel - Next.js"]
    V --> R["Render - FastAPI"]
    V --> F["Firebase Authentication"]
    R --> F
    R --> M[("MongoDB Atlas")]
    R --> C["Cloudinary"]
    R --> O["OpenRouter AI"]
```

### Frontend — Vercel

1. Import the GitHub repository into Vercel.
2. Set the root directory to `frontend`.
3. Configure the frontend environment variables.
4. Set `NEXT_PUBLIC_API_BASE_URL` to the deployed backend URL followed by `/api`.
5. Deploy the application.

### Backend — Render

1. Create a Render Web Service.
2. Connect the GitHub repository.
3. Set the root directory to `backend`.
4. Configure Python 3.11.
5. Configure MongoDB Atlas and backend environment variables.
6. Configure the backend start command.

```bash
uvicorn app.main:app --host 0.0.0.0 --port $PORT
```

7. Deploy the backend.
8. Configure CORS to allow the deployed frontend domain.

### Database — MongoDB Atlas

- Create a MongoDB Atlas cluster.
- Configure database authentication.
- Configure network access.
- Add the MongoDB connection string to the backend environment.

For complete deployment instructions, refer to [`DEPLOYMENT.md`](DEPLOYMENT.md).

---

## 🛡️ Security Features

SmartVeg incorporates multiple security mechanisms to protect application data and operations.

| Security Mechanism | Purpose |
| :--- | :--- |
| Firebase Authentication | User identity verification |
| Email Verification | Verified account registration |
| JWT Authentication | Secure API access |
| Refresh Tokens | Authentication session renewal |
| Argon2 Hashing | Password protection |
| Role-Based Access Control | Restrict unauthorized operations |
| Pydantic Validation | Backend input validation |
| Zod Validation | Frontend form validation |
| CORS Configuration | Control cross-origin requests |
| Environment Variables | Protect sensitive credentials |
| Audit Logging | Maintain user action records |
| Workflow Validation | Prevent invalid lifecycle transitions |

---

## 🎯 Engineering Highlights

<div align="center">

| REST API Endpoints | API Routers | User Roles | Lifecycle Stages |
| :---: | :---: | :---: | :---: |
| **~68** | **17** | **4** | **7** |

</div>

- Modular full-stack architecture.
- Separation of frontend and backend responsibilities.
- AI and machine learning integration.
- Capacity-constrained logistics optimization.
- Secure authentication and authorization.
- Explicit state-machine-based workflow management.
- Database-driven analytics.
- Cloud storage integration.
- Containerized local development.
- Automated backend testing.
- Independent frontend and backend deployment.

---

## 🔍 Transparency by Design

SmartVeg is designed to avoid misleading users about system capabilities.

- Dashboard statistics are calculated from database records rather than hard-coded values.
- Authentication uses real identity verification and signed tokens.
- AI demonstration predictions are explicitly labelled using `is_demo=true`.
- Simulated routing responses are explicitly labelled using `is_simulated=true`.
- Invalid waste lifecycle transitions are rejected.
- Waste quantity measurements are stored separately.
- Demonstration data is clearly distinguished from operational data.
- Environmental impact objectives are not presented as measured results.

---

## 🌍 Environmental & Social Impact

SmartVeg aims to support sustainable development by improving vegetable waste management and resource recovery.

### Environmental Objectives

- Reduce improper organic waste disposal.
- Reduce dependence on landfill disposal.
- Encourage compost and biogas production.
- Improve organic resource utilization.
- Reduce unnecessary transportation.
- Support circular economy practices.

### Social Objectives

- Improve vegetable market cleanliness.
- Encourage responsible waste disposal.
- Increase transparency in waste collection.
- Improve coordination between stakeholders.
- Promote awareness of sustainable waste management.

### Sustainable Development Goals

SmartVeg aligns with the objectives of the following United Nations Sustainable Development Goals:

| SDG | Objective |
| :--- | :--- |
| SDG 7 | Affordable and Clean Energy |
| SDG 9 | Industry, Innovation and Infrastructure |
| SDG 11 | Sustainable Cities and Communities |
| SDG 12 | Responsible Consumption and Production |
| SDG 13 | Climate Action |

These represent intended sustainability contributions rather than independently measured environmental outcomes.

---

## 🔮 Future Scope

Potential future enhancements include:

- [ ] IoT-based smart vegetable waste bins.
- [ ] Automated waste weight measurement using sensors.
- [ ] Real-time GPS vehicle tracking.
- [ ] Predictive waste generation forecasting.
- [ ] Advanced AI-based waste quality assessment.
- [ ] Carbon footprint estimation.
- [ ] Dynamic traffic-aware route optimization.
- [ ] Dedicated Android and iOS applications.
- [ ] Multilingual AI assistant.
- [ ] Automated compost quality monitoring.
- [ ] Resource recovery marketplace.
- [ ] Municipal waste management integration.
- [ ] Large-scale multi-city waste management.
- [ ] Advanced predictive analytics.

---

## 🤝 Contributing

Contributions, suggestions and improvements are welcome.

1. Fork the repository.
2. Create a new feature branch.

```bash
git checkout -b feature/your-feature
```

3. Implement your changes.
4. Test your changes.
5. Commit your changes.

```bash
git commit -m "feat: add new functionality"
```

6. Push your branch.

```bash
git push origin feature/your-feature
```

7. Open a Pull Request.

Please maintain the existing architecture, security standards and workflow validation rules when contributing.

---

## 🙏 Acknowledgements

SmartVeg is built using the following open-source technologies and platforms:

- [Next.js](https://nextjs.org/)
- [React](https://react.dev/)
- [FastAPI](https://fastapi.tiangolo.com/)
- [MongoDB](https://www.mongodb.com/)
- [PyTorch](https://pytorch.org/)
- [Google OR-Tools](https://developers.google.com/optimization)
- [Firebase](https://firebase.google.com/)
- [OpenStreetMap](https://www.openstreetmap.org/)
- [OpenRouter](https://openrouter.ai/)
- [Cloudinary](https://cloudinary.com/)
- [Docker](https://www.docker.com/)
- [Vercel](https://vercel.com/)
- [Render](https://render.com/)

---

<div align="center">

## 🌱 SmartVeg

### Smart Technology. Sustainable Future.

**Reducing Waste • Optimizing Resources • Building a Greener Tomorrow**

Built with 💚 using Artificial Intelligence, Modern Web Technologies and Sustainable Engineering Principles.

⭐ **If you find this project useful, consider giving the repository a star!**

</div>
