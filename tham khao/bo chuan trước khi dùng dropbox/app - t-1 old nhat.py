from flask import Flask, request, render_template, redirect, url_for, session
from functools import wraps
import pandas as pd
from datetime import datetime


app = Flask(__name__)

app.secret_key = "conghoanabc123"  # Dùng để mã hóa session
# Decorator kiểm tra đăng nhập
def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "username" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function

#trang login
# Đọc dữ liệu người dùng từ file Excel users trong thu mục cùng với file này----------
def load_users():
    df = pd.read_excel("users.xlsx")
    return df.to_dict(orient="records")

# Kiểm tra đăng nhập hệ thống
@app.route("/login", methods=["GET", "POST"])
def login():
    error = None  # Khởi tạo biến lỗi

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        users = load_users()
        for user in users:
            # Kiểm tra Đăng nhập thành công, chuyển hướng sang trang khác
            if str(user["username"]).strip() == username.strip() and str(user["password"]).strip() == password.strip():
                session["username"] = username  # Lưu trạng thái đăng nhập
                return redirect(url_for("welcome"))# chuyển qua trang welcome (trang chủ)
        error = "Bạn đăng nhập - Sai tên hoặc mật khẩu. Vui lòng thử lại."# Nếu không qua trang chủ thì báo lỗi sai
    return render_template("login.html", error=error)


# Chỉ hiển thị trang chủ khi đăng nhập thành công
@app.route("/welcome")
@login_required
def welcome():
    if "username" not in session:
        return redirect(url_for("login"))  # Nếu chưa đăng nhập, quay về login
    username = session["username"]
    return render_template("welcome.html", username=username)

# Đăng xuất
@app.route("/logout")
def logout():
    session.pop("username", None) # Xóa thông tin đăng nhập
    return redirect(url_for("login")) # Chuyển về trang login


# Chưc nang hien thi danh sách các phieu đã nhạp vào hệ thống
@app.route("/list")
def list_phieu():
    df = pd.read_excel("data.xlsx")
    return render_template("list.html", data=df.to_dict(orient="records"))

# liên quan đến form
@app.route('/form')
# Chưc nang hien thi gọi ra form nhập
def show_form():
    df = pd.read_excel("data.xlsx")
    return render_template("form.html", data=df.to_dict(orient="records"))
# Trang form – chỉ truy cập khi đã đăng nhập
@app.route('/form')
@login_required
def form():
    if "username" not in session:
        return redirect(url_for("login"))  # Nếu chưa đăng nhập, quay về login
    nguoinhap = session["username"]
    return render_template("form.html", username=nguoinhap)



# Lien quan chức năng Edit
@app.route("/edit/<id>")
def edit_phieu(Maphieu):
    df = pd.read_excel("data.xlsx")
    record = df[df["id"].astype(str) == str(id)].to_dict(orient="records")
    if record:
        return render_template("edit.html", data=record[0])
    else:
        return "Không tìm thấy phiếu", 404

@app.route("/update", methods=["POST"])
def update_phieu():
    form_data = request.form.to_dict()
    df = pd.read_excel("data.xlsx")
    mask = df["id"].astype(str) == form_data["id"]
    if mask.any():
        for key in form_data:
            df.loc[mask, key] = form_data[key]
        df.loc[mask, "timestamp"] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        df.to_excel("data.xlsx", index=False)
        return redirect("/list")
    else:
        return "Không tìm thấy phiếu để cập nhật", 404

@app.route('/form', methods=['GET', 'POST'])
def survey():
    errors = []
    form_data = {
        'nguoinhap': '',
        'maphieu': '',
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
            'nguoinhap': request.form.get('nguoinhap', '').strip(),
            'maphieu': request.form.get('maphieu', '').strip(),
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
        if not form_data['maphieu']:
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
