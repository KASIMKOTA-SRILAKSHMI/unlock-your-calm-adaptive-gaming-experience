from django.shortcuts import render

# Create your views here.
from django.contrib import messages
from django.shortcuts import render, redirect, get_object_or_404
from django.core.paginator import Paginator
from django.utils.timezone import localtime
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report, confusion_matrix
import pandas as pd
from django.utils import timezone
# Local imports
from mainapp.models import UserModel
from mainapp.models import Feedback
from adminapp.models import (
    UploadDatasetModel,
    DecisionTreeModel,
    RandomForestModel,
    LogisticRegressionModel,
    XGBoostModel,
    NeuralNetworkModel
)



# Create your views here.
from django.core.paginator import Paginator
from django.utils.timezone import localtime



def admin_dash(req):
    # Get all users ordered by date (most recent first)
    all_recent_users = UserModel.objects.all().order_by('-Date_Time')

    # Paginate users (e.g., 4 per page)
    paginator = Paginator(all_recent_users, 3)  
    page_number = req.GET.get("page")
    recent_users_page = paginator.get_page(page_number)

    # Format users for table
    formatted_users = []
    for user in recent_users_page:
        formatted_users.append({
            'user_id': user.user_id,
            'user_phone': user.user_contact,
            'user_age': user.user_age,
            'user_status': user.User_Status,
            'user_image': user.user_image,
            'user_name': user.user_name,
            'user_email': user.user_email,
            'date_time': localtime(user.Date_Time).strftime('%d/%m/%Y %H:%M')
        })

    return render(
        req,
        "admin/admin-dashboard.html",
        {
            "all_users": UserModel.objects.count(),
            "pending_users": UserModel.objects.filter(User_Status="pending").count(),
            "rejected_users": UserModel.objects.filter(User_Status="rejected").count(),
            "accepted_users": UserModel.objects.filter(User_Status="accepted").count(),
            "feedback_count": Feedback.objects.count(),
            "classification_count": UserModel.objects.count(),
            "recent_users": formatted_users,
            "page_obj": recent_users_page,  # for pagination
        },
    )



def pendingusers(req):
    pending = UserModel.objects.filter(User_Status="pending").order_by("user_id")
    paginator = Paginator(pending, 5)
    page_number = req.GET.get("page")
    page_obj = paginator.get_page(page_number)
    return render(req, "admin/pending-users.html", {"users": page_obj})



def adminlogout(req):
    messages.info(req, "You are logged out.")
    return redirect("admin_login")



def allusers(req):
    all_users = UserModel.objects.all().order_by("user_id")
    paginator = Paginator(all_users, 5)  # 5 per page
    page_number = req.GET.get("page")
    page_obj = paginator.get_page(page_number)
    return render(req, "admin/all-users.html", {"allu": page_obj})


def delete_user(req, user_id):
    try:
        user = UserModel.objects.get(user_id=user_id)
        user.delete()
        messages.warning(req, "User was deleted successfully!")
    except UserModel.DoesNotExist:
        messages.error(req, "User does not exist.")
    except Exception as e:
        messages.error(req, f"An error occurred: {str(e)}")
    
    return redirect("allusers")


# Acept users button
def accept_user(req, id):
    try:
        status_update = UserModel.objects.get(user_id=id)
        status_update.User_Status = "accepted"
        status_update.save()
        messages.success(req, "User was accepted successfully!")
    except UserModel.DoesNotExist:
        messages.error(req, "User does not exist.")
    except Exception as e:
        messages.error(req, f"An error occurred: {str(e)}")
    
    return redirect("pendingusers")


# Remove user button
def reject_user(req, id):
    status_update2 = UserModel.objects.get(user_id=id)
    status_update2.User_Status = "rejected"
    status_update2.save()
    messages.warning(req, "User was Rejected..!")
    return redirect("pendingusers")

# Change status users button
def change_status(req, id):
    user_data = UserModel.objects.get(user_id=id)
    if user_data.User_Status == "rejected":
        user_data.User_Status = "accepted"
        user_data.save()
    elif user_data.User_Status == "accepted":
        user_data.User_Status = "rejected"
        user_data.save()
    elif user_data.User_Status == "pending":
        messages.info(req, "Accept the user first..!")
        return redirect ("allusers")
    messages.success(req, "User status was changed..!")
    return redirect("allusers")


# views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.paginator import Paginator
import pandas as pd
from .models import UploadDatasetModel




from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from django.core.paginator import Paginator
import pandas as pd
import os

# Local imports
from .models import UploadDatasetModel

# ... (other imports and functions) ...

def adminview(request):
    """
    Renders the admin dataset view. Fetches all uploaded datasets from the
    database and handles pagination.
    """
    # Fetch all uploaded datasets from the database, ordered by upload date
    all_datasets = UploadDatasetModel.objects.all().order_by('-uploaded_at')

    # Paginate the datasets to display them in manageable chunks (e.g., 5 per page)
    paginator = Paginator(all_datasets, 5)  
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    # Pass the paginated datasets object to the template
    return render(request, "admin/view-dataset.html", {
        "datasets": page_obj
    })


def adminupload(request):
    """
    Handles the dataset upload form submission.
    """
    if request.method == 'POST':
        if 'dataset-upload' in request.FILES:
            uploaded_file = request.FILES['dataset-upload']

            # Get file size in bytes
            file_size_bytes = uploaded_file.size
            
            # Create and save a new UploadDatasetModel instance
            UploadDatasetModel.objects.create(
                dataset=uploaded_file,
                file_size=file_size_bytes
            )

            messages.success(request, "Dataset uploaded successfully!")
            return redirect('admin_view')
        else:
            messages.error(request, "No file selected for upload.")
            return redirect('admin_view')
    return render(request, "admin/upload-dataset.html")

