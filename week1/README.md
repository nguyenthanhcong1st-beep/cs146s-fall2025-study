# Week 1 — LLM Prompting Playground

Sáu kỹ thuật prompting và tiêu chí kiểm tra nằm trong [đề bài](assignment.md). [Báo cáo kết quả](results.md) lưu các prompt cuối, phản hồi thực tế từ Ollama và kết quả từng phép kiểm tra.

## Chạy lại trên Windows

Mở PowerShell thứ nhất để chạy Ollama với kho model hiện có trên ổ D.

~~~powershell
$env:OLLAMA_MODELS = 'D:\Stanford\Models\Ollama'
$env:OLLAMA_HOST = '127.0.0.1:11434'
& 'D:\Apps\Ollama\ollama.exe' serve
~~~

Trong PowerShell thứ hai, dùng Python 3.12 và các thư viện đã có.

~~~powershell
Set-Location D:\Stanford\cs146s
$env:PYTHONPATH = 'D:\Apps\Miniforge3\envs\cs146s\Lib\site-packages'
$env:OLLAMA_HOST = '127.0.0.1:11434'
$env:PYTHONUTF8 = '1'
$python = 'D:\Apps\Python312\python.exe'

$env:CS146S_OLLAMA_MODEL = 'qwen3:1.7b'
& $python -B week1/k_shot_prompting.py

$env:CS146S_OLLAMA_MODEL = 'qwen2.5:1.5b'
foreach ($exercise in @('chain_of_thought', 'tool_calling', 'self_consistency_prompting', 'rag')) {
    & $python -B "week1/$exercise.py"
}
~~~

Các bài báo `SUCCESS` khi đạt. Với Reflexion, xem mã Python do model tạo trước khi đánh giá bằng `evaluate_function`. Lượt kiểm thử đã ghi trong báo cáo giới hạn mã sinh ra ở các phép xử lý chuỗi của bài tập. RAG chỉ tạo đoạn mã từ tài liệu mẫu. Kiểm thử bổ sung dùng phản hồi HTTP giả lập.

Bản chạy trên ổ D dùng hai model Qwen đã có sẵn. Mã bài vẫn giữ model mặc định đề xuất của khóa nếu không đặt `CS146S_OLLAMA_MODEL`.
