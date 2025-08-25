from flask import Flask, request, render_template, redirect, url_for, session, send_file
from functools import wraps
from datetime import datetime
import pandas as pd

app = Flask(__name__)
app.secret_key = "conghoanabc123"  # Dùng để mã hóa session

def login_required(f):# login_required dùng để chèn vào các trang phải đăng nhập mới xem được nội dung trang
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "username" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function

# Đăng nhập hệ thống
def load_users():  #load danh sách người dùng từ file users.xlsx
    df = pd.read_excel("users.xlsx")
    return df.to_dict(orient="records")

# Đăng nhập hệ thống
@app.route("/login", methods=["GET", "POST"])# Truy cập trang login.html
def login(): #Kiểm tra thông tin và mật khẩu của người truy cập hệ thống
    error = None  # Khởi tạo biến lỗi
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        users = load_users()# lấy thông tin người dùng từ file excel thông qua def load_users
        for user in users:
            # Kiểm tra đăng nhập thành công
            if str(user["username"]).strip() == username.strip() and str(user["password"]).strip() == password.strip():
                session["username"] = username # lưu trạng thái thông tin của người đăng nhập
                return redirect(url_for("welcome"))  # Chuyển sang trang chủ welcome
        error = "Bạn đăng nhập - Sai tên hoặc mật khẩu. Vui lòng thử lại."
    return render_template("login.html", error=error)

# Đăng xuất hệ thống
@app.route("/logout")
def logout(): # không chuyển đến trang logout mà chuyển về trang đăng nhập mới
    session.pop("username", None) # Xóa thông tin đăng nhập
    return redirect(url_for("login")) # Chuyển về trang login

# Sau khi đăng nhập thành công trang chủ hiện ra --> truy cập trang chủ
@app.route("/welcome") # Truy cập trang welcome.html, trang này nằm trong thư mục templates
@login_required #phải đăng nhập mới được xem nội dung trang
def welcome():
    username = session["username"]# Lưu trạng thái tài khoản đăng nhập
    return render_template("welcome.html", username=username)

# Trong trang chủ có menu có menu quản lý các phiếu đã nhập của người nhập
@app.route("/list") #Truy cập trang list.html, trang này nằm trong thư mục templates
@login_required #phải đăng nhập mới được xem nội dung trang
def list_phieu():
    df = pd.read_excel("data.xlsx")
    current_user = session["username"]
    # Nếu là admin thì hiển thị tất cả
    if current_user == "admin":
        total = len(df[df["nguoinhap"] == "admin"])# tổng số phiếu nhập của admin nếu admin cũng tham gia nhập phiếu
    else:
        # Hiển thị số phiếu do chính bản thân họ nhập
        df = df[df["nguoinhap"].astype(str).str.strip() == current_user.strip()]
        total = len(df) # tổng số phiếu nhập của bản thân
    return render_template("list.html", data=df.to_dict(orient="records"), username=session["username"], total=total)
# Lua chọn đia phương theo gioi tinh

# Trong trang chủ có menu thống kê số menu này chỉ dành cho admin xem số lượng phiếu của mỗi người nhập được là bao nhiêu
@app.route("/thongke") #Truy cập trang thongke.html, trang này nằm trong thư mục templates
@login_required #phải đăng nhập mới được xem nội dung trang
def thongke():
    current_user = session["username"]
    if current_user != "admin":
        return "Bạn không có quyền truy cập trang này.", 403
    df = pd.read_excel("data.xlsx")
    # Thống kê số lượng phiếu theo người nhập
    thongke_data = df["nguoinhap"].value_counts().reset_index()
    thongke_data.columns = ["Nguời nhập", "Số phiếu"]
     # Tính tổng số phiếu đã nhập
    tong_so_phieu = thongke_data["Số phiếu"].sum()
    return render_template("thongke.html", data=thongke_data.to_dict(orient="records"), tong=tong_so_phieu)

@app.route('/form')
@login_required
def form():

    df1 = pd.read_excel('locations.xlsx')
    male_locations = df1[df1['gender'] == 'Nam']['diaphuong'].tolist()
    female_locations = df1[df1['gender'] == 'Nữ']['diaphuong'].tolist()

    df = pd.read_excel("data.xlsx")
    if "username" not in session:
        return redirect(url_for("login"))  # Nếu chưa đăng nhập, quay về login
    nguoinhap = session["username"]
    return render_template("form.html", username=nguoinhap, data=df.to_dict(orient="records"), male_locations=male_locations, female_locations=female_locations)