def delete_dataset(request, id):
    """
    Deletes a dataset by its ID.
    """
    try:
        dataset = get_object_or_404(UploadDatasetModel, pk=id)
        # Delete the file from the filesystem as well
        if dataset.dataset:
            if os.path.exists(dataset.dataset.path):
                os.remove(dataset.dataset.path)
        dataset.delete()
        messages.success(request, "Dataset deleted successfully.")
    except Exception as e:
        messages.error(request, f"Error deleting dataset: {e}")
    return redirect("admin_view")
    
from django.core.paginator import Paginator

def adminviewresult(request, id):
    """
    Retrieves a dataset by its ID, paginates the rows, and renders the table.
    """
    try:
        dataset = get_object_or_404(UploadDatasetModel, pk=id)
        file_path = dataset.dataset.path

        # Load full CSV
        df = pd.read_csv(file_path)

        # Convert to list of rows
        data_list = df.values.tolist()
        table_columns = df.columns.tolist()

        # Paginate rows: 20 per page
        paginator = Paginator(data_list, 20)
        page_number = request.GET.get('page', 1)
        page_obj = paginator.get_page(page_number)

    except Exception as e:
        messages.error(request, f"Error reading file: {e}")
        return redirect("admin_view")

    return render(request, "admin/view-dataset-result.html", {
        "page_obj": page_obj,
        "table_columns": table_columns,
        "dataset_name": dataset.dataset.name
    })


def data_overview(req):
    # Load your text emotion detection dataset
    df = pd.read_csv(r'D:\emotion_app\Emotion_Detection\clean_emotion.csv') 

    # Prepare overview cards
    cards = [
        {
            "title": "Dataset Columns Overview",
            "code": "df.columns",
            "output": f"{df.columns.tolist()}",
            "description": "Lists all the column names in the dataset. For text emotion detection, common columns are 'text' (the input sentence) and 'emotion' (the target label, e.g., happy, sad, angry, etc.)."
        },
        
        {
            "title": "Dataset Shape Overview",
            "code": "df.shape",
            "output": f"Shape: {df.shape}",
            "description": "Shows the number of rows and columns in the dataset. Each row corresponds to a text entry, and the columns include the input text and its associated emotion label."
        },

        {
            "title": "Descriptive Stats",
            "code": "df.describe(include='all')",
            "output": str(df.describe(include='all')),
            "description": "Generates a statistical summary of the dataset. Since the dataset contains categorical labels (emotions), it shows counts, unique values, top categories, and frequency of occurrence. This helps to see which emotions dominate the dataset."
        },

        {
            "title": "Unique Values in Each Column",
            "code": "df.nunique()",
            "output": str(df.nunique()),
            "description": "Shows the number of unique entries in each column. For example, the 'emotion' column reveals how many distinct emotion categories (like joy, sadness, fear, anger, etc.) are present."
        },

        {
            "title": "Null Value Check",
            "code": "df.isnull().sum()",
            "output": str(df.isnull().sum()),
            "description": "Counts missing values in each column. Ensures that both text and emotion labels are complete without gaps."
        },

        {
            "title": "Check for Duplicates",
            "code": "df.duplicated().sum()",
            "output": str(df.duplicated().sum()),
            "description": "Checks for duplicate rows in the dataset. Duplicate text samples could bias the model if not removed."
        }
    ]

    return render(req, 'admin/data-preprocessing.html', {"cards": cards})



def train_split(req):
    # Load dataset
    df = pd.read_csv(r'D:\emotion_app\Emotion_Detection\clean_emotion.csv')
    # Prepare cards
    cards = [
        {
            "title": "Splitting of Data",
            "code": """from sklearn.model_selection import train_test_split

# Define feature set and target label
X = df.drop(columns=['result'])  # Features: Journal_Entry + other metadata
y = df['result']                # Target: Emotion label

# Split into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(
    X, 
    y, 
    test_size=0.3,  # 30% for testing
    random_state=11 # Ensures reproducibility
)

# Print shapes of the splits
print("X_train shape: ", X_train.shape)
print("y_train shape: ", y_train.shape)
print("X_test shape: ", X_test.shape)
print("y_test shape: ", y_test.shape)""",
            "output": "X_train shape:  (??? , ???)\ny_train shape:  (??? ,)\nX_test shape:  (??? ,)\ny_test shape:  (??? ,)",
            "description": "The text emotion detection dataset is divided into training and testing sets using scikit-learn's train_test_split. The target variable 'result' contains the emotion labels (e.g., Happy, Calm, Anxious). The remaining columns — such as 'Journal_Entry', 'Rumination_Score', 'Theme', and 'Rumination_Pattern' — form the feature set. 70% of the data is used to train the model, and 30% is reserved for testing. A fixed random seed (11) ensures reproducibility, so results remain consistent across runs."
        }
    ]

    return render(req, 'admin/train-test-split.html', {"cards": cards})

#------------------------------------Data-Analysis-----------------------------------------

from .utils import load_dataset, plot_to_base64
import seaborn as sns
import matplotlib.pyplot as plt
from django.contrib import messages
from django.shortcuts import render, redirect

