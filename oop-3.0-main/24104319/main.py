import tkinter as tk
from tkinter import messagebox, ttk
import csv
import os
from user_manager import UserApprovalWindow
from parking_manager import ParkingManager
from notification_system import NotificationSystem, NotificationWindow
from parking_windows import CheckInWindow, CheckOutWindow, ParkingStatusWindow, ParkingConfigWindow, ParkingHistoryWindow, ActiveParkingWindow

class ParkingManagementSystem:
    def __init__(self):
        self.users_file = "users.csv"
        self.setup_files()
        
    def setup_files(self):
        # Tạo file users.csv nếu chưa tồn tại
        if not os.path.exists(self.users_file):
            with open(self.users_file, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(['username', 'password', 'fullname', 'phone', 'email', 'license_plate', 'role', 'approved'])
            
            # Tạo tài khoản manager mặc định
            self.create_manager_account()
    
    def create_manager_account(self):
        manager_data = ['manager', 'manager123', 'Quản Lý Hệ Thống', '0123456789', 'manager@parking.com', '', 'manager', 'True']
        with open(self.users_file, 'a', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(manager_data)

class MainSystem:
    def __init__(self, root, user_info):
        self.root = root
        self.user_info = user_info
        self.parking_manager = ParkingManager()
        self.notification_system = NotificationSystem()
        
        self.root.title(f"Hệ Thống Quản Lý Bãi Đỗ Xe - {user_info['role'].upper()}")
        self.root.geometry("800x600")
        
        # SỬA: Đổi tên thành create_interface
        self.create_interface()
    
    def create_interface(self):  # SỬA: Đổi tên từ create_main_interface
        # Xóa widget cũ
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Main frame
        main_frame = tk.Frame(self.root, padx=20, pady=20)
        main_frame.pack(expand=True, fill='both')
        
        # Tiêu đề
        title_label = tk.Label(main_frame, text=f"HỆ THỐNG QUẢN LÝ BÃI ĐỖ XE", 
                              font=("Arial", 18, "bold"), fg="#2c3e50")
        title_label.pack(pady=10)
        
        # Thông tin user
        user_label = tk.Label(main_frame, 
                             text=f"👤 Người dùng: {self.user_info['username']} | Vai trò: {self.user_info['role']}", 
                             font=("Arial", 12), fg="#7f8c8d")
        user_label.pack(pady=5)
        
        # Hiển thị interface theo role
        if self.user_info['role'] == 'manager':
            self.create_manager_interface(main_frame)
        elif self.user_info['role'] == 'staff':
            self.create_staff_interface(main_frame)
        elif self.user_info['role'] == 'driver':
            self.create_driver_interface(main_frame)
        
        # Nút đăng xuất
        logout_btn = tk.Button(main_frame, text="🚪 Đăng Xuất", 
                              command=self.logout,
                              bg="#e74c3c", fg="white", 
                              font=("Arial", 10, "bold"))
        logout_btn.pack(pady=20)
    
    def create_manager_interface(self, parent):
        functions_frame = tk.Frame(parent)
        functions_frame.pack(pady=20)
    
        # User approval button
        approve_btn = tk.Button(functions_frame, text="📋 Duyệt Tài Khoản", 
                               command=self.open_user_approval,
                               bg="#3498db", fg="white", 
                               font=("Arial", 12, "bold"),
                               width=25, height=2)
        approve_btn.pack(pady=10)
        
        # Parking config button
        config_btn = tk.Button(functions_frame, text="⚙️ Cài Đặt Giá & Chỗ Đỗ", 
                              command=self.open_parking_config,
                              bg="#f39c12", fg="white", 
                              font=("Arial", 12, "bold"),
                               width=25, height=2)
        config_btn.pack(pady=10)
        
        # Parking management button
        management_btn = tk.Button(functions_frame, text="🏢 Quản Lý Bãi Đỗ", 
                                  command=self.open_parking_management,
                                  bg="#9b59b6", fg="white", 
                                  font=("Arial", 12, "bold"),
                                  width=25, height=2)
        management_btn.pack(pady=10)
        
        # Reports button
        reports_btn = tk.Button(functions_frame, text="📊 Báo Cáo Thống Kê", 
                               command=self.open_reports,
                               bg="#27ae60", fg="white", 
                               font=("Arial", 12, "bold"),
                               width=25, height=2)
        reports_btn.pack(pady=10)
        
        # Dashboard button
        dashboard_btn = tk.Button(functions_frame, text="📈 Dashboard Tổng Quan", 
                                 command=self.open_dashboard,
                                 bg="#e74c3c", fg="white", 
                                 font=("Arial", 12, "bold"),
                                 width=25, height=2)
        dashboard_btn.pack(pady=10)
        
        # Thông báo button
        notifications_btn = tk.Button(functions_frame, text="🔔 Quản Lý Thông Báo", 
                                     command=self.open_notifications_management,
                                     bg="#1abc9c", fg="white", 
                                     font=("Arial", 12, "bold"),
                                     width=25, height=2)
        notifications_btn.pack(pady=10)


        logout_btn = tk.Button(functions_frame, text="🚪 Đăng Xuất", 
                              command=self.logout,  # Gọi phương thức logout
                              bg="#e74c3c", fg="white", 
                              font=("Arial", 12, "bold"),
                              width=25, height=2)
        logout_btn.pack(pady=10)
        # Logout button
    def logout(self):
        """Đăng xuất - quay lại màn hình đăng nhập"""
        if messagebox.askyesno("Xác nhận", "Bạn có chắc chắn muốn đăng xuất?"):
            # Xóa tất cả widget
            for widget in self.root.winfo_children():
                widget.destroy()
            
            # Tạo lại cửa sổ đăng nhập
            LoginWindow(self.root)
    def create_staff_interface(self, parent):
        functions_frame = tk.Frame(parent)
        functions_frame.pack(pady=20)
        
        # Check-in button
        checkin_btn = tk.Button(functions_frame, text="✅ Check-in Xe", 
                               command=self.open_checkin_window,
                               bg="#27ae60", fg="white", 
                               font=("Arial", 12, "bold"),
                               width=25, height=2)
        checkin_btn.pack(pady=10)
        
        # Check-out button
        checkout_btn = tk.Button(functions_frame, text="🚗 Check-out Xe", 
                                command=self.open_checkout_window,
                                bg="#e74c3c", fg="white", 
                                font=("Arial", 12, "bold"),
                                width=25, height=2)
        checkout_btn.pack(pady=10)
        
        # Parking status button
        status_btn = tk.Button(functions_frame, text="🅿️ Trạng Thái Bãi Đỗ", 
                              command=self.open_parking_status,
                              bg="#3498db", fg="white", 
                              font=("Arial", 12, "bold"),
                              width=25, height=2)
        status_btn.pack(pady=10)
        
        # Notifications button
        notifications_btn = tk.Button(functions_frame, text="🔔 Thông Báo", 
                                     command=self.open_notifications,
                                     bg="#f39c12", fg="white", 
                                     font=("Arial", 12, "bold"),
                                     width=25, height=2)
        notifications_btn.pack(pady=10)
    
    def create_driver_interface(self, parent):
        functions_frame = tk.Frame(parent)
        functions_frame.pack(pady=20)
        
        # Active parking button
        active_btn = tk.Button(functions_frame, text="🚗 Xe Đang Gửi", 
                              command=self.open_active_parking,
                              bg="#3498db", fg="white", 
                              font=("Arial", 12, "bold"),
                              width=25, height=2)
        active_btn.pack(pady=10)
        
        # Parking history button
        history_btn = tk.Button(functions_frame, text="📜 Lịch Sử Đỗ Xe", 
                               command=self.open_parking_history,
                               bg="#9b59b6", fg="white", 
                               font=("Arial", 12, "bold"),
                               width=25, height=2)
        history_btn.pack(pady=10)
        
        # Notifications button
        notifications_btn = tk.Button(functions_frame, text="🔔 Thông Báo", 
                                     command=self.open_notifications,
                                     bg="#f39c12", fg="white", 
                                     font=("Arial", 12, "bold"),
                                     width=25, height=2)
        notifications_btn.pack(pady=10)
    
    # ========== Các phương thức mở cửa sổ ==========
    
    def open_user_approval(self):
        """Mở duyệt tài khoản"""
        try:
            from user_manager import UserApprovalWindow
            UserApprovalWindow(self.root)
        except Exception as e:
            messagebox.showerror("Lỗi", f"Có lỗi xảy ra: {str(e)}")
    
    def open_parking_config(self):
        """Mở cài đặt giá"""
        try:
            from parking_windows import ParkingConfigWindow
            ParkingConfigWindow(self.root, self.parking_manager)
        except Exception as e:
            messagebox.showerror("Lỗi", f"Có lỗi xảy ra: {str(e)}")
    
    def open_parking_management(self):
        """Mở quản lý bãi đỗ"""
        try:
            from parking_management import ParkingManagementWindow
            ParkingManagementWindow(self.root, self.parking_manager)
        except ImportError as e:
            messagebox.showerror("Lỗi", f"Không thể mở Quản lý bãi đỗ: {e}")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Có lỗi xảy ra: {str(e)}")
    
    def open_reports(self):
        """Mở báo cáo thống kê"""
        try:
            from reports import ReportWindow
            ReportWindow(self.root, self.parking_manager)
        except ImportError as e:
            messagebox.showerror("Lỗi", f"Không thể mở Báo cáo: {e}")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Có lỗi xảy ra: {str(e)}")
    
    def open_dashboard(self):
        """Mở dashboard tổng quan"""
        try:
            from dashboard import DashboardWindow
            DashboardWindow(self.root, self.parking_manager)
        except ImportError as e:
            messagebox.showerror("Lỗi", f"Không thể mở Dashboard: {e}")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Có lỗi xảy ra: {str(e)}")
    
    def open_notifications_management(self):
        """Mở quản lý thông báo"""
        try:
            from notification_management import NotificationManagementWindow
            NotificationManagementWindow(self.root, self.notification_system)
        except ImportError:
            messagebox.showinfo("Thông báo", "Chức năng Quản lý Thông báo đang phát triển!")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Có lỗi xảy ra: {str(e)}")
    
    def open_checkin_window(self):
        """Mở cửa sổ check-in"""
        try:
            from parking_windows import CheckInWindow
            CheckInWindow(self.root, self.parking_manager, self.notification_system)
        except Exception as e:
            messagebox.showerror("Lỗi", f"Có lỗi xảy ra: {str(e)}")
    
    def open_checkout_window(self):
        """Mở cửa sổ check-out"""
        try:
            from parking_windows import CheckOutWindow
            CheckOutWindow(self.root, self.parking_manager, self.notification_system)
        except Exception as e:
            messagebox.showerror("Lỗi", f"Có lỗi xảy ra: {str(e)}")
    
    def open_parking_status(self):
        """Mở trạng thái bãi đỗ"""
        try:
            from parking_windows import ParkingStatusWindow
            ParkingStatusWindow(self.root, self.parking_manager)
        except Exception as e:
            messagebox.showerror("Lỗi", f"Có lỗi xảy ra: {str(e)}")
    
    def open_notifications(self):
        """Mở thông báo"""
        try:
            NotificationWindow(self.root, self.user_info['username'])
        except Exception as e:
            messagebox.showerror("Lỗi", f"Có lỗi xảy ra: {str(e)}")
    
    def open_active_parking(self):
        """Mở xe đang gửi"""
        try:
            from parking_windows import ActiveParkingWindow
            ActiveParkingWindow(self.root, self.parking_manager, self.user_info['username'])
        except Exception as e:
            messagebox.showerror("Lỗi", f"Có lỗi xảy ra: {str(e)}")
    
    def open_parking_history(self):
        """Mở lịch sử đỗ xe"""
        try:
            from parking_windows import ParkingHistoryWindow
            ParkingHistoryWindow(self.root, self.parking_manager, self.user_info['username'])
        except Exception as e:
            messagebox.showerror("Lỗi", f"Có lỗi xảy ra: {str(e)}")
    
    def logout(self):
        """Đăng xuất"""
        for widget in self.root.winfo_children():
            widget.destroy()
        LoginWindow(self.root)

class LoginWindow:
    def __init__(self, root):
        self.root = root
        self.root.title("Hệ Thống Quản Lý Bãi Đỗ Xe - Đăng Nhập")
        self.root.geometry("400x300")
        self.root.resizable(False, False)
        
        self.system = ParkingManagementSystem()
        
        self.create_widgets()
    
    def create_widgets(self):
        # Frame chính
        main_frame = tk.Frame(self.root, padx=20, pady=20)
        main_frame.pack(expand=True, fill='both')
        
        # Tiêu đề
        title_label = tk.Label(main_frame, text="ĐĂNG NHẬP HỆ THỐNG", 
                              font=("Arial", 16, "bold"), fg="#2c3e50")
        title_label.pack(pady=20)
        
        # Frame cho form đăng nhập
        form_frame = tk.Frame(main_frame)
        form_frame.pack(pady=20)
        
        # Tài khoản
        tk.Label(form_frame, text="Tài khoản:", font=("Arial", 10)).grid(row=0, column=0, sticky='w', pady=10)
        self.username_entry = tk.Entry(form_frame, width=25, font=("Arial", 10))
        self.username_entry.grid(row=0, column=1, padx=10, pady=10)
        
        # Mật khẩu
        tk.Label(form_frame, text="Mật khẩu:", font=("Arial", 10)).grid(row=1, column=0, sticky='w', pady=10)
        self.password_entry = tk.Entry(form_frame, width=25, show="*", font=("Arial", 10))
        self.password_entry.grid(row=1, column=1, padx=10, pady=10)
        
        # Frame cho nút
        button_frame = tk.Frame(main_frame)
        button_frame.pack(pady=20)
        
        # Nút đăng nhập
        login_btn = tk.Button(button_frame, text="Đăng Nhập", command=self.login,
                             bg="#3498db", fg="white", font=("Arial", 10, "bold"),
                             width=15, height=2)
        login_btn.pack(side='left', padx=10)
        
        # Nút đăng ký
        register_btn = tk.Button(button_frame, text="Đăng Ký", command=self.open_register,
                                bg="#27ae60", fg="white", font=("Arial", 10, "bold"),
                                width=15, height=2)
        register_btn.pack(side='left', padx=10)
        
        # Bind Enter key để đăng nhập
        self.root.bind('<Return>', lambda event: self.login())
        
        # Auto-focus vào username field
        self.username_entry.focus()
    
    def login(self):
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        
        if not username or not password:
            messagebox.showerror("Lỗi", "Vui lòng nhập đầy đủ tài khoản và mật khẩu!")
            return
        
        # Đọc file users.csv để kiểm tra
        try:
            with open(self.system.users_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    if (row['username'] == username and 
                        row['password'] == password and 
                        row['approved'] == 'True'):
                        messagebox.showinfo("Thành công", f"Đăng nhập thành công!\nChào mừng {username}!")
                        self.open_main_system(row)
                        return
                
                messagebox.showerror("Lỗi", "Tài khoản hoặc mật khẩu không đúng, hoặc tài khoản chưa được duyệt!")
                
        except Exception as e:
            messagebox.showerror("Lỗi", f"Có lỗi xảy ra: {str(e)}")
    
    def open_register(self):
        RegisterWindow(self.root)
    
    def open_main_system(self, user_info):
        """Mở hệ thống chính với thông tin user"""
        MainSystem(self.root, user_info)

class RegisterWindow:
    def __init__(self, parent):
        self.parent = parent
        self.window = tk.Toplevel(parent)
        self.window.title("Đăng Ký Tài Khoản")
        self.window.geometry("500x600")
        self.window.resizable(False, False)
        self.window.transient(parent)
        self.window.grab_set()
        
        self.system = ParkingManagementSystem()
        self.role_var = tk.StringVar(value="driver")
        
        self.create_widgets()
    
    def create_widgets(self):
        # Frame chính
        main_frame = tk.Frame(self.window, padx=20, pady=20)
        main_frame.pack(expand=True, fill='both')
        
        # Tiêu đề
        title_label = tk.Label(main_frame, text="ĐĂNG KÝ TÀI KHOẢN", 
                              font=("Arial", 16, "bold"), fg="#2c3e50")
        title_label.pack(pady=10)
        
        # Frame cho form
        form_frame = tk.Frame(main_frame)
        form_frame.pack(pady=10, fill='both', expand=True)
        
        # Loại tài khoản
        tk.Label(form_frame, text="Loại tài khoản:", font=("Arial", 10, "bold")).grid(row=0, column=0, sticky='w', pady=5)
        role_frame = tk.Frame(form_frame)
        role_frame.grid(row=0, column=1, sticky='w', pady=5)
        
        tk.Radiobutton(role_frame, text="Tài xế (Driver)", variable=self.role_var, 
                      value="driver", command=self.toggle_license_plate).pack(side='left')
        tk.Radiobutton(role_frame, text="Nhân viên (Staff)", variable=self.role_var, 
                      value="staff", command=self.toggle_license_plate).pack(side='left')
        
        # Tài khoản
        tk.Label(form_frame, text="Tài khoản *:", font=("Arial", 10)).grid(row=1, column=0, sticky='w', pady=8)
        self.username_entry = tk.Entry(form_frame, width=30, font=("Arial", 10))
        self.username_entry.grid(row=1, column=1, padx=10, pady=8, sticky='w')
        
        # Mật khẩu
        tk.Label(form_frame, text="Mật khẩu *:", font=("Arial", 10)).grid(row=2, column=0, sticky='w', pady=8)
        self.password_entry = tk.Entry(form_frame, width=30, show="*", font=("Arial", 10))
        self.password_entry.grid(row=2, column=1, padx=10, pady=8, sticky='w')
        
        # Họ tên
        tk.Label(form_frame, text="Họ và tên *:", font=("Arial", 10)).grid(row=3, column=0, sticky='w', pady=8)
        self.fullname_entry = tk.Entry(form_frame, width=30, font=("Arial", 10))
        self.fullname_entry.grid(row=3, column=1, padx=10, pady=8, sticky='w')
        
        # Số điện thoại
        tk.Label(form_frame, text="Số điện thoại *:", font=("Arial", 10)).grid(row=4, column=0, sticky='w', pady=8)
        self.phone_entry = tk.Entry(form_frame, width=30, font=("Arial", 10))
        self.phone_entry.grid(row=4, column=1, padx=10, pady=8, sticky='w')
        
        # Email
        tk.Label(form_frame, text="Email *:", font=("Arial", 10)).grid(row=5, column=0, sticky='w', pady=8)
        self.email_entry = tk.Entry(form_frame, width=30, font=("Arial", 10))
        self.email_entry.grid(row=5, column=1, padx=10, pady=8, sticky='w')
        
        # Biển số xe (chỉ hiển thị cho driver)
        self.license_label = tk.Label(form_frame, text="Biển số xe *:", font=("Arial", 10))
        self.license_label.grid(row=6, column=0, sticky='w', pady=8)
        self.license_entry = tk.Entry(form_frame, width=30, font=("Arial", 10))
        self.license_entry.grid(row=6, column=1, padx=10, pady=8, sticky='w')
        
        # Ghi chú
        note_label = tk.Label(form_frame, text="* Tài khoản cần được Manager duyệt trước khi sử dụng", 
                             font=("Arial", 9), fg="red")
        note_label.grid(row=7, column=0, columnspan=2, pady=10)
        
        # Frame cho nút
        button_frame = tk.Frame(main_frame)
        button_frame.pack(pady=20)
        
        # Nút đăng ký
        register_btn = tk.Button(button_frame, text="Đăng Ký", command=self.register,
                                bg="#27ae60", fg="white", font=("Arial", 10, "bold"),
                                width=15, height=2)
        register_btn.pack(side='left', padx=10)
        
        # Nút hủy
        cancel_btn = tk.Button(button_frame, text="Hủy", command=self.window.destroy,
                              bg="#e74c3c", fg="white", font=("Arial", 10, "bold"),
                              width=15, height=2)
        cancel_btn.pack(side='left', padx=10)
    
    def toggle_license_plate(self):
        if self.role_var.get() == "driver":
            self.license_label.grid()
            self.license_entry.grid()
        else:
            self.license_label.grid_remove()
            self.license_entry.grid_remove()
    
    def register(self):
        # Lấy dữ liệu từ form
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()
        fullname = self.fullname_entry.get().strip()
        phone = self.phone_entry.get().strip()
        email = self.email_entry.get().strip()
        license_plate = self.license_entry.get().strip()
        role = self.role_var.get()
        
        # Kiểm tra dữ liệu
        if not all([username, password, fullname, phone, email]):
            messagebox.showerror("Lỗi", "Vui lòng điền đầy đủ các trường bắt buộc!")
            return
        
        if role == "driver" and not license_plate:
            messagebox.showerror("Lỗi", "Vui lòng nhập biển số xe cho tài khoản tài xế!")
            return
        
        # Kiểm tra username đã tồn tại chưa
        try:
            with open(self.system.users_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    if row['username'] == username:
                        messagebox.showerror("Lỗi", "Tài khoản đã tồn tại! Vui lòng chọn tài khoản khác.")
                        return
        except Exception as e:
            messagebox.showerror("Lỗi", f"Có lỗi khi kiểm tra tài khoản: {str(e)}")
            return
        
        # Lưu thông tin user
        user_data = [username, password, fullname, phone, email, 
                    license_plate if role == "driver" else "", role, "False"]
        
        try:
            with open(self.system.users_file, 'a', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(user_data)
            
            messagebox.showinfo("Thành công", 
                              "Đăng ký tài khoản thành công!\nTài khoản của bạn đang chờ được Manager duyệt.")
            self.window.destroy()
            
        except Exception as e:
            messagebox.showerror("Lỗi", f"Có lỗi khi lưu thông tin: {str(e)}")
# main.py - Thêm vào class MainSystem


def open_parking_management(self):
    """Mở cửa sổ quản lý bãi đỗ"""
    from parking_management import ParkingManagementWindow
    ParkingManagementWindow(self.root, self.parking_manager)

def open_reports(self):
    """Mở cửa sổ báo cáo thống kê"""
    from reports import ReportWindow
    ReportWindow(self.root, self.parking_manager)

def open_dashboard(self):
    """Mở dashboard tổng quan"""
    from dashboard import DashboardWindow
    DashboardWindow(self.root, self.parking_manager)
def main():
    root = tk.Tk()
    app = LoginWindow(root)
    root.mainloop()

if __name__ == "__main__":
    main()
