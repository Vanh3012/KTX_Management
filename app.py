from flask import Flask, render_template, request ,  redirect, url_for, flash, session
import mysql.connector
from mysql.connector import IntegrityError  # để bắt lỗi UNIQUE
from datetime import timedelta
import re

app = Flask(__name__)
app.secret_key = "secret_key"
app.permanent_session_lifetime = timedelta(minutes=10)


def get_db_connection():
    conn = mysql.connector.connect(
        host = "localhost",
        user = "root",
        password = "@Anh3112005",
        database = "ktx_management"
    )
    return conn


@app.route('/')
def home():
    return render_template('home.html')

# ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# ĐĂNG NHẬP
@app.route('/login', methods = ['GET', 'POST'])
def login():
    
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        # Xóa session cũ để tránh sót trạng thái đăng nhập
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        sql = "SELECT * FROM users WHERE email = %s AND password = %s"
        cursor.execute(sql, (email, password))
        user = cursor.fetchone()

        cursor.close()
        conn.close()

        if user:
            # Lưu thông tin cần thiết vào session
            session["user_id"] = user["id"]
            session["username"] = user["username"]
            session["role"] = user["role"]
            session.permanent = False

            flash("Đăng nhập thành công!", "success")

            # Điều hướng theo vai trò
            if user["role"] == "admin":
                return redirect(url_for("admin_dashboard"))
            else:
                return redirect(url_for("student_dashboard"))
            
        else:
                # Sai thông tin đăng nhập
                flash("Sai email hoặc mật khẩu!", "danger")
                return redirect(url_for("login")) 
              
    return render_template('login.html')

# ----------------------------------------------------
# ĐĂNG KÝ
@app.route('/register', methods = ['GET', 'POST'])
def register():
    if request.method == 'POST':
        # Lấy dữ liệu từ form
        username = request.form['username']
        student_id = request.form['student_id']
        class_id = request.form['class_id']
        email = request.form['email']
        password = request.form['password']
        confirm_password  = request.form['confirm_password']
        
        
        # kiểm tra mật khẩu nhập lại
        if confirm_password != password :
            flash('Mật khẩu không khớp, vui lòng thử lại!', 'error')
            return redirect(url_for('register'))
        
        # du lieu luu vao database
        conn = get_db_connection()
        cursor = conn.cursor()

        try:
            sql = """
                INSERT INTO users (username, student_id, class_id, email, password)
                VALUES (%s, %s, %s, %s, %s)
            """
            cursor.execute(sql, (username, student_id, class_id, email, password))
            conn.commit()
            flash("Đăng ký thành công. Mời đăng nhập!", "success")
            return redirect(url_for('login'))
        except IntegrityError:
            # Lỗi trùng UNIQUE ( student_id / email)
            conn.rollback()
            flash("Đăng ký thất bại: Email / Mã SV đã tồn tại.", "danger")
            return redirect(url_for('register'))
        except Exception as e:
            conn.rollback()
            flash("Có lỗi xảy ra khi đăng ký. Vui lòng thử lại.", "danger")
            return redirect(url_for('register'))
        finally:
            cursor.close()
            conn.close()

    # GET: hiển thị form đăng ký
    return render_template('register.html')

# ----------------------------------------------------
# ĐĂNG XUẤT
@app.route('/logout')
def logout():
    session.clear()
    flash("Bạn đã đăng xuất.", "info")
    return redirect(url_for('home'))

# ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------



# TRANG SINH VIÊN
@app.route('/student/dashboard')
def student_dashboard():
    # Chặn nếu chưa đăng nhập hoặc không phải student
    if "user_id" not in session or session["role"] != "student":
        flash("Vui lòng đăng nhập bằng tài khoản sinh viên.", "danger")
        return redirect(url_for("login"))

    return render_template("student_dashboard.html", username=session["username"])

