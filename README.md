# Travexo AI – Intelligent Travel Recommendation System Using AI

Travexo AI is an intelligent travel recommendation web application designed to help users plan trips based on their budget, travel preferences, trip type, group size, and season.

The application provides destination recommendations along with useful travel information to make trip planning easier.

## Features

- User registration and login
- AI-based destination recommendations
- Budget-based trip planning
- Destination comparison
- Destination details and images
- Weather information
- Hotel recommendations
- Restaurant recommendations
- Popular visiting places
- Local food information
- Location and map integration
- Travel itinerary information

## Technology Stack

### Frontend
- React.js
- React Router DOM
- Vite
- HTML
- CSS
- JavaScript

### Backend
- Python
- Flask
- Flask-CORS

### Database
- MySQL
- MySQL Connector for Python

### External Services
- Pexels API for images
- OpenStreetMap / Nominatim for online place information

## Project Structure

```text
travexoAI/
│
├── backend/
│   ├── ai_service.py
│   ├── app.py
│   ├── database.py
│   ├── free_place_service.py
│   ├── image_service.py
│   ├── map_service.py
│   ├── travel_service.py
│   ├── weather_service.py
│   ├── requirements.txt
│   └── .env
│
├── frontend/
│   ├── public/
│   │   └── images/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── App.jsx
│   │   ├── index.css
│   │   └── main.jsx
│   └── package.json
│
├── .gitignore
└── README.md
```

## Installation and Setup

### 1. Prerequisites

Install the following:

- Python
- Node.js and npm
- MySQL Server
- MySQL Workbench
- Git

### 2. Clone the Repository

```bash
git clone https://github.com/EguturuMahalakshmi/travexoAI.git
```

```bash
cd travexoAI
```

### 3. Backend Setup

Open a terminal and navigate to the backend folder:

```bash
cd backend
```

Create a virtual environment:

```bash
python -m venv venv
```

Activate it in Windows PowerShell:

```powershell
.\venv\Scripts\Activate
```

Install the required packages:

```bash
python -m pip install -r requirements.txt
```

### 4. Environment Configuration

Create a `.env` file inside the backend folder.

Add the following configuration:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=travexo_ai
PEXELS_API_KEY=your_pexels_api_key
```

Replace the placeholder values with your own credentials.

Ensure that the MySQL database and required tables are configured before running the application.

**Important:** Never upload your `.env` file or expose database passwords and API keys on GitHub.

### 5. Run the Backend

From the backend folder, execute:

```bash
python app.py
```

The Flask backend runs locally at:

```text
http://127.0.0.1:5000
```

### 6. Frontend Setup

Open another terminal and navigate to the frontend folder:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Start the development server:

```bash
npm run dev
```

Open the local Vite URL displayed in your terminal, usually:

```text
http://localhost:5173
```

## Running the Application

Run both servers simultaneously:

1. Start the Flask backend.
2. Start the React frontend.
3. Open the frontend URL in your browser.
4. Register or log in.
5. Enter your trip preferences.
6. Explore recommended destinations and travel information.

## Security

- Database credentials are stored in environment variables.
- API keys should be stored in the backend `.env` file.
- Environment files and dependency folders are excluded through `.gitignore`.

## Project Title

**INTELLIGENT TRAVEL RECOMMENDATION SYSTEM USING AI**

Developed as an AI-based travel planning application.