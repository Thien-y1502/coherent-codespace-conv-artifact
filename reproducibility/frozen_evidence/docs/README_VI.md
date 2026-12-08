# QPAGE-H1: Pre-QPU physical-gate scientific gate — 20/10/2026

**Giữ nguyên đề tài:** Quantum-native online paging cho logical quantum pages nhiều tầng. Đây KHÔNG PHẢI một bài mới về repetition code. Code conversion chỉ là một action primitive cần kiểm định trước khi nối vào bộ điều khiển paging thống nhất.

## Trạng thái

- Kernel CPU sạch: mã nguồn thực thi trên NumPy; không chạy QPU, không sử dụng SDK và không cần key.
- 6 qubit QASM2: q0 address, q1–q3 physical code, q4–q5 parity syndrome; 15 mạch đã khóa, 3456 shots dự kiến **chưa chạy**.
- Code vật lý: repetition code bit-flip B (sửa một lỗi X) và code P=H^3B (sửa một lỗi Z), cùng 3 qubit. Không được gọi là code tổng quát sửa mọi Pauli error.
- Chuyển đổi code B↔P: H^3, điều khiển theo quantum address qua 3 gate CH được phân rã thành CZ/RY/CX. Chuyển code space KHÔNG chứng minh chuyển trạng thái giữa hai vùng bộ nhớ vật lý.
- Syndrome extraction: đo parity ZZ bằng ancilla một cách nondestructive (trong mô hình). Syndrome của lỗi vẫn giữ sau correction; phép reset/syndrome disposal cần bước riêng. Chỉ RECOVER_X_MIDDLE triển khai sửa lỗi có điều khiển trong bộ QASM; cả ba lỗi X đơn được sửa trên statevector CPU.
- Coherent address interference: SWITCH_ECHO và PATH_ERASE phải phục hồi +1; WHICH_TIER_LEAK dự kiến 0. Kết quả lý tưởng và QPU có thể khác mạnh khi noise/native routing xảy ra.
- Nhiễu: p_L=3p^2-2p^3 cho **X độc lập trên ba data qubit, một chu kỳ lỗi và sửa chính xác**; không có idle/measurement/decoder circuit noise, correlated error hoặc repeated rounds. Đây là công thức đã biết, không phải novelty.
- Robust DP/Shields của bản unified vẫn là historical baselines, chưa có lợi thế thuật toán so với strongest comparator. Chưa được gắn nhãn PASS novelty.

## Cách thực thi offline

- Mở `QPAGE_H1_PREQPU_COLAB_RUN_ALL_20261020.ipynb` bằng Colab, Run all, CPU. Không cần key, không gửi job và không dùng Spark.
- Hoặc từ thư mục source: `PYTHONPATH=src python -m pytest -q tests` rồi `PYTHONPATH=src python src/run_preflight.py --out /tmp/qpage_h1_gate`.
- Kết quả `results.zip`, `hardware_frozen_protocol.json`, `file_hashes.json`, QASM, tables, decision and raw exact calculations.
- Notebook resume theo science hash từ Drive, không dùng lại file lệch hash. Mã nguồn có đầy đủ trong notebook.

## Hướng QPU, không tiêu Spark tự động

1. Từ Colab có key an toàn, khi thực sự được phép: kiểm tra balance/org, plan Public+Standard, qubit topology, gate set, quote *tất cả* công việc. Cần kiểm tra 15 job/3456 planned shots theo chi phí live, không suy diễn 1 Spark/job.
2. Ngay cả khi gate mạch lý tưởng PASS, phải chấp nhận native transpilation. CCX và nhiều CX có thể bị biên dịch thành sâu hoặc bác bỏ.
3. Các stage phải chạy theo thứ tự 0→4; bất kỳ stage nào FAIL thì STOP, không thử lại cho kết quả đẹp. Không đảo bit hậu nghiệm, không tăng shots sau khi thấy dữ liệu.
4. Lưu *mỗi* job: source QASM + hash, native circuit, chosen physical qubits, backend, topology, execution time, calibration data URL/nội dung nếu có, raw counts, full quote/credit log, Wilson intervals. Thiếu metadata nghĩa là PHYSICAL_PROVENANCE_UNRESOLVED.
5. `src/qpu_gate.py` chỉ phân tích một file JSON counts đã canonical hóa thủ công, không tạo hay gửi job.

## Quyết định

**GO — offline physical primitive correctness** (limited 3-qubit repetition codes). **CONDITIONAL — prepare a hardware diagnostic/quote** after topology and SDK live compatibility. **NO-GO — use this as top-journal algorithmic advantage or physical multi-tier memory deployment**. Không lấy một ít echo QPU làm minh chứng cho fault tolerance hay thắng robust DP.

## Bổ sung một phép chuyển giữa hai thanh ghi vật lý trên cùng thiết bị

Ngoài 15 mạch 6 qubit cơ sở có **2 mạch 7 qubit tùy chọn** (512 shots riêng): ba Fredkin chuyển mã trạng thái lượng tử chưa biết từ q1–q3 sang q4–q6 khi address=1, sau đó ánh xạ B→P; nhánh address=0 giữ page tại nguồn. Lần chạy CPU thêm một qubit tham chiếu để kiểm tra bảo toàn entanglement. Lượt này có physical register MOVE qua những dây khác nhau, không phải tier dị thể có decoder/lifetime đo thật. Không mặc định chạy hai mạch sâu trên QPU; phải quote, native transpile và đánh giá số cổng sau routing.
