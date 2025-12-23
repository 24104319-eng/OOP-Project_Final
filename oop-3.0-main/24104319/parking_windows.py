import tkinter as tk
from tkinter import ttk, messagebox
import csv
from datetime import datetime

class CheckInWindow:
    def __init__(self, parent, parking_manager, notification_system):
        self.parent = parent
        self.parking_manager = parking_manager
        self.notification_system = notification_system
        
        self.window = tk.Toplevel(parent)
        self.window.title("Check-in Xe")
        self.window.geometry("400x300")
        self.window.transient(parent)
        self.window.grab_set()
        
        self.create_widgets()
    
    def create_widgets(self):
        main_frame = tk.Frame(self.window, padx=20, pady=20)
        main_frame.pack(expand=True, fill='both')
        
        tk.Label(main_frame, text="CHECK-IN XE", font=("Arial", 16, "bold")).pack(pady=10)
        
        # Biển số xe
        tk.Label(main_frame, text="Biển số xe:").pack(anchor='w', pady=5)
        self.license_entry = tk.Entry(main_frame, width=30)
        self.license_entry.pack(fill='x', pady=5)
        
        # Chọn chỗ đỗ
        tk.Label(main_frame, text="Chỗ đỗ:").pack(anchor='w', pady=5)
        available_spots = self.parking_manager.get_available_spots()
        self.spot_var = tk.StringVar()
        
        if available_spots:
            spot_combo = ttk.Combobox(main_frame, textvariable=self.spot_var, values=available_spots)
            spot_combo.pack(fill='x', pady=5)
            spot_combo.set(available_spots[0])
        else:
            tk.Label(main_frame, text="Không có chỗ đỗ trống!", fg="red").pack(pady=5)
        
        # Nút check-in
        checkin_btn = tk.Button(main_frame, text="Check-in", command=self.process_checkin,
                               bg="#27ae60", fg="white", font=("Arial", 12, "bold"))
        checkin_btn.pack(pady=20)
    
    def process_checkin(self):
        license_plate = self.license_entry.get().strip()
        parking_spot = self.spot_var.get()
    
        if not license_plate:
            messagebox.showerror("Lỗi", "Vui lòng nhập biển số xe!")
            return
    
        if not parking_spot:
            messagebox.showerror("Lỗi", "Vui lòng chọn chỗ đỗ!")
            return
    
        # Tìm username của chủ xe
        username = self.parking_manager.get_username_by_license_plate(license_plate)
    
        # Giả sử username là "staff" cho staff thực hiện check-in
        ticket_id = self.parking_manager.check_in_vehicle(license_plate, "staff", parking_spot)
    
        if ticket_id:
            # Tạo thông báo cho driver cụ thể
            if username:
                message = f"Xe {license_plate} vừa check-in, tại {parking_spot}. Mã vé: {ticket_id}"
                self.notification_system.add_notification(username, message)
            else:
                # Nếu không tìm thấy username, gửi cho tất cả driver
                message = f"Xe {license_plate} vừa check-in, tại {parking_spot}. Mã vé: {ticket_id}"
                self.notification_system.add_notification("driver", message)
        
            messagebox.showinfo("Thành công", 
                          f"Check-in thành công!\nMã vé: {ticket_id}\nChỗ đỗ: {parking_spot}")
            self.window.destroy()
        else:
            messagebox.showerror("Lỗi", "Check-in thất bại!")

