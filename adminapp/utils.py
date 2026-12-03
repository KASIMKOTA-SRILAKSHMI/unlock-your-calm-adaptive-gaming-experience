import base64
from io import BytesIO
import matplotlib.pyplot as plt

def render_plot_to_base64():
    buffer = BytesIO()
    plt.savefig(buffer, format='png', bbox_inches="tight")
    buffer.seek(0)
    image_png = buffer.getvalue()
    buffer.close()
    graphic = base64.b64encode(image_png).decode('utf-8')
    plt.close()
    return graphic


import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer

def load_and_prepare_data():
    try:
        df = pd.read_csv(r'C:\Users\VIKRAM\Desktop\emotion_detection_app\Emotion_Detection\cleaned_data.csv')  # or load from UploadDatasetModel
    except Exception as e:
        return None, None, None, None, None, None, None, f"Error loading dataset: {e}"

    # Features and target
    X = df['Journal_Entry'].values
    y = df['result'].values

    # Convert text to TF-IDF features
    vectorizer = TfidfVectorizer(max_features=5000)
    X = vectorizer.fit_transform(X)

    # Train/test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    return X_train, X_test, y_train, y_test, X, y, vectorizer, None


import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from io import BytesIO
import base64
from adminapp.models import UploadDatasetModel


def plot_to_base64():
    """Convert current matplotlib plot to base64 image string."""
    buf = BytesIO()
    plt.savefig(buf, format="png", bbox_inches="tight")
    buf.seek(0)
    img_data = base64.b64encode(buf.getvalue()).decode("utf-8")
    plt.close("all")
    return f"data:image/png;base64,{img_data}"


def figure_to_base64(fig):
    """Convert a Seaborn/Matplotlib figure object to base64 string."""
    buf = BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight")
    buf.seek(0)
    img_data = base64.b64encode(buf.getvalue()).decode("utf-8")
    plt.close("all")
    return f"data:image/png;base64,{img_data}"


def load_dataset():
    """Fetch most recent uploaded dataset from DB."""
    if not UploadDatasetModel.objects.exists():
        return None, "No dataset uploaded."

    dataset = UploadDatasetModel.objects.last()
    try:
        df = pd.read_csv(dataset.dataset.path)
        return df, None
    except Exception as e:
        return None, f"Error reading dataset: {e}"
