from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField, IntegerField
from wtforms.validators import DataRequired, Length
from FprocessExcel import lay_lua_chon_tu_excel
lua_chon = lay_lua_chon_tu_excel()# Lấy def lựa chọn sở thích theo giới tính

class FormNhap(FlaskForm): # Cấu trúc của phiếu nhập gồm các thông tin như dưới đây
    nguoinhap = StringField('Người nhập phiếu')
    maphieu =IntegerField('Mã phiếu')
    ten = StringField("Tên chủ Doanh nghiệp")
    tuoi = IntegerField('Tuổi ')
    mausac = SelectField('Màu yêu thích ', choices=[('red', 'Đỏ'), ('blue', 'Xanh dương'), ('green', 'Xanh lá')])
    gioitinh = SelectField('Giới tính ', choices=[(gt, gt) for gt in lua_chon.keys()])
    sothich = SelectField('Sở thích ', choices=[], coerce=str)
    submit = SubmitField('Lưu Phiếu')
