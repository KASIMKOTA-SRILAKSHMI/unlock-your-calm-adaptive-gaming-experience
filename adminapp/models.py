from django.db import models

# No need for BaseModelWithAutoIncrement for a standard DB.
# Let Django handle auto-incrementing primary keys.

class UploadDatasetModel(models.Model):
    dataset = models.FileField(upload_to='dataset/')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    file_size = models.PositiveBigIntegerField(default=0)
 # Added file_size field

    @property
    def human_size(self):
        try:
            size = self.file_size  # Use the stored file_size
        except Exception:
            return "0 Bytes"

        # Format size
        if size < 1024:
            return f"{size} Bytes"
        elif size < 1024 * 1024:
            return f"{size / 1024:.2f} KB"
        elif size < 1024 * 1024 * 1024:
            return f"{size / (1024 * 1024):.2f} MB"
        else:
            return f"{size / (1024 * 1024 * 1024):.2f} GB"


class DecisionTreeModel(models.Model):
    # Using Django's default auto-incrementing primary key
    Name = models.CharField(max_length=100)
    Accuracy = models.FloatField()
    Precision = models.FloatField()
    Recall = models.FloatField()
    F1_Score = models.FloatField()

    class Meta:
        db_table = 'decision_tree'


class RandomForestModel(models.Model):
    # Using Django's default auto-incrementing primary key
    Name = models.CharField(max_length=100)
    Accuracy = models.FloatField()
    Precision = models.FloatField()
    Recall = models.FloatField()
    F1_Score = models.FloatField()

    class Meta:
        db_table = 'Random_Forest'


class LogisticRegressionModel(models.Model):
    # Using Django's default auto-incrementing primary key
    Name = models.CharField(max_length=100)
    Accuracy = models.FloatField()
    Precision = models.FloatField()
    Recall = models.FloatField()
    F1_Score = models.FloatField()

    class Meta:
        db_table = 'Logistic_Regression'


class XGBoostModel(models.Model):
    # Using Django's default auto-incrementing primary key
    Name = models.CharField(max_length=100)
    Accuracy = models.FloatField()
    Precision = models.FloatField()
    Recall = models.FloatField()
    F1_Score = models.FloatField()

    class Meta:
        db_table = 'XGBoost'


class NeuralNetworkModel(models.Model):
    # Using Django's default auto-incrementing primary key
    Name = models.CharField(max_length=100)
    Accuracy = models.FloatField()
    Precision = models.FloatField()
    Recall = models.FloatField()
    F1_Score = models.FloatField()

    class Meta:
        db_table = 'Neural_Network'

class BiLSTMModel(models.Model):
     Random_ID = models.AutoField(primary_key = True)
     Accuracy = models.TextField(max_length = 100)
     Precision = models.TextField(max_length = 100) 
     F1_Score = models.TextField(max_length = 100)
     Recall = models.TextField(max_length = 100)
     Name = models.TextField(max_length = 100)
    
     class Meta:
         db_table ='bilstm'
class ComparisonGraphModel(models.Model):
    S_No = models.AutoField(primary_key=True)
    DecisionTree = models.FloatField(null=True)
    RandomForest = models.FloatField(null=True)
    LogisticRegression = models.FloatField(null=True)
    XGBoost = models.FloatField(null=True)
    NeuralNetwork = models.FloatField(null=True)
    BiLSTM = models.FloatField(null=True)  # <-- added field for BiLSTM

    class Meta:
        db_table = "comparison_graph"
