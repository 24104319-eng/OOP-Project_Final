# reports.py - PHIÊN BẢN HOÀN CHỈNH

import tkinter as tk
from tkinter import ttk, messagebox
import csv
from datetime import datetime, timedelta
import calendar
import os
import matplotlib
matplotlib.use('Agg')  # Sử dụng backend không cần GUI
import matplotlib.pyplot as plt
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import matplotlib.dates as mdates

class ChartSystem:
    def __init__(self, report_system):
        self.report_system = report_system
    
    def create_daily_revenue_chart(self, date=None):
        """Tạo biểu đồ doanh thu theo giờ trong ngày"""
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')
        
        try:
            # Tạo figure
            fig = Figure(figsize=(10, 4), dpi=100)
            ax = fig.add_subplot(111)
            
            # Lấy dữ liệu doanh thu theo giờ
            hourly_revenue = {str(i).zfill(2): 0 for i in range(24)}
            
            with open(self.report_system.parking_manager.parking_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    if row['checkout_time'] and row['checkout_time'].startswith(date):
                        checkout_hour = row['checkout_time'].split()[1].split(':')[0]
                        revenue = float(row['total_cost'])
                        hourly_revenue[checkout_hour] += revenue
            
            # Chuẩn bị dữ liệu
            hours = list(hourly_revenue.keys())
            revenues = list(hourly_revenue.values())
            
            # Tạo biểu đồ
            bars = ax.bar(hours, revenues, color='#3498db', edgecolor='black')
            
            # Tô màu thanh cao nhất
            if max(revenues) > 0:
                max_index = revenues.index(max(revenues))
                bars[max_index].set_color('#e74c3c')
            
            # Cấu hình biểu đồ
            ax.set_title(f'Doanh Thu Theo Giờ - {date}', fontsize=14, fontweight='bold')
            ax.set_xlabel('Giờ', fontsize=10)
            ax.set_ylabel('Doanh Thu (VND)', fontsize=10)
            ax.grid(axis='y', alpha=0.3)
            
            # Format trục y
            ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x:,.0f}'))
            
            # Xoay nhãn trục x
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
            
            # Thêm giá trị trên các cột
            for bar in bars:
                height = bar.get_height()
                if height > 0:
                    ax.text(bar.get_x() + bar.get_width()/2., height,
                           f'{height:,.0f}', ha='center', va='bottom', fontsize=8)
            
            fig.tight_layout()
            return fig
            
        except Exception as e:
            print(f"Lỗi tạo biểu đồ ngày: {e}")
            return self.create_empty_chart("Không có dữ liệu")
    
    def create_weekly_revenue_chart(self, start_date=None):
        """Tạo biểu đồ doanh thu 7 ngày gần nhất"""
        if start_date is None:
            start_date = datetime.now() - timedelta(days=6)
        
        try:
            fig = Figure(figsize=(10, 4), dpi=100)
            ax = fig.add_subplot(111)
            
            # Lấy dữ liệu 7 ngày
            dates = []
            revenues = []
            
            for i in range(7):
                current_date = start_date + timedelta(days=i)
                date_str = current_date.strftime('%Y-%m-%d')
                dates.append(date_str)
                
                daily_revenue = 0
                with open(self.report_system.parking_manager.parking_file, 'r', encoding='utf-8') as file:
                    reader = csv.DictReader(file)
                    for row in reader:
                        if row['checkout_time'] and row['checkout_time'].startswith(date_str):
                            daily_revenue += float(row['total_cost'])
                
                revenues.append(daily_revenue)
            
            # Format dates for display
            display_dates = [datetime.strptime(d, '%Y-%m-%d').strftime('%d/%m') for d in dates]
            
            # Tạo biểu đồ đường
            line = ax.plot(display_dates, revenues, marker='o', linewidth=2, markersize=8, 
                          color='#27ae60', markerfacecolor='#2c3e50')
            
            # Tô màu vùng dưới đường
            ax.fill_between(display_dates, revenues, alpha=0.2, color='#27ae60')
            
            # Cấu hình biểu đồ
            ax.set_title('Doanh Thu 7 Ngày Gần Nhất', fontsize=14, fontweight='bold')
            ax.set_xlabel('Ngày', fontsize=10)
            ax.set_ylabel('Doanh Thu (VND)', fontsize=10)
            ax.grid(True, alpha=0.3)
            
            # Format trục y
            ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x:,.0f}'))
            
            # Xoay nhãn trục x
            plt.setp(ax.xaxis.get_majorticklabels(), rotation=45)
            
            # Thêm giá trị trên các điểm
            for i, (date, revenue) in enumerate(zip(display_dates, revenues)):
                if revenue > 0:
                    ax.annotate(f'{revenue:,.0f}', 
                               xy=(date, revenue),
                               xytext=(0, 10),
                               textcoords='offset points',
                               ha='center', va='bottom',
                               fontsize=8, fontweight='bold')
            
            fig.tight_layout()
            return fig
            
        except Exception as e:
            print(f"Lỗi tạo biểu đồ tuần: {e}")
            return self.create_empty_chart("Không có dữ liệu")
    
    def create_monthly_revenue_chart(self, year, month):
        """Tạo biểu đồ doanh thu theo ngày trong tháng"""
        try:
            fig = Figure(figsize=(12, 5), dpi=100)
            ax = fig.add_subplot(111)
            
            # Lấy số ngày trong tháng
            days_in_month = calendar.monthrange(year, month)[1]
            
            # Khởi tạo dữ liệu
            daily_revenues = {day: 0 for day in range(1, days_in_month + 1)}
            
            with open(self.report_system.parking_manager.parking_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    if row['checkout_time']:
                        checkout_date = datetime.strptime(row['checkout_time'].split()[0], '%Y-%m-%d')
                        if checkout_date.year == year and checkout_date.month == month:
                            day = checkout_date.day
                            revenue = float(row['total_cost'])
                            daily_revenues[day] += revenue
            
            # Chuẩn bị dữ liệu
            days = list(daily_revenues.keys())
            revenues = list(daily_revenues.values())
            
            # Tạo biểu đồ cột
            bars = ax.bar(days, revenues, color='#9b59b6', edgecolor='black', alpha=0.8)
            
            # Cấu hình biểu đồ
            month_name = calendar.month_name[month]
            ax.set_title(f'Doanh Thu Tháng {month_name}/{year}', fontsize=14, fontweight='bold')
            ax.set_xlabel('Ngày', fontsize=10)
            ax.set_ylabel('Doanh Thu (VND)', fontsize=10)
            ax.grid(axis='y', alpha=0.3)
            
            # Format trục y
            ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x:,.0f}'))
            
            # Thêm đường trung bình
            avg_revenue = sum(revenues) / len(revenues) if revenues else 0
            if avg_revenue > 0:
                ax.axhline(y=avg_revenue, color='#e74c3c', linestyle='--', linewidth=2,
                          label=f'Trung bình: {avg_revenue:,.0f} VND')
                ax.legend()
            
            # Thêm giá trị trên các cột cao
            for bar in bars:
                height = bar.get_height()
                if height > avg_revenue * 1.5:  # Chỉ hiển thị giá trị cao
                    ax.text(bar.get_x() + bar.get_width()/2., height,
                           f'{height:,.0f}', ha='center', va='bottom', 
                           fontsize=8, fontweight='bold', color='red')
            
            fig.tight_layout()
            return fig
            
        except Exception as e:
            print(f"Lỗi tạo biểu đồ tháng: {e}")
            return self.create_empty_chart("Không có dữ liệu")
    
    def create_revenue_comparison_chart(self, period1_start, period1_end, period2_start, period2_end):
        """Tạo biểu đồ so sánh doanh thu 2 khoảng thời gian"""
        try:
            fig = Figure(figsize=(10, 5), dpi=100)
            ax = fig.add_subplot(111)
            
            # Tính tổng doanh thu cho mỗi khoảng
            def calculate_revenue(start_date, end_date):
                total = 0
                try:
                    with open(self.report_system.parking_manager.parking_file, 'r', encoding='utf-8') as file:
                        reader = csv.DictReader(file)
                        for row in reader:
                            if row['checkout_time']:
                                checkout_date = row['checkout_time'].split()[0]
                                if start_date <= checkout_date <= end_date:
                                    total += float(row['total_cost'])
                except:
                    pass
                return total
            
            revenue1 = calculate_revenue(period1_start, period1_end)
            revenue2 = calculate_revenue(period2_start, period2_end)
            
            # Tạo biểu đồ cột so sánh
            period1_label = f"{period1_start}\ntới\n{period1_end}"
            period2_label = f"{period2_start}\ntới\n{period2_end}"
            
            periods = [period1_label, period2_label]
            revenues = [revenue1, revenue2]
            colors = ['#3498db', '#e74c3c']
            
            bars = ax.bar(periods, revenues, color=colors, edgecolor='black', width=0.6)
            
            # Cấu hình biểu đồ
            ax.set_title('So Sánh Doanh Thu 2 Khoảng Thời Gian', fontsize=14, fontweight='bold')
            ax.set_ylabel('Doanh Thu (VND)', fontsize=10)
            ax.grid(axis='y', alpha=0.3)
            
            # Format trục y
            ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, p: f'{x:,.0f}'))
            
            # Thêm giá trị trên các cột
            for bar, revenue in zip(bars, revenues):
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width()/2., height,
                       f'{revenue:,.0f} VND', ha='center', va='bottom',
                       fontsize=10, fontweight='bold')
            
            # Tính phần trăm thay đổi
            if revenue1 > 0:
                change_percent = ((revenue2 - revenue1) / revenue1) * 100
                ax.text(0.5, 0.95, f'Thay đổi: {change_percent:+.1f}%',
                       transform=ax.transAxes, ha='center', va='top',
                       fontsize=12, fontweight='bold',
                       color='green' if change_percent > 0 else 'red',
                       bbox=dict(boxstyle='round,pad=0.3', facecolor='yellow', alpha=0.5))
            
            fig.tight_layout()
            return fig
            
        except Exception as e:
            print(f"Lỗi tạo biểu đồ so sánh: {e}")
            return self.create_empty_chart("Không có dữ liệu")
    
    def create_pie_chart_vehicle_types(self):
        """Tạo biểu đồ tròn phân loại xe (đơn giản)"""
        try:
            fig = Figure(figsize=(8, 6), dpi=100)
            ax = fig.add_subplot(111)
            
            # Phân loại xe đơn giản (có thể mở rộng)
            vehicle_counts = {
                'Xe con': 0,
                'Xe tải nhẹ': 0,
                'Khác': 0
            }
            
            with open(self.report_system.parking_manager.parking_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    license_plate = row['license_plate']
                    # Phân loại đơn giản dựa trên biển số
                    if any(keyword in license_plate.lower() for keyword in ['tải', 'container', 'xe']):
                        vehicle_counts['Xe tải nhẹ'] += 1
                    else:
                        vehicle_counts['Xe con'] += 1
            
            # Lọc loại có số lượng > 0
            labels = []
            sizes = []
            colors = ['#3498db', '#e74c3c', '#f39c12']
            
            for vehicle_type, count in vehicle_counts.items():
                if count > 0:
                    labels.append(f'{vehicle_type}\n({count} xe)')
                    sizes.append(count)
            
            if not sizes:
                return self.create_empty_chart("Không có dữ liệu xe")
            
            # Tạo biểu đồ tròn
            wedges, texts, autotexts = ax.pie(sizes, labels=labels, colors=colors[:len(sizes)],
                                             autopct='%1.1f%%', startangle=90,
                                             textprops={'fontsize': 10})
            
            # Cấu hình
            ax.set_title('Phân Loại Xe Theo Biển Số', fontsize=14, fontweight='bold')
            
            # Tạo legend
            ax.legend(wedges, labels, title="Loại xe", loc="center left", bbox_to_anchor=(1, 0, 0.5, 1))
            
            fig.tight_layout()
            return fig
            
        except Exception as e:
            print(f"Lỗi tạo biểu đồ tròn: {e}")
            return self.create_empty_chart("Không có dữ liệu")
    
    def create_spot_utilization_chart(self):
        """Tạo biểu đồ sử dụng chỗ đỗ"""
        try:
            fig = Figure(figsize=(10, 5), dpi=100)
            ax = fig.add_subplot(111)
            
            # Lấy cấu hình chỗ đỗ
            config = self.report_system.parking_manager.get_parking_config()
            all_spots = config.get('parking_spots', '').split(',')
            
            if not all_spots or all_spots[0] == '':
                return self.create_empty_chart("Chưa cấu hình chỗ đỗ")
            
            # Đếm chỗ đang sử dụng
            occupied_spots = set()
            with open(self.report_system.parking_manager.parking_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    if row['status'] == 'checked_in':
                        occupied_spots.add(row['parking_spot'])
            
            # Tính toán
            total_spots = len(all_spots)
            occupied_count = len(occupied_spots)
            available_count = total_spots - occupied_count
            
            # Dữ liệu cho biểu đồ
            labels = ['Đang sử dụng', 'Còn trống']
            sizes = [occupied_count, available_count]
            colors = ['#e74c3c', '#27ae60']
            
            # Tạo biểu đồ
            wedges, texts, autotexts = ax.pie(sizes, labels=labels, colors=colors,
                                             autopct=lambda pct: f'{pct:.1f}%\n({int(pct/100*sum(sizes))} chỗ)',
                                             startangle=90,
                                             textprops={'fontsize': 10})
            
            # Cấu hình
            utilization_rate = (occupied_count / total_spots * 100) if total_spots > 0 else 0
            ax.set_title(f'Tỷ Lệ Sử Dụng Chỗ Đỗ\n({utilization_rate:.1f}%)', 
                        fontsize=14, fontweight='bold')
            
            fig.tight_layout()
            return fig
            
        except Exception as e:
            print(f"Lỗi tạo biểu đồ sử dụng: {e}")
            return self.create_empty_chart("Không có dữ liệu")
    
    def create_empty_chart(self, message="Không có dữ liệu"):
        """Tạo biểu đồ trống với thông báo"""
        fig = Figure(figsize=(8, 4), dpi=100)
        ax = fig.add_subplot(111)
        ax.text(0.5, 0.5, message, 
               ha='center', va='center', 
               fontsize=14, fontweight='bold',
               transform=ax.transAxes,
               color='gray')
        ax.set_xticks([])
        ax.set_yticks([])
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
        ax.spines['bottom'].set_visible(False)
        ax.spines['left'].set_visible(False)
        fig.tight_layout()
        return fig




class ReportSystem:
    def __init__(self, parking_manager):
        self.parking_manager = parking_manager
        self.parking_file = parking_manager.parking_file
        self.chart_system = ChartSystem(self)
    
    def get_daily_report(self, date=None):
        """Lấy báo cáo ngày"""
        if date is None:
            date = datetime.now().strftime('%Y-%m-%d')
        
        report = {
            'date': datetime.now().strftime('%d/%m/%Y'),
            'daily_income': 0,
            'total_checkins': 0,
            'total_checkouts': 0,
            'active_parking': 0
        }
        
        try:
            with open(self.parking_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    checkin_date = row['checkin_time'].split()[0] if row['checkin_time'] else ''
                    checkout_date = row['checkout_time'].split()[0] if row['checkout_time'] else ''
                    
                    # Đếm xe vào
                    if checkin_date == date:
                        report['total_checkins'] += 1
                    
                    # Đếm xe ra và doanh thu
                    if checkout_date == date:
                        report['total_checkouts'] += 1
                        if row['total_cost']:
                            report['daily_income'] += float(row['total_cost'])
                    
                    # Đếm xe đang gửi
                    if row['status'] == 'checked_in':
                        report['active_parking'] += 1
                        
        except Exception as e:
            print(f"Lỗi tạo báo cáo ngày: {e}")
        
        return report
    
    def get_monthly_report(self, month, year):
        """Lấy báo cáo tháng"""
        try:
            report = {
                'month': f"{month}/{year}",
                'monthly_income': 0,
                'total_checkins': 0,
                'total_checkouts': 0,
                'avg_daily_income': 0,
                'daily_data': {}
            }
            
            # Tạo từ điển cho từng ngày trong tháng
            for day in range(1, 32):
                date_str = f"{year}-{month:02d}-{day:02d}"
                report['daily_data'][date_str] = {
                    'income': 0,
                    'checkouts': 0
                }
            
            with open(self.parking_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    if row['checkout_time']:
                        checkout_date = row['checkout_time'].split()[0]
                        checkout_datetime = datetime.strptime(checkout_date, '%Y-%m-%d')
                        
                        if checkout_datetime.year == year and checkout_datetime.month == month:
                            day = checkout_datetime.day
                            revenue = float(row['total_cost'])
                            
                            # Cập nhật doanh thu ngày
                            date_key = f"{year}-{month:02d}-{day:02d}"
                            if date_key in report['daily_data']:
                                report['daily_data'][date_key]['income'] += revenue
                                report['daily_data'][date_key]['checkouts'] += 1
                            
                            # Cập nhật tổng doanh thu tháng
                            report['monthly_income'] += revenue
                            report['total_checkouts'] += 1
                    
                    # Đếm xe vào
                    if row['checkin_time']:
                        checkin_date = row['checkin_time'].split()[0]
                        checkin_datetime = datetime.strptime(checkin_date, '%Y-%m-%d')
                        if checkin_datetime.year == year and checkin_datetime.month == month:
                            report['total_checkins'] += 1
            
            # Tính doanh thu trung bình ngày
            days_with_data = sum(1 for day_data in report['daily_data'].values() if day_data['income'] > 0)
            if days_with_data > 0:
                report['avg_daily_income'] = report['monthly_income'] / days_with_data
            
            return report
            
        except Exception as e:
            print(f"Lỗi tạo báo cáo tháng: {e}")
            return None
    
    def export_to_csv(self, data, filename):
        """Xuất dữ liệu ra file CSV"""
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerows(data)
            return True
        except Exception as e:
            print(f"Lỗi xuất CSV: {e}")
            return False
    
    def get_weekly_report(self, start_date):
        """Lấy báo cáo tuần"""
        report = {
            'period': f"{start_date.strftime('%d/%m/%Y')} - {(start_date + timedelta(days=6)).strftime('%d/%m/%Y')}",
            'weekly_income': 0,
            'daily_income': {},
            'vehicle_count': 0
        }
        
        try:
            # Khởi tạo dữ liệu 7 ngày
            for i in range(7):
                date = start_date + timedelta(days=i)
                date_str = date.strftime('%Y-%m-%d')
                report['daily_income'][date_str] = 0
            
            with open(self.parking_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    if row['checkout_time']:
                        checkout_date = row['checkout_time'].split()[0]
                        if checkout_date in report['daily_income']:
                            revenue = float(row['total_cost'])
                            report['daily_income'][checkout_date] += revenue
                            report['weekly_income'] += revenue
                            report['vehicle_count'] += 1
            
            return report
            
        except Exception as e:
            print(f"Lỗi tạo báo cáo tuần: {e}")
            return None

class ReportWindow:
    def __init__(self, parent, parking_manager):
        self.parent = parent
        self.parking_manager = parking_manager
        self.report_system = ReportSystem(parking_manager)
        
        self.window = tk.Toplevel(parent)
        self.window.title("Báo Cáo & Biểu Đồ - Manager")
        self.window.geometry("1200x800")
        self.window.transient(parent)
        
        self.create_widgets()
        self.load_daily_report()
    
    def create_widgets(self):
        # Main frame với notebook
        main_frame = tk.Frame(self.window, padx=10, pady=10)
        main_frame.pack(expand=True, fill='both')
        
        # Tiêu đề
        title_label = tk.Label(main_frame, text="📊 BÁO CÁO & BIỂU ĐỒ THỐNG KÊ", 
                              font=("Arial", 16, "bold"), fg="#2c3e50")
        title_label.pack(pady=10)
        
        # Tạo notebook với nhiều tab hơn
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(expand=True, fill='both', pady=10)
        
        # Tạo các frame cho từng tab
        self.daily_frame = tk.Frame(self.notebook)
        self.weekly_frame = tk.Frame(self.notebook)
        self.monthly_frame = tk.Frame(self.notebook)
        self.comparison_frame = tk.Frame(self.notebook)
        self.vehicle_frame = tk.Frame(self.notebook)
        self.utilization_frame = tk.Frame(self.notebook)
        
        self.notebook.add(self.daily_frame, text="📅 Hôm Nay")
        self.notebook.add(self.weekly_frame, text="📈 7 Ngày")
        self.notebook.add(self.monthly_frame, text="📆 Tháng")
        self.notebook.add(self.comparison_frame, text="⚖️ So Sánh")
        self.notebook.add(self.vehicle_frame, text="🚗 Phân Loại Xe")
        self.notebook.add(self.utilization_frame, text="🅿️ Sử Dụng Chỗ Đỗ")
        
        # Tạo nội dung cho từng tab
        self.create_daily_tab()
        self.create_weekly_tab()
        self.create_monthly_tab()
        self.create_comparison_tab()
        self.create_vehicle_tab()
        self.create_utilization_tab()
        
        # Nút điều khiển
        control_frame = tk.Frame(main_frame)
        control_frame.pack(pady=10)
        
        refresh_btn = tk.Button(control_frame, text="🔄 Làm Mới Tất Cả", 
                               command=self.refresh_all,
                               bg="#3498db", fg="white", 
                               font=("Arial", 10, "bold"))
        refresh_btn.pack(side='left', padx=5)
        
        export_btn = tk.Button(control_frame, text="📁 Xuất CSV", 
                              command=self.export_current_tab,
                              bg="#27ae60", fg="white", 
                              font=("Arial", 10, "bold"))
        export_btn.pack(side='left', padx=5)
        
        close_btn = tk.Button(control_frame, text="❌ Đóng", 
                             command=self.window.destroy,
                             bg="#e74c3c", fg="white", 
                             font=("Arial", 10, "bold"))
        close_btn.pack(side='left', padx=5)
    
    def create_daily_tab(self):
        """Tab báo cáo và biểu đồ ngày"""
        content_frame = tk.Frame(self.daily_frame, padx=20, pady=20)
        content_frame.pack(expand=True, fill='both')
        
        # Ngày hiện tại
        today = datetime.now().strftime('%d/%m/%Y')
        date_label = tk.Label(content_frame, text=f"📅 Ngày: {today}", 
                             font=("Arial", 12, "bold"), fg="#2c3e50")
        date_label.pack(anchor='w', pady=10)
        
        # Frame chứa cả báo cáo và biểu đồ
        main_content = tk.Frame(content_frame)
        main_content.pack(expand=True, fill='both')
        
        # Left - Báo cáo chi tiết
        left_frame = tk.Frame(main_content, width=300)
        left_frame.pack(side='left', fill='y', padx=(0, 20))
        
        tk.Label(left_frame, text="📋 BÁO CÁO CHI TIẾT", 
                font=("Arial", 11, "bold")).pack(pady=5)
        
        # Treeview báo cáo
        columns = ('metric', 'value')
        self.daily_tree = ttk.Treeview(left_frame, columns=columns, show='headings', height=8)
        
        self.daily_tree.heading('metric', text='Chỉ số')
        self.daily_tree.heading('value', text='Giá trị')
        
        self.daily_tree.column('metric', width=150)
        self.daily_tree.column('value', width=120)
        
        self.daily_tree.pack(fill='both', expand=True)
        
        # Right - Biểu đồ
        right_frame = tk.Frame(main_content)
        right_frame.pack(side='right', expand=True, fill='both')
        
        tk.Label(right_frame, text="📊 BIỂU ĐỒ DOANH THU THEO GIỜ", 
                font=("Arial", 11, "bold")).pack(pady=5)
        
        # Canvas cho biểu đồ
        self.daily_chart_frame = tk.Frame(right_frame, bg='white')
        self.daily_chart_frame.pack(expand=True, fill='both')
        
        # Nút tải lại biểu đồ
        refresh_btn = tk.Button(content_frame, text="🔄 Tải Lại Biểu Đồ", 
                               command=self.load_daily_chart,
                               bg="#3498db", fg="white")
        refresh_btn.pack(pady=10)
    
    def create_weekly_tab(self):
        """Tab biểu đồ 7 ngày"""
        content_frame = tk.Frame(self.weekly_frame, padx=20, pady=20)
        content_frame.pack(expand=True, fill='both')
        
        # Tiêu đề
        tk.Label(content_frame, text="📈 BIỂU ĐỒ DOANH THU 7 NGÀY GẦN NHẤT", 
                font=("Arial", 12, "bold"), fg="#2c3e50").pack(anchor='w', pady=10)
        
        # Frame cho biểu đồ
        chart_container = tk.Frame(content_frame)
        chart_container.pack(expand=True, fill='both')
        
        # Canvas cho biểu đồ
        self.weekly_chart_frame = tk.Frame(chart_container, bg='white')
        self.weekly_chart_frame.pack(expand=True, fill='both')
        
        # Control panel
        control_frame = tk.Frame(content_frame)
        control_frame.pack(pady=10)
        
        tk.Label(control_frame, text="Ngày bắt đầu:").pack(side='left', padx=5)
        
        default_start = (datetime.now() - timedelta(days=6)).strftime('%Y-%m-%d')
        self.weekly_start_var = tk.StringVar(value=default_start)
        start_entry = tk.Entry(control_frame, textvariable=self.weekly_start_var, width=12)
        start_entry.pack(side='left', padx=5)
        
        load_btn = tk.Button(control_frame, text="📊 Tải Biểu Đồ", 
                            command=self.load_weekly_chart,
                            bg="#27ae60", fg="white")
        load_btn.pack(side='left', padx=10)
    
    def create_monthly_tab(self):
        """Tab biểu đồ tháng"""
        content_frame = tk.Frame(self.monthly_frame, padx=20, pady=20)
        content_frame.pack(expand=True, fill='both')
        
        # Tiêu đề
        tk.Label(content_frame, text="📆 BIỂU ĐỒ DOANH THU THEO THÁNG", 
                font=("Arial", 12, "bold"), fg="#2c3e50").pack(anchor='w', pady=10)
        
        # Control panel
        control_frame = tk.Frame(content_frame)
        control_frame.pack(fill='x', pady=10)
        
        tk.Label(control_frame, text="Tháng:").pack(side='left', padx=5)
        self.month_var = tk.StringVar(value=str(datetime.now().month))
        month_spinbox = tk.Spinbox(control_frame, from_=1, to=12, 
                                  textvariable=self.month_var, width=5)
        month_spinbox.pack(side='left', padx=5)
        
        tk.Label(control_frame, text="Năm:").pack(side='left', padx=5)
        self.year_var = tk.StringVar(value=str(datetime.now().year))
        year_spinbox = tk.Spinbox(control_frame, from_=2020, to=2030, 
                                 textvariable=self.year_var, width=8)
        year_spinbox.pack(side='left', padx=5)
        
        load_btn = tk.Button(control_frame, text="📊 Tải Biểu Đồ", 
                            command=self.load_monthly_chart,
                            bg="#27ae60", fg="white")
        load_btn.pack(side='left', padx=10)
        
        # Frame cho biểu đồ
        self.monthly_chart_frame = tk.Frame(content_frame, bg='white')
        self.monthly_chart_frame.pack(expand=True, fill='both', pady=10)
    
    def create_comparison_tab(self):
        """Tab so sánh 2 khoảng thời gian"""
        content_frame = tk.Frame(self.comparison_frame, padx=20, pady=20)
        content_frame.pack(expand=True, fill='both')
        
        # Tiêu đề
        tk.Label(content_frame, text="⚖️ SO SÁNH DOANH THU 2 KHOẢNG THỜI GIAN", 
                font=("Arial", 12, "bold"), fg="#2c3e50").pack(anchor='w', pady=10)
        
        # Control panel
        control_frame = tk.Frame(content_frame)
        control_frame.pack(fill='x', pady=10)
        
        # Khoảng thời gian 1
        period1_frame = tk.Frame(control_frame)
        period1_frame.pack(side='left', padx=20)
        
        tk.Label(period1_frame, text="Khoảng 1:").pack(anchor='w')
        
        period1_start_frame = tk.Frame(period1_frame)
        period1_start_frame.pack(fill='x', pady=2)
        tk.Label(period1_start_frame, text="Từ:").pack(side='left')
        self.period1_start_var = tk.StringVar(value=(datetime.now() - timedelta(days=14)).strftime('%Y-%m-%d'))
        tk.Entry(period1_start_frame, textvariable=self.period1_start_var, width=12).pack(side='left', padx=5)
        
        period1_end_frame = tk.Frame(period1_frame)
        period1_end_frame.pack(fill='x', pady=2)
        tk.Label(period1_end_frame, text="Đến:").pack(side='left')
        self.period1_end_var = tk.StringVar(value=(datetime.now() - timedelta(days=8)).strftime('%Y-%m-%d'))
        tk.Entry(period1_end_frame, textvariable=self.period1_end_var, width=12).pack(side='left', padx=5)
        
        # Khoảng thời gian 2
        period2_frame = tk.Frame(control_frame)
        period2_frame.pack(side='left', padx=20)
        
        tk.Label(period2_frame, text="Khoảng 2:").pack(anchor='w')
        
        period2_start_frame = tk.Frame(period2_frame)
        period2_start_frame.pack(fill='x', pady=2)
        tk.Label(period2_start_frame, text="Từ:").pack(side='left')
        self.period2_start_var = tk.StringVar(value=(datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d'))
        tk.Entry(period2_start_frame, textvariable=self.period2_start_var, width=12).pack(side='left', padx=5)
        
        period2_end_frame = tk.Frame(period2_frame)
        period2_end_frame.pack(fill='x', pady=2)
        tk.Label(period2_end_frame, text="Đến:").pack(side='left')
        self.period2_end_var = tk.StringVar(value=datetime.now().strftime('%Y-%m-%d'))
        tk.Entry(period2_end_frame, textvariable=self.period2_end_var, width=12).pack(side='left', padx=5)
        
        # Nút tải
        button_frame = tk.Frame(control_frame)
        button_frame.pack(side='left', padx=20)
        
        load_btn = tk.Button(button_frame, text="📊 So Sánh", 
                            command=self.load_comparison_chart,
                            bg="#9b59b6", fg="white", height=2)
        load_btn.pack()
        
        # Frame cho biểu đồ
        self.comparison_chart_frame = tk.Frame(content_frame, bg='white')
        self.comparison_chart_frame.pack(expand=True, fill='both', pady=10)
    
    def create_vehicle_tab(self):
        """Tab phân loại xe"""
        content_frame = tk.Frame(self.vehicle_frame, padx=20, pady=20)
        content_frame.pack(expand=True, fill='both')
        
        # Tiêu đề
        tk.Label(content_frame, text="🚗 PHÂN LOẠI XE THEO BIỂN SỐ", 
                font=("Arial", 12, "bold"), fg="#2c3e50").pack(anchor='w', pady=10)
        
        # Frame cho biểu đồ
        self.vehicle_chart_frame = tk.Frame(content_frame, bg='white')
        self.vehicle_chart_frame.pack(expand=True, fill='both')
        
        # Nút tải
        load_btn = tk.Button(content_frame, text="🔄 Tải Biểu Đồ", 
                            command=self.load_vehicle_chart,
                            bg="#f39c12", fg="white")
        load_btn.pack(pady=10)
    
    def create_utilization_tab(self):
        """Tab tỷ lệ sử dụng chỗ đỗ"""
        content_frame = tk.Frame(self.utilization_frame, padx=20, pady=20)
        content_frame.pack(expand=True, fill='both')
        
        # Tiêu đề
        tk.Label(content_frame, text="🅿️ TỶ LỆ SỬ DỤNG CHỖ ĐỖ", 
                font=("Arial", 12, "bold"), fg="#2c3e50").pack(anchor='w', pady=10)
        
        # Frame cho biểu đồ
        self.utilization_chart_frame = tk.Frame(content_frame, bg='white')
        self.utilization_chart_frame.pack(expand=True, fill='both')
        
        # Nút tải
        load_btn = tk.Button(content_frame, text="🔄 Tải Biểu Đồ", 
                            command=self.load_utilization_chart,
                            bg="#2c3e50", fg="white")
        load_btn.pack(pady=10)
    
    def load_daily_report(self):
        """Tải báo cáo ngày"""
        # Xóa dữ liệu cũ
        for item in self.daily_tree.get_children():
            self.daily_tree.delete(item)
        
        # Lấy báo cáo ngày
        report = self.report_system.get_daily_report()
        
        if report:
            self.daily_tree.insert('', 'end', values=("📅 Ngày", report['date']))
            self.daily_tree.insert('', 'end', values=("💰 Doanh thu", f"{report['daily_income']:,.0f} VND"))
            self.daily_tree.insert('', 'end', values=("🚗 Xe vào", report['total_checkins']))
            self.daily_tree.insert('', 'end', values=("🚙 Xe ra", report['total_checkouts']))
            self.daily_tree.insert('', 'end', values=("⏳ Xe đang gửi", report['active_parking']))
        
        # Tải biểu đồ
        self.load_daily_chart()
    
    def load_daily_chart(self):
        """Tải biểu đồ ngày"""
        # Xóa biểu đồ cũ
        for widget in self.daily_chart_frame.winfo_children():
            widget.destroy()
        
        # Tạo biểu đồ mới
        fig = self.report_system.chart_system.create_daily_revenue_chart()
        
        # Nhúng vào Tkinter
        canvas = FigureCanvasTkAgg(fig, self.daily_chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(expand=True, fill='both')
    
    def load_weekly_chart(self):
        """Tải biểu đồ tuần"""
        # Xóa biểu đồ cũ
        for widget in self.weekly_chart_frame.winfo_children():
            widget.destroy()
        
        try:
            start_date = datetime.strptime(self.weekly_start_var.get(), '%Y-%m-%d')
            fig = self.report_system.chart_system.create_weekly_revenue_chart(start_date)
            
            # Nhúng vào Tkinter
            canvas = FigureCanvasTkAgg(fig, self.weekly_chart_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(expand=True, fill='both')
        except ValueError:
            messagebox.showerror("Lỗi", "Vui lòng nhập ngày theo định dạng YYYY-MM-DD")
    
    def load_monthly_chart(self):
        """Tải biểu đồ tháng"""
        # Xóa biểu đồ cũ
        for widget in self.monthly_chart_frame.winfo_children():
            widget.destroy()
        
        try:
            month = int(self.month_var.get())
            year = int(self.year_var.get())
            fig = self.report_system.chart_system.create_monthly_revenue_chart(year, month)
            
            # Nhúng vào Tkinter
            canvas = FigureCanvasTkAgg(fig, self.monthly_chart_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(expand=True, fill='both')
        except ValueError:
            messagebox.showerror("Lỗi", "Vui lòng nhập tháng/năm hợp lệ!")
    
    def load_comparison_chart(self):
        """Tải biểu đồ so sánh"""
        # Xóa biểu đồ cũ
        for widget in self.comparison_chart_frame.winfo_children():
            widget.destroy()
        
        try:
            period1_start = self.period1_start_var.get()
            period1_end = self.period1_end_var.get()
            period2_start = self.period2_start_var.get()
            period2_end = self.period2_end_var.get()
            
            # Kiểm tra định dạng
            datetime.strptime(period1_start, '%Y-%m-%d')
            datetime.strptime(period1_end, '%Y-%m-%d')
            datetime.strptime(period2_start, '%Y-%m-%d')
            datetime.strptime(period2_end, '%Y-%m-%d')
            
            if period1_start > period1_end or period2_start > period2_end:
                messagebox.showerror("Lỗi", "Ngày bắt đầu phải nhỏ hơn ngày kết thúc!")
                return
            
            fig = self.report_system.chart_system.create_revenue_comparison_chart(
                period1_start, period1_end, period2_start, period2_end
            )
            
            # Nhúng vào Tkinter
            canvas = FigureCanvasTkAgg(fig, self.comparison_chart_frame)
            canvas.draw()
            canvas.get_tk_widget().pack(expand=True, fill='both')
            
        except ValueError:
            messagebox.showerror("Lỗi", "Vui lòng nhập ngày theo định dạng YYYY-MM-DD")
    
    def load_vehicle_chart(self):
        """Tải biểu đồ phân loại xe"""
        # Xóa biểu đồ cũ
        for widget in self.vehicle_chart_frame.winfo_children():
            widget.destroy()
        
        fig = self.report_system.chart_system.create_pie_chart_vehicle_types()
        
        # Nhúng vào Tkinter
        canvas = FigureCanvasTkAgg(fig, self.vehicle_chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(expand=True, fill='both')
    
    def load_utilization_chart(self):
        """Tải biểu đồ sử dụng chỗ đỗ"""
        # Xóa biểu đồ cũ
        for widget in self.utilization_chart_frame.winfo_children():
            widget.destroy()
        
        fig = self.report_system.chart_system.create_spot_utilization_chart()
        
        # Nhúng vào Tkinter
        canvas = FigureCanvasTkAgg(fig, self.utilization_chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(expand=True, fill='both')
    
    def export_current_tab(self):
        """Xuất dữ liệu tab hiện tại"""
        current_tab = self.notebook.index(self.notebook.select())
        
        if current_tab == 0:  # Hôm nay
            report = self.report_system.get_daily_report()
            data = [["Chỉ số", "Giá trị"]]
            for key, value in report.items():
                data.append([key, value])
            filename = f"daily_report_{datetime.now().strftime('%Y%m%d')}.csv"
            
        elif current_tab == 1:  # 7 ngày
            # Xuất dữ liệu 7 ngày
            data = [["Ngày", "Doanh thu (VND)"]]
            start_date = datetime.strptime(self.weekly_start_var.get(), '%Y-%m-%d')
            for i in range(7):
                date = (start_date + timedelta(days=i)).strftime('%Y-%m-%d')
                daily_data = self.report_system.get_daily_report(date)
                data.append([date, daily_data['daily_income']])
            filename = f"weekly_report_{start_date.strftime('%Y%m%d')}.csv"
            
        elif current_tab == 2:  # Tháng
            month = int(self.month_var.get())
            year = int(self.year_var.get())
            report = self.report_system.get_monthly_report(month, year)
            data = [["Chỉ số", "Giá trị"]]
            for key, value in report.items():
                if key != 'daily_data':
                    data.append([key, value])
            filename = f"monthly_report_{year}{month:02d}.csv"
            
        else:
            messagebox.showinfo("Thông báo", "Chức năng xuất cho tab này đang phát triển!")
            return
        
        # Xuất file
        if self.report_system.export_to_csv(data, filename):
            messagebox.showinfo("Thành công", f"✅ Đã xuất dữ liệu ra file:\n{filename}")
        else:
            messagebox.showerror("Lỗi", "❌ Không thể xuất dữ liệu!")
    
    def refresh_all(self):
        """Làm mới tất cả các tab"""
        # Làm mới báo cáo ngày
        self.load_daily_report()
        
        # Làm mới biểu đồ tuần
        self.load_weekly_chart()
        
        # Làm mới biểu đồ tháng
        self.load_monthly_chart()
        
        # Làm mới biểu đồ so sánh
        self.load_comparison_chart()
        
        # Làm mới biểu đồ phân loại xe
        self.load_vehicle_chart()
        
        # Làm mới biểu đồ sử dụng
        self.load_utilization_chart()
        
        messagebox.showinfo("Thành công", "🔄 Đã làm mới tất cả biểu đồ!")