def data_correlation(request):
    df, error = load_dataset()
    if error:
        messages.error(request, error)
        return redirect("admin_view")

    numeric_df = df.select_dtypes(include="number")
    if numeric_df.empty:
        messages.error(request, "No numeric columns found for correlation.")
        return redirect("admin_view")

    plt.figure(figsize=(10, 8))
    sns.heatmap(numeric_df.corr(), annot=True, fmt=".2f", cmap="coolwarm")
    plt.title("Data Correlation")

    graphic = plot_to_base64()
    return render(request, "admin/plots.html", {"graphic": graphic, "title": "Data Correlation"})


from .utils import load_dataset, figure_to_base64
import seaborn as sns

def features_relation(request):
    df, error = load_dataset()
    if error:
        messages.error(request, error)
        return redirect("admin_view")

    g = sns.pairplot(df, diag_kind="hist")  # scatter + hist
    graphic = figure_to_base64(g)

    return render(request, "admin/plots.html", {
        "graphic": graphic,
        "title": "Feature Relationships"
    })

# def confusion_matrix_view(request):
#     df, error = load_dataset()
#     if error:
#         messages.error(request, error)
#         return redirect("admin_view")

#     g = sns.pairplot(df, diag_kind="hist")  # scatter + hist
#     graphic = figure_to_base64(g)

#     return render(request, "admin/plots.html", {
#         "graphic": graphic,
#         "title": "Confusion matrix"
#     })
from django.shortcuts import render
from django.templatetags.static import static

def confusion_matrix_view(request):
    """
    View to display the confusion matrix image.
    Uses a static PNG file (output.png) instead of generating a plot.
    """
    # Path to the static image
    image_url = static("main/images/output.png")  # Make sure output.png is in static/images/

    return render(request, "admin/plots.html", {
        "graphic": image_url,  # matches your template's <img src="{{ graphic }}">
        "title": "Confusion Matrix"
    })


from .utils import load_dataset, plot_to_base64
from sklearn.metrics import confusion_matrix as sk_confusion_matrix
import seaborn as sns
import joblib
from django.conf import settings



# 5. Model Performance Comparison
def model_comparison_view(request):
    model = joblib.load(settings.BASE_DIR / "dt_yt.pkl")

    X = df.drop(columns=["result", "User_ID"])
    y_true = df["result"]
    y_pred = model.predict(X)

    # Real metrics for Decision Tree
    accuracy = [accuracy_score(y_true, y_pred)]
    precision = [precision_score(y_true, y_pred, average="weighted", zero_division=0)]
    recall = [recall_score(y_true, y_pred, average="weighted", zero_division=0)]
    f1 = [f1_score(y_true, y_pred, average="weighted", zero_division=0)]

    # Dummy placeholders for other models (you can replace later)
    models = ["DecisionTree", "RandomForest", "XGBoost", "BERT"]
    accuracy += [0.89, 0.91, 0.95]
    precision += [0.88, 0.90, 0.94]
    recall += [0.87, 0.91, 0.96]
    f1 += [0.88, 0.91, 0.95]

    metrics = {"Accuracy": accuracy, "Precision": precision, "Recall": recall, "F1": f1}
    df_metrics = pd.DataFrame(metrics, index=models)

    df_metrics.plot(kind="bar", figsize=(8,6))
    plt.title("Model Performance Comparison")
    plt.ylabel("Score")
    plt.ylim(0,1)
    plt.xticks(rotation=0)
    graphic = render_plot_to_base64()
    return render(request, "admin/plots.html", {"graphic": graphic, "title": "Model Comparison"})


#--------------------------------Data-Analysis End-----------------------------------------

import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import io
import base64
from django.shortcuts import render

def render_plot_to_base64():
    """Convert the current matplotlib plot to a base64 string for Django template."""
    buf = io.BytesIO()
    plt.savefig(buf, format='png', bbox_inches='tight')
    buf.seek(0)
    string = base64.b64encode(buf.read()).decode('utf-8')
    buf.close()
    return string

def target_column(request):
    # Load your dataset
    df = pd.read_csv(r'D:\emotion_app\Emotion_Detection\clean_emotion.csv')  # Update path

    # Try to automatically detect target column
    # If you know it, just set target_col = 'YourColumnName'
    categorical_cols = df.select_dtypes(include=['object', 'category']).columns
    if len(categorical_cols) == 0:
        return render(request, "admin/target-column.html", {
            "error": "No categorical/text column found for target distribution."
        })
    elif len(categorical_cols) == 1:
        target_col = categorical_cols[0]
    else:
        # Multiple categorical columns: pick one manually or the first one
        target_col = categorical_cols[0]

    # Metadata for the card
    card = {
        "title": "Target Column Distribution",
        "description": (
            f"This chart shows the distribution of the target variable '{target_col}'. "
            "If the dataset is imbalanced, it may bias the model towards the majority class. "
            "Consider techniques such as oversampling, undersampling, class weighting, "
            "or evaluation metrics beyond accuracy (e.g., precision, recall, F1-score)."
        )
    }

    # Generate target distribution plot
    plt.figure(figsize=(6, 4))
    sns.countplot(x=target_col, data=df, palette="Set2")
    plt.title(f"Target Column Distribution ({target_col})")
    plt.xlabel("Emotion Label")
    plt.ylabel("Count")

    graphic = render_plot_to_base64()
    plt.close()  # Close the plot to avoid overlap in multiple requests

    return render(request, "admin/target-column.html", {
        "graphic": graphic,
        "card": card
    })

#-------------------------Algorithms------------------------


from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
import pandas as pd

