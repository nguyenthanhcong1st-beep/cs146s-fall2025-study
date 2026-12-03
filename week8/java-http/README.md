# Pocket Planner · Java HttpServer

Phiên bản Java kết xuất HTML trên máy chủ. Thêm, sửa, xóa, hoàn thành, mở lại và lọc công việc qua biểu mẫu và liên kết HTML.

## Chạy trên Windows

Cần JDK 17 có mô-đun `jdk.httpserver`. Java trên ổ D đã được dùng để kiểm thử.

~~~powershell
Set-Location D:\Stanford\cs146s\week8\java-http
& 'D:\SDKs\Java17\bin\java.exe' '-Dfile.encoding=UTF-8' --add-modules jdk.httpserver --source 17 Planner.java
~~~

Mở [Pocket Planner](http://127.0.0.1:4175/). Chế độ chạy mã nguồn của Java tự biên dịch chương trình. Trên máy khác, có thể dùng lệnh `java` trong PATH với cùng các đối số. Chạy từ thư mục chứa `Planner.java` và `style.css`.

| Biến | Mặc định | Hành vi |
| --- | --- | --- |
| `PORT` | `4175` | Cổng HTTP trên địa chỉ 127.0.0.1 |
| `TASK_FILE` | `tasks.properties` | Đường dẫn tệp lưu công việc dạng Java Properties |

## Ghi chú triển khai

`GET /` hiển thị bảng và biểu mẫu. `POST /tasks` nhận thao tác và chuyển hướng về bảng sau khi ghi thành công. Biểu mẫu sai trả `422` và giữ phần nhập để sửa. Mục không tồn tại trả `404`. Các giá trị nhập được thoát ký tự khi kết xuất HTML. Khi có thay đổi, ứng dụng ghi tệp tạm và thay tệp lưu bằng thao tác đổi tên nguyên tử. Dùng một tiến trình cho mỗi tệp dữ liệu.
