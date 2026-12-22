from django.shortcuts import render, redirect
from django.contrib.auth import get_user_model
from django.contrib.auth.tokens import default_token_generator
from django.utils.http import urlsafe_base64_decode
from django.contrib.auth.forms import SetPasswordForm
from django.contrib import messages

User = get_user_model()

import logging
logger = logging.getLogger(__name__)

def custom_password_reset_confirm(request, uidb64=None, token=None):
    # 🛡️ Always render the form bridge. 
    # Verification will happen via AJAX call to the API confirming it.
    return render(request, 'registration/password_reset_confirm.html', {
        'uid': uidb64,
        'token': token,
    })
