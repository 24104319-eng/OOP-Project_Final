import csv
import tkinter as tk
from tkinter import ttk, messagebox

class UserManager:
    def __init__(self, users_file="users.csv"):
        self.users_file = users_file
    
    def get_pending_users(self):
        """Lấy danh sách user chờ duyệt - CHỈ những user có approved = 'False'"""
        pending_users = []
        try:
            with open(self.users_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                # CHỈ lấy những user có approved = 'False'
                    if row['approved'] == 'False':
                        pending_users.append(row)
            return pending_users
        except Exception as e:
            print(f"Lỗi khi đọc file: {e}")
            return []

    def approve_user(self, username):
        """Duyệt user"""
        return self.update_user_status(username, 'True')
    
    def reject_user(self, username):
        """Từ chối user"""
        return self.update_user_status(username, 'Rejected')
    
    def update_user_status(self, username, status):
        """Cập nhật trạng thái user"""
        try:
            # Đọc toàn bộ dữ liệu
            rows = []
            with open(self.users_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                rows = list(reader)
            
            # Cập nhật trạng thái
            for row in rows:
                if row['username'] == username:
                    row['approved'] = status
            
            # Ghi lại file
            with open(self.users_file, 'w', newline='', encoding='utf-8') as file:
                writer = csv.DictWriter(file, fieldnames=reader.fieldnames)
                writer.writeheader()
                writer.writerows(rows)
            
            return True
        except Exception as e:
            print(f"Lỗi khi cập nhật user: {e}")
            return False

class UserApprovalWindow:
    def __init__(self, parent):
        self.parent = parent
        self.window = tk.Toplevel(parent)
        self.window.title("Duyệt Tài Khoản - Manager")
        self.window.geometry("800x400")
        
        self.user_manager = UserManager()
        
        self.create_widgets()
        self.load_pending_users()
    
    def create_widgets(self):
        # Frame chính
        main_frame = tk.Frame(self.window, padx=20, pady=20)
        main_frame.pack(expand=True, fill='both')
        
        # Tiêu đề
        title_label = tk.Label(main_frame, text="DUYỆT TÀI KHOẢN NGƯỜI DÙNG", 
                              font=("Arial", 16, "bold"), fg="#2c3e50")
        title_label.pack(pady=10)
        
        # Treeview để hiển thị users
        columns = ('username', 'fullname', 'phone', 'email', 'license_plate', 'role')
        self.tree = ttk.Treeview(main_frame, columns=columns, show='headings', height=10)
        
        # Định nghĩa headings
        self.tree.heading('username', text='Tài khoản')
        self.tree.heading('fullname', text='Họ tên')
        self.tree.heading('phone', text='SĐT')
        self.tree.heading('email', text='Email')
        self.tree.heading('license_plate', text='Biển số xe')
        self.tree.heading('role', text='Vai trò')
        
        # Đặt kích thước cột
        self.tree.column('username', width=100)
        self.tree.column('fullname', width=150)
        self.tree.column('phone', width=100)
        self.tree.column('email', width=150)
        self.tree.column('license_plate', width=100)
        self.tree.column('role', width=80)
        
        self.tree.pack(fill='both', expand=True, pady=10)
        
        # Frame cho nút
        button_frame = tk.Frame(main_frame)
        button_frame.pack(pady=10)
        
        # Nút duyệt
        approve_btn = tk.Button(button_frame, text="Duyệt Tài Khoản", 
                               command=self.approve_selected,
                               bg="#27ae60", fg="white", font=("Arial", 10, "bold"))
        approve_btn.pack(side='left', padx=5)
        
        # Nút từ chối
        reject_btn = tk.Button(button_frame, text="Từ Chối", 
                              command=self.reject_selected,
                              bg="#e74c3c", fg="white", font=("Arial", 10, "bold"))
        reject_btn.pack(side='left', padx=5)
        
        # Nút làm mới
        refresh_btn = tk.Button(button_frame, text="Làm Mới", 
                               command=self.load_pending_users,
                               bg="#3498db", fg="white", font=("Arial", 10, "bold"))
        refresh_btn.pack(side='left', padx=5)
    
    def load_pending_users(self):
    # Xóa dữ liệu cũ
        for item in self.tree.get_children():
            self.tree.delete(item)
    
    # Tải users chờ duyệt - CHỈ những user có approved = 'False'
        pending_users = self.user_manager.get_pending_users()
    
        if not pending_users:
        # Hiển thị thông báo nếu không có user nào chờ duyệt
            self.tree.insert('', 'end', values=("Không có tài khoản nào chờ duyệt", "", "", "", "", ""))
            return
    
        for user in pending_users:
            self.tree.insert('', 'end', values=(
                user['username'],
                user['fullname'],
                user['phone'],
                user['email'],
                user['license_plate'],
                user['role']
            ))
    
    def approve_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn tài khoản để duyệt!")
            return
    
        approved_count = 0
        for item in selected:
            username = self.tree.item(item)['values'][0]
            if self.user_manager.approve_user(username):
                approved_count += 1
    
        if approved_count > 0:
            messagebox.showinfo("Thành công", f"Đã duyệt {approved_count} tài khoản!")
            # LÀM MỚI DANH SÁCH NGAY LẬP TỨC
            self.load_pending_users()
        else:
            messagebox.showerror("Lỗi", "Không thể duyệt tài khoản!")
    
    def reject_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn tài khoản để từ chối!")
            return
    
        if messagebox.askyesno("Xác nhận", "Bạn có chắc chắn muốn từ chối các tài khoản này?"):
            rejected_count = 0
            for item in selected:
                username = self.tree.item(item)['values'][0]
                if self.user_manager.reject_user(username):
                    rejected_count += 1
        
            if rejected_count > 0:
                messagebox.showinfo("Thành công", f"Đã từ chối {rejected_count} tài khoản!")
            # LÀM MỚI DANH SÁCH NGAY LẬP TỨC
                self.load_pending_users()
            else:
                messagebox.showerror("Lỗi", "Không thể từ chối tài khoản!")
    def create_widgets(self):
    # Frame chính
        main_frame = tk.Frame(self.window, padx=20, pady=20)
        main_frame.pack(expand=True, fill='both')
    
    # Tiêu đề
        title_label = tk.Label(main_frame, text="DUYỆT TÀI KHOẢN NGƯỜI DÙNG", 
                          font=("Arial", 16, "bold"), fg="#2c3e50")
        title_label.pack(pady=10)
    
    # Thông báo trạng thái
        self.status_label = tk.Label(main_frame, text="", font=("Arial", 10), fg="green")
        self.status_label.pack(pady=5)
    
    # Treeview để hiển thị users
        columns = ('username', 'fullname', 'phone', 'email', 'license_plate', 'role')
        self.tree = ttk.Treeview(main_frame, columns=columns, show='headings', height=10)
    
    # Định nghĩa headings
        self.tree.heading('username', text='Tài khoản')
        self.tree.heading('fullname', text='Họ tên')
        self.tree.heading('phone', text='SĐT')
        self.tree.heading('email', text='Email')
        self.tree.heading('license_plate', text='Biển số xe')
        self.tree.heading('role', text='Vai trò')
    
    # Đặt kích thước cột
        self.tree.column('username', width=100)
        self.tree.column('fullname', width=150)
        self.tree.column('phone', width=100)
        self.tree.column('email', width=150)
        self.tree.column('license_plate', width=100)
        self.tree.column('role', width=80)
    
        self.tree.pack(fill='both', expand=True, pady=10)
    
    # Frame cho nút
        button_frame = tk.Frame(main_frame)
        button_frame.pack(pady=10)
    
    # Nút duyệt
        approve_btn = tk.Button(button_frame, text="Duyệt Tài Khoản", 
                           command=self.approve_selected,
                           bg="#27ae60", fg="white", font=("Arial", 10, "bold"))
        approve_btn.pack(side='left', padx=5)
    
    # Nút từ chối
        reject_btn = tk.Button(button_frame, text="Từ Chối", 
                          command=self.reject_selected,
                          bg="#e74c3c", fg="white", font=("Arial", 10, "bold"))
        reject_btn.pack(side='left', padx=5)
    
    # Nút làm mới
        refresh_btn = tk.Button(button_frame, text="Làm Mới", 
                           command=self.load_pending_users,
                           bg="#3498db", fg="white", font=("Arial", 10, "bold"))
        refresh_btn.pack(side='left', padx=5)
    
    # Nút đóng
        close_btn = tk.Button(button_frame, text="Đóng", 
                         command=self.window.destroy,
                         bg="#95a5a6", fg="white", font=("Arial", 10, "bold"))
        close_btn.pack(side='left', padx=5)