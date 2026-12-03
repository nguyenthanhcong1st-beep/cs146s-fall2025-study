import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;

import java.io.IOException;
import java.net.InetSocketAddress;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.Properties;
import java.util.TreeMap;

public class Planner {
    record Task(long id, String title, String details, boolean done) {}

    static final class RequestError extends RuntimeException {
        final int status;

        RequestError(int status, String message) {
            super(message);
            this.status = status;
        }
    }

    static final class Store {
        private final Path file;
        private TreeMap<Long, Task> tasks = new TreeMap<>();
        private long nextId = 1;

        Store(Path file) throws IOException {
            this.file = file.toAbsolutePath();
            if (!Files.exists(this.file)) return;
            var data = new Properties();
            try (var reader = Files.newBufferedReader(this.file)) {
                data.load(reader);
            }
            nextId = Long.parseLong(data.getProperty("nextId", "1"));
            for (var key : data.stringPropertyNames()) {
                if (!key.endsWith(".title")) continue;
                var id = Long.parseLong(key.substring(0, key.indexOf('.')));
                tasks.put(id, new Task(id, data.getProperty(key), data.getProperty(id + ".details", ""),
                        Boolean.parseBoolean(data.getProperty(id + ".done"))));
            }
        }

        synchronized List<Task> all() {
            return new ArrayList<>(tasks.descendingMap().values());
        }

        synchronized Task get(long id) {
            var task = tasks.get(id);
            if (task == null) throw new RequestError(404, "Không tìm thấy công việc.");
            return task;
        }

        synchronized void mutate(String action, long id, String title, String details) throws IOException {
            var updated = new TreeMap<>(tasks);
            long newNext = nextId;
            switch (action) {
                case "create" -> {
                    updated.put(nextId, new Task(nextId, title, details, false));
                    newNext++;
                }
                case "edit" -> updated.put(id, new Task(id, title, details, get(id).done()));
                case "done", "open" -> {
                    var current = get(id);
                    updated.put(id, new Task(id, current.title(), current.details(), action.equals("done")));
                }
                case "delete" -> {
                    get(id);
                    updated.remove(id);
                }
                default -> throw new RequestError(400, "Thao tác không hợp lệ.");
            }

            var data = new Properties();
            data.setProperty("nextId", Long.toString(newNext));
            for (var task : updated.values()) {
                data.setProperty(task.id() + ".title", task.title());
                data.setProperty(task.id() + ".details", task.details());
                data.setProperty(task.id() + ".done", Boolean.toString(task.done()));
            }
            var parent = file.getParent();
            Files.createDirectories(parent);
            var staging = Files.createTempFile(parent, "planner-", ".tmp");
            try {
                try (var writer = Files.newBufferedWriter(staging)) {
                    data.store(writer, "Pocket Planner");
                }
                Files.move(staging, file, StandardCopyOption.ATOMIC_MOVE, StandardCopyOption.REPLACE_EXISTING);
            } finally {
                Files.deleteIfExists(staging);
            }
            tasks = updated;
            nextId = newNext;
        }
    }

    public static void main(String[] args) throws IOException {
        var file = Path.of(System.getenv().getOrDefault("TASK_FILE", "tasks.properties"));
        var port = Integer.parseInt(System.getenv().getOrDefault("PORT", "4175"));
        var store = new Store(file);
        var stylesheet = Files.readString(Path.of("style.css"));
        var server = HttpServer.create(new InetSocketAddress("127.0.0.1", port), 0);
        server.createContext("/", exchange -> {
            try (exchange) {
                try {
                    route(exchange, store, stylesheet, server.getAddress().getPort());
                } catch (RequestError error) {
                    send(exchange, error.status, "text/html; charset=utf-8",
                            page(store.all(), "all", null, null, error.getMessage()));
                } catch (IOException failure) {
                    System.err.println(failure);
                    send(exchange, 500, "text/plain; charset=utf-8", "Không thể đọc hoặc lưu công việc.");
                }
            }
        });
        server.start();
        System.out.println("Pocket Planner http://127.0.0.1:" + server.getAddress().getPort());
    }

