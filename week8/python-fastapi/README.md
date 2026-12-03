# Pocket Planner · FastAPI

Giao diện tiếng Việt để thêm, sửa, xóa công việc, đổi trạng thái và lọc danh sách. FastAPI phục vụ cả API JSON lẫn HTML, CSS và JavaScript. SQLite giữ dữ liệu sau khi đóng trình duyệt hoặc khởi động lại máy chủ.

## Chạy trên máy này

Cần Python 3.12 và các thư viện trong `requirements.txt`. Môi trường kiểm thử Week 6 trên ổ D đã có sẵn các phiên bản cần thiết.

~~~powershell
Set-Location D:\Stanford\cs146s\week8\python-fastapi
$python = 'D:\Codex\2026-12-03\https-themodernsoftware-dev-fall2025-zarsrc-30\work\week6-test-venv\Scripts\python.exe'
& $python -B -m uvicorn app:app --host 127.0.0.1 --port 4174
~~~

Mở [ứng dụng](http://127.0.0.1:4174/) hoặc [tài liệu API tương tác](http://127.0.0.1:4174/docs). Trên máy khác, tạo môi trường Python 3.12, chạy `python -m pip install -r requirements.txt` trong thư mục này, rồi chạy `python -m uvicorn app:app --host 127.0.0.1 --port 4174`.

## Dữ liệu và API

Mặc định dữ liệu nằm trong `tasks.sqlite3` bên cạnh `app.py`. Đặt biến môi trường `TASK_DB` để dùng đường dẫn khác. Không cần tài khoản hoặc cấu hình dịch vụ đám mây.

| Phương thức và đường dẫn | Hành vi |
| --- | --- |
| GET /api/tasks | Liệt kê công việc mới nhất trước |
| POST /api/tasks | Tạo công việc và trả `201` |
| PUT /api/tasks/{id} | Lưu đầy đủ tiêu đề, ghi chú và trạng thái |
| DELETE /api/tasks/{id} | Xóa và trả `204` với nội dung rỗng |

Dữ liệu gửi gồm `title`, `details` và `done`. API trả `422` khi dữ liệu không hợp lệ và `404` khi công việc đã biến mất. Giao diện hiển thị kết quả xác thực bằng tiếng Việt.

## Ghi chú triển khai

Codex dùng SQLite của thư viện chuẩn, một kết nối ngắn cho mỗi yêu cầu và câu lệnh SQL tham số hóa. Không có bước biên dịch frontend. Đây là ứng dụng một người dùng chạy trên máy cục bộ.
