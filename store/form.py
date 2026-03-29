from django import forms
from django.contrib.auth.models import User
from .models import Order

class RegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput, label="Mật khẩu")
    confirm_password = forms.CharField(widget=forms.PasswordInput, label="Xác nhận mật khẩu")

    class Meta:
        model = User
        fields = ['username', 'email', 'password']

    def clean_confirm_password(self):
        p = self.cleaned_data.get('password')
        p2 = self.cleaned_data.get('confirm_password')
        if p and p2 and p != p2:
            raise forms.ValidationError("Mật khẩu không khớp!")
        return p2

    def save(self, commit=True):
        user = super().save(commit=False)
        user.set_password(self.cleaned_data["password"])
        if commit:
            user.save()
        return user
    
class OrderForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ['full_name', 'phone', 'address']
        labels = {
            'full_name': 'Họ và tên người nhận',
            'phone': 'Số điện thoại',
            'address': 'Địa chỉ giao hàng',
        }