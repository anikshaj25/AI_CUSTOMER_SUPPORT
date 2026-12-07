# AI-Based Customer Support System

An AI-powered customer support chatbot built using Python, Django, MySQL, and the Gemini API. The system automates customer query handling, stores conversation history, and provides an admin dashboard with customer management and analytics.

## Features

- **AI Chatbot:** Answers customer queries using the Gemini API.
- **Customer Management:** Stores customer details and links them to conversations.
- **Conversation History:** Saves and displays customer messages and AI responses.
- **Admin Dashboard:** Secure staff login and logout.
- **Analytics Dashboard:** Displays customer activity, daily conversations, and frequently asked questions.
- **Data Analysis:** Uses Pandas to process and analyze chatbot data.
- **CSV Export:** Downloads analytics reports.


## Application Screenshots

### AI Customer Support Chatbot
![Chatbot](screenshots/chatbot.png)

### Admin Dashboard
![Dashboard](screenshots/dashboard.png)

### Customer Management
![Customers](screenshots/customers.png)

### Conversation History
![Conversations](screenshots/conversations.png)

### Analytics Dashboard
![Analytics](screenshots/analytics.png)



## Technology Stack

- **Backend:** Python, Django
- **Database:** MySQL
- **AI Integration:** Google Gemini API
- **Frontend:** HTML, CSS, Bootstrap, JavaScript
- **Data Analysis:** Pandas
- **Charts:** Chart.js
- **Version Control:** Git and GitHub

## Project Structure

```text
AI_Customer_Support/
│
├── chatbot/
├── dashboard/
├── chatbot_project/
├── templates/
├── manage.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

## Installation and Setup

1. Clone the repository:

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd AI_Customer_Support
```

2. Create and activate a virtual environment:

```bash
python -m venv venv
venv\Scripts\activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Configure your environment variables in a `.env` file using `.env.example` as a reference. Add your Gemini API key and database settings.

5. Create the MySQL database and configure its connection in Django settings.

6. Run migrations:

```bash
python manage.py migrate
```

7. Create an admin account:

```bash
python manage.py createsuperuser
```

8. Start the development server:

```bash
python manage.py runserver
```

Open `http://127.0.0.1:8000/` in your browser.

## Security

- Keep API keys and database passwords in environment variables.
- Never commit your `.env` file or secret credentials.
- The dashboard requires staff authentication.

## Author

Developed as a portfolio project to demonstrate Python web development, AI integration, database management, and data analytics.