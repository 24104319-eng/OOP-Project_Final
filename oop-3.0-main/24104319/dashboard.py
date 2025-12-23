# dashboard.py - PHIÊN BẢN HOÀN CHỈNH
import tkinter as tk
from tkinter import ttk, messagebox
import csv
from datetime import datetime, timedelta
import calendar

class DashboardWindow:
    def __init__(self, parent, parking_manager):
        self.parent = parent
        self.parking_manager = parking_manager
        
        self.window = tk.Toplevel(parent)
        self.window.title("Dashboard Tổng Quan - Manager")
        self.window.geometry("1000x700")
        self.window.transient(parent)
        
        self.create_widgets()
        self.load_dashboard_data()
    
    def create_widgets(self):
        # Main frame
        main_frame = tk.Frame(self.window, padx=20, pady=20)
        main_frame.pack(expand=True, fill='both')
        
        # Tiêu đề
        title_label = tk.Label(main_frame, text="📊 DASHBOARD TỔNG QUAN", 
                              font=("Arial", 18, "bold"), fg="#2c3e50")
        title_label.pack(pady=10)
        
        # Thông tin ngày
        today = datetime.now().strftime('%A, %d/%m/%Y')
        time_now = datetime.now().strftime('%H:%M:%S')
        date_label = tk.Label(main_frame, 
                             text=f"📅 {today} | 🕒 {time_now}", 
                             font=("Arial", 12), fg="#7f8c8d")
        date_label.pack(pady=5)
        
        # Grid cho các card (2x2)
        cards_frame = tk.Frame(main_frame)
        cards_frame.pack(fill='both', expand=True, pady=20)
        
        # Cấu hình grid
        cards_frame.columnconfigure(0, weight=1)
        cards_frame.columnconfigure(1, weight=1)
        cards_frame.rowconfigure(0, weight=1)
        cards_frame.rowconfigure(1, weight=1)
        
        # Card 1: Tổng quan bãi đỗ
        self.card1 = self.create_dashboard_card(cards_frame, "🏢 TỔNG QUAN BÃI ĐỖ", 
                                               "", 0, 0, "#3498db")
        
        # Card 2: Doanh thu hôm nay
        self.card2 = self.create_dashboard_card(cards_frame, "💰 DOANH THU HÔM NAY", 
                                               "0 VND", 0, 1, "#27ae60")
        
        # Card 3: Xe đang gửi
        self.card3 = self.create_dashboard_card(cards_frame, "🚗 XE ĐANG GỬI", 
                                               "0", 1, 0, "#e74c3c")
        
        # Card 4: Tỷ lệ sử dụng
        self.card4 = self.create_dashboard_card(cards_frame, "📊 TỶ LỆ SỬ DỤNG", 
                                               "0%", 1, 1, "#9b59b6")
        
        # Phần biểu đồ doanh thu 7 ngày
        chart_frame = tk.Frame(main_frame)
        chart_frame.pack(fill='both', expand=True, pady=10)
        
        tk.Label(chart_frame, text="📈 DOANH THU 7 NGÀY GẦN NHẤT", 
                font=("Arial", 12, "bold")).pack(anchor='w', pady=5)
        
        # Canvas cho biểu đồ đơn giản (có thể nâng cấp dùng matplotlib sau)
        self.chart_canvas = tk.Canvas(chart_frame, height=250, bg='white', 
                                     highlightthickness=1, highlightbackground="#ddd")
        self.chart_canvas.pack(fill='x', pady=10)
        
        # Nút điều khiển
        control_frame = tk.Frame(main_frame)
        control_frame.pack(pady=10)
        
        refresh_btn = tk.Button(control_frame, text="🔄 Làm Mới", 
                               command=self.load_dashboard_data,
                               bg="#3498db", fg="white", 
                               font=("Arial", 10, "bold"),
                               width=15)
        refresh_btn.pack(side='left', padx=5)
        
        details_btn = tk.Button(control_frame, text="📊 Xem Báo Cáo Chi Tiết", 
                               command=self.open_detailed_report,
                               bg="#27ae60", fg="white", 
                               font=("Arial", 10, "bold"),
                               width=20)
        details_btn.pack(side='left', padx=5)
        
        close_btn = tk.Button(control_frame, text="❌ Đóng", 
                             command=self.window.destroy,
                             bg="#e74c3c", fg="white", 
                             font=("Arial", 10, "bold"),
                             width=15)
        close_btn.pack(side='left', padx=5)
    
    def create_dashboard_card(self, parent, title, value, row, col, color):
        """Tạo card dashboard với màu sắc"""
        card = tk.Frame(parent, relief='raised', bd=2, bg=color)
        card.grid(row=row, column=col, padx=10, pady=10, sticky='nsew')
        
        # Tiêu đề
        title_label = tk.Label(card, text=title, font=("Arial", 12, "bold"), 
                              bg=color, fg="white")
        title_label.pack(pady=(20, 10))
        
        # Giá trị
        value_label = tk.Label(card, text=value, font=("Arial", 24, "bold"), 
                              bg=color, fg="white")
        value_label.pack(pady=(10, 20))
        
        return value_label
    
    def load_dashboard_data(self):
        """Tải dữ liệu dashboard"""
        try:
            today = datetime.now().strftime('%Y-%m-%d')
            
            # Khởi tạo biến
            total_income_today = 0
            active_parking_count = 0
            total_records = 0
            monthly_income = 0
            
            with open(self.parking_manager.parking_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    total_records += 1
                    
                    if row['status'] == 'checked_in':
                        active_parking_count += 1
                    
                    if row['checkout_time']:
                        checkout_date = row['checkout_time'].split()[0]
                        revenue = float(row['total_cost'])
                        
                        # Doanh thu hôm nay
                        if checkout_date == today:
                            total_income_today += revenue
                        
                        # Doanh thu tháng này
                        checkout_datetime = datetime.strptime(checkout_date, '%Y-%m-%d')
                        if checkout_datetime.month == datetime.now().month:
                            monthly_income += revenue
            
            # Lấy thông tin chỗ đỗ
            config = self.parking_manager.get_parking_config()
            all_spots = config.get('parking_spots', '').split(',')
            total_spots = len(all_spots) if all_spots[0] != '' else 0
            
            # Tính tỷ lệ sử dụng
            utilization = 0
            if total_spots > 0:
                utilization = (active_parking_count / total_spots) * 100
            
            # Cập nhật cards
            self.card1.config(text=f"{total_spots} chỗ\n{total_records} lượt")
            self.card2.config(text=f"{total_income_today:,.0f} VND")
            self.card3.config(text=f"{active_parking_count} xe")
            self.card4.config(text=f"{utilization:.1f}%")
            
            # Cập nhật biểu đồ
            self.draw_weekly_chart()
            
            # Cập nhật thời gian
            time_now = datetime.now().strftime('%H:%M:%S')
            for widget in self.window.winfo_children():
                if isinstance(widget, tk.Frame):
                    for child in widget.winfo_children():
                        if isinstance(child, tk.Label) and "🕒" in child.cget("text"):
                            child.config(text=f"📅 {datetime.now().strftime('%A, %d/%m/%Y')} | 🕒 {time_now}")
            
        except Exception as e:
            print(f"Lỗi tải dashboard: {e}")
            messagebox.showerror("Lỗi", f"Không thể tải dữ liệu: {str(e)}")
    
    def draw_weekly_chart(self):
        """Vẽ biểu đồ doanh thu 7 ngày đơn giản"""
        self.chart_canvas.delete("all")
        
        # Tính doanh thu 7 ngày gần nhất
        daily_revenue = {}
        today = datetime.now()
        
        for i in range(6, -1, -1):
            date = (today - timedelta(days=i)).strftime('%Y-%m-%d')
            daily_revenue[date] = 0
        
        try:
            with open(self.parking_manager.parking_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    if row['checkout_time']:
                        checkout_date = row['checkout_time'].split()[0]
                        if checkout_date in daily_revenue:
                            daily_revenue[checkout_date] += float(row['total_cost'])
        except:
            pass
        
        # Chuẩn bị dữ liệu
        dates = list(daily_revenue.keys())
        revenues = list(daily_revenue.values())
        
        if not any(revenues):  # Nếu không có doanh thu nào
            self.chart_canvas.create_text(500, 125, 
                                         text="📊 Không có dữ liệu doanh thu trong 7 ngày qua", 
                                         fill="gray", font=("Arial", 12))
            return
        
        # Vẽ biểu đồ cột đơn giản
        canvas_width = self.chart_canvas.winfo_width() or 900
        canvas_height = 250
        max_bar_height = 180
        bar_width = 80
        padding = 50
        
        # Tìm giá trị lớn nhất để scaling
        max_revenue = max(revenues)
        scale_factor = max_bar_height / max_revenue if max_revenue > 0 else 1
        
        # Vẽ trục
        self.chart_canvas.create_line(padding, canvas_height - 40, 
                                     canvas_width - padding, canvas_height - 40, 
                                     width=2, fill="#34495e")
        
        # Vẽ các cột
        for i, (date, revenue) in enumerate(zip(dates, revenues)):
            x_center = padding + (i * (bar_width + 20)) + (bar_width // 2)
            bar_height = revenue * scale_factor
            
            # Tọa độ cột
            x1 = x_center - (bar_width // 2)
            y1 = canvas_height - 40 - bar_height
            x2 = x_center + (bar_width // 2)
            y2 = canvas_height - 40
            
            # Màu cột (màu xanh cho doanh thu > 0, xám cho doanh thu = 0)
            color = "#3498db" if revenue > 0 else "#bdc3c7"
            
            # Vẽ cột
            self.chart_canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline="#2c3e50", width=1)
            
            # Hiển thị giá trị
            if revenue > 0:
                self.chart_canvas.create_text(x_center, y1 - 10, 
                                             text=f"{revenue:,.0f}", 
                                             font=("Arial", 8, "bold"),
                                             fill="#2c3e50")
            
            # Hiển thị ngày (dd/mm)
            day_label = date.split('-')[2] + '/' + date.split('-')[1]
            self.chart_canvas.create_text(x_center, y2 + 15, 
                                         text=day_label, 
                                         font=("Arial", 9),
                                         fill="#34495e")
        
        # Thêm tiêu đề biểu đồ
        total_weekly = sum(revenues)
        self.chart_canvas.create_text(canvas_width // 2, 20, 
                                     text=f"Tổng doanh thu 7 ngày: {total_weekly:,.0f} VND", 
                                     font=("Arial", 11, "bold"),
                                     fill="#2c3e50")
    
    def open_detailed_report(self):
        """Mở báo cáo chi tiết"""
        from reports import ReportWindow
        ReportWindow(self.parent, self.parking_manager)