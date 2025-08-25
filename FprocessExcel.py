import pandas as pd
from openpyxl import Workbook, load_workbook
import os

# Đường dẫn tới thư mục static/data nơi chứa # Đường dẫn tới file Excel
DATA_DIR = os.path.join(os.getcwd(), 'static', 'data')
EXCEL_FILE = os.path.join(DATA_DIR, 'data.xlsx')# DATA PHIEU NHAP LUU VAO DAY
USERS_FILE = os.path.join(DATA_DIR, 'users.xlsx')

#Hàm kiểm tra đăng nhập đọc thông tin tài khoản từ file users.xlsx
def kiem_tra_dang_nhap(username, password, file_path=USERS_FILE):
    try:
        df = pd.read_excel(file_path)
        user_match = df[
            (df['username'] == username) &
            (df['password'] == password)
        ]
        return not user_match.empty
    except Exception as e:
        print("Lỗi khi đọc file Excel:", e)
        return False

# tạo hàm lua chọn sở thích theo giới tính
def lay_lua_chon_tu_excel():
    file_path = os.path.join(DATA_DIR, 'gioi tinh-so thich.xlsx')
    df = pd.read_excel(file_path)  # Đường dẫn tới file Excel
    lua_chon = {}

    for _, row in df.iterrows():
        gt = row['gioitinh']
        st = row['sothich']
        if gt not in lua_chon:
            lua_chon[gt] = []
        lua_chon[gt].append((st.upper(), st))  # (value, label) trong đó (st.upper(), st) st.upper() là label nên dùng (st, st)

    return lua_chon

# tạo hàm lưu file excel
def luu_excel(sheet_name, headers, data):
    if not os.path.exists(EXCEL_FILE):
        # Tạo workbook mới và thêm sheet
        wb = Workbook()
        ws = wb.active
        ws.title = sheet_name
        ws.append(headers)
        ws.append(data)
        wb.save(EXCEL_FILE)
    else:
        wb = load_workbook(EXCEL_FILE)
        # Nếu sheet chưa có, tạo mới
        if sheet_name in wb.sheetnames:
            ws = wb[sheet_name]
        else:
            ws = wb.create_sheet(sheet_name)
            ws.append(headers)  # Thêm tiêu đề nếu là sheet mới
        ws.append(data)
        wb.save(EXCEL_FILE)
# XÂY DỰNG CHỨC NĂNG ĐỌC DỮ LIỆU FILE EXCEL
def doc_du_lieu():
    try:
        df = pd.read_excel(EXCEL_FILE)
        return df
    except Exception as e:
        print("Lỗi đọc dữ liệu:", e)
        return pd.DataFrame()