# ----------------------------------------------------
# ĐĂNG KÝ NỘI TRÚ KÝ TÚC XÁ
@app.route('/student/dorm-register', methods=['GET', 'POST'])
def student_dorm_register():
    if "user_id" not in session or session.get("role") != "student":
        flash("Vui lòng đăng nhập bằng tài khoản sinh viên.", "danger")
        return redirect(url_for("login"))

    if request.method == 'POST':
        full_name = request.form.get('full_name')
        date_of_birth = request.form.get('date_of_birth')
        student_id = request.form.get('student_id')
        class_id = request.form.get('class_id')
        citizen_id = request.form.get('citizen_id')
        phone = request.form.get('phone')
        email = request.form.get('email')
        campus = request.form.get('campus')
        block = request.form.get('block')
        room_number = request.form.get('room_number')

        # === KIỂM TRA RÀNG BUỘC ===
        errors = []

        # Tên và họ
        if not full_name.strip():
            errors.append("Họ tên không được để trống.")

        # Mã sinh viên (chỉ số và chữ, ví dụ PTIT123)
        if not student_id.isalnum():
            errors.append("Mã sinh viên không hợp lệ.")

        # Mã lớp (ví dụ D21CQCN01)
        if not re.fullmatch(r'[A-Za-z0-9-]{11}', class_id or ''):
            errors.append("Mã lớp không hợp lệ.")

        # Số CCCD phải là số và có 12 ký tự
        if not (citizen_id.isdigit() and len(citizen_id) == 12):
            errors.append("Số CCCD phải gồm 12 chữ số.")

        # Số điện thoại phải là số, 10 chữ số
        if not (phone.isdigit() and len(phone) == 10):
            errors.append("Số điện thoại phải gồm 10 chữ số.")

        # Email phải chứa @
        if "@" not in email:
            errors.append("Email không hợp lệ.")

        # Kiểm tra phòng tồn tại trong DB
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT * FROM rooms
            WHERE address=%s AND block=%s AND room_number=%s
        """, (campus, block, room_number))
        room = cursor.fetchone()
        cursor.close(); conn.close()

        if not room:
            errors.append("Phòng không tồn tại trong cơ sở dữ liệu.")

        # Nếu có lỗi → flash tất cả và quay lại form
        if errors:
            for e in errors:
                flash(e, "danger")
            return redirect(url_for("student_dorm_register"))

        # === Nếu hợp lệ → Insert applications ===
        conn = get_db_connection()
        cursor = conn.cursor()
        sql = """
            INSERT INTO applications 
            (full_name, date_of_birth, student_id, class_id, citizen_id, phone, email, campus, block, room_number)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        """
        cursor.execute(sql, (
            full_name, date_of_birth, student_id, class_id,
            citizen_id, phone, email, campus, block, room_number
        ))
        conn.commit()
        cursor.close(); conn.close()

        flash("Đăng ký thành công! Vui lòng chờ duyệt.", "success")
        return redirect(url_for("student_dorm_register"))

    return render_template('student_dorm_register.html', username=session.get('username'))

# ----------------------------------------------------
# Đăng ký giặt sấy
@app.route('/student/laundry', methods=['GET','POST'])
def student_laundry():
    if "role" not in session or session.get("role") != "student":
        flash("Vui lòng đăng nhập bằng tài khoản sinh viên.", "danger")
        return redirect(url_for("login"))

    if request.method == "POST":
        plan = request.form.get("laundry_plan")

        # Bảng giá theo gói
        price_map = {
            "week": 50000,
            "month": 150000,
            "quarter": 400000
        }

        if plan not in price_map:
            flash("Gói dịch vụ không hợp lệ.", "danger")
            return redirect(url_for("student_laundry"))

        price = price_map[plan]

        conn = get_db_connection()
        cursor = conn.cursor()

        # Tạo hóa đơn giặt sấy (service_type = laundry)
        cursor.execute("""
            INSERT INTO payments (user_id, student_id, service_type, laundry_plan, amount)
            VALUES (%s, %s, 'laundry', %s, %s)
        """, (session["user_id"], session["username"], plan, price))

        conn.commit()
        cursor.close(); conn.close()

        flash("Đăng ký giặt sấy thành công! Hóa đơn đã được tạo.", "success")
        return redirect(url_for("student_laundry"))

    # GET: lấy lịch sử đăng ký giặt sấy
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT * FROM payments 
        WHERE user_id=%s AND service_type='laundry'
        ORDER BY created_at DESC
    """, (session["user_id"],))
    records = cursor.fetchall()
    cursor.close(); conn.close()

    return render_template("student_laundry.html", records=records, username=session.get("username"))