    static void route(HttpExchange exchange, Store store, String css, int port) throws IOException {
        var host = exchange.getRequestHeaders().getFirst("Host");
        if (!("127.0.0.1:" + port).equals(host) && !("localhost:" + port).equals(host)) {
            throw new RequestError(403, "Địa chỉ truy cập không hợp lệ.");
        }

        var path = exchange.getRequestURI().getPath();
        var method = exchange.getRequestMethod();
        if (method.equals("GET") && path.equals("/style.css")) {
            send(exchange, 200, "text/css; charset=utf-8", css);
            return;
        }
        if (method.equals("GET") && path.equals("/")) {
            var params = parse(exchange.getRequestURI().getRawQuery());
            var edit = params.containsKey("edit") ? store.get(id(params.get("edit"))) : null;
            var deletion = params.containsKey("delete") ? store.get(id(params.get("delete"))) : null;
            send(exchange, 200, "text/html; charset=utf-8",
                    page(store.all(), filter(params.get("view")), edit, deletion, ""));
            return;
        }
        if (!method.equals("POST") || !path.equals("/tasks")) {
            throw new RequestError(404, "Không tìm thấy trang.");
        }

        var origin = exchange.getRequestHeaders().getFirst("Origin");
        if (origin != null && !origin.equals("http://" + host)) {
            throw new RequestError(403, "Yêu cầu không cùng nguồn.");
        }
        var contentType = exchange.getRequestHeaders().getFirst("Content-Type");
        if (contentType == null || !contentType.split(";")[0].trim().equalsIgnoreCase(
                "application/x-www-form-urlencoded")) {
            throw new RequestError(415, "Định dạng biểu mẫu không hợp lệ.");
        }
        var body = exchange.getRequestBody().readNBytes(65537);
        if (body.length > 65536) throw new RequestError(413, "Nội dung gửi quá dài.");
        var params = parse(new String(body, StandardCharsets.UTF_8));
        var action = params.getOrDefault("action", "");
        var view = filter(params.get("view"));
        long id = action.equals("create") ? 0 : id(params.get("id"));
        var title = params.getOrDefault("title", "").strip();
        var details = params.getOrDefault("details", "").strip();
        if ((action.equals("create") || action.equals("edit")) &&
                (title.isEmpty() || title.length() > 120 || details.length() > 4000)) {
            var draft = new Task(id, title, details, false);
            send(exchange, 422, "text/html; charset=utf-8", page(store.all(), view, draft, null,
                    "Cần nhập tiêu đề từ 1–120 ký tự. Ghi chú tối đa 4000 ký tự."));
            return;
        }
        store.mutate(action, id, title, details);
        exchange.getResponseHeaders().set("Location", "/?view=" + view);
        exchange.sendResponseHeaders(303, -1);
    }

    static String page(List<Task> tasks, String view, Task edit, Task deletion, String error) {
        var summary = tasks.stream().filter(Task::done).count() + "/" + tasks.size() + " đã xong";
        var rows = new StringBuilder();
        for (var task : tasks) {
            if (view.equals("done") && !task.done() || view.equals("open") && task.done()) continue;
            rows.append("""
                <li><div class="task-head"><h3>%s</h3><span class="tag%s">%s</span></div>
                %s<div class="controls">
                <form method="post" action="/tasks">%s<button>%s</button></form>
                <a class="link-button" href="/?view=%s&amp;edit=%d">Sửa</a>
                <a class="link-button danger" href="/?view=%s&amp;delete=%d">Xóa</a>
                </div></li>
                """.formatted(html(task.title()), task.done() ? " done" : "", task.done() ? "Đã xong" : "Đang làm",
                    task.details().isEmpty() ? "" : "<p class=\"notes\">" + html(task.details()) + "</p>",
                    hidden(task.done() ? "open" : "done", task.id(), view), task.done() ? "Mở lại" : "Hoàn thành",
                    view, task.id(), view, task.id()));
        }
        var list = rows.isEmpty()
                ? "<p class=\"empty\">" + (tasks.isEmpty() ? "Chưa có công việc." : "Không có công việc trong bộ lọc này.") + "</p>"
                : "<ul class=\"tasks\">" + rows + "</ul>";
        return """
            <!doctype html><html lang="vi"><head><meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <title>Pocket Planner</title><link rel="stylesheet" href="/style.css"></head><body><main>
            <header class="hero"><h1>Pocket Planner<span>.</span></h1>
            <p>Việc cần làm và những việc bạn đã hoàn thành.</p></header><div class="board">
            <section class="panel editor">%s%s</section>
            <section class="panel"><div class="list-head"><div><h2>Danh sách</h2><p class="muted">%s</p></div>
            <nav aria-label="Lọc công việc">%s%s%s</nav></div>%s</section></div></main></body></html>
            """.formatted(editor(view, edit, deletion), error.isEmpty() ? "" : "<p role=\"alert\">" + html(error) + "</p>",
                summary, filterLink(view, "all", "Tất cả"), filterLink(view, "open", "Đang làm"),
                filterLink(view, "done", "Đã xong"), list);
    }