#trong trang quản lý các phiếu đã nhập có chức năng sửa phiếu (Sửa chọn theo mã phiếu nhập)
@app.route("/edit/<maphieu>")
@login_required #phải đăng nhập mới được xem nội dung trang
def edit_phieu(maphieu):
    df = pd.read_excel("data.xlsx") # lấy thông tin phiếu nhập trong file data.xlsx
    #Tìm theo mã phiếu
    phieu = df[df["maphieu"].astype(str).str.strip() == str(maphieu).strip()].to_dict(orient="records")
    if not phieu:
        return "Không tìm thấy phiếu", 404
    return render_template(
        "edit.html",
        data=phieu[0],
        nguoinhap=phieu[0].get("nguoinhap", session.get("username")),errors=[])

# trong trang quản lý các phiếu đã nhập có chức năng xóa phiếu (Xóa theo mã phiếu nhập)
@app.route("/delete/<maphieu>")
@login_required #phải đăng nhập mới được xem nội dung trang
def delete_phieu(maphieu):
    df = pd.read_excel("data.xlsx")
    current_user = session["username"]
    record = df[df["maphieu"].astype(str).str.strip() == str(maphieu).strip()]
    if record.empty:
        return "Không tìm thấy phiếu", 404
    phiếu = record.iloc[0]
    if current_user != "admin" and str(phiếu["nguoinhap"]).strip() != current_user.strip():
        return "Bạn không có quyền xóa phiếu này", 403
    # Xóa xong phải lưu lại file data
    df = df[df["maphieu"].astype(str).str.strip() != str(maphieu).strip()]
    df.to_excel("data.xlsx", index=False)
    return redirect("/list")
        
@app.route("/update", methods=["POST"])
@login_required #phải đăng nhập mới được xem nội dung trang
def update_phieu():
    df = pd.read_excel("data.xlsx")
    maphieu = request.form["maphieu"]

    record_index = df[df["maphieu"].astype(str).str.strip() == str(maphieu).strip()].index
    if record_index.empty:
        return "Không tìm thấy phiếu", 404
    # Cập nhật toàn bộ trường từ form
    for field in request.form:
        df.loc[record_index[0], field] = request.form[field]
    # Ghi lại file Excel
    df.to_excel("data.xlsx", index=False)
    return redirect("/list")


#xuất file excel thống kê số lượng phiếu theo người nhập
@app.route("/xuat_excel")
@login_required
def xuat_excel_logic():
    df = pd.read_excel("data.xlsx")
    # Thống kê số phiếu theo người nhập
    thongke_data = df["nguoinhap"].value_counts().reset_index()
    thongke_data.columns = ["Tài khoản người nhập", "Số phiếu đã nhập"]
    # Ghi ra file Excel
    file_path = "thongke_phieu.xlsx"
    thongke_data.to_excel(file_path, index=False)
    return send_file(file_path, as_attachment=True)

#Xuất file excel danh sách phiếu tên các doanh nghiệp đã khảo sát thu thập
 #Trong trang chủ có menu điều hướng đến trang form.html để tiến hành điền phiếu

#Form thu thập phiếu
@app.route('/form', methods=['GET', 'POST'])
@login_required
def survey():
    errors = []
    form_data = {
        'nguoinhap':'',
        'maphieu': '',
        'name': '',
        'age': '',
        'gender': '',
        'diaphuong': '',
        'tenxa': '',
        'danso': ''
    }

    #Xử lý dữ liệu nếu post
    if request.method == 'POST':
        form_data = {
            'nguoinhap': session.get("username"),
            'maphieu': request.form.get('maphieu', '').strip(),
            'name': request.form.get('name', '').strip(),
            'age': request.form.get('age', '').strip(),
            'gender': request.form.get('gender', '').strip(),
            'diaphuong': request.form.get('diaphuong', '').strip(),
            'tenxa': request.form.get('tenxa', '').strip(),
            'danso': request.form.get("danso", '').strip()
        }
        # Kiểm tra Họ tên
        if not form_data['maphieu']:
            errors.append("1 - Mã số phiếu không được để trống.")

        # Kiểm tra dân số
        try:
            danso = int(form_data['danso'])
            if danso < 1:
                errors.append("6 - Dân số phải lớn hơn 1.")
        except ValueError:
            errors.append("6 - Dân số không hợp lệ. Vui lòng nhập số.")
        # Nếu có lỗi, hiển thị lại form
        if errors:
            return render_template("form.html", errors=errors, data=form_data)#  cần lọc gì thì phải đưa def vào đây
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