def load_and_prepare_data():
    try:
        # Load your cleaned emotion dataset
        df = pd.read_csv(r'D:\emotion_app\Emotion_Detection\clean_emotion.csv')
    except Exception as e:
        return None, None, None, None, None, None, None, f"Error loading data: {e}"

    # Check if target column exists
    if 'result' not in df.columns:
        return None, None, None, None, None, None, None, "'result' column missing"

    # Features (drop User_ID and target column)
    X = df.drop(columns=['User_ID', 'result'])

    # Target column
    y = df['result']

    # Ensure correct dtypes for ML
    X = X.astype('float32')  # Assuming numeric features like embeddings or rumination scores
    y = y.astype('int')

    # Split dataset
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=11
    )

    # Scale features
    scaler = StandardScaler()
    X_train = scaler.fit_transform(X_train)
    X_test = scaler.transform(X_test)

    return X_train, X_test, y_train.values, y_test.values, X, y, list(X.columns), None


# views.py

from django.shortcuts import render, redirect
from django.contrib import messages
from .models import RandomForestModel
from .utils import load_and_prepare_data  # Make sure your function is imported
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import cross_val_score
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report


def random_forest(request):
    context = {
        "title": "Random Forest Algorithm",
        "description": "Random Forest builds multiple decision trees and combines their results to improve accuracy. "
                       "It uses random subsets of data and features for each tree, reducing overfitting and increasing robustness. "
                       "Commonly used for classification and regression tasks.",
        "link": "rf_result"
    }
    return render(request, 'admin/algorithm-details.html', context)


from django.shortcuts import render, redirect
from django.contrib import messages
import pandas as pd
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import LabelEncoder
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
from .models import RandomForestModel

def rf_result(request):
    # Optional: custom dataset path
    dataset_path = r'D:\emotion_app\Emotion_Detection\clean_emotion.csv'

    # Step 0: Check if results already exist
    latest_result = RandomForestModel.objects.last()
    if latest_result:
        messages.success(request, "Fetched existing Random Forest results.")
        return render(request, 'admin/algorithm-result.html', {
            'name': latest_result.Name,
            'accuracy': latest_result.Accuracy,
            'precision': latest_result.Precision,
            'recall': latest_result.Recall,
            'f1': latest_result.F1_Score,
            'report': "Previously computed. Report not stored."
        })

    # Step 1: Load dataset
    try:
        df = pd.read_csv(dataset_path)
    except Exception as e:
        messages.error(request, f"Error loading dataset: {e}")
        return redirect('admin_upload')

    # Step 1a: Encode labels
    target_col = 'label'
    if target_col not in df.columns:
        messages.error(request, f"'{target_col}' column missing in dataset")
        return redirect('admin_upload')

    le = LabelEncoder()
    y = le.fit_transform(df[target_col])

    # Step 2: Convert text to numeric features using TF-IDF
    vectorizer = TfidfVectorizer(max_features=5000)
    X = vectorizer.fit_transform(df['text'])

    # Step 3: Train-test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=42
    )

    # Step 4: Train Random Forest
    model = RandomForestClassifier(random_state=42)
    model.fit(X_train, y_train)

    # Step 5: Predictions & metrics
    y_pred = model.predict(X_test)
    test_accuracy = accuracy_score(y_test, y_pred) * 100
    precision = precision_score(y_test, y_pred, average='weighted', zero_division=0) * 100
    recall = recall_score(y_test, y_pred, average='weighted', zero_division=0) * 100
    f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0) * 100
    report_text = classification_report(y_test, y_pred)

    # Step 6: Cross-validation
    try:
        cv_scores = cross_val_score(model, X, y, cv=5)
        cv_mean = cv_scores.mean() * 100
    except Exception as e:
        print("Cross-validation failed:", e)
        cv_mean = 0.0

    # Step 7: Save results to DB
    RandomForestModel.objects.create(
        Name="Random Forest Classifier",
        Accuracy=f"{test_accuracy:.2f}",
        Precision=f"{precision:.2f}",
        Recall=f"{recall:.2f}",
        F1_Score=f"{f1:.2f}"
    )

    # Step 8: Render results
    context = {
        'name': "Random Forest Classifier",
        'accuracy': f"{test_accuracy:.2f}",
        'precision': f"{precision:.2f}",
        'recall': f"{recall:.2f}",
        'f1': f"{f1:.2f}",
        'report': report_text.replace('\n', '<br>'),
        'cv_score': f"{cv_mean:.2f}"
    }

    messages.success(request, 'Random Forest executed successfully.')
    return render(request, 'admin/algorithm-result.html', context)


# views.py


from xgboost import XGBClassifier

def xg_boost(request):
    context = {
        "title": "XGBoost Algorithm",
        "description": (
            "XGBoost (Extreme Gradient Boosting) is an optimized and scalable implementation of gradient boosting "
            "used for supervised learning tasks like classification and regression. It builds decision trees sequentially, "
            "where each new tree corrects the errors of the previous ones. Known for its regularization, parallel processing, "
            "and handling of missing values, XGBoost is fast, accurate, and suitable for large datasets."
        ),
        "link": "xg_result"
    }
    return render(request, 'admin/algorithm-details.html', context)


from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
from sklearn.feature_extraction.text import TfidfVectorizer
from xgboost import XGBClassifier
from django.contrib import messages
from django.shortcuts import render, redirect
from .models import XGBoostModel
import pandas as pd

