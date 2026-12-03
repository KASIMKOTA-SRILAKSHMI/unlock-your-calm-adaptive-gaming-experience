from django.db import models

class UserModel(models.Model):
    user_id = models.AutoField(primary_key=True)
    user_name = models.CharField(max_length=50)
    user_email = models.EmailField(unique=True)
    user_age = models.IntegerField(null=True, blank=True)
    user_address = models.CharField(max_length=200, blank=True)
    user_contact = models.CharField(max_length=15, blank=True)
    user_password = models.CharField(max_length=128)
    user_image = models.ImageField(
        upload_to="user_images/",
        blank=True,
        null=True,
        default="user_images/default_profile.png"
    )

    def __str__(self):
        return self.user_name


from django.db import models
from mainapp.models import UserModel   # <-- USE YOUR CUSTOM MODEL

class EmotionHistory(models.Model):
    user = models.ForeignKey(UserModel, on_delete=models.CASCADE)   # <-- FIXED
    input_text = models.TextField()
    predicted_emotion = models.CharField(max_length=50)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.user_name} - {self.predicted_emotion}"
