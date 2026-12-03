# Unlock Your Calm: Adaptive Gaming Experience

A deep learning-based emotion detection and adaptive gaming web application that analyzes users' text, identifies their emotional states, and recommends suitable games and activities to support emotional well-being.

## 📌 Project Overview

**Unlock Your Calm** is a web application developed using Python and Django that integrates Natural Language Processing (NLP), Machine Learning, and Deep Learning to identify emotions from user-entered text.

The application uses a **Bidirectional Long Short-Term Memory (BiLSTM)** model to classify text into six emotion categories. Based on the predicted emotion, the system recommends relevant games and activities.

The platform also provides user registration, email OTP verification, emotion prediction history, profile management, and feedback sentiment analysis.

## ✨ Key Features

### 1. User Authentication
- User registration and login.
- Email-based OTP verification.
- Session-based user login and logout.
- User profile management.

### 2. Deep Learning-Based Emotion Detection
- Analyzes text entered by users.
- Uses a trained BiLSTM deep learning model.
- Identifies six emotion categories:
  - Sadness
  - Joy
  - Love
  - Anger
  - Fear
  - Surprise

### 3. Emotion Prediction Results
- Displays the predicted emotion.
- Shows the top five emotion predictions with confidence scores.
- Presents emotion-related suggestions.

### 4. Adaptive Game Recommendations
- Recommends games and activities according to the predicted emotion.
- Provides six recommendations for each emotion category.
- Includes puzzles, breathing exercises, memory games, and interactive activities.

### 5. Emotion Prediction History
- Stores users' previous emotion predictions.
- Displays submitted text, predicted emotion, and date/time.
- Supports paginated history records.

### 6. User Dashboard
- Displays emotion detection information.
- Presents model performance metrics and visualizations.

### 7. Feedback and Sentiment Analysis
- Allows users to submit ratings and feedback.
- Uses VADER Sentiment Analysis to classify feedback sentiment.

### 8. User Profile Management
- View and update profile information.
- Upload and update profile pictures.

## 🧠 Machine Learning Models

The project includes two text-classification implementations:

**1. BiLSTM Emotion Classification**

The primary emotion detection system uses a Bidirectional Long Short-Term Memory (BiLSTM) model built with TensorFlow and Keras.

It classifies user-entered text into six emotion categories.

**2. Random Forest-Based Text Classification**

The project also includes a separate text-classification implementation using:
- Random Forest
- Scikit-learn
- Text Vectorization

### Emotion Categories

| Class | Emotion |
|---|---|
| 0 | Sadness |
| 1 | Joy |
| 2 | Love |
| 3 | Anger |
| 4 | Fear |
| 5 | Surprise |

### BiLSTM Model Performance

| Metric | Result |
|---|---:|
| Test Accuracy | 93.40% |

The accuracy represents the evaluated performance of the trained BiLSTM model on the test dataset.

## 🛠️ Technologies Used

**Backend**
- Python
- Django

**Frontend**
- HTML5
- CSS3
- JavaScript
- Bootstrap

**Deep Learning and NLP**
- TensorFlow
- Keras
- BiLSTM
- NLTK
- Porter Stemmer

**Machine Learning**
- Scikit-learn
- Random Forest
- Text Vectorization

**Sentiment Analysis**
- VADER Sentiment Analysis

**Database**
- MongoDB
- Djongo

**Development Tools**
- Jupyter Notebook
- Visual Studio Code
- Git
- GitHub

## ⚙️ Project Workflow

1. User registers and verifies their email through OTP.
2. User logs into the application.
3. User enters text describing their feelings or thoughts.
4. The text is preprocessed using lowercasing, tokenization, and stemming.
5. The trained BiLSTM model processes the text and predicts the emotion.
6. The application displays the predicted emotion and top five emotion scores.
7. Suitable games and activities are recommended according to the predicted emotion.
8. The prediction is saved in the user's emotion history.
9. Users can view their previous predictions through the history section.

## 📂 Project Structure

```text
unlock-your-calm-adaptive-gaming-experience/
│
├── Emotion_Detection/
│   ├── emotion-classification.ipynb
│   ├── emotion-recognition-using-lstm.ipynb
│   ├── rf_yt.pkl
│   ├── vectorizer.pkl
│   ├── your_model.h5
│   └── your_tokenizer.pkl
│
├── adminapp/
├── assets/
├── emotion_app/
├── mainapp/
├── userapp/
│
├── manage.py
├── requirements.txt
├── req-commands.txt
├── req-software.txt
├── .gitignore
└── README.md
```

## 🚀 Installation and Setup

### Prerequisites

- Python
- MongoDB
- Git

### Step 1: Clone the Repository

```bash
git clone https://github.com/KASIMKOTA-SRILAKSHMI/unlock-your-calm-adaptive-gaming-experience.git
```

### Step 2: Navigate to the Project Directory

```bash
cd unlock-your-calm-adaptive-gaming-experience
```

### Step 3: Create a Virtual Environment

```bash
python -m venv env
```

Activate the environment on Windows:

```bash
env\Scripts\activate
```

### Step 4: Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 5: Configure MongoDB

Install and start MongoDB locally.

The project uses the following database configuration:

| Setting | Value |
|---|---|
| Database | `emotiondb` |
| Database Engine | Djongo |
| MongoDB Host | `mongodb://127.0.0.1:27017` |

### Step 6: Configure Environment Variables

Configure the required environment variables, including:

- `DJANGO_SECRET_KEY`
- `EMAIL_HOST_USER`
- `EMAIL_HOST_PASSWORD`

Do not publish private credentials in the repository.

### Step 7: Run Database Migrations

```bash
python manage.py migrate
```

### Step 8: Start the Development Server

```bash
python manage.py runserver
```

Open your browser and visit:

```text
http://127.0.0.1:8000/
```

**Note:** The model and tokenizer loading paths must be configured relative to the project directory before running the application on another computer.

## 📸 Application Screenshots

Application screenshots will be organized in the `docs/images/` directory.

### Home Page
![Home Page](docs/images/home.png)

### User Dashboard
![User Dashboard](docs/images/dashboard.png)

### Emotion Detection
![Emotion Detection](docs/images/emotion-detection.png)

### Prediction Results
![Prediction Results](docs/images/prediction-results.png)

### Game Recommendations
![Game Recommendations](docs/images/game-recommendations.png)

### Emotion History
![Emotion History](docs/images/emotion-history.png)

### User Profile
![User Profile](docs/images/profile.png)
## 🎯 Project Objective

The objective of this project is to demonstrate the integration of Deep Learning, Natural Language Processing, and web development to recognize emotions from text and provide adaptive, emotion-based game recommendations.

## 🔮 Future Enhancements

- Improve emotion classification performance.
- Introduce additional interactive games and activities.
- Enhance personalized game recommendations.
- Add more detailed emotion analytics and visualizations.
- Improve deployment and application scalability.

## 👩‍💻 Author

**KASIMKOTA SRILAKSHMI**

B.Tech – Computer Science and Engineering

GitHub: [KASIMKOTA-SRILAKSHMI](https://github.com/KASIMKOTA-SRILAKSHMI)

---

⭐ If you find this project interesting, consider giving the repository a star!

*Disclaimer: Emotion predictions are model-generated estimates and should not be considered medical or psychological diagnoses.*