def xg_result(request):
    # Optional: custom dataset path
    dataset_path = r'D:\emotion_app\Emotion_Detection\clean_emotion.csv'

    # Step 0: Check if result already exists
    latest_result = XGBoostModel.objects.last()
    if latest_result:
        messages.success(request, "Fetched existing XGBoost results.")
        return render(request, 'admin/algorithm-result.html', {
            'name': latest_result.Name,
            'accuracy': latest_result.Accuracy,
            'precision': latest_result.Precision,
            'recall': latest_result.Recall,
            'f1': latest_result.F1_Score,
            'report': "Previously computed. Report not stored."
        })

    # Step 1: Load dataset
    try:
        df = pd.read_csv(dataset_path)
    except Exception as e:
        messages.error(request, f"Error loading dataset: {e}")
        return redirect('admin_upload')

    # Step 1a: Prepare labels
    target_col = 'label'
    if target_col not in df.columns:
        messages.error(request, f"'{target_col}' column missing in dataset")
        return redirect('admin_upload')

    le = LabelEncoder()
    y = le.fit_transform(df[target_col])

    # Step 2: Convert text to numeric features using TF-IDF
    vectorizer = TfidfVectorizer(max_features=5000)
    X = vectorizer.fit_transform(df['text'])

    # Step 3: Train-test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=42
    )

    # Step 4: Train XGBoost model
    xgb_model = XGBClassifier(use_label_encoder=False, eval_metric='mlogloss', random_state=42)
    xgb_model.fit(X_train, y_train)

    # Step 5: Predictions
    y_pred = xgb_model.predict(X_test)

    # Step 6: Evaluation metrics
    test_accuracy = accuracy_score(y_test, y_pred) * 100
    precision = precision_score(y_test, y_pred, average='weighted', zero_division=0) * 100
    recall = recall_score(y_test, y_pred, average='weighted', zero_division=0) * 100
    f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0) * 100
    report_text = classification_report(y_test, y_pred)

    # Step 7: Cross-validation
    try:
        cv_scores = cross_val_score(xgb_model, X, y, cv=5)
        cv_mean = cv_scores.mean() * 100
    except Exception as e:
        print("Cross-validation failed:", e)
        cv_mean = 0.0

    # Step 8: Save results to DB
    XGBoostModel.objects.create(
        Name="XGBoost Classifier",
        Accuracy=f"{test_accuracy:.2f}",
        Precision=f"{precision:.2f}",
        Recall=f"{recall:.2f}",
        F1_Score=f"{f1:.2f}"
    )

    # Step 9: Render results
    context = {
        'name': "XGBoost Classifier",
        'accuracy': f"{test_accuracy:.2f}",
        'precision': f"{precision:.2f}",
        'recall': f"{recall:.2f}",
        'f1': f"{f1:.2f}",
        'report': report_text.replace('\n', '<br>'),
        'cv_score': f"{cv_mean:.2f}"
    }

    messages.success(request, 'XGBoost executed successfully.')
    return render(request, 'admin/algorithm-result.html', context)

from django.shortcuts import render, redirect
from django.contrib import messages
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Embedding, Bidirectional, LSTM, Dropout, Dense
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.preprocessing.sequence import pad_sequences
from tensorflow.keras.utils import to_categorical
from tensorflow.keras.optimizers import Adam
from .models import BiLSTMModel

# --- BiLSTM description page ---
def bilstm_view(request):
    context = {
        "title": "BiLSTM Algorithm",
        "description": (
            "Bidirectional LSTM (BiLSTM) is a type of RNN that processes sequences in both forward and backward directions, "
            "capturing past and future context. Ideal for text classification, sentiment analysis, and NLP tasks."
        ),
        "link": "bilstm_result"
    }
    return render(request, 'admin/algorithm-details.html', context)


# --- BiLSTM result page ---
from django.shortcuts import render, redirect
from django.contrib import messages
import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.utils.class_weight import compute_class_weight
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Embedding, Bidirectional, LSTM, Dropout, Dense, Flatten
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.preprocessing.sequence import pad_sequences
from tensorflow.keras.utils import to_categorical
from tensorflow.keras.optimizers import Adam
from .models import BiLSTMModel

