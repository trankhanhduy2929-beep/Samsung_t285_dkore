# Dkore Dashboard (custom integration cho Home Assistant)

Custom integration tạo một **Lovelace dashboard riêng tên “Dkore”** trong thanh bên Home Assistant, dùng làm giao diện Home Assistant đầy đủ trên tablet Dkore OS.

- Đường dẫn dashboard: `/dkore-dashboard`
- Tiêu đề trên sidebar: **Dkore**
- Biểu tượng: `mdi:tablet-dashboard`
- Chế độ: Lovelace storage — chỉnh sửa trực tiếp trong Home Assistant như mọi dashboard khác
- Đồng bộ hai chiều: Dkore Panel mở đúng dashboard này trong WebView bằng phiên đăng nhập Home Assistant hiện có (external auth). Mọi thẻ, thiết bị, kịch bản, lịch sử, theme có sẵn của Home Assistant đều dùng được; điều khiển từ Home Assistant hay từ các tab native của Dkore đều ghi vào cùng trạng thái Home Assistant nên hai bên cập nhật theo nhau.

## Cài đặt

### Cách 1 — HACS (custom repository)

1. Đưa nội dung thư mục `ha-dkore-dashboard` này lên gốc một repository GitHub sao cho `custom_components/dkore_dashboard/manifest.json` nằm đúng vị trí `custom_components/...` ở gốc repo.
2. Trong HACS → **Integrations** → menu ba chấm → **Custom repositories**, thêm URL repository đó với loại **Integration**.
3. Tìm **Dkore Dashboard** → **Download** rồi khởi động lại Home Assistant nếu HACS yêu cầu.
4. Vào **Settings → Devices & services → Add integration** → tìm **Dkore Dashboard** → **Submit**.
5. Dashboard **Dkore** xuất hiện trong thanh bên; khởi động lại Home Assistant nếu chưa thấy ngay.

### Cách 2 — Sao chép thủ công (hoặc dùng file zip)

1. Giải nén `dist/ha-dkore-dashboard-1.0.0.zip` vào thư mục cấu hình Home Assistant (`/config`), hoặc sao chép thư mục `custom_components/dkore_dashboard` vào `/config/custom_components/dkore_dashboard`.
2. Khởi động lại Home Assistant.
3. Vào **Settings → Devices & services → Add integration** → **Dkore Dashboard** → **Submit**.

## Sử dụng

1. Trên Home Assistant, mở dashboard **Dkore** ở thanh bên.
2. Bấm biểu tượng chỉnh sửa (bút chì) để thêm/thay đổi thẻ, view, thiết bị. Dashboard bắt đầu ở chế độ tự động (auto-gen) cho tới lần chỉnh sửa đầu tiên.
3. Trên tablet Dkore Panel, **vuốt từ vùng thanh dưới (dock) lên** để mở tab giao diện Home Assistant. Nút **Dkore** nổi ở góc dưới bên phải để quay lại giao diện Dkore.
4. Thay đổi trên Home Assistant (bố cục, thẻ, trạng thái thiết bị) sẽ hiện ngay trong tab Dkore vì đây là cùng một dashboard và cùng phiên Home Assistant.

## Ghi chú

- Integration không đổi cấu hình Lovelace hiện có; nếu dashboard `/dkore-dashboard` đã tồn tại, nó được dùng tiếp.
- Khi gỡ integration, dashboard và bố cục đã chỉnh vẫn được giữ lại (có thể xoá thủ công trong **Settings → Dashboards**).
- Yêu cầu: Home Assistant có Lovelace/frontend tiêu chuẩn (đã kiểm tra tương thích API frontend 2025.x và 2026.x). Không cần mở port riêng hay cấu hình thêm YAML.
- Nếu tablet báo `Chưa có dashboard “Dkore”`, kiểm tra integration đã được thêm và dashboard **Dkore** đã xuất hiện trên Home Assistant.
- Nếu Home Assistant từ chối phiên đăng nhập, vào **Cài đặt** trên Dkore Panel để đăng nhập lại tài khoản Home Assistant rồi mở lại giao diện.
- Kiểm thử logic tạo dashboard không cần cài Home Assistant: `python3 -m unittest discover -s ha-dkore-dashboard/tests -v`.
