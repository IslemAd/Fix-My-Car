# Fix My Car - Monorepo

A comprehensive car diagnostic system with machine learning-powered fault detection.

## Project Structure

```
fix-mycar/
├── fix-mycar-back/      # Flask backend with ML model
│   ├── app/            # Flask application
│   ├── ml/             # Machine learning models and training
│   ├── data/           # Dataset and training data
│   └── requirements.txt
│
└── fix-mycar-front/     # Next.js frontend
    ├── app/            # Next.js app router
    ├── components/     # React components
    ├── lib/            # Utilities and API clients
    └── prisma/         # Database schema and migrations
```

## Features

- 🤖 **ML-Powered Diagnosis**: Decision Tree model for automotive fault detection
- 🔍 **Dynamic Form Data**: Form options loaded from backend dataset
- 📊 **Real-time Dashboard**: Dynamic KPIs with trend analysis
- 💾 **Database Integration**: PostgreSQL with Prisma ORM
- 🔐 **Authentication**: User authentication and session management
- 📱 **Responsive UI**: Modern, mobile-friendly interface

## Tech Stack

### Backend
- Python 3.12
- Flask
- scikit-learn (Decision Tree Classifier)
- TF-IDF Vectorization
- CORS enabled

### Frontend
- Next.js 16
- React
- TypeScript
- Prisma ORM
- PostgreSQL
- Tailwind CSS
- shadcn/ui

## Getting Started

### Prerequisites
- Python 3.12+
- Node.js 18+
- PostgreSQL

### Backend Setup

```bash
cd fix-mycar-back

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
.\venv\Scripts\Activate.ps1
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Train the model (optional, model already included)
python ml/train_decision_tree.py

# Run the backend
python run.py
```

Backend runs on `http://localhost:5000`

### Frontend Setup

```bash
cd fix-mycar-front

# Install dependencies
npm install

# Setup environment variables
# Create .env.local with:
# DATABASE_URL="postgresql://user:password@localhost:5432/fixmycar"
# NEXTAUTH_SECRET="your-secret-key"
# NEXTAUTH_URL="http://localhost:3000"

# Run database migrations
npx prisma migrate dev

# Run the frontend
npm run dev
```

Frontend runs on `http://localhost:3000`

## API Endpoints

### Backend (Flask)
- `GET /api/diagnosis/form-data` - Get dynamic form data (symptoms, warning lights, categories)
- `POST /api/diagnosis/predict` - Get ML prediction for diagnostic
- `GET /api/diagnosis/categories` - Get problem categories

### Frontend (Next.js)
- `POST /api/diagnosis/save` - Save diagnostic to database
- `GET /api/dashboard/stats` - Get dashboard statistics

## Machine Learning Model

The system uses a Decision Tree Classifier trained on automotive fault data. The model predicts:
- Problem category
- Diagnosis
- Parts involved
- Severity level
- Urgency level

Training script: `fix-mycar-back/ml/train_decision_tree.py`

## Database Schema

- **User**: User accounts and authentication
- **Vehicle**: Vehicle information
- **Diagnosis**: Diagnostic results and predictions

## License

MIT

