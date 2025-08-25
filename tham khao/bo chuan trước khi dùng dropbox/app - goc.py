from flask import Flask, request, render_template
import pandas as pd
from datetime import datetime

app = Flask(__name__)

@app.route('/', methods=['GET', 'POST'])
def survey():
    errors = []
    form_data = {
        'phieu': '',
        'name': '',
        'age': '',
        'gender': 'Nam',
        'diaphuong': '',
        'tenxa': '',
        'danso': '',
        'Cau11': '', 'Cau12': '', 'Cau13': '',
        'Cau14': '', 'Cau15': '', 'Cau16': ''
    }

    if request.method == 'POST':
        form_data = {
            'phieu': request.form.get('phieu', '').strip(),
            'name': request.form.get('name', '').strip(),
            'age': request.form.get('age', '').strip(),
            'gender': request.form.get('gender', 'Nam'),
            'diaphuong': request.form.get('diaphuong', '').strip(),
            'tenxa': request.form.get('tenxa', '').strip(),
            'danso': request.form.get('danso', '').strip(),
            'Cau11': request.form.get('Cau11', '').strip(),
            'Cau12': request.form.get('Cau12', '').strip(),
            'Cau13': request.form.get('Cau13', '').strip(),
            'Cau14': request.form.get('Cau14', '').strip(),
            'Cau15': request.form.get('Cau15', '').strip(),
            'Cau16': request.form.get('Cau16', '').strip()
        }
        # Kiểm tra Họ tên
        if not form_data['phieu']:
            errors.append("1 - Ma so phieu khong duoc de trong.")

        # Kiểm tra Họ tên
        if not form_data['name']:
            errors.append("1 - Họ và tên không được để trống.")

        # Kiểm tra tuổi
        try:
            age = int(form_data['age'])
            if age < 20 or age > 50:
                errors.append("2 - Tuổi phải từ 20 đến 50.")
        except ValueError:
            errors.append("2 - Tuổi không hợp lệ. Vui lòng nhập số.")

        # Kiểm tra địa phương và tên xã
        if not form_data['diaphuong']:
            errors.append("4 - Địa phương không được để trống.")
        if not form_data['tenxa']:
            errors.append("5 - Tên xã không được để trống.")

        # Kiểm tra dân số
        try:
            danso = int(form_data['danso'])
            if danso < 1:
                errors.append("6 - Dân số phải lớn hơn 1.")
        except ValueError:
            errors.append("6 - Dân số không hợp lệ. Vui lòng nhập số.")

        # Kiểm tra câu 11 và liên quan đến câu 12, 13
        if form_data['Cau11'] not in ['Có', 'Không']:
            errors.append("Vui lòng chọn Có hoặc Không cho câu 11.")
        else:
            if form_data['Cau11'] == 'Có' and not form_data['Cau12']:
                errors.append("Vui lòng mô tả công việc bạn đã làm trong 7 ngày qua (Câu 12).")
            if form_data['Cau11'] == 'Không' and not form_data['Cau13']:
                errors.append("Vui lòng mô tả dự định của bạn nếu không đi làm (Câu 13).")

        # Kiểm tra câu 14 và liên quan đến câu 15, 16
        if form_data['Cau14'] not in ['Có', 'Không']:
            errors.append("Vui lòng chọn Có hoặc Không cho câu 14.")
        else:
            if form_data['Cau14'] == 'Có' and not form_data['Cau15']:
                errors.append("Vui lòng mô tả công việc có tiền bạn sẽ làm gì (Câu 15).")
            if form_data['Cau14'] == 'Không' and not form_data['Cau16']:
                errors.append("Vui lòng mô tả dự định của bạn nếu không có tiền sẽ làm gì (Câu 16).")

        # Nếu có lỗi, hiển thị lại form
        if errors:
            return render_template("form.html", errors=errors, data=form_data)

        # Lưu dữ liệu nếu hợp lệ
        data = {
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            **form_data
        }

        file_name = "data.xlsx"
        try:
            df_existing = pd.read_excel(file_name)
            df_combined = pd.concat([df_existing, pd.DataFrame([data])], ignore_index=True)
        except FileNotFoundError:
            df_combined = pd.DataFrame([data])

        df_combined.to_excel(file_name, index=False)
        return render_template("save.html")

    return render_template("form.html", errors=[], data=form_data)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
