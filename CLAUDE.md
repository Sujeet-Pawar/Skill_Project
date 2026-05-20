# Smart Product Recommendation System

## Project Overview
A full-stack product recommendation system using content-based and collaborative filtering.

## Tech Stack
- **Frontend:** React.js (Vite), Tailwind CSS, Axios
- **Backend:** FastAPI (Python), Uvicorn
- **Database:** PostgreSQL
- **ML:** Pandas, NumPy, Scikit-learn, Joblib

## Dataset
- Retailrocket Recommender System Dataset
- Contains: clicks, add-to-cart, transactions, item properties, category trees

## Project Structure
```
/backend
  /app
    /api         - API routes
    /core        - Config, database
    /ml          - ML models
    /schemas     - Pydantic models
  main.py
  requirements.txt

/frontend
  /src
    /components
    /pages
    /services
  package.json
  vite.config.js
```

## API Endpoints
- `GET /products` - List products
- `GET /products/{id}` - Product details
- `GET /recommendations/{user_id}` - Personalized recommendations
- `GET /similar-products/{product_id}` - Similar products
- `POST /interactions` - Log user interaction

## Phases
1. Project Setup & Data Preparation
2. ML Model Development
3. Backend API Development
4. Frontend Development
5. Integration & Testing