# ----------------------------------------------------
#Sinh vien thanh toan hoa don
@app.route('/student/payments')
def student_payments():
    if "role" not in session or session.get("role") != "student":
        flash("Vui lòng đăng nhập bằng tài khoản sinh viên.", "danger")
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM payments WHERE user_id=%s ORDER BY created_at DESC",
                   (session.get("user_id"),))
    all_bills = cursor.fetchall()
    cursor.close(); conn.close()

    # Chia theo loại dịch vụ
    dorm_bills = [b for b in all_bills if b["service_type"] == "dorm"]
    utility_bills = [b for b in all_bills if b["service_type"] == "utility"]
    laundry_bills = [b for b in all_bills if b["service_type"] == "laundry"]

    return render_template("student_payments.html",
                           dorm_bills=dorm_bills,
                           utility_bills=utility_bills,
                           laundry_bills=laundry_bills,
                           username=session.get("username"))

@app.route('/student/payments/<int:payment_id>/pay')
def pay_bill(payment_id):
    if "role" not in session or session.get("role") != "student":
        flash("Vui lòng đăng nhập bằng tài khoản sinh viên.", "danger")
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM payments WHERE id=%s AND user_id=%s",
                   (payment_id, session.get("user_id")))
    bill = cursor.fetchone()

    if bill and bill["status"] == "unpaid":
        # cập nhật hóa đơn thành paid
        cursor.execute("UPDATE payments SET status='paid' WHERE id=%s", (payment_id,))

        # trừ available trong bảng rooms
        cursor.execute("""
            UPDATE rooms
            SET available = available - 1
            WHERE address=%s AND block=%s AND room_number=%s AND available > 0
        """, (bill["campus"], bill["block"], bill["room_number"]))

        conn.commit()
        flash("Thanh toán thành công, phòng đã được giữ chỗ.", "success")
    else:
        flash("Không tìm thấy hóa đơn hoặc hóa đơn đã thanh toán.", "danger")

    cursor.close(); conn.close()
    return redirect(url_for("student_payments"))


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------
# TRANG ADMIN QUẢN LÝ
@app.route('/admin/dashboard')
def admin_dashboard():
    # Chặn nếu chưa đăng nhập hoặc không phải admin
    if "user_id" not in session or session["role"] != "admin":
        flash("Vui lòng đăng nhập bằng tài khoản admin.", "danger")
        return redirect(url_for("login"))

    return render_template("admin_dashboard.html", username=session["username"])

# ----------------------------------------------------
# Duyệt đơn đăng ký KTX
@app.route('/admin/applications')
def admin_applications():
    if "role" not in session or session["role"] != "admin":
        return redirect(url_for("login"))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("select * from applications order by created_at DESC") # sap xep don theo thoi gian tao
    apps = cursor.fetchall()
    cursor.close(); conn.close()

    return render_template('admin_applications.html', apps=apps, username=session["username"])

@app.route('/admin/applications/<int:app_id>/approve')
def approve_application(app_id):
    if "role" not in session or session.get("role") != "admin":
        flash("Chỉ admin mới được duyệt đơn.", "danger")
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # lấy đơn
    cursor.execute("SELECT * FROM applications WHERE id=%s", (app_id,))
    app = cursor.fetchone()

    if app and app["status"] == "pending":
        # lấy user_id từ bảng users theo student_id
        cursor.execute("SELECT id FROM users WHERE student_id=%s", (app["student_id"],))
        user = cursor.fetchone()

        if not user:
            flash("Không tìm thấy tài khoản sinh viên cho đơn này.", "danger")
            cursor.close(); conn.close()
            return redirect(url_for("admin_applications"))

        # lấy giá tiền từ bảng rooms
        cursor.execute("""
            SELECT price FROM rooms
            WHERE address=%s AND block=%s AND room_number=%s
        """, (app["campus"], app["block"], app["room_number"]))
        room = cursor.fetchone()
        amount = room["price"] if room else 0

        # cập nhật trạng thái đơn
        cursor.execute("UPDATE applications SET status='approved' WHERE id=%s", (app_id,))

        # tạo hóa đơn unpaid
        cursor.execute("""
            INSERT INTO payments (id, user_id, student_id, campus, block, room_number, amount)
            VALUES (%s,%s,%s,%s,%s,%s,%s)
        """, (
            app["id"], user["id"], app["student_id"],
            app["campus"], app["block"], app["room_number"], amount
        ))

        conn.commit()
        flash("Đã duyệt đơn và tạo hóa đơn.", "success")

    cursor.close(); conn.close()
    return redirect(url_for("admin_applications"))

@app.route('/admin/applications/<int:app_id>/reject')
def reject_application(app_id):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE applications SET status='rejected' WHERE id=%s", (app_id,))
    conn.commit()
    cursor.close(); conn.close()
    flash("Đã từ chối đơn.", "danger")
    return redirect(url_for("admin_applications"))

