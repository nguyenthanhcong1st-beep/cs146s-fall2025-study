# CS146S Fall 2025 · Bài tập tự học

Mã nguồn và báo cáo Week 1–8 của Nguyễn Thành Công.

| Tuần | Nội dung |
| --- | --- |
| [Week 1](week1/README.md) | Sáu kỹ thuật prompting và [kết quả chạy](week1/results.md) |
| [Week 2](week2/writeup.md) | Trích xuất Action Items |
| [Week 3](week3/README.md) | MCP server cho Open Library, đã chạy demo qua STDIO |
| [Week 4](week4/writeup.md) | Hai quy trình Codex và tìm kiếm Notes |
| [Week 5](week5/writeup.md) | Phát triển song song với agent, kiểm thử và mở rộng ứng dụng |
| [Week 6](week6/writeup.md) | Sửa lỗi bảo mật và quét lại bằng Semgrep |
| [Week 7](week7/writeup.md) | Bốn thay đổi đã kiểm thử và bốn PR trên GitHub |
| [Week 8](week8/writeup.md) | Pocket Planner với Python/FastAPI, Java và Bolt/Node.js |

Week 7 có bốn PR trên GitHub, đã được Graphite review và ghi kết quả trong báo cáo. Bên dưới là hướng dẫn môi trường từ kho bài tập gốc. Đề bài và mã khởi đầu thuộc [kho bài tập của khóa](https://github.com/mihail911/modern-software-dev-assignments).

---

# Assignments for CS146S: The Modern Software Developer

This is the home of the assignments for [CS146S: The Modern Software Developer](https://themodernsoftware.dev), taught at Stanford University fall 2025.

## Repo Setup
These steps work with Python 3.12.

1. Install Anaconda
   - Download and install: [Anaconda Individual Edition](https://www.anaconda.com/download)
   - Open a new terminal so `conda` is on your `PATH`.

2. Create and activate a Conda environment (Python 3.12)
   ```bash
   conda create -n cs146s python=3.12 -y
   conda activate cs146s
   ```

3. Install Poetry
   ```bash
   curl -sSL https://install.python-poetry.org | python -
   ```

4. Install project dependencies with Poetry (inside the activated Conda env)
   From the repository root:
   ```bash
   poetry install --no-interaction
   ```