    static String editor(String view, Task edit, Task deletion) {
        var cancel = "<a class=\"link-button\" href=\"/?view=" + view + "\">Hủy</a>";
        if (deletion != null) {
            return """
                <h2>Xóa công việc?</h2><p>%s</p><form method="post" action="/tasks">%s
                <div class="controls"><button class="danger">Xóa công việc</button>%s</div></form>
                """.formatted(html(deletion.title()), hidden("delete", deletion.id(), view), cancel);
        }
        boolean editing = edit != null && edit.id() != 0;
        return """
            <h2>%s</h2><form method="post" action="/tasks">%s
            <label for="title">Tiêu đề</label><input id="title" name="title" maxlength="120" required value="%s">
            <label for="details">Ghi chú</label><textarea id="details" name="details" maxlength="4000" rows="4">%s</textarea>
            <div class="controls"><button class="primary">%s</button>%s</div></form>
            """.formatted(editing ? "Sửa công việc" : "Thêm công việc",
                hidden(editing ? "edit" : "create", editing ? edit.id() : 0, view),
                edit == null ? "" : html(edit.title()), edit == null ? "" : html(edit.details()),
                editing ? "Lưu thay đổi" : "Thêm công việc", editing ? cancel : "");
    }

    static String hidden(String action, long id, String view) {
        return """
            <input type="hidden" name="action" value="%s"><input type="hidden" name="id" value="%d">
            <input type="hidden" name="view" value="%s">
            """.formatted(action, id, view);
    }

    static String filterLink(String view, String value, String label) {
        return "<a class=\"link-button\" " + (view.equals(value) ? "aria-current=\"page\" " : "")
                + "href=\"/?view=" + value + "\">" + label + "</a>";
    }

    static String filter(String value) {
        return "done".equals(value) || "open".equals(value) ? value : "all";
    }

    static long id(String value) {
        try {
            long parsed = Long.parseLong(value);
            if (parsed > 0) return parsed;
        } catch (NumberFormatException ignored) {
            // The 400 response below covers missing and malformed IDs.
        }
        throw new RequestError(400, "Mã công việc không hợp lệ.");
    }

    static Map<String, String> parse(String query) {
        var result = new HashMap<String, String>();
        if (query == null || query.isEmpty()) return result;
        try {
            for (var part : query.split("&")) {
                var pieces = part.split("=", 2);
                result.put(URLDecoder.decode(pieces[0], StandardCharsets.UTF_8),
                        pieces.length == 2 ? URLDecoder.decode(pieces[1], StandardCharsets.UTF_8) : "");
            }
        } catch (IllegalArgumentException invalid) {
            throw new RequestError(400, "Dữ liệu biểu mẫu không hợp lệ.");
        }
        return result;
    }

    static String html(String input) {
        return input.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
                .replace("\"", "&quot;").replace("'", "&#39;");
    }

    static void send(HttpExchange exchange, int status, String type, String content) throws IOException {
        var bytes = content.getBytes(StandardCharsets.UTF_8);
        exchange.getResponseHeaders().set("Content-Type", type);
        exchange.getResponseHeaders().set("Cache-Control", "no-store");
        exchange.sendResponseHeaders(status, bytes.length);
        exchange.getResponseBody().write(bytes);
    }
}
