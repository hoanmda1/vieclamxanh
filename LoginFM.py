from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField
from wtforms.validators import DataRequired

class LoginDangNhap(FlaskForm):
    username = StringField('👨‍💼 Tên đăng nhập:')
    password = PasswordField('🔑 Mật khẩu:')
    submit = SubmitField('🔁 Đăng Nhập')