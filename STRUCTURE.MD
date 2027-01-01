WWM_Code_Manager/
|-- main.py              # Diem vao ung dung
|-- gui_app.py           # Luong nghiep vu va dieu phoi giao dien
|-- ui/                  # Thanh phan giao dien co the tai su dung
|   |-- theme.py         # Bang mau, font va ttkbootstrap styles
|   |-- icons.py         # Icon dong bo ve bang Pillow
|   |-- code_pool_viewer.py # Cua so kho code va thao tac theo account
|   |-- pending_codes_table.py # Bang code cho co chieu cao co dinh
|   |-- run_progress.py  # Tien do nhap code
|   `-- startup_splash.py # Splash loading luc khoi dong
|-- auto_engine.py       # Tu dong click/nhap va kiem tra ket qua
|-- data_manager.py      # Luu kho code, tai khoan, toa do va cau hinh
|-- scraper_service.py   # Quet nhieu URL va phat hien code tiem nang
|-- tests/               # Unit tests
|-- requirements.txt     # Cac thu vien Python can cai
|-- Chay_Tool.bat        # Kiem tra/cai thu vien lan dau va chay ung dung
|-- README.md            # Huong dan cai dat va su dung
|-- STRUCTURE.MD         # So do thu muc nay
|-- wwm_database.json    # Du lieu tao tu dong khi chay lan dau
`-- origin/
    `-- auto_code_wwm.py # Script cu, khong phai diem vao chinh