class CheckOutWindow:
    def __init__(self, parent, parking_manager, notification_system, username=None):  # SỬA: Thêm tham số username
        self.parent = parent
        self.parking_manager = parking_manager
        self.notification_system = notification_system
        self.username = username  # SỬA: Lưu username nếu có
        
        self.window = tk.Toplevel(parent)
        self.window.title("Check-out Xe")
        self.window.geometry("500x400")
        self.window.transient(parent)
        self.window.grab_set()
        
        self.create_widgets()
        self.load_active_parking()
    
    def create_widgets(self):
        main_frame = tk.Frame(self.window, padx=20, pady=20)
        main_frame.pack(expand=True, fill='both')
        
        tk.Label(main_frame, text="CHECK-OUT XE", font=("Arial", 16, "bold")).pack(pady=10)
        
        # Danh sách xe đang gửi
        tk.Label(main_frame, text="Chọn xe để check-out:").pack(anchor='w', pady=5)
        
        self.tree_frame = tk.Frame(main_frame)
        self.tree_frame.pack(fill='both', expand=True, pady=10)
        
        self.create_treeview()
        
        # Nút check-out
        checkout_btn = tk.Button(main_frame, text="Check-out", command=self.process_checkout,
                                bg="#e74c3c", fg="white", font=("Arial", 12, "bold"))
        checkout_btn.pack(pady=10)
    
    def create_treeview(self):
        columns = ('ticket_id', 'license_plate', 'checkin_time', 'parking_spot')
        self.tree = ttk.Treeview(self.tree_frame, columns=columns, show='headings', height=8)
        
        self.tree.heading('ticket_id', text='Mã vé')
        self.tree.heading('license_plate', text='Biển số')
        self.tree.heading('checkin_time', text='Thời gian vào')
        self.tree.heading('parking_spot', text='Chỗ đỗ')
        
        self.tree.column('ticket_id', width=120)
        self.tree.column('license_plate', width=100)
        self.tree.column('checkin_time', width=150)
        self.tree.column('parking_spot', width=80)
        
        scrollbar = ttk.Scrollbar(self.tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def load_active_parking(self):
        # Xóa dữ liệu cũ
        for item in self.tree.get_children():
            self.tree.delete(item)
    
        # Lấy tất cả xe đang gửi (không cần username)
        active_parking = []
        try:
            with open(self.parking_manager.parking_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    if row['status'] == 'checked_in':
                        active_parking.append(row)
        except Exception as e:
            print(f"Lỗi đọc active parking: {e}")
    
        if not active_parking:
            # Hiển thị thông báo nếu không có xe
            self.tree.insert('', 'end', values=(
                "Không có xe nào đang gửi", "", "", ""
            ))
            return
    
        for parking in active_parking:
            self.tree.insert('', 'end', values=(
                parking['ticket_id'],
                parking['license_plate'],
                parking['checkin_time'],
                parking['parking_spot']
            ))
          
    def process_checkout(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn xe để check-out!")
            return
    
        item = selected[0]
        ticket_id = self.tree.item(item)['values'][0]
        license_plate = self.tree.item(item)['values'][1]
    
        # Kiểm tra nếu dòng là thông báo không có xe
        if ticket_id == "Không có xe nào đang gửi":
            return
    
        result = self.parking_manager.check_out_vehicle(ticket_id)
    
        if result:
            total_cost = result['total_cost']
        
            # Tìm username của chủ xe
            username = self.parking_manager.get_username_by_license_plate(license_plate)
        
            # Tạo thông báo
            if username:
                message = f"Xe {license_plate} vừa check-out. Tổng cước: {self.parking_manager.format_currency(total_cost)}"
                self.notification_system.add_notification(username, message)
            else:
                message = f"Xe {license_plate} vừa check-out. Tổng cước: {self.parking_manager.format_currency(total_cost)}"
                self.notification_system.add_notification("driver", message)
        
            messagebox.showinfo("Thành công", 
                          f"Check-out thành công!\nTổng cước phí: {self.parking_manager.format_currency(total_cost)}")
            self.load_active_parking()  # Làm mới danh sách
        else:
            messagebox.showerror("Lỗi", "Check-out thất bại!")
class ParkingConfigWindow:
    def __init__(self, parent, parking_manager):
        self.parent = parent
        self.parking_manager = parking_manager
        
        self.window = tk.Toplevel(parent)
        self.window.title("Cài Đặt Giá Gửi Xe - Manager")
        self.window.geometry("500x400")
        self.window.transient(parent)
        self.window.grab_set()
        
        self.create_widgets()
        self.load_current_config()
    
    def create_widgets(self):
        main_frame = tk.Frame(self.window, padx=20, pady=20)
        main_frame.pack(expand=True, fill='both')
        
        # Tiêu đề
        title_label = tk.Label(main_frame, text="CÀI ĐẶT GIÁ GỬI XE", 
                              font=("Arial", 16, "bold"), fg="#2c3e50")
        title_label.pack(pady=10)
        
        # Frame cho form
        form_frame = tk.Frame(main_frame)
        form_frame.pack(fill='both', expand=True, pady=10)
        
        # Giá theo giờ
        tk.Label(form_frame, text="Giá theo giờ (VND):", 
                font=("Arial", 10, "bold")).grid(row=0, column=0, sticky='w', pady=8)
        self.hourly_price = tk.Entry(form_frame, width=20, font=("Arial", 10))
        self.hourly_price.grid(row=0, column=1, padx=10, pady=8, sticky='w')
        
        # Giá theo ngày
        tk.Label(form_frame, text="Giá theo ngày (VND):", 
                font=("Arial", 10, "bold")).grid(row=1, column=0, sticky='w', pady=8)
        self.daily_price = tk.Entry(form_frame, width=20, font=("Arial", 10))
        self.daily_price.grid(row=1, column=1, padx=10, pady=8, sticky='w')
        
        # Phút miễn phí
        tk.Label(form_frame, text="Phút miễn phí:", 
                font=("Arial", 10, "bold")).grid(row=2, column=0, sticky='w', pady=8)
        self.free_minutes = tk.Entry(form_frame, width=20, font=("Arial", 10))
        self.free_minutes.grid(row=2, column=1, padx=10, pady=8, sticky='w')
        
        # Danh sách chỗ đỗ
        tk.Label(form_frame, text="Danh sách chỗ đỗ (cách nhau bằng dấu phẩy):", 
                font=("Arial", 10, "bold")).grid(row=3, column=0, sticky='w', pady=8)
        self.parking_spots = tk.Entry(form_frame, width=20, font=("Arial", 10))
        self.parking_spots.grid(row=3, column=1, padx=10, pady=8, sticky='w')
        
        # Hiển thị giá hiện tại
        current_frame = tk.Frame(main_frame)
        current_frame.pack(fill='x', pady=10)
        
        tk.Label(current_frame, text="Giá hiện tại:", 
                font=("Arial", 10, "bold")).pack(anchor='w')
        
        self.current_price_label = tk.Label(current_frame, text="", 
                                          font=("Arial", 9), fg="green")
        self.current_price_label.pack(anchor='w', pady=5)
        
        # Frame cho nút
        button_frame = tk.Frame(main_frame)
        button_frame.pack(pady=10)
        
        # Nút lưu
        save_btn = tk.Button(button_frame, text="Lưu Cài Đặt", 
                            command=self.save_config,
                            bg="#27ae60", fg="white", 
                            font=("Arial", 12, "bold"),
                            width=15, height=1)
        save_btn.pack(side='left', padx=5)
        
        # Nút hủy
        cancel_btn = tk.Button(button_frame, text="Hủy", 
                              command=self.window.destroy,
                              bg="#e74c3c", fg="white", 
                              font=("Arial", 12, "bold"),
                              width=15, height=1)
        cancel_btn.pack(side='left', padx=5)
        
        # Nút đặt lại mặc định
        default_btn = tk.Button(button_frame, text="Đặt Lại Mặc Định", 
                               command=self.reset_to_default,
                               bg="#3498db", fg="white", 
                               font=("Arial", 12, "bold"),
                               width=15, height=1)
        default_btn.pack(side='left', padx=5)
    
    def load_current_config(self):
        config = self.parking_manager.get_parking_config()
        
        # Điền giá hiện tại vào các ô nhập liệu
        self.hourly_price.delete(0, tk.END)
        self.hourly_price.insert(0, config.get('price_per_hour', '5000'))
        
        self.daily_price.delete(0, tk.END)
        self.daily_price.insert(0, config.get('price_per_day', '50000'))
        
        self.free_minutes.delete(0, tk.END)
        self.free_minutes.insert(0, config.get('free_minutes', '15'))
        
        self.parking_spots.delete(0, tk.END)
        self.parking_spots.insert(0, config.get('parking_spots', 'A1,A2,A3,B1,B2,B3,C1,C2,C3'))
        
        # Hiển thị giá hiện tại
        self.update_current_price_display(config)
    
    def update_current_price_display(self, config):
        current_text = f"Giờ: {config.get('price_per_hour', '5000')} VND/h | "
        current_text += f"Ngày: {config.get('price_per_day', '50000')} VND/ngày | "
        current_text += f"Miễn phí: {config.get('free_minutes', '15')} phút"
        
        self.current_price_label.config(text=current_text)
    
    def save_config(self):
        try:
            # Kiểm tra và lấy giá trị từ các ô nhập liệu
            hourly = self.hourly_price.get().strip()
            daily = self.daily_price.get().strip()
            free_mins = self.free_minutes.get().strip()
            spots = self.parking_spots.get().strip()
            
            # Kiểm tra dữ liệu nhập vào
            if not hourly or not daily or not free_mins or not spots:
                messagebox.showerror("Lỗi", "Vui lòng điền đầy đủ thông tin!")
                return
            
            # Kiểm tra định dạng số
            try:
                hourly_int = int(hourly)
                daily_int = int(daily)
                free_mins_int = int(free_mins)
                
                if hourly_int <= 0 or daily_int <= 0 or free_mins_int < 0:
                    messagebox.showerror("Lỗi", "Giá trị phải là số dương!")
                    return
                    
            except ValueError:
                messagebox.showerror("Lỗi", "Vui lòng nhập số hợp lệ!")
                return
            
            # Kiểm tra danh sách chỗ đỗ
            if not spots:
                messagebox.showerror("Lỗi", "Vui lòng nhập danh sách chỗ đỗ!")
                return
            
            # Lưu cấu hình
            success_count = 0
            if self.parking_manager.update_parking_config('price_per_hour', hourly):
                success_count += 1
            if self.parking_manager.update_parking_config('price_per_day', daily):
                success_count += 1
            if self.parking_manager.update_parking_config('free_minutes', free_mins):
                success_count += 1
            if self.parking_manager.update_parking_config('parking_spots', spots):
                success_count += 1
            
            if success_count == 4:
                # Cập nhật hiển thị giá hiện tại
                updated_config = self.parking_manager.get_parking_config()
                self.update_current_price_display(updated_config)
                
                messagebox.showinfo("Thành công", 
                                  f"Đã lưu cài đặt giá!\n\n"
                                  f"• Giá theo giờ: {hourly} VND\n"
                                  f"• Giá theo ngày: {daily} VND\n"
                                  f"• Phút miễn phí: {free_mins} phút\n"
                                  f"• Số chỗ đỗ: {len(spots.split(','))} chỗ")
            else:
                messagebox.showerror("Lỗi", "Có lỗi xảy ra khi lưu cài đặt!")
            
        except Exception as e:
            messagebox.showerror("Lỗi", f"Có lỗi xảy ra: {str(e)}")
    
    def reset_to_default(self):
        """Đặt lại giá mặc định"""
        if messagebox.askyesno("Xác nhận", "Bạn có chắc chắn muốn đặt lại giá mặc định?"):
            # Giá mặc định
            default_hourly = "5000"
            default_daily = "50000"
            default_free_mins = "15"
            default_spots = "A1,A2,A3,B1,B2,B3,C1,C2,C3"
            
            # Cập nhật ô nhập liệu
            self.hourly_price.delete(0, tk.END)
            self.hourly_price.insert(0, default_hourly)
            
            self.daily_price.delete(0, tk.END)
            self.daily_price.insert(0, default_daily)
            
            self.free_minutes.delete(0, tk.END)
            self.free_minutes.insert(0, default_free_mins)
            
            self.parking_spots.delete(0, tk.END)
            self.parking_spots.insert(0, default_spots)
            
            messagebox.showinfo("Thành công", "Đã đặt lại giá mặc định!\nVui lòng nhấn 'Lưu Cài Đặt' để áp dụng.")
class ParkingStatusWindow:
    def __init__(self, parent, parking_manager):
        self.parent = parent
        self.parking_manager = parking_manager
        
        self.window = tk.Toplevel(parent)
        self.window.title("Trạng Thái Bãi Đỗ Xe")
        self.window.geometry("700x500")
        self.window.transient(parent)
        self.window.grab_set()
        
        self.create_widgets()
        self.load_parking_status()
    
    def create_widgets(self):
        main_frame = tk.Frame(self.window, padx=20, pady=20)
        main_frame.pack(expand=True, fill='both')
        
        tk.Label(main_frame, text="TRẠNG THÁI BÃI ĐỖ XE", 
                font=("Arial", 16, "bold")).pack(pady=10)
        
        # Frame cho thống kê
        stats_frame = tk.Frame(main_frame)
        stats_frame.pack(fill='x', pady=10)
        
        self.total_label = tk.Label(stats_frame, text="Tổng số chỗ: --", 
                                   font=("Arial", 10, "bold"), fg="#2c3e50")
        self.total_label.pack(side='left', padx=10)
        
        self.occupied_label = tk.Label(stats_frame, text="Đã sử dụng: --", 
                                      font=("Arial", 10, "bold"), fg="#e74c3c")
        self.occupied_label.pack(side='left', padx=10)
        
        self.available_label = tk.Label(stats_frame, text="Còn trống: --", 
                                       font=("Arial", 10, "bold"), fg="#27ae60")
        self.available_label.pack(side='left', padx=10)
        
        # Treeview cho danh sách xe đang gửi
        self.tree_frame = tk.Frame(main_frame)
        self.tree_frame.pack(fill='both', expand=True, pady=10)
        
        self.create_treeview()
        
        # Nút làm mới
        refresh_btn = tk.Button(main_frame, text="Làm Mới", 
                               command=self.load_parking_status,
                               bg="#3498db", fg="white", font=("Arial", 10, "bold"))
        refresh_btn.pack(pady=10)
    
    def create_treeview(self):
        columns = ('license_plate', 'checkin_time', 'parking_spot', 'duration', 'current_cost')
        self.tree = ttk.Treeview(self.tree_frame, columns=columns, show='headings', height=15)
        
        self.tree.heading('license_plate', text='Biển số xe')
        self.tree.heading('checkin_time', text='Thời gian vào')
        self.tree.heading('parking_spot', text='Chỗ đỗ')
        self.tree.heading('duration', text='Thời gian gửi')
        self.tree.heading('current_cost', text='Cước hiện tại (VND)')
        
        self.tree.column('license_plate', width=120)
        self.tree.column('checkin_time', width=150)
        self.tree.column('parking_spot', width=80)
        self.tree.column('duration', width=100)
        self.tree.column('current_cost', width=120)
        
        scrollbar = ttk.Scrollbar(self.tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    # parking_windows.py - ParkingStatusWindow class
    def load_parking_status(self):
        # Xóa dữ liệu cũ
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Lấy thông tin bãi đỗ
        config = self.parking_manager.get_parking_config()
        all_spots = config.get('parking_spots', '').split(',')
        total_spots = len(all_spots)
        
        # Lấy xe đang gửi
        occupied_spots = set()
        active_parking = []
        
        try:
            with open(self.parking_manager.parking_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    if row['status'] == 'checked_in':
                        occupied_spots.add(row['parking_spot'])
                        
                        # Tính thời gian gửi và chi phí hiện tại
                        checkin_time = datetime.strptime(row['checkin_time'], '%Y-%m-%d %H:%M:%S')
                        current_time = datetime.now()
                        duration = current_time - checkin_time
                        
                        hours = int(duration.total_seconds() // 3600)
                        minutes = int((duration.total_seconds() % 3600) // 60)
                        duration_str = f"{hours}h {minutes}p"
                        
                        current_cost = self.parking_manager.get_current_parking_cost(row['ticket_id'])
                        
                        active_parking.append({
                            'license_plate': row['license_plate'],
                            'checkin_time': row['checkin_time'],
                            'parking_spot': row['parking_spot'],
                            'duration': duration_str,
                            'current_cost': current_cost
                        })
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể tải trạng thái bãi đỗ: {e}")
            return
        
        # Cập nhật thống kê
        occupied_count = len(occupied_spots)
        available_count = total_spots - occupied_count
        
        self.total_label.config(text=f"Tổng số chỗ: {total_spots}")
        self.occupied_label.config(text=f"Đã sử dụng: {occupied_count}")
        self.available_label.config(text=f"Còn trống: {available_count}")
        
        # Thêm dữ liệu vào treeview
        for parking in active_parking:
            self.tree.insert('', 'end', values=(
                parking['license_plate'],
                parking['checkin_time'],
                parking['parking_spot'],
                parking['duration'],
                parking['current_cost']
            ))
class ParkingHistoryWindow:
    def __init__(self, parent, parking_manager, username):
        self.parent = parent
        self.parking_manager = parking_manager
        self.username = username
        
        self.window = tk.Toplevel(parent)
        self.window.title("Lịch Sử Đỗ Xe")
        self.window.geometry("800x500")
        self.window.transient(parent)
        self.window.grab_set()
        
        self.create_widgets()
        self.load_parking_history()
    
    def create_widgets(self):
        main_frame = tk.Frame(self.window, padx=20, pady=20)
        main_frame.pack(expand=True, fill='both')
        
        tk.Label(main_frame, text="LỊCH SỬ ĐỖ XE", 
                font=("Arial", 16, "bold")).pack(pady=10)
        
        # Treeview cho lịch sử
        self.tree_frame = tk.Frame(main_frame)
        self.tree_frame.pack(fill='both', expand=True, pady=10)
        
        self.create_treeview()
        
        # Nút làm mới
        refresh_btn = tk.Button(main_frame, text="Làm Mới", 
                               command=self.load_parking_history,
                               bg="#3498db", fg="white", font=("Arial", 10, "bold"))
        refresh_btn.pack(pady=10)
    
    def create_treeview(self):
        columns = ('license_plate', 'checkin_time', 'checkout_time', 'parking_spot', 'total_cost')
        self.tree = ttk.Treeview(self.tree_frame, columns=columns, show='headings', height=15)
        
        self.tree.heading('license_plate', text='Biển số xe')
        self.tree.heading('checkin_time', text='Thời gian vào')
        self.tree.heading('checkout_time', text='Thời gian ra')
        self.tree.heading('parking_spot', text='Chỗ đỗ')
        self.tree.heading('total_cost', text='Tổng cước (VND)')
        
        self.tree.column('license_plate', width=120)
        self.tree.column('checkin_time', width=150)
        self.tree.column('checkout_time', width=150)
        self.tree.column('parking_spot', width=80)
        self.tree.column('total_cost', width=120)
        
        scrollbar = ttk.Scrollbar(self.tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    # parking_windows.py - ParkingHistoryWindow class
    def load_parking_history(self):
        # Xóa dữ liệu cũ
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Lấy lịch sử đỗ xe - SỬA: bao gồm cả xe được check-in hộ
        history = self.parking_manager.get_user_parking_history(self.username)
        
        if not history:
            # Hiển thị thông báo nếu không có lịch sử
            self.tree.insert('', 'end', values=(
                "Không có lịch sử đỗ xe", "", "", "", ""
            ))
            return
        
        for record in history:
            status = "Đang gửi" if record['status'] == 'checked_in' else "Đã check-out"
            checkout_time = record['checkout_time'] if record['checkout_time'] else status
            
            # Format total_cost
            total_cost = "0 VND"
            if record['total_cost'] and record['total_cost'] != '0':
                try:
                    total_cost = f"{int(record['total_cost']):,} VND"
                except:
                    total_cost = record['total_cost'] + " VND"
            
            self.tree.insert('', 'end', values=(
                record['license_plate'],
                record['checkin_time'],
                checkout_time,
                record['parking_spot'],
                total_cost
            ))
class ActiveParkingWindow:
    def __init__(self, parent, parking_manager, username):
        self.parent = parent
        self.parking_manager = parking_manager
        self.username = username
        
        self.window = tk.Toplevel(parent)
        self.window.title("Xe Đang Gửi")
        self.window.geometry("700x400")
        self.window.transient(parent)
        self.window.grab_set()
        
        self.create_widgets()
        self.load_active_parking()
    
    def create_widgets(self):
        main_frame = tk.Frame(self.window, padx=20, pady=20)
        main_frame.pack(expand=True, fill='both')
        
        tk.Label(main_frame, text="XE ĐANG GỬI", 
                font=("Arial", 16, "bold")).pack(pady=10)
        
        # Treeview cho xe đang gửi
        self.tree_frame = tk.Frame(main_frame)
        self.tree_frame.pack(fill='both', expand=True, pady=10)
        
        self.create_treeview()
        
        # Nút làm mới
        refresh_btn = tk.Button(main_frame, text="Làm Mới", 
                               command=self.load_active_parking,
                               bg="#3498db", fg="white", font=("Arial", 10, "bold"))
        refresh_btn.pack(pady=10)
    
    def create_treeview(self):
        columns = ('ticket_id', 'license_plate', 'checkin_time', 'parking_spot', 'current_cost')
        self.tree = ttk.Treeview(self.tree_frame, columns=columns, show='headings', height=10)
        
        self.tree.heading('ticket_id', text='Mã vé')
        self.tree.heading('license_plate', text='Biển số xe')
        self.tree.heading('checkin_time', text='Thời gian vào')
        self.tree.heading('parking_spot', text='Chỗ đỗ')
        self.tree.heading('current_cost', text='Cước hiện tại (VND)')
        
        self.tree.column('ticket_id', width=120)
        self.tree.column('license_plate', width=120)
        self.tree.column('checkin_time', width=150)
        self.tree.column('parking_spot', width=80)
        self.tree.column('current_cost', width=120)
        
        scrollbar = ttk.Scrollbar(self.tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def load_active_parking(self):
        # Xóa dữ liệu cũ
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Lấy xe đang gửi
        active_parking = self.parking_manager.get_active_parking(self.username)
        
        for parking in active_parking:
            current_cost = self.parking_manager.get_current_parking_cost(parking['ticket_id'])
            self.tree.insert('', 'end', values=(
                parking['ticket_id'],
                parking['license_plate'],
                parking['checkin_time'],
                parking['parking_spot'],
                current_cost
            ))