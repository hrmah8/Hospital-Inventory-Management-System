from django.conf import settings
from django.contrib.auth import logout
from django.contrib.auth.views import redirect_to_login
from django.shortcuts import redirect
from django.urls import reverse

from allauth.account.authentication import get_authentication_records
from allauth.mfa.utils import is_mfa_enabled

class AdminMFAMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response
        
    def __call__(self, request):
        user = request.user
        
        #Only apply MFA requirements to authenticated Admin users
        if user.is_authenticated and user.groups.filter(name="Admin").exists():
            
            mfa_url = reverse("mfa_index")
            logout_url = reverse("account_logout")
            reauth_url = reverse("account_reauthenticate")
            
            #Admin users must enroll in MFA first.
            if not is_mfa_enabled(user):
                
                #Allow access to MFA setup and logout pages.
                if (
                    request.path.startswith(mfa_url)
                    or request.path == logout_url
                    or request.path == reauth_url
                ):
                    return self.get_response(request)
                
                return redirect(mfa_url)
            
            #Check whether Allauth recorded a successful MFA verification.

            records = get_authentication_records(request, user)

            mfa_completed = any(
                record.get("method") == "mfa"
                for record in records
            )
            
            if not mfa_completed:
                if request.path == logout_url:
                    return self.get_response(request)
                
                logout(request)
                
                return redirect_to_login(
                    request.get_full_path(),
                    login_url=settings.LOGIN_URL,
                )
        
        return self.get_response(request)