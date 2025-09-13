
CREATE DATABASE IF NOT EXISTS ktx_management;
USE ktx_management;

-- Bảng Users
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    username VARCHAR(50)  NOT NULL,
    student_id VARCHAR(20) UNIQUE NOT NULL,
    class_id VARCHAR(20) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    role ENUM('admin', 'student') NOT NULL DEFAULT 'student',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);


-- Bảng Rooms
CREATE TABLE if not exists rooms (
    id INT AUTO_INCREMENT PRIMARY KEY,             -- Primary key
    address VARCHAR(255) NOT NULL,                 -- Dormitory address
    block ENUM('A','B','C') NOT NULL,              -- Block (A, B, C)
    room_number VARCHAR(10) NOT NULL,              -- Room number (e.g., 101, 202)
    capacity INT NOT NULL CHECK (capacity > 0),    -- Maximum number of students
    available INT NOT NULL CHECK (available >= 0), -- Number of available spots
    price DECIMAL(10,2) NOT NULL CHECK (price > 0),-- Monthly fee
    CONSTRAINT chk_available_capacity
        CHECK (available <= capacity),             -- Available must not exceed capacity
    CONSTRAINT uq_room UNIQUE (address, block, room_number) 
);

ALTER TABLE rooms 
ADD COLUMN id INT AUTO_INCREMENT PRIMARY KEY FIRST;

-- Bảng biểu mẫu đăng ký 
CREATE TABLE if not exists applications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    date_of_birth DATE NOT NULL,
    student_id VARCHAR(20) NOT NULL,
    class_id VARCHAR(20) NOT NULL,
    citizen_id VARCHAR(20) NOT NULL,      -- số CCCD
    phone VARCHAR(15) NOT NULL,
    email VARCHAR(100) NOT NULL,

    campus ENUM('Hà Đông', 'Ngọc Trục', 'Hoàng Quốc Việt') NOT NULL,
    block ENUM('A','B','C') NOT NULL,
    room_number VARCHAR(10) NOT NULL,

    status ENUM('pending','approved','rejected') DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);



-- Bảng Payments
CREATE TABLE payments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,                                -- FK tới users.id
    student_id VARCHAR(20) NOT NULL,                     -- Mã sinh viên
    service_type ENUM('dorm','utility','laundry') NOT NULL, -- Loại dịch vụ
    laundry_plan ENUM('week','month','quarter') NULL,    -- Gói giặt sấy (nếu có)
    campus VARCHAR(100) NULL,                            -- Cho tiền phòng
    block ENUM('A','B','C') NULL,                        -- Cho tiền phòng
    room_number VARCHAR(10) NULL,                        -- Cho tiền phòng
    month_year VARCHAR(7) NULL,                          -- Cho hóa đơn điện/nước: định dạng YYYY-MM (vd: 2025-09)
    amount DECIMAL(10,2) NOT NULL CHECK (amount > 0),    -- Số tiền
    status ENUM('unpaid','paid') DEFAULT 'unpaid',       -- Trạng thái thanh toán
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT fk_payment_user FOREIGN KEY (user_id) REFERENCES users(id)
        ON DELETE CASCADE
);








-- Hà Đông
INSERT INTO rooms (address, block, room_number, capacity, available, price) VALUES
-- Dãy A
('Hà Đông', 'A', 'A101', 4, 4, 1800000.00),
('Hà Đông', 'A', 'A102', 4, 4, 1800000.00),
('Hà Đông', 'A', 'A103', 4, 4, 1800000.00),
('Hà Đông', 'A', 'A104', 4, 4, 1800000.00),
('Hà Đông', 'A', 'A105', 4, 4, 1800000.00),
-- Dãy B
('Hà Đông', 'B', 'B101', 4, 4, 1800000.00),
('Hà Đông', 'B', 'B102', 4, 4, 1800000.00),
('Hà Đông', 'B', 'B103', 4, 4, 1800000.00),
('Hà Đông', 'B', 'B104', 4, 4, 1800000.00),
('Hà Đông', 'B', 'B105', 4, 4, 1800000.00),
-- Dãy C
('Hà Đông', 'C', 'C101', 4, 4, 500000.00),
('Hà Đông', 'C', 'C102', 4, 4, 500000.00),
('Hà Đông', 'C', 'C103', 4, 4, 500000.00),
('Hà Đông', 'C', 'C104', 4, 4, 500000.00),
('Hà Đông', 'C', 'C105', 4, 4, 500000.00);

-- Hoàng Quốc Việt
INSERT INTO rooms (address, block, room_number, capacity, available, price) VALUES
-- Dãy A
('Hoàng Quốc Việt', 'A', 'A101', 3, 3, 700000.00),
('Hoàng Quốc Việt', 'A', 'A102', 3, 3, 700000.00),
('Hoàng Quốc Việt', 'A', 'A103', 3, 3, 700000.00),
('Hoàng Quốc Việt', 'A', 'A104', 3, 3, 700000.00),
('Hoàng Quốc Việt', 'A', 'A105', 3, 3, 700000.00),
-- Dãy B
('Hoàng Quốc Việt', 'B', 'B101', 3, 3, 800000.00),
('Hoàng Quốc Việt', 'B', 'B102', 3, 3, 800000.00),
('Hoàng Quốc Việt', 'B', 'B103', 3, 3, 800000.00),
('Hoàng Quốc Việt', 'B', 'B104', 3, 3, 800000.00),
('Hoàng Quốc Việt', 'B', 'B105', 3, 3, 800000.00),
-- Dãy C
('Hoàng Quốc Việt', 'C', 'C101', 3, 3, 500000.00),
('Hoàng Quốc Việt', 'C', 'C102', 3, 3, 500000.00),
('Hoàng Quốc Việt', 'C', 'C103', 3, 3, 500000.00),
('Hoàng Quốc Việt', 'C', 'C104', 3, 3, 500000.00),
('Hoàng Quốc Việt', 'C', 'C105', 3, 3, 500000.00);


-- Ngọc Trục
INSERT INTO rooms (address, block, room_number, capacity, available, price) VALUES
-- Dãy A
('Ngọc Trục', 'A', 'A101', 6, 6, 1500000.00),
('Ngọc Trục', 'A', 'A102', 6, 6, 1500000.00),
('Ngọc Trục', 'A', 'A103', 6, 6, 1500000.00),
('Ngọc Trục', 'A', 'A104', 6, 6, 1500000.00),
('Ngọc Trục', 'A', 'A105', 6, 6, 1500000.00),
-- Dãy B
('Ngọc Trục', 'B', 'B101', 6, 6, 1500000.00),
('Ngọc Trục', 'B', 'B102', 6, 6, 1500000.00),
('Ngọc Trục', 'B', 'B103', 6, 6, 1500000.00),
('Ngọc Trục', 'B', 'B104', 6, 6, 1500000.00),
('Ngọc Trục', 'B', 'B105', 6, 6, 1500000.00),
-- Dãy C
('Ngọc Trục', 'C', 'C101', 6, 6, 1500000.00),
('Ngọc Trục', 'C', 'C102', 6, 6, 1500000.00),
('Ngọc Trục', 'C', 'C103', 6, 6, 1500000.00),
('Ngọc Trục', 'C', 'C104', 6, 6, 1500000.00),
('Ngọc Trục', 'C', 'C105', 6, 6, 1500000.00);




