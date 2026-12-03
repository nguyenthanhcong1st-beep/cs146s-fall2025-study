# Pocket Planner · Bolt và Node.js

Bản này được tạo trong [dự án Bolt](https://bolt.new/~/sb1-qdzjpqnz), xuất mã nguồn rồi rà soát và kiểm thử trên ổ D. Backend dùng `node:http`, `node:fs`. Giao diện tiếng Việt dùng một Web Component để hiển thị công việc. Dự án có thể chạy bằng Node.js 22 trở lên mà không cần cài gói npm.

## Chạy trên Windows

~~~powershell
Set-Location D:\Stanford\cs146s\week8\bolt-node
node index.js
~~~

Mở [Pocket Planner](http://127.0.0.1:4173/). Có thể chạy `npm start` nếu dùng npm. Bản đã được kiểm thử với Node.js 24 có sẵn trên ổ D.

| Biến | Mặc định | Hành vi |
| --- | --- | --- |
| `PORT` | `4173` | Cổng HTTP |
| `HOST` | `127.0.0.1` | Địa chỉ lắng nghe |
| `TASK_FILE` | `data/tasks.json` | Tệp JSON phía máy chủ |

Ứng dụng ghi qua một tệp tạm rồi đổi tên. Dùng một tiến trình cho mỗi tệp dữ liệu. Tác vụ, tài khoản và dữ liệu người dùng không được xuất kèm mã nguồn.

## API

- `GET /api/tasks` liệt kê công việc mới nhất trước. `POST /api/tasks` tạo công việc.
- `GET /api/tasks/{id}` trả một công việc. `PUT` và `PATCH` tại cùng đường dẫn lưu các trường được cung cấp.
- `DELETE /api/tasks/{id}` xóa và trả `{"ok":true}`.
- Gửi `Content-Type: application/json` khi tạo hoặc sửa. Máy chủ trả dữ liệu lỗi dưới dạng `{"error":"..."}`.

## Điều chỉnh sau khi xuất

Giữ lại cấu trúc và giao diện do Bolt tạo. Bản cục bộ đọc xong phần thân yêu cầu rồi mới đọc và ghi JSON, tránh ghi đè các thay đổi gần nhau. Nút đổi trạng thái chỉ gửi trường `done`. Hộp thoại xóa đặt lại kết quả khi mở và thẻ công việc được đóng gói thành Web Component. Bản chạy trên ổ D mặc định chỉ lắng nghe loopback.