def bilstm_result(request):
    # Step 0: Check if result already exists
    latest_result = BiLSTMModel.objects.last()
    if latest_result:
        messages.success(request, "Fetched existing BiLSTM results.")
        return render(request, 'admin/algorithm-result.html', {
            'name': latest_result.Name,
            'accuracy': latest_result.Accuracy,
            'precision': latest_result.Precision,
            'recall': latest_result.Recall,
            'f1': latest_result.F1_Score,
            'report': "Previously computed. Report not stored."
        })

    # Step 1: Load dataset
    dataset_path = r'D:\emotion_app\Emotion_Detection\clean_emotion.csv'
    df = pd.read_csv(dataset_path)

    # Step 2: Encode labels
    le = LabelEncoder()
    y_labels = le.fit_transform(df['label'])
    num_classes = len(le.classes_)
    y = to_categorical(y_labels, num_classes=num_classes)

    # Step 3: Tokenize text
    max_words = 15000  # larger vocab
    max_len = 256
    tokenizer = Tokenizer(num_words=max_words, oov_token="<OOV>")
    tokenizer.fit_on_texts(df['text'])
    sequences = tokenizer.texts_to_sequences(df['text'])
    X = pad_sequences(sequences, maxlen=max_len, padding='post', truncating='post')

    # Step 4: Train-test split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y_labels)

    # Step 5: Compute class weights
    class_weights = compute_class_weight(class_weight='balanced', classes=np.unique(y_labels), y=y_labels)
    class_weights_dict = dict(enumerate(class_weights))

    # Step 6: Build BiLSTM model
    embedding_dim = 256
    model = Sequential()
    model.add(Embedding(input_dim=max_words, output_dim=embedding_dim, input_length=max_len))
    model.add(Bidirectional(LSTM(128, return_sequences=True)))  # bigger LSTM
    model.add(Dropout(0.5))
    model.add(Flatten())  # use all outputs
    model.add(Dense(num_classes, activation='softmax'))

    model.compile(optimizer=Adam(learning_rate=1e-3),  # faster LR
                  loss='categorical_crossentropy',
                  metrics=['accuracy'])

    # Step 7: Train model
    model.fit(X_train, y_train, epochs=20, batch_size=32, validation_split=0.2, class_weight=class_weights_dict)

    # Step 8: Evaluate
    y_test_pred = np.argmax(model.predict(X_test), axis=-1)
    y_test_true = np.argmax(y_test, axis=-1)

    test_accuracy = accuracy_score(y_test_true, y_test_pred) * 100
    precision = precision_score(y_test_true, y_test_pred, average='weighted', zero_division=0) * 100
    recall = recall_score(y_test_true, y_test_pred, average='weighted', zero_division=0) * 100
    f1 = f1_score(y_test_true, y_test_pred, average='weighted', zero_division=0) * 100
    report_text = classification_report(y_test_true, y_test_pred)

    # Step 9: Save to DB
    BiLSTMModel.objects.create(
        Name="Optimized BiLSTM",
        Accuracy=f"{test_accuracy:.2f}",
        Precision=f"{precision:.2f}",
        Recall=f"{recall:.2f}",
        F1_Score=f"{f1:.2f}"
    )

    # Step 10: Render results
    context = {
        'name': "Optimized BiLSTM",
        'accuracy': f"{test_accuracy:.2f}",
        'precision': f"{precision:.2f}",
        'recall': f"{recall:.2f}",
        'f1': f"{f1:.2f}",
        'report': report_text.replace('\n', '<br>')
    }
    messages.success(request, 'Optimized BiLSTM executed successfully.')
    return render(request, 'admin/algorithm-result.html', context)

# views.py

# views.py

# ------------------ IMPORTS ------------------
from django.shortcuts import render, redirect
from django.contrib import messages
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import cross_val_score
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report

# Import your dataset loader and model
from .models import LogisticRegressionModel
from .utils import load_and_prepare_data  # adjust import based on your project

# ------------------ LOGISTIC REGRESSION ------------------
def logistic_regression(request):
    context = {
        "title": "Logistic Regression Algorithm",
        "description": (
            "Logistic Regression is a supervised learning algorithm used for binary and multi-class classification problems. "
            "It models the probability of an outcome belonging to a class using the logistic (sigmoid) function, mapping values between 0 and 1. "
            "Widely used in applications like spam detection, medical diagnosis, and customer churn prediction."
        ),
        "link": "lr_result"
    }
    return render(request, 'admin/algorithm-details.html', context)


from django.shortcuts import render, redirect
from django.contrib import messages
from .models import LogisticRegressionModel
import pandas as pd
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import LabelEncoder
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report

def lr_result(request):
    # Optional: custom dataset path
    dataset_path = r'D:\emotion_app\Emotion_Detection\clean_emotion.csv'

    # Step 0: Check if result already exists
    latest_result = LogisticRegressionModel.objects.last()
    if latest_result:
        messages.success(request, "Fetched existing Logistic Regression results.")
        return render(request, 'admin/algorithm-result.html', {
            'name': latest_result.Name,
            'accuracy': latest_result.Accuracy,
            'precision': latest_result.Precision,
            'recall': latest_result.Recall,
            'f1': latest_result.F1_Score,
            'report': "Previously computed. Report not stored."
        })

    # Step 1: Load dataset
    try:
        df = pd.read_csv(dataset_path)
    except Exception as e:
        messages.error(request, f"Error loading dataset: {e}")
        return redirect('admin_upload')

    target_col = 'label'
    if target_col not in df.columns:
        messages.error(request, f"'{target_col}' column missing in dataset")
        return redirect('admin_upload')

    # Step 2: Encode labels
    le = LabelEncoder()
    y = le.fit_transform(df[target_col])

    # Step 3: TF-IDF vectorization for text
    vectorizer = TfidfVectorizer(max_features=5000)
    X = vectorizer.fit_transform(df['text'])

    # Step 4: Train-test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=42
    )

    # Step 5: Train Logistic Regression
    lr_model = LogisticRegression(max_iter=1000, random_state=42)
    lr_model.fit(X_train, y_train)

    # Step 6: Predictions & metrics
    y_pred = lr_model.predict(X_test)
    test_accuracy = accuracy_score(y_test, y_pred) * 100
    precision = precision_score(y_test, y_pred, average='weighted', zero_division=0) * 100
    recall = recall_score(y_test, y_pred, average='weighted', zero_division=0) * 100
    f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0) * 100
    report_text = classification_report(y_test, y_pred)

    # Step 7: Cross-validation
    try:
        cv_scores = cross_val_score(lr_model, X, y, cv=5)
        cv_mean = cv_scores.mean() * 100
    except Exception as e:
        print("Cross-validation failed:", e)
        cv_mean = 0.0

    # Step 8: Save results to DB
    LogisticRegressionModel.objects.create(
        Name="Logistic Regression",
        Accuracy=f"{test_accuracy:.2f}",
        Precision=f"{precision:.2f}",
        Recall=f"{recall:.2f}",
        F1_Score=f"{f1:.2f}"
    )

    # Step 9: Render results
    context = {
        'name': "Logistic Regression",
        'accuracy': f"{test_accuracy:.2f}",
        'precision': f"{precision:.2f}",
        'recall': f"{recall:.2f}",
        'f1': f"{f1:.2f}",
        'report': report_text.replace('\n', '<br>'),
        'cv_score': f"{cv_mean:.2f}"
    }

    messages.success(request, 'Logistic Regression executed successfully.')
    return render(request, 'admin/algorithm-result.html', context)

