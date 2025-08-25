from flask import Flask, render_template, redirect, flash, url_for, request, session
from functools import wraps# cài cái này mới thưc hiện được kiểm tra các trang phải đăng nhập
from LoginFM import LoginDangNhap
from forms import FormNhap, lua_chon
from FprocessExcel import lay_lua_chon_tu_excel, luu_excel, kiem_tra_dang_nhap, doc_du_lieu

app = Flask(__name__)
app.config['SECRET_KEY'] = 'conghoan123'# để hiển thị được các thông báo lỗi thì SECRET_KEY không được bỏ trống

def login_required(f): # def này dùng để kiểm tra các trang phải đăng nhập mới xem được nội dung
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if "username" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated_function

# PHẦN XỬ LÝ ĐĂNG NHẬP
@app.route('/', methods=['GET', 'POST'])
def login():
    form = LoginDangNhap() # Lấy trong định nghĩa LoginFM.py
    if form.validate_on_submit():
        # Lấy dữ liệu người dùng nhập
        input_username = form.username.data
        input_password = form.password.data
        # Kiểm tra thông tin có khớp không
        if kiem_tra_dang_nhap(input_username, input_password):
            flash(f"Đăng nhập thành công! Xin chào {input_username}")
            session['username'] = input_username # lưu thông tin trang thái đăng nhập tạm thời
            return redirect(url_for("welcome", username=input_username))  # Chuyển sang trang chủ welcome
        else:
            flash("Sai tên hoặc mật khẩu. Vui lòng thử lại.")
            return redirect(url_for("login")) # Quay lại login
    return render_template('login.html', form=form)

# PHẦN XỬ LÝ ĐĂNG XUẤT
@app.route("/logout")
@login_required #kiểm tra trang phải đăng nhập
def logout(): # không chuyển đến trang logout mà chuyển về trang đăng nhập mới
    session.pop("username", None) # Xóa thông tin đăng nhập
    return redirect(url_for("login")) # Chuyển về trang login

# TRUY CẠP TRANG WELCOME.HTML NẰM TRONG THU MỤC TEMPLATES

@app.route("/welcome")
@login_required 
def welcome():
    username = session["username"]# Lưu trạng thái tài khoản đăng nhập
    return render_template("welcome.html", username=username)

# Trong trang chủ có menu có menu quản lý các phiếu đã nhập của người nhập
@app.route("/list") #Truy cập trang list.html, trang này nằm trong thư mục templates
@login_required #phải đăng nhập mới được xem nội dung trang
def list_phieu():
    df = doc_du_lieu() # đọc dữ liệu từ file data
    current_user = session["username"]
    # Nếu là admin thì hiển thị tất cả
    if current_user == "admin":
        total = len(df[df["nguoinhap"] == "admin"])# tổng số phiếu nhập của admin nếu admin cũng tham gia nhập phiếu
    else:
        # Hiển thị số phiếu do chính bản thân họ nhập
        df = df[df["nguoinhap"].astype(str).str.strip() == current_user.strip()]
        total = len(df) # tổng số phiếu nhập của bản thân
    return render_template("list.html", data=df.to_dict(orient="records"), username=session["username"], total=total)

#trong trang quản lý các phiếu đã nhập có chức năng sửa phiếu (Sửa chọn theo mã phiếu nhập)


@app.route("/edit/<maphieu>/<int:index>", methods=["GET", "POST"])
@login_required
def edit_phieu(maphieu, index):
    df = doc_du_lieu()
    current_user = session["username"].strip()
    # Lọc dòng có mã phiếu trùng khớp
    record = df[df["maphieu"].astype(str).str.strip() == str(maphieu).strip()]
    if record.empty:
        return "Không tìm thấy phiếu", 404
    index = record.index[0]
    phieu = df.loc[index]
    nguoinhap = str(phieu.get("nguoinhap", "")).strip()
# Kiểm tra quyền sửa
    if current_user != "admin" and nguoinhap != current_user:
        return "Bạn không có quyền sửa phiếu này", 403
    form = FormNhap()
    form.nguoinhap.data = phieu["nguoinhap"]
    form.maphieu.data = phieu["maphieu"]
    form.ten.data = phieu["ten"]
    form.tuoi.data = phieu["tuoi"]
    form.mausac.data = phieu["mausac"]
    form.gioitinh.data = phieu["gioitinh"]
    form.sothich.data = phieu["sothich"]

    lua_chon = lay_lua_chon_tu_excel()
    return render_template("edit.html", form=form, lua_chon=lua_chon, index=index)

#Các đoạn code xử lý dữ liệu và cập nhật phiếu sẽ được đặt ở đây
# trong trang quản lý các phiếu đã nhập có chức năng xóa phiếu (Xóa theo mã phiếu nhập)
@app.route("/delete/<maphieu>/<int:index>")
@login_required  # phải đăng nhập mới được xem nội dung trang
def delete_phieu(maphieu, index):
    df = doc_du_lieu()  # đọc dữ liệu từ file data
    current_user = session["username"].strip()

    # Lọc dòng có mã phiếu trùng khớp
    record = df[df["maphieu"].astype(str).str.strip() == str(maphieu).strip()]
    if record.empty:
        return "Không tìm thấy phiếu", 404

    phieu = record.iloc[0]
    nguoinhap = str(phieu.get("nguoinhap", "")).strip()

    # Kiểm tra quyền xóa
    if current_user != "admin" and nguoinhap != current_user:
        return "Bạn không có quyền xóa phiếu này", 403

    # Kiểm tra index có tồn tại trong DataFrame
    if index not in df.index:
        return "Index không hợp lệ", 400

    # Xóa dòng theo index
    df = df.drop(index)

    # Lưu lại file Excel
    df.to_excel("static/data/data.xlsx", sheet_name="PhieuNhap", index=False)

    return redirect("/list")
        
