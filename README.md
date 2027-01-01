# WWM Code Manager

Auto add gift codes for Where Winds Meet.

Ung dung Tkinter tu dong nhap code, quan ly lich su theo tai khoan va luu toa do tren may.

## Chay ung dung

1. Cai Python 3 tren Windows va chon tuy chon them Python vao `PATH`.
2. Mo `Chay_Tool.bat`.
3. Lan dau chay, neu thieu thu vien, ung dung se hoi co cai dat khong. Chon `Y` de cai tu `requirements.txt`; neu khong muon cai, chon `N`.
4. Sau khi kiem tra/cai dat thanh cong, file `.dependencies_installed` duoc tao de bo qua buoc kiem tra thu vien o cac lan chay sau. Dấu xác nhận có phiên bản để yêu cầu kiểm tra lại sau khi thay đổi danh sách thư viện.

Neu muon kiem tra hoac cai lai thu vien, xoa `.dependencies_installed` roi mo lai `Chay_Tool.bat`.

## Du lieu va chuc nang hien co

- `wwm_database.json` tu dong duoc tao ben canh cac file Python de luu toa do, thoi gian cho, danh sach URL, kho code va lich su tung tai khoan.
- Dung `Quản lý URL` de them/xoa cac trang HTTP/HTTPS; `Quét Code` truy cap lan luot trong luong nen, gop ma trung va luu domain nguon.
- Sau khi quet thanh cong, bam `Xuất CSV` de luu bao cao cac ma tiềm năng kem URL/domain nguon va thoi diem thu thap. CSV dung UTF-8 BOM de mo tieng Viet trong Excel; cac ma trong bao cao van can duoc xac minh trong game.
- URL bai viet Fandom dang `/wiki/Ten_trang` se duoc chuyen sang MediaWiki API cong khai (`/api.php?action=parse&prop=text&format=json`) tu dong. Cung co the nhap URL MediaWiki `api.php` neu URL co tham so `page=...`.
- Cac API rieng cua website khac khong co mot chuan chung de tu dong nhan dien; hay dung URL bai viet HTML hoac can bo sung adapter rieng theo tai lieu API cua trang do.
- Kho code co cac trang thai chung `new` (chua xac nhan), `valid` (da co lan nhap thanh cong o mot account) va `dead` (duoc nguoi dung danh dau het han). Ket qua tung account duoc luu rieng: thanh cong, that bai hoac chua xac nhan.
- Danh sach cho o muc 4 doc truc tiep tu `code_pool`, hien STT, code, ngay phat hien/nap dau tien, nguon va tinh trang o account khac; mac dinh sap xep code moi truoc. Code cu chua co ngay hien `Chua luu`; quet trung khong doi ngay dau tien. Ngay dau tien moi duoc luu trong metadata cua tung code.
- Giao dien dung theme toi vang dong tuy chinh, dong nhat font va chieu cao nut; cac icon duoc ve dong bo de tranh lech do emoji. Muc 1 va cot trang thai dung mau rieng cho thanh cong, chua thu, that bai va het han. Bang code cho o muc 4 hien toi da 10 dong, co zebra nhe va cuon khi co nhieu hon.
- `Chay_Tool.bat` kiem tra dependency marker v3; neu co `pythonw.exe`, tool mo splash loading theo cac buoc khoi dong roi hien giao dien, khong de lai cua so CMD trong khi dung app.
- Khi dang nhap code, thanh tien do mau vang dong hien so ma da xu ly tren tong so ma va tu an khi ket thuc. Thanh mau, icon, bang code cho, cua so kho code va splash duoc tach vao package `ui/` de de bao tri giao dien.
- Cua so `Kho code` co the tim kiem, loc theo trang thai/nguon/tai khoan; khi loc mot tai khoan, cot ket qua va lan thu gan nhat chi hien cua tai khoan do. Thoi diem thu duoc luu cho cac lan nhap moi; du lieu lich su cu khong co thoi gian se hien `Chua luu`.
- Trong `Kho code`, chon nhieu dong bang Ctrl/Shift roi bam `Copy code` (hoac Ctrl+C) de chi copy cac ma. Chon mot tai khoan cu the de dung `Cho nhap lai cho account`, `Danh dau thanh cong` hoac `Danh dau that bai`; ket qua cua cac account khac duoc giu nguyen. Khi cho nhap lai, ket qua hien tai cua account do duoc xoa nhung thoi diem thu gan nhat van duoc giu.
- Moi lan mo ung dung, ban du lieu hien tai duoc sao luu vao thu muc `backups` truoc khi ghi lai. Neu tool khong tao duoc ban sao, thao tac ghi du lieu se bao loi thay vi bo qua viec sao luu.
- Sau moi luot auto, log hien tong so thanh cong, that bai da xac nhan, chua xac nhan va code chua chay. Cac thao tac click, xoa, dan code va xac nhan duoc goi lien tiep, khong chen thoi gian cho co dinh; sau F7/F9, tool doi trang thai popup de biet luc nao mo/da dong. Neu F9 that bai va popup van mo, tool giu popup, xoa code cu tai F8 va thu code tiep theo; neu popup dong thanh cong, vong lap mo lai bang F7. Nhan dien hien tai dua tren trang thai dong/mo cua so, chua doc thong bao thanh cong trong game; co the sua ket qua thu cong trong `Kho code`.
- Cac ma trong `Kho code` co the duoc danh dau het han; bam tieu de cot de sap xep.
- Cac ma quet duoc la ma tiem nang. Parser co the nhan nham hoac bo sot ma neu trang thay doi cau truc; hay kiem tra danh sach trong `Xem kho code` va xac nhan trong game.
- Du lieu cu dung `all_codes` se duoc chuyen sang `code_pool` khi mo lan dau sau cap nhat; lich su tai khoan duoc giu lai.
- Thu muc `origin` chua ban script cu, khong phai diem vao chay chinh. Ung dung hien tai duoc khoi dong bang `main.py`.

Neu `wwm_database.json` bi hong, ung dung se bao loi thay vi tu dong ghi de bang du lieu mac dinh. Hay sua hoac khoi phuc file tu ban sao trong `backups`.