# ----------------------------------------------------
# Quản lí sinh viên
@app.route('/admin/students')
def admin_students():
    if "role" not in session or session.get("role") != "admin":
        flash("Bạn không có quyền truy cập!", "danger")
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Lấy thông tin sinh viên + hóa đơn tiền phòng gần nhất
    cursor.execute("""
        SELECT u.id as user_id, u.username, u.student_id, u.class_id, u.email,
               p.campus, p.block, p.room_number,
               COALESCE(p.status, 'chưa có') as payment_status
        FROM users u
        LEFT JOIN payments p ON u.student_id = p.student_id 
                             AND p.service_type='dorm'
                             AND p.id = (SELECT MAX(id) FROM payments WHERE payments.student_id=u.student_id AND service_type='dorm')
        WHERE u.role='student'
        ORDER BY u.student_id
    """)
    students = cursor.fetchall()
    cursor.close(); conn.close()

    return render_template("admin_students.html", students=students, username=session.get("username"))

@app.route('/admin/students/<int:user_id>')
def admin_student_detail(user_id):
    if "role" not in session or session.get("role") != "admin":
        flash("Bạn không có quyền truy cập!", "danger")
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Lấy thông tin sinh viên
    cursor.execute("SELECT * FROM users WHERE id=%s", (user_id,))
    student = cursor.fetchone()

    # Lấy tất cả hóa đơn liên quan
    cursor.execute("""
        SELECT * FROM payments
        WHERE user_id=%s
        ORDER BY created_at DESC
    """, (user_id,))
    bills = cursor.fetchall()

    cursor.close(); conn.close()

    return render_template("admin_student_detail.html",
                           student=student, bills=bills,
                           username=session.get("username"))

# ----------------------------------------------------
#Quản lý phòng
@app.route('/admin/rooms', methods=['GET', 'POST'])
def admin_rooms():
    if "role" not in session or session.get("role") != "admin":
        flash("Bạn không có quyền truy cập!", "danger")
        return redirect(url_for("login"))

    campus = request.args.get('campus')
    block = request.args.get('block')
    room_number = request.args.get('room_number')

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Base query
    sql = "SELECT * FROM rooms WHERE 1=1"
    params = []

    if campus:
        sql += " AND address=%s"
        params.append(campus)
    if block:
        sql += " AND block=%s"
        params.append(block)
    if room_number:
        sql += " AND room_number=%s"
        params.append(room_number)

    cursor.execute(sql, params)
    rooms = cursor.fetchall()

    # Lấy danh sách distinct để fill vào dropdown
    cursor.execute("SELECT DISTINCT address FROM rooms")
    campuses = [row["address"] for row in cursor.fetchall()]

    cursor.execute("SELECT DISTINCT block FROM rooms")
    blocks = [row["block"] for row in cursor.fetchall()]

    cursor.execute("SELECT DISTINCT room_number FROM rooms")
    room_numbers = [row["room_number"] for row in cursor.fetchall()]

    cursor.close(); conn.close()

    return render_template("admin_rooms.html",
                           rooms=rooms,
                           campuses=campuses,
                           blocks=blocks,
                           room_numbers=room_numbers,
                           selected_campus=campus,
                           selected_block=block,
                           selected_room=room_number,
                           username=session.get("username"))

@app.route('/admin/rooms/<int:room_id>')
def admin_room_detail(room_id):
    if "role" not in session or session.get("role") != "admin":
        flash("Bạn không có quyền truy cập!", "danger")
        return redirect(url_for("login"))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Lấy thông tin phòng theo id
    cursor.execute("SELECT * FROM rooms WHERE id=%s", (room_id,))
    room = cursor.fetchone()

    # Lấy sinh viên thuộc phòng này
    cursor.execute("""
        SELECT u.student_id, u.username, u.class_id, u.email, p.status
        FROM users u
        JOIN payments p ON u.student_id = p.student_id
        WHERE p.service_type='dorm'
          AND p.room_number=%s AND p.block=%s AND p.campus=%s
        ORDER BY u.student_id
    """, (room["room_number"], room["block"], room["address"]))
    students = cursor.fetchall()

    cursor.close(); conn.close()

    return render_template("admin_room_detail.html",
                           room=room, students=students,
                           username=session.get("username"))


# ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

# THÔNG TIN KÝ TÚC XÁ
@app.route('/ktx_info')
def ktx_info():
    return render_template('ktx_info.html')

if __name__ == '__main__':
    app.run(debug=True)