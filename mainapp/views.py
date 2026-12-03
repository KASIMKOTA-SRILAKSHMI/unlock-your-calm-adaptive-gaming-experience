from django.shortcuts import render, redirect
from mainapp.models import *
from django.contrib import messages 
from django.core.mail import send_mail
import ssl
import urllib.parse
from django.conf import settings
from django.core.paginator import Paginator
import urllib.request
import random
from .models import UserModel

# Create your views here.

def index(req):
    return render(req,"index.html")

def about(req):
    return render(req,"about.html")

def contact(req):
    if req.method == "POST":
        name = req.POST.get("Name")
        email = req.POST.get("Email")
        subject = req.POST.get("Subject")
        message = req.POST.get("Message")
        phone = req.POST.get("Phone")
        if not name or not email or not subject or not message or not phone:
            messages.warning(req, "Enter all the fields to continue")
            return render(req, 'contact.html')
        Contact_Us.objects.create(
            Full_Name=name, Email_Address=email, Subject=subject, Message=message, Phone=phone
        )
        messages.success(req, "Your message has been submitted successfully.")
    return render(req,"contact.html")


from django.shortcuts import render, redirect
from django.contrib import messages
from mainapp.models import UserModel
from django.utils import timezone

def login(request):
    if request.method == "POST":
        user_email = request.POST.get("email")
        password = request.POST.get("password")

        # Safely get the first matching user (prevents MultipleObjectsReturned)
        user = UserModel.objects.filter(user_email=user_email).first()

        if user:
            if user.user_password == password:  # If using plain text; else use hashed check
                # Update last login info
                user.Last_Login_Date = timezone.now().date()
                user.Last_Login_Time = timezone.now().time()
                user.No_Of_Times_Login = (user.No_Of_Times_Login or 0) + 1
                user.save()

                # Save user info in session
                request.session['user_id'] = user.user_id
                request.session['user_name'] = user.user_name
                request.session['user_email'] = user.user_email

                messages.success(request, "Login successful.")
                return redirect('user_dashboard')  # Change to your dashboard URL
            else:
                messages.error(request, "Invalid password.")
                return redirect('login')
        else:
            messages.error(request, "User does not exist.")
            return redirect('login')

    return render(request, "login.html")



def signup(req):
    if req.method == "POST":
        fullname = req.POST.get("name")
        email = req.POST.get("email")
        password = req.POST.get("password")
        age = req.POST.get("age")
        address = req.POST.get("address")
        phone = req.POST.get("phone")
        image = req.FILES.get("image")
        number = random.randint(1000, 9999)

        if not fullname or not email or not password or not age or not address or not phone or not image:
            messages.warning(req, "Enter all the fields to continue")
            return render(req, 'signup.html')

        # check duplicate
        if UserModel.objects.filter(user_email=email).exists():
            messages.warning(req, "Email already registered. Please login.")
            return redirect("login")

        # send OTP SMS + Mail
        sendSMS(fullname, number, phone)
        mail_message = f"Registration Successful.\nYour 4-digit OTP is {number}"
        send_mail("Verify your OTP", mail_message, settings.EMAIL_HOST_USER, [email])

        # save user
        UserModel.objects.create(
            user_name=fullname,
            user_email=email,
            user_contact=phone,
            user_age=age,
            user_password=password,
            user_address=address,
            user_image=image,
            Otp_Num=number,
            Otp_Status="pending",   # 👈 not yet verified
            User_Status="active",  # ✅ wait for admin approval

        )

        req.session["user_email"] = email
        messages.success(req, "Account created. Please verify OTP.")
        return redirect("otp")

    return render(req, "signup.html")

 
def admin_login(req):
    admin_name = "admin"
    admin_pwd = "admin"
    if req.method == "POST":
        admin_n = req.POST.get("username")
        admin_p = req.POST.get("password")
        if not admin_n or not admin_p:
            messages.warning(req, "Enter all the fields to continue")
            return render(req, 'admin-login.html')
        if admin_n == admin_name and admin_p == admin_pwd:
            messages.success(req, "You are logged in..")
            return redirect("admin_dash")
        else:
            messages.error(req, "You are trying to login with wrong details..")
            return redirect("admin_login")
    return render(req,"admin-login.html")

from django.shortcuts import render, redirect
from django.contrib import messages
from .models import UserModel   # ✅ import model properly

def otp(req):
    user_email = req.session.get("user_email")
    if not user_email:
        messages.error(req, "Session expired. Please login again.")
        return redirect("login")

    try:
        user_o = UserModel.objects.get(user_email=user_email)
    except UserModel.DoesNotExist:
        messages.error(req, "User not found.")
        return redirect("signup")

    if req.method == "POST":
        otp_digits = "".join([
            req.POST.get("otp1", ""),
            req.POST.get("otp2", ""),
            req.POST.get("otp3", ""),
            req.POST.get("otp4", "")
        ])

def otp(req):
    user_email = req.session.get("user_email")
    if not user_email:
        messages.error(req, "Session expired. Please login again.")
        return redirect("login")

    try:
        user_o = UserModel.objects.get(user_email=user_email)
    except UserModel.DoesNotExist:
        messages.error(req, "User not found.")
        return redirect("signup")

    if req.method == "POST":
        otp_digits = "".join([
            req.POST.get("otp1", ""),
            req.POST.get("otp2", ""),
            req.POST.get("otp3", ""),
            req.POST.get("otp4", "")
        ])

        if otp_digits and otp_digits.isdigit():
            if int(otp_digits) == user_o.Otp_Num:
                user_o.Otp_Status = "verified"
                user_o.save()
                messages.success(req, "OTP verified successfully! You can now login.")
                return redirect("login")
            else:
                messages.error(req, "Invalid OTP. Try again.")
        else:
            messages.error(req, "Please enter all digits.")

    return render(req, "otp.html")

    

def sendSMS(user, otp, mobile):
    data = urllib.parse.urlencode(
        {
            "username": "Codebook",
            "apikey": "6876b58478ee6ece5fad",
            "mobile": mobile,
            "message": f"Hello {user}, your OTP for account activation is {otp}. This message is generated from https://www.codebook.in server. Thank you",
            "senderid": "CODEBK",
        }
    )
    data = data.encode("utf-8")
    # Disable SSL certificate verification
    context = ssl._create_unverified_context()
    request = urllib.request.Request("https://smslogin.co/v3/api.php?")
    f = urllib.request.urlopen(request, data, context=context)
    return f.read()