# views.py


from .models import DecisionTreeModel
from .utils import load_and_prepare_data
import pandas as pd
import numpy as np
import joblib
import matplotlib.pyplot as plt
import seaborn as sns
from django.shortcuts import render, redirect
from django.contrib import messages
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, confusion_matrix


def decision_tree(request):
    context = {
        "title": "Decision Tree Algorithm",
        "description": (
            "Decision Tree is a supervised learning algorithm used for classification and regression. "
            "It splits data into branches based on feature values to make predictions. "
            "Decision Trees are easy to interpret, handle both numerical and categorical data, "
            "and can capture complex relationships in the data."
        ),
        "link": "dt_result"
    }
    return render(request, 'admin/algorithm-details.html', context)


from django.shortcuts import render, redirect
from django.contrib import messages
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
from .models import DecisionTreeModel

def dt_result(request):
    # Optional: custom dataset path
    dataset_path = r'D:\emotion_app\Emotion_Detection\clean_emotion.csv'

    # Step 0: Check if result already exists
    latest_result = DecisionTreeModel.objects.last()
    if latest_result:
        messages.success(request, "Fetched existing Decision Tree results.")
        return render(request, 'admin/algorithm-result.html', {
            'name': latest_result.Name,
            'accuracy': latest_result.Accuracy,
            'precision': latest_result.Precision,
            'recall': latest_result.Recall,
            'f1': latest_result.F1_Score,
            'report': "Previously computed. Report not stored."
        })

    # Step 1: Load dataset
    try:
        df = pd.read_csv(dataset_path)
    except Exception as e:
        messages.error(request, f"Error loading dataset: {e}")
        return redirect('admin_upload')

    # Step 1a: Check target column
    target_col = 'label'
    if target_col not in df.columns:
        messages.error(request, f"'{target_col}' column missing in dataset")
        return redirect('admin_upload')

    # Step 2: Encode labels
    le = LabelEncoder()
    y = le.fit_transform(df[target_col])

    # Step 3: Convert text to numeric features using TF-IDF
    vectorizer = TfidfVectorizer(max_features=5000)
    X = vectorizer.fit_transform(df['text'])  # returns numeric sparse matrix

    # Step 4: Train-test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=42
    )

    # Step 5: Train Decision Tree
    dt_model = DecisionTreeClassifier(random_state=42)
    dt_model.fit(X_train, y_train)

    # Step 6: Predictions & metrics
    y_pred = dt_model.predict(X_test)
    test_accuracy = accuracy_score(y_test, y_pred) * 100
    precision = precision_score(y_test, y_pred, average='weighted', zero_division=0) * 100
    recall = recall_score(y_test, y_pred, average='weighted', zero_division=0) * 100
    f1 = f1_score(y_test, y_pred, average='weighted', zero_division=0) * 100
    report_text = classification_report(y_test, y_pred)

    # Step 7: Save results
    DecisionTreeModel.objects.create(
        Name="Decision Tree Classifier",
        Accuracy=f"{test_accuracy:.2f}",
        Precision=f"{precision:.2f}",
        Recall=f"{recall:.2f}",
        F1_Score=f"{f1:.2f}"
    )

    # Step 8: Render results
    context = {
        'name': "Decision Tree Classifier",
        'accuracy': f"{test_accuracy:.2f}",
        'precision': f"{precision:.2f}",
        'recall': f"{recall:.2f}",
        'f1': f"{f1:.2f}",
        'report': report_text.replace('\n', '<br>')
    }

    messages.success(request, 'Decision Tree executed successfully.')
    return render(request, 'admin/algorithm-result.html', context)

# views.py

from django.shortcuts import render, redirect
from django.contrib import messages
from .models import NeuralNetworkModel
from .utils import load_and_prepare_data
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import cross_val_score, KFold
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
import numpy as np
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout
from tensorflow.keras.utils import to_categorical

from sklearn.preprocessing import LabelEncoder
from keras.utils import to_categorical
from keras.models import Sequential
from keras.layers import Dense, Dropout
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
import numpy as np
from django.contrib import messages
from django.shortcuts import render, redirect

def neural_network(request):
    context = {
        "title": "Neural Network (Keras Sequential Model)",
        "description": (
            "Neural Networks are a set of algorithms modeled after the human brain, capable of "
            "learning patterns from data. The Keras Sequential API allows building feedforward networks "
            "with layers of neurons. Commonly used for complex tasks like emotion detection, image recognition, and NLP."
        ),
        "link": "nn_result"
    }
    return render(request, 'admin/algorithm-details.html', context)


from django.shortcuts import render, redirect
from django.contrib import messages
from .models import NeuralNetworkModel
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.preprocessing import LabelEncoder
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score, classification_report
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Dense, Dropout
from tensorflow.keras.utils import to_categorical

