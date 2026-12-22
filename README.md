SecureSpend 💰

A Personal Finance and Expense Management System

SecureSpend is a web-based personal finance management application built using Python Flask and MySQL. It helps users record income, track expenses, manage their accounts, and understand their spending habits through visual analytics.

# Live Demo

[Visit SecureSpend](https://securespend-production.up.railway.app)

Explore the deployed application and its features.

🚀 Features

- Dashboard: View total income, expenses, balance, and recent transactions.
- Income Management: Add, edit, and delete income records.
- Expense Management: Track, edit, and delete expenses.
- Account Management: Update personal profile information.
- Analytics: Visualize monthly income, expenses, and category-wise spending.
- Settings: Access account settings.
- Authentication: User registration and login.
- Password Security: Password hashing and password change functionality.
- CSRF Protection: Protects forms against Cross-Site Request Forgery.
- Input Validation: Validates user inputs before database operations.
  
  ---

# Application Screenshots

🔐 Login Page
![Login Page](login.png)

📊 Dashboard
![Dashboard](dashboard.png)

💰 Income Management
![Income Management](income.png)

💸 Expense Management
![Expense Management](expenses.png)

📈 Financial Analytics
![Analytics](analytics.png)

⚙️ Settings
![Settings](settings.png)

🔒 Account Management
![Accounts](account.png)

🛠️ Technologies Used

Technology| Purpose
Python| Backend programming
Flask| Web framework
MySQL| Database management
PyMySQL| Database connectivity
HTML5| Web page structure
CSS3| Styling and responsive design
JavaScript| Frontend interactions
Chart.js| Data visualization
Flask-WTF| CSRF protection
Git & GitHub| Version control

📁 Project Structure

SecureSpend/
├── database/
|   └── schema.sql
├── app.py
├── config.py
├── test_db.py
├── requirements.txt
├── .gitignore
├── README.md
│
├── templates/
│   ├── login.html
│   ├── register.html
│   ├── dashboard.html
│   ├── income.html
│   ├── expenses.html
│   ├── edit_income.html
│   ├── edit_expense.html
│   ├── account.html
│   ├── change_password.html
│   ├── settings.html
│   └── analytics.html
│
└── static/
    ├── css/
    │   └── style.css
    └── js/
        └── analytics.js

⚙️ Installation and Setup

1. Clone the repository

git clone https://github.com/affyishere/SecureSpend.git
cd SecureSpend

2. Create a virtual environment

python -m venv .venv

Activate it on Windows:

.venv\Scripts\Activate.ps1

3. Install dependencies

pip install -r requirements.txt

4. Configure MySQL

Create a database in MySQL:

CREATE DATABASE securespend;

Create the required tables: "users", "income", and "expenses", using the database schema configured for this project.

5. Configure environment variables

Create a ".env" file in the project root:

DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=securespend
SECRET_KEY=your_generated_secret_key
FLASK_DEBUG=True

Replace the example credentials with your local configuration.

Important: Never upload your ".env" file or expose database credentials and secret keys publicly.

6. Run the application

python app.py

Open your browser:

http://127.0.0.1:5000/

🔐 Security Implementations

- Password hashing using Werkzeug.
- Parameterized SQL queries.
- Session-based authentication.
- CSRF protection using Flask-WTF.
- Input validation for financial records and account information.
- Environment variables for sensitive configuration.
- Protected routes for authenticated users.

Note: This project is currently intended for educational and development purposes. Production deployment requires additional security configuration.

🎯 Project Objective

The objective of SecureSpend is to develop practical skills in Python backend development, database management, web application security, and data visualization through a functional personal finance application.

👨‍💻 Developer

Shabbir Ahmad

BCA Undergraduate | Data Science Specialization with Python

GitHub: https://github.com/affyishere

---

SecureSpend | Personal Finance Management System
