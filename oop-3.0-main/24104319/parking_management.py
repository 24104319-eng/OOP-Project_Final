import tkinter as tk
from tkinter import ttk, messagebox
import csv
from datetime import datetime, timedelta
import os
class ParkingManagement:
    def __init__(self, parking_manager):
        self.parking_manager = parking_manager
    
    def get_all_parking_records(self, filter_status=None):
        """Lấy tất cả bản ghi parking"""
        try:
            records = []
            with open(self.parking_manager.parking_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    if filter_status is None or row['status'] == filter_status:
                        records.append(row)
            return records
        except Exception as e:
            print(f"Lỗi đọc records: {e}")
            return []
    
    def search_parking_records(self, keyword, search_by='license_plate'):
        """Tìm kiếm bản ghi parking"""
        try:
            results = []
            keyword = keyword.lower()
            
            with open(self.parking_manager.parking_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    if keyword in row[search_by].lower():
                        results.append(row)
            
            return results
        except Exception as e:
            print(f"Lỗi tìm kiếm: {e}")
            return []
    
    def get_parking_statistics(self):
        """Thống kê tổng quan parking"""
        try:
            stats = {
                'total_records': 0,
                'active_parking': 0,
                'completed_parking': 0,
                'total_revenue': 0,
                'avg_parking_time': 0
            }
            
            total_duration = 0
            completed_count = 0
            
            with open(self.parking_manager.parking_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    stats['total_records'] += 1
                    
                    if row['status'] == 'checked_in':
                        stats['active_parking'] += 1
                    elif row['status'] == 'checked_out':
                        stats['completed_parking'] += 1
                        stats['total_revenue'] += float(row['total_cost'])
                        
                        # Tính thời gian gửi trung bình
                        if row['checkin_time'] and row['checkout_time']:
                            checkin = datetime.strptime(row['checkin_time'], '%Y-%m-%d %H:%M:%S')
                            checkout = datetime.strptime(row['checkout_time'], '%Y-%m-%d %H:%M:%S')
                            duration = (checkout - checkin).total_seconds() / 3600  # Giờ
                            total_duration += duration
                            completed_count += 1
            
            if completed_count > 0:
                stats['avg_parking_time'] = round(total_duration / completed_count, 2)
            
            return stats
        except Exception as e:
            print(f"Lỗi thống kê: {e}")
            return None
    
    def get_spot_usage_history(self, spot_name, days=30):
        """Lịch sử sử dụng của một chỗ đỗ"""
        try:
            usage = []
            cutoff_date = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')
            
            with open(self.parking_manager.parking_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    if row['parking_spot'] == spot_name and row['checkin_time']:
                        checkin_date = row['checkin_time'].split()[0]
                        if checkin_date >= cutoff_date:
                            usage.append({
                                'license_plate': row['license_plate'],
                                'checkin_time': row['checkin_time'],
                                'checkout_time': row['checkout_time'],
                                'duration': self.calculate_duration(row['checkin_time'], row['checkout_time']),
                                'revenue': float(row['total_cost']) if row['total_cost'] else 0
                            })
            
            return usage
        except Exception as e:
            print(f"Lỗi lấy lịch sử chỗ đỗ: {e}")
            return []
    
    def calculate_duration(self, checkin_time, checkout_time):
        """Tính thời lượng gửi xe"""
        if not checkin_time or not checkout_time:
            return "N/A"
        
        try:
            checkin = datetime.strptime(checkin_time, '%Y-%m-%d %H:%M:%S')
            checkout = datetime.strptime(checkout_time, '%Y-%m-%d %H:%M:%S')
            duration = checkout - checkin
            
            hours = int(duration.total_seconds() // 3600)
            minutes = int((duration.total_seconds() % 3600) // 60)
            
            if hours > 0:
                return f"{hours}h {minutes}m"
            else:
                return f"{minutes}m"
        except:
            return "N/A"


class ParkingManagementWindow:
    def __init__(self, parent, parking_manager):
        self.parent = parent
        self.parking_manager = parking_manager
        self.management = ParkingManagement(parking_manager)
        
        self.window = tk.Toplevel(parent)
        self.window.title("Quản Lý Bãi Đỗ Xe - Manager")
        self.window.geometry("1200x700")
        self.window.transient(parent)
        
        self.create_widgets()
        self.load_overview()
    
    def create_widgets(self):
        # Main frame với notebook
        main_frame = tk.Frame(self.window, padx=10, pady=10)
        main_frame.pack(expand=True, fill='both')
        
        # Tiêu đề
        title_label = tk.Label(main_frame, text="QUẢN LÝ BÃI ĐỖ XE", 
                              font=("Arial", 16, "bold"), fg="#2c3e50")
        title_label.pack(pady=10)
        
        # Tạo notebook
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(expand=True, fill='both', pady=10)
        
        # Tạo các tab
        self.overview_frame = tk.Frame(self.notebook)
        self.records_frame = tk.Frame(self.notebook)
        self.search_frame = tk.Frame(self.notebook)
        self.spots_frame = tk.Frame(self.notebook)
        
        self.notebook.add(self.overview_frame, text="Tổng Quan")
        self.notebook.add(self.records_frame, text="Tất Cả Bản Ghi")
        self.notebook.add(self.search_frame, text="Tìm Kiếm")
        self.notebook.add(self.spots_frame, text="Quản Lý Chỗ Đỗ")
        
        # Tạo nội dung các tab
        self.create_overview_tab()
        self.create_records_tab()
        self.create_search_tab()
        self.create_spots_tab()
    
    def create_overview_tab(self):
        content_frame = tk.Frame(self.overview_frame, padx=20, pady=20)
        content_frame.pack(expand=True, fill='both')
        
        # Frame cho thống kê
        stats_frame = tk.Frame(content_frame)
        stats_frame.pack(fill='x', pady=10)
        
        # Tạo các card thống kê
        self.total_records_label = self.create_stat_card(stats_frame, "Tổng số lượt gửi", "0", 0)
        self.active_parking_label = self.create_stat_card(stats_frame, "Xe đang gửi", "0", 1)
        self.completed_label = self.create_stat_card(stats_frame, "Đã hoàn thành", "0", 2)
        self.revenue_label = self.create_stat_card(stats_frame, "Tổng doanh thu", "0 VND", 3)
        
        # Biểu đồ/table chi tiết
        detail_frame = tk.Frame(content_frame)
        detail_frame.pack(fill='both', expand=True, pady=10)
        
        # Treeview cho xe đang gửi
        tk.Label(detail_frame, text="Xe Đang Gửi Hiện Tại", 
                font=("Arial", 12, "bold")).pack(anchor='w', pady=5)
        
        columns = ('license_plate', 'checkin_time', 'parking_spot', 'duration', 'current_cost')
        self.active_tree = ttk.Treeview(detail_frame, columns=columns, show='headings', height=8)
        
        self.active_tree.heading('license_plate', text='Biển số')
        self.active_tree.heading('checkin_time', text='Thời gian vào')
        self.active_tree.heading('parking_spot', text='Chỗ đỗ')
        self.active_tree.heading('duration', text='Thời gian gửi')
        self.active_tree.heading('current_cost', text='Cước hiện tại')
        
        self.active_tree.column('license_plate', width=120)
        self.active_tree.column('checkin_time', width=150)
        self.active_tree.column('parking_spot', width=80)
        self.active_tree.column('duration', width=100)
        self.active_tree.column('current_cost', width=120)
        
        scrollbar = ttk.Scrollbar(detail_frame, orient="vertical", command=self.active_tree.yview)
        self.active_tree.configure(yscrollcommand=scrollbar.set)
        
        self.active_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Nút làm mới
        refresh_btn = tk.Button(content_frame, text="Làm Mới", 
                               command=self.load_overview,
                               bg="#3498db", fg="white")
        refresh_btn.pack(pady=10)
    
    def create_stat_card(self, parent, title, value, col):
        """Tạo card thống kê"""
        card_frame = tk.Frame(parent, relief='raised', bd=2, bg='white')
        card_frame.grid(row=0, column=col, padx=10, pady=5, sticky='nsew')
        
        # Tiêu đề
        title_label = tk.Label(card_frame, text=title, font=("Arial", 10), bg='white')
        title_label.pack(pady=(10, 5))
        
        # Giá trị
        value_label = tk.Label(card_frame, text=value, font=("Arial", 14, "bold"), 
                              fg="#2c3e50", bg='white')
        value_label.pack(pady=(5, 10))
        
        return value_label
    
    def create_records_tab(self):
        content_frame = tk.Frame(self.records_frame, padx=20, pady=20)
        content_frame.pack(expand=True, fill='both')
        
        # Filter options
        filter_frame = tk.Frame(content_frame)
        filter_frame.pack(fill='x', pady=10)
        
        tk.Label(filter_frame, text="Lọc theo:").pack(side='left', padx=5)
        
        self.filter_var = tk.StringVar(value="all")
        tk.Radiobutton(filter_frame, text="Tất cả", variable=self.filter_var, 
                      value="all", command=self.load_records).pack(side='left', padx=5)
        tk.Radiobutton(filter_frame, text="Đang gửi", variable=self.filter_var, 
                      value="checked_in", command=self.load_records).pack(side='left', padx=5)
        tk.Radiobutton(filter_frame, text="Đã check-out", variable=self.filter_var, 
                      value="checked_out", command=self.load_records).pack(side='left', padx=5)
        
        # Treeview cho tất cả bản ghi
        columns = ('ticket_id', 'license_plate', 'checkin_time', 'checkout_time', 
                  'parking_spot', 'total_cost', 'status', 'username')
        self.records_tree = ttk.Treeview(content_frame, columns=columns, show='headings', height=15)
        
        self.records_tree.heading('ticket_id', text='Mã vé')
        self.records_tree.heading('license_plate', text='Biển số')
        self.records_tree.heading('checkin_time', text='Thời gian vào')
        self.records_tree.heading('checkout_time', text='Thời gian ra')
        self.records_tree.heading('parking_spot', text='Chỗ đỗ')
        self.records_tree.heading('total_cost', text='Tổng cước')
        self.records_tree.heading('status', text='Trạng thái')
        self.records_tree.heading('username', text='Username')
        
        for col in columns:
            self.records_tree.column(col, width=100)
        
        scrollbar = ttk.Scrollbar(content_frame, orient="vertical", command=self.records_tree.yview)
        self.records_tree.configure(yscrollcommand=scrollbar.set)
        
        self.records_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Nút xuất dữ liệu
        export_btn = tk.Button(content_frame, text="Xuất CSV", 
                              command=self.export_records,
                              bg="#27ae60", fg="white")
        export_btn.pack(pady=10)
    
    def create_search_tab(self):
        content_frame = tk.Frame(self.search_frame, padx=20, pady=20)
        content_frame.pack(expand=True, fill='both')
        
        # Search panel
        search_panel = tk.Frame(content_frame)
        search_panel.pack(fill='x', pady=10)
        
        tk.Label(search_panel, text="Tìm kiếm:").pack(side='left', padx=5)
        self.search_entry = tk.Entry(search_panel, width=30)
        self.search_entry.pack(side='left', padx=5)
        
        tk.Label(search_panel, text="Theo:").pack(side='left', padx=5)
        self.search_by_var = tk.StringVar(value="license_plate")
        search_combo = ttk.Combobox(search_panel, textvariable=self.search_by_var, 
                                   values=['license_plate', 'ticket_id', 'username', 'parking_spot'],
                                   width=15)
        search_combo.pack(side='left', padx=5)
        
        search_btn = tk.Button(search_panel, text="Tìm", 
                              command=self.perform_search,
                              bg="#3498db", fg="white")
        search_btn.pack(side='left', padx=10)
        
        clear_btn = tk.Button(search_panel, text="Xóa", 
                             command=self.clear_search,
                             bg="#e74c3c", fg="white")
        clear_btn.pack(side='left', padx=5)
        
        # Treeview cho kết quả tìm kiếm
        columns = ('ticket_id', 'license_plate', 'checkin_time', 'checkout_time', 
                  'parking_spot', 'total_cost', 'status')
        self.search_tree = ttk.Treeview(content_frame, columns=columns, show='headings', height=15)
        
        self.search_tree.heading('ticket_id', text='Mã vé')
        self.search_tree.heading('license_plate', text='Biển số')
        self.search_tree.heading('checkin_time', text='Thời gian vào')
        self.search_tree.heading('checkout_time', text='Thời gian ra')
        self.search_tree.heading('parking_spot', text='Chỗ đỗ')
        self.search_tree.heading('total_cost', text='Tổng cước')
        self.search_tree.heading('status', text='Trạng thái')
        
        for col in columns:
            self.search_tree.column(col, width=100)
        
        scrollbar = ttk.Scrollbar(content_frame, orient="vertical", command=self.search_tree.yview)
        self.search_tree.configure(yscrollcommand=scrollbar.set)
        
        self.search_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def create_spots_tab(self):
        content_frame = tk.Frame(self.spots_frame, padx=20, pady=20)
        content_frame.pack(expand=True, fill='both')
        
        # Danh sách chỗ đỗ
        spots_frame = tk.Frame(content_frame)
        spots_frame.pack(fill='both', expand=True, pady=10)
        
        tk.Label(spots_frame, text="Danh Sách Chỗ Đỗ và Trạng Thái", 
                font=("Arial", 12, "bold")).pack(anchor='w', pady=5)
        
        # Lấy danh sách chỗ đỗ
        config = self.parking_manager.get_parking_config()
        all_spots = config.get('parking_spots', '').split(',')
        
        # Lấy chỗ đang sử dụng
        occupied_spots = set()
        try:
            with open(self.parking_manager.parking_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    if row['status'] == 'checked_in':
                        occupied_spots.add(row['parking_spot'])
        except:
            pass
        
        # Hiển thị grid chỗ đỗ
        self.spots_canvas = tk.Canvas(spots_frame, bg='white')
        scrollbar = ttk.Scrollbar(spots_frame, orient="vertical", command=self.spots_canvas.yview)
        self.spots_canvas.configure(yscrollcommand=scrollbar.set)
        
        self.spots_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Frame bên trong canvas
        self.spots_inner_frame = tk.Frame(self.spots_canvas, bg='white')
        self.spots_canvas.create_window((0, 0), window=self.spots_inner_frame, anchor="nw")
        
        # Tạo grid chỗ đỗ
        self.draw_parking_grid(all_spots, occupied_spots)
        
        # Cập nhật scrollregion
        self.spots_inner_frame.update_idletasks()
        self.spots_canvas.configure(scrollregion=self.spots_canvas.bbox("all"))
        
        # Thống kê chỗ đỗ
        stats_frame = tk.Frame(content_frame)
        stats_frame.pack(fill='x', pady=10)
        
        total_spots = len(all_spots)
        occupied_count = len(occupied_spots)
        available_count = total_spots - occupied_count
        utilization = (occupied_count / total_spots * 100) if total_spots > 0 else 0
        
        stats_text = f"Tổng: {total_spots} chỗ | Đang sử dụng: {occupied_count} | "
        stats_text += f"Còn trống: {available_count} | Tỷ lệ sử dụng: {utilization:.1f}%"
        
        stats_label = tk.Label(stats_frame, text=stats_text, 
                              font=("Arial", 10, "bold"), fg="#2c3e50")
        stats_label.pack()
        
        # Nút làm mới
        refresh_btn = tk.Button(content_frame, text="Cập Nhật Trạng Thái", 
                               command=self.refresh_spots,
                               bg="#3498db", fg="white")
        refresh_btn.pack(pady=10)
    
    def draw_parking_grid(self, all_spots, occupied_spots):
        """Vẽ grid chỗ đỗ"""
        # Xóa widget cũ
        for widget in self.spots_inner_frame.winfo_children():
            widget.destroy()
        
        # Sắp xếp chỗ đỗ theo thứ tự
        all_spots.sort()
        
        # Tạo grid 3 cột
        cols = 3
        for i, spot in enumerate(all_spots):
            row = i // cols
            col = i % cols
            
            # Xác định màu sắc
            if spot in occupied_spots:
                bg_color = "#e74c3c"  # Đỏ - đang sử dụng
                text_color = "white"
                status = "Đang sử dụng"
            else:
                bg_color = "#27ae60"  # Xanh - còn trống
                text_color = "white"
                status = "Còn trống"
            
            # Tạo frame cho mỗi chỗ đỗ
            spot_frame = tk.Frame(self.spots_inner_frame, relief='raised', bd=2, 
                                 bg=bg_color, width=120, height=80)
            spot_frame.grid(row=row, column=col, padx=10, pady=10, sticky='nsew')
            
            # Tên chỗ đỗ
            name_label = tk.Label(spot_frame, text=spot, font=("Arial", 14, "bold"), 
                                 bg=bg_color, fg=text_color)
            name_label.pack(pady=5)
            
            # Trạng thái
            status_label = tk.Label(spot_frame, text=status, font=("Arial", 9), 
                                   bg=bg_color, fg=text_color)
            status_label.pack()
            
            # Thêm tooltip nếu đang sử dụng
            if spot in occupied_spots:
                # Tìm thông tin xe đang đỗ
                vehicle_info = self.get_vehicle_in_spot(spot)
                if vehicle_info:
                    tooltip_text = f"Xe: {vehicle_info['license_plate']}\nVào: {vehicle_info['checkin_time']}"
                    
                    def make_lambda(text):
                        return lambda e: self.show_tooltip(e, text)
                    
                    spot_frame.bind("<Enter>", make_lambda(tooltip_text))
                    spot_frame.bind("<Leave>", lambda e: self.hide_tooltip())
    
    def get_vehicle_in_spot(self, spot):
        """Lấy thông tin xe đang đỗ ở chỗ cụ thể"""
        try:
            with open(self.parking_manager.parking_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    if row['parking_spot'] == spot and row['status'] == 'checked_in':
                        return {
                            'license_plate': row['license_plate'],
                            'checkin_time': row['checkin_time'].split()[1] if ' ' in row['checkin_time'] else row['checkin_time']
                        }
        except:
            pass
        return None
    
    def show_tooltip(self, event, text):
        """Hiển thị tooltip"""
        self.tooltip = tk.Toplevel(self.window)
        self.tooltip.wm_overrideredirect(True)
        self.tooltip.wm_geometry(f"+{event.x_root+10}+{event.y_root+10}")
        
        label = tk.Label(self.tooltip, text=text, justify='left',
                        background="#ffffe0", relief='solid', borderwidth=1,
                        font=("Arial", 9))
        label.pack()
    
    def hide_tooltip(self):
        """Ẩn tooltip"""
        if hasattr(self, 'tooltip'):
            self.tooltip.destroy()
    
    def load_overview(self):
        """Tải dữ liệu tổng quan"""
        # Load statistics
        stats = self.management.get_parking_statistics()
        
        if stats:
            self.total_records_label.config(text=str(stats['total_records']))
            self.active_parking_label.config(text=str(stats['active_parking']))
            self.completed_label.config(text=str(stats['completed_parking']))
            self.revenue_label.config(text=f"{stats['total_revenue']:,.0f} VND")
        
        # Load active parking
        for item in self.active_tree.get_children():
            self.active_tree.delete(item)
        
        active_records = self.management.get_all_parking_records('checked_in')
        for record in active_records:
            # Tính thời gian gửi
            checkin_time = datetime.strptime(record['checkin_time'], '%Y-%m-%d %H:%M:%S')
            current_time = datetime.now()
            duration = current_time - checkin_time
            
            hours = int(duration.total_seconds() // 3600)
            minutes = int((duration.total_seconds() % 3600) // 60)
            duration_str = f"{hours}h {minutes}p"
            
            current_cost = self.parking_manager.get_current_parking_cost(record['ticket_id'])
            
            self.active_tree.insert('', 'end', values=(
                record['license_plate'],
                record['checkin_time'],
                record['parking_spot'],
                duration_str,
                current_cost
            ))
    
    def load_records(self):
        """Tải tất cả bản ghi"""
        for item in self.records_tree.get_children():
            self.records_tree.delete(item)
        
        filter_status = None
        if self.filter_var.get() != "all":
            filter_status = self.filter_var.get()
        
        records = self.management.get_all_parking_records(filter_status)
        
        for record in records:
            # Format total cost
            total_cost = "0 VND"
            if record['total_cost'] and record['total_cost'] != '0':
                try:
                    total_cost = f"{float(record['total_cost']):,.0f} VND"
                except:
                    total_cost = record['total_cost']
            
            self.records_tree.insert('', 'end', values=(
                record['ticket_id'],
                record['license_plate'],
                record['checkin_time'],
                record['checkout_time'] if record['checkout_time'] else "Đang gửi",
                record['parking_spot'],
                total_cost,
                "Đang gửi" if record['status'] == 'checked_in' else "Đã check-out",
                record['username']
            ))
    
    def perform_search(self):
        """Thực hiện tìm kiếm"""
        keyword = self.search_entry.get().strip()
        if not keyword:
            messagebox.showwarning("Cảnh báo", "Vui lòng nhập từ khóa tìm kiếm!")
            return
        
        search_by = self.search_by_var.get()
        results = self.management.search_parking_records(keyword, search_by)
        
        # Xóa kết quả cũ
        for item in self.search_tree.get_children():
            self.search_tree.delete(item)
        
        if not results:
            self.search_tree.insert('', 'end', values=("Không tìm thấy kết quả", "", "", "", "", "", ""))
            return
        
        for record in results:
            total_cost = "0 VND"
            if record['total_cost'] and record['total_cost'] != '0':
                try:
                    total_cost = f"{float(record['total_cost']):,.0f} VND"
                except:
                    total_cost = record['total_cost']
            
            self.search_tree.insert('', 'end', values=(
                record['ticket_id'],
                record['license_plate'],
                record['checkin_time'],
                record['checkout_time'] if record['checkout_time'] else "Đang gửi",
                record['parking_spot'],
                total_cost,
                "Đang gửi" if record['status'] == 'checked_in' else "Đã check-out"
            ))
    
    def clear_search(self):
        """Xóa tìm kiếm"""
        self.search_entry.delete(0, tk.END)
        for item in self.search_tree.get_children():
            self.search_tree.delete(item)
    
    def refresh_spots(self):
        """Làm mới trạng thái chỗ đỗ"""
        config = self.parking_manager.get_parking_config()
        all_spots = config.get('parking_spots', '').split(',')
        
        occupied_spots = set()
        try:
            with open(self.parking_manager.parking_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    if row['status'] == 'checked_in':
                        occupied_spots.add(row['parking_spot'])
        except:
            pass
        
        self.draw_parking_grid(all_spots, occupied_spots)
    
    def export_records(self):
        """Xuất bản ghi ra CSV"""
        try:
            filename = f"parking_records_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            
            with open(self.parking_manager.parking_file, 'r', encoding='utf-8') as source:
                reader = csv.reader(source)
                rows = list(reader)
            
            with open(filename, 'w', newline='', encoding='utf-8') as target:
                writer = csv.writer(target)
                writer.writerows(rows)
            
            messagebox.showinfo("Thành công", f"Đã xuất dữ liệu ra file: {filename}")
        except Exception as e:
            messagebox.showerror("Lỗi", f"Không thể xuất dữ liệu: {str(e)}")