def nn_result(request):
    # Optional: custom dataset path
    dataset_path = r'D:\emotion_app\Emotion_Detection\clean_emotion.csv'

    # Step 0: Check if result already exists
    latest_result = NeuralNetworkModel.objects.last()
    if latest_result:
        messages.success(request, "Fetched existing Neural Network results.")
        return render(request, 'admin/algorithm-result.html', {
            'name': latest_result.Name,
            'accuracy': latest_result.Accuracy,
            'precision': latest_result.Precision,
            'recall': latest_result.Recall,
            'f1': latest_result.F1_Score,
            'report': "Previously computed. Report not stored."
        })

    # Step 1: Load dataset
    try:
        df = pd.read_csv(dataset_path)
    except Exception as e:
        messages.error(request, f"Error loading dataset: {e}")
        return redirect('admin_upload')

    target_col = 'label'
    if target_col not in df.columns:
        messages.error(request, f"'{target_col}' column missing in dataset")
        return redirect('admin_upload')

    # Step 2: Encode labels
    le = LabelEncoder()
    y = le.fit_transform(df[target_col])
    num_classes = len(le.classes_)

    # Step 3: TF-IDF vectorization
    vectorizer = TfidfVectorizer(max_features=5000)
    X = vectorizer.fit_transform(df['text']).toarray()  # Convert to dense array for Keras

    # Step 4: Train-test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.3, random_state=42
    )

    # Step 5: One-hot encode targets for Keras
    y_train_cat = to_categorical(y_train, num_classes)
    y_test_cat = to_categorical(y_test, num_classes)

    # Step 6: Build Neural Network
    model = Sequential()
    model.add(Dense(128, input_dim=X_train.shape[1], activation='relu'))
    model.add(Dropout(0.3))
    model.add(Dense(64, activation='relu'))
    model.add(Dropout(0.2))
    model.add(Dense(num_classes, activation='softmax'))

    model.compile(loss='categorical_crossentropy', optimizer='adam', metrics=['accuracy'])

    # Step 7: Train model
    model.fit(X_train, y_train_cat, epochs=30, batch_size=16, verbose=0)

    # Step 8: Predictions
    train_pred = np.argmax(model.predict(X_train), axis=1)
    test_pred = np.argmax(model.predict(X_test), axis=1)

    # Step 9: Evaluation metrics
    test_accuracy = accuracy_score(y_test, test_pred) * 100
    precision = precision_score(y_test, test_pred, average='weighted', zero_division=0) * 100
    recall = recall_score(y_test, test_pred, average='weighted', zero_division=0) * 100
    f1 = f1_score(y_test, test_pred, average='weighted', zero_division=0) * 100
    report_text = classification_report(y_test, test_pred)

    # Step 10: Save results
    NeuralNetworkModel.objects.create(
        Name="Neural Network (Keras Sequential)",
        Accuracy=f"{test_accuracy:.2f}",
        Precision=f"{precision:.2f}",
        Recall=f"{recall:.2f}",
        F1_Score=f"{f1:.2f}"
    )

    # Step 11: Render results
    context = {
        'name': "Neural Network (Keras Sequential)",
        'accuracy': f"{test_accuracy:.2f}",
        'precision': f"{precision:.2f}",
        'recall': f"{recall:.2f}",
        'f1': f"{f1:.2f}",
        'report': report_text.replace('\n', '<br>')
    }

    messages.success(request, 'Neural Network executed successfully.')
    return render(request, 'admin/algorithm-result.html', context)





#------------------Algo ENd-------------------------
from django.shortcuts import render, redirect
from django.contrib import messages
from .models import (
    DecisionTreeModel,
    RandomForestModel,
    LogisticRegressionModel,
    XGBoostModel,
    NeuralNetworkModel,
    BiLSTMModel  # <-- Added
)

def graphcomparison(request):
    dt_details = DecisionTreeModel.objects.last()
    rf_details = RandomForestModel.objects.last()
    lr_details = LogisticRegressionModel.objects.last()
    xgb_details = XGBoostModel.objects.last()
    nn_details = NeuralNetworkModel.objects.last()
    bilstm_details = BiLSTMModel.objects.last()  # <-- Added

    if not all([dt_details, rf_details, lr_details, xgb_details, nn_details, bilstm_details]):
        messages.error(request, 'Run all algorithms first to generate comparison.')
        return redirect('decision_tree')

    # **Keys match template**
    context = {
        'lr_accuracy': float(lr_details.Accuracy),
        'dt_accuracy': float(dt_details.Accuracy),
        'rf_accuracy': float(rf_details.Accuracy),
        'xgb_accuracy': float(xgb_details.Accuracy),
        'nn_accuracy': float(nn_details.Accuracy),
        'bilstm_accuracy': float(bilstm_details.Accuracy),  # <-- Added
    }

    return render(request, "admin/comparison-graph.html", context)


def feedback(req):
    feed = Feedback.objects.all().order_by("-Feed_id")  # newest first
    paginator = Paginator(feed, 5)  # show 5 feedbacks per page
    page_number = req.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(req, "admin/admin-feedback.html", {"back": page_obj})

def sentimentanalysis(req):
    fee = Feedback.objects.all().order_by("-Feed_id")  # newest first
    paginator = Paginator(fee, 5)  # show 5 feedbacks per page
    page_number = req.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(req, "admin/sentiment-analysis.html", {"cat": page_obj})


def sentimentanalysisgraph(req):
    positive = Feedback.objects.filter(Sentiment="positive").count()
    very_positive = Feedback.objects.filter(Sentiment="very positive").count()
    negative = Feedback.objects.filter(Sentiment="negative").count()
    very_negative = Feedback.objects.filter(Sentiment="very negative").count()
    neutral = Feedback.objects.filter(Sentiment="neutral").count()
    context = {
        "vp": very_positive,
        "p": positive,
        "neg": negative,
        "vn": very_negative,
        "ne": neutral,
    }
    return render(req, "admin/sentiment-analysis-graph.html", context)

   