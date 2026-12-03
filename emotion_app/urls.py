"""emotion_app URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/3.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path


from django.contrib import admin
from django.urls import path
from django.conf import settings
from django.conf.urls.static import static

from mainapp import views as mainapp_views
from userapp import views as user_views
from adminapp import views as admin_views

urlpatterns = [
    # Admin site
    path('admin/', admin.site.urls),

    # Main pages
    path('', mainapp_views.index, name="index"),
    path('index', mainapp_views.index, name="index"),
    path('about/', mainapp_views.about, name="about"),
    path('contact', mainapp_views.contact, name="contact"),
    path('login', mainapp_views.login, name="login"),
    path('signup', mainapp_views.signup, name="signup"),
    path('admin-login', mainapp_views.admin_login, name="admin_login"),
    path('otp', mainapp_views.otp, name="otp"),

    # User
    path("user-dashboard", user_views.user_dashboard, name="user_dashboard"),
    path('predict/', user_views.predict_view, name='predict'),
    # path("predict-emotion/",user_views.emotion_predict_view, name="predict_emotion"),
    path("emotion-history/", user_views.emotion_history_view, name="emotion_history"),
    path('emotion/', user_views.emotion_predict_view, name='emotion_form'),
    # path("history/", user_views.history_view, name="history"),

    # path("speech-text/", user_views.speech_text_view, name="speech_text"),
   
    path("user-logout", user_views.user_logout, name="user_logout"),
    path("profile/", user_views.profile, name="profile"),
    path("userfeedback", user_views.userfeedback, name="userfeedback"),

      # Admin module
    path("admin-dashboard", admin_views.admin_dash, name="admin_dash"),
    path("all-users", admin_views.allusers, name="allusers"),
    path("pending-users", admin_views.pendingusers, name="pendingusers"),
    path('delete-user/<int:user_id>/', admin_views.delete_user, name='delete_user'),
    path('accept-user/<int:id>', admin_views.accept_user, name='accept_user'),
    path('reject-user/<int:id>', admin_views.reject_user, name='reject'),
    path('change-status/<int:id>', admin_views.change_status, name='change_status'),
    path('admin-logout', admin_views.adminlogout, name='adminlogout'),

path("admin-upload", admin_views.adminupload, name="admin_upload"),
path("admin-view", admin_views.adminview, name="admin_view"),
path('delete-dataset/<int:id>/', admin_views.delete_dataset, name='delete_dataset'),
 path('admin-view-result/<int:id>/', admin_views.adminviewresult, name='admin_view_result'),


    # Data Preprocessing
    path("dataset-overview", admin_views.data_overview, name="data_overview"),
    path("train-test-split", admin_views.train_split, name="train_split"),

    # EDA
    path('features-relation/', admin_views.features_relation, name='features_relation'),
    path('data-correlation/', admin_views.data_correlation, name='data_correlation'),
    path("confusion-matrix/", admin_views.confusion_matrix_view, name="confusion_matrix"),

    path("target-column", admin_views.target_column, name="target_column"),
    path("decision-tree", admin_views.decision_tree, name="decision_tree"),
    path("random-forest", admin_views.random_forest, name="random_forest"),
    path("xg-boost", admin_views.xg_boost, name="xg_boost"),
    path("neural-network", admin_views.neural_network, name="neural_network"),
    path("logistic-regression", admin_views.logistic_regression, name="logistic_regression"),
    path('bilstm/', admin_views.bilstm_view, name='bilstm_view'),

    # Result pages
path("decision-tree-result", admin_views.dt_result, name="dt_result"),
path("random-forest-result", admin_views.rf_result, name="rf_result"),
path("xgboost-result", admin_views.xg_result, name="xg_result"),
path("neural-network-result", admin_views.nn_result, name="nn_result"),
path("logistic-regression-result", admin_views.lr_result, name="lr_result"),
path('bilstm/result/', admin_views.bilstm_result, name='bilstm_result'),
# Graphs
    path("comparison-graph", admin_views.graphcomparison, name="comparison_graph"),

    # Feedback
    path('admin-feedback', admin_views.feedback, name="admin_feedback"),
    path("sentiment-analysis", admin_views.sentimentanalysis, name="sentiment_analysis"),
    path("sentiment-analysis-graph", admin_views.sentimentanalysisgraph, name="sentiment_analysis_graph"),
    # path('predict_catboost/', user_views.predict_catboost, name='predict_catboost'),
]
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)