@app.route("/update/<int:index>", methods=["POST"])
@login_required
def update_phieu(index):
    df = doc_du_lieu()
    if index not in df.index:
        return "Không tìm thấy phiếu", 404

    current_user = session["username"].strip()
    phieu = df.loc[index]
    if current_user != "admin" and str(phieu["nguoinhap"]).strip() != current_user:
        return "Bạn không có quyền sửa phiếu này", 403

    # Lấy dữ liệu từ form
    nguoinhap = request.form.get("nguoinhap", "").strip()
    maphieu = request.form.get("maphieu", "").strip()
    ten = request.form.get("ten", "").strip()
    tuoi_raw = request.form.get("tuoi", "").strip()
    mausac = request.form.get("mausac", "").strip()
    gioitinh = request.form.get("gioitinh", "").strip()
    sothich = request.form.get("sothich", "").strip()

    # Kiểm tra lỗi
    errors = []
    if not ten:
        errors.append("Họ và tên không được để trống.")
    elif len(ten) > 12:
        errors.append("Họ và tên không được vượt quá 12 ký tự.")

    try:
        tuoi = int(tuoi_raw)
        if tuoi < 20 or tuoi > 50:
            errors.append("Tuổi phải từ 20 đến 50.")
    except ValueError:
        errors.append("Tuổi phải là số nguyên.")

    if not mausac:
        errors.append("Màu yêu thích không được để trống.")
    if gioitinh not in ["Nam", "Nữ"]:
        errors.append("Giới tính phải là Nam hoặc Nữ.")
    if not sothich:
        errors.append("Sở thích không được để trống.")

    # Nếu có lỗi, hiển thị lại form
    if errors:
        from forms import FormNhap  # nếu chưa import
        form = FormNhap()
        form.nguoinhap.data = nguoinhap
        form.maphieu.data = maphieu
        form.ten.data = ten
        form.tuoi.data = tuoi_raw
        form.mausac.data = mausac
        form.gioitinh.data = gioitinh
        form.sothich.data = sothich
        lua_chon = lay_lua_chon_tu_excel()
        return render_template("edit.html", form=form, errors=errors, lua_chon=lua_chon, index=index)

    # Nếu không có lỗi, cập nhật dữ liệu
    df.at[index, "nguoinhap"] = nguoinhap
    df.at[index, "maphieu"] = maphieu
    df.at[index, "ten"] = ten
    df.at[index, "tuoi"] = tuoi
    df.at[index, "mausac"] = mausac
    df.at[index, "gioitinh"] = gioitinh
    df.at[index, "sothich"] = sothich
    df.to_excel("static/data/data.xlsx", sheet_name="PhieuNhap", index=False)
    return redirect("/list")

#PHẦN XỬ LÝ NHẬP FORM NHẬP PHIẾU
# Phần xử lý lưu data nhập mới
@app.route('/form', methods=['GET', 'POST'])
@login_required
def form():
    errors = []
    form = FormNhap()
    form.nguoinhap.data = session['username']  # Gán tên người nhập
    lua_chon = lay_lua_chon_tu_excel() # Đảm bảo gọi hàm này lựa chọn sở thichs theo giới tính
  
    if request.method == 'POST':
        headers = ['Người nhập phiếu','Mã phiếu','Họ và tên', 'Tuổi', 'Màu yêu thích', 'Giới tính', 'Sở thích']
        data = [
            form.nguoinhap.data,
            form.maphieu.data,
            form.ten.data,
            form.tuoi.data,
            form.mausac.data,
            form.gioitinh.data,
            form.sothich.data
        ]
        #Kiểm tra dữ liệu form
        if not request.form.get("maphieu"):
            errors.append("Mã phiếu không được để trống.")
        if not request.form.get("ten"):
            errors.append("Họ và tên không được để trống.")
        try:
            tuoi = int(request.form.get("tuoi", ""))
            if tuoi <= 0:
                errors.append("Tuổi phải lớn hơn 0.")
        except ValueError:
            errors.append("Tuổi phải là số nguyên.")
        if not request.form.get("mausac"):
            errors.append("Màu yêu thích không được để trống.")
        if request.form.get("gioitinh") not in ["Nam", "Nữ"]:
            errors.append("Giới tính phải là Nam hoặc Nữ.")
        if not request.form.get("sothich"):
            errors.append("Sở thích không được để trống.")
        # Nếu lỗi thì render ra lỗi
        if errors:
            return render_template("FormNhap.html", form=form, lua_chon=lua_chon, errors=errors)
        else:
        # Kết thúc kiểm tra các lỗi nếu không còn lỗi thì lưu trữ phiếu nhập
            luu_excel(sheet_name='PhieuNhap', headers=headers, data=data)
            return render_template("save.html")
        #lua_chon = lay_lua_chon_tu_excel() # Đảm bảo gọi hàm này
    return render_template("FormNhap.html", form=form, lua_chon=lua_chon, errors=[])
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)