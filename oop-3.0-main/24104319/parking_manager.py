import csv
import math
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, timedelta
import os

class ParkingManager:
    def __init__(self):
        self.parking_file = "parking_records.csv"
        self.parking_config_file = "parking_config.csv"
        self.setup_parking_files()
    
    def setup_parking_files(self):
        # Tạo file records nếu chưa tồn tại
        if not os.path.exists(self.parking_file):
            with open(self.parking_file, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(['ticket_id', 'license_plate', 'checkin_time', 'checkout_time', 
                               'parking_spot', 'total_cost', 'status', 'username'])
        
        # Tạo file config nếu chưa tồn tại
        if not os.path.exists(self.parking_config_file):
            with open(self.parking_config_file, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(['config_key', 'config_value'])
                # Giá mặc định
                writer.writerow(['price_per_hour', '5000'])
                writer.writerow(['price_per_day', '50000'])
                writer.writerow(['free_minutes', '15'])
                writer.writerow(['parking_spots', 'A1,A2,A3,B1,B2,B3,C1,C2,C3'])
    
    def generate_ticket_id(self):
        return f"TKT{datetime.now().strftime('%Y%m%d%H%M%S')}"
    
    def check_in_vehicle(self, license_plate, username, parking_spot):
        ticket_id = self.generate_ticket_id()
        checkin_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        record = [ticket_id, license_plate, checkin_time, '', parking_spot, '0', 'checked_in', username]
        
        try:
            with open(self.parking_file, 'a', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(record)
            
            return ticket_id
        except Exception as e:
            print(f"Lỗi khi check-in: {e}")
            return None
    
    def check_out_vehicle(self, ticket_id):
        try:
            records = []
            updated_record = None
            
            with open(self.parking_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                records = list(reader)
            
            for record in records:
                if record['ticket_id'] == ticket_id and record['status'] == 'checked_in':
                    checkout_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                    total_cost = self.calculate_cost(record['checkin_time'], checkout_time)
                    
                    record['checkout_time'] = checkout_time
                    record['total_cost'] = str(total_cost)
                    record['status'] = 'checked_out'
                    updated_record = record
                    break
            
            if updated_record:
                with open(self.parking_file, 'w', newline='', encoding='utf-8') as file:
                    writer = csv.DictWriter(file, fieldnames=reader.fieldnames)
                    writer.writeheader()
                    writer.writerows(records)
                
                return updated_record
            
            return None
        except Exception as e:
            print(f"Lỗi khi check-out: {e}")
            return None
    
    def calculate_cost(self, checkin_time_str, checkout_time_str):
        """Tính chi phí gửi xe"""
        try:
            # Đọc cấu hình giá
            config = self.get_parking_config()
            price_per_hour = float(config.get('price_per_hour', 5000))
            price_per_day = float(config.get('price_per_day', 50000))
            free_minutes = int(config.get('free_minutes', 15))
            
            checkin_time = datetime.strptime(checkin_time_str, '%Y-%m-%d %H:%M:%S')
            checkout_time = datetime.strptime(checkout_time_str, '%Y-%m-%d %H:%M:%S')
            
            duration = checkout_time - checkin_time
            total_minutes = duration.total_seconds() / 60
            
            # Miễn phí nếu dưới free_minutes
            if total_minutes <= free_minutes:
                return 0
            
            total_hours = total_minutes / 60
            
            # Tính theo ngày nếu trên 24 giờ
            if total_hours >= 24:
                days = int(total_hours // 24)
                remaining_hours = total_hours % 24
                cost = days * price_per_day
                
                # Làm tròn giờ lên cho phần còn lại
                if remaining_hours > 0:
                    cost += math.ceil(remaining_hours) * price_per_hour
            else:
                # Làm tròn giờ lên
                cost = math.ceil(total_hours) * price_per_hour
            
            return int(cost)
        except Exception as e:
            print(f"Lỗi tính tiền: {e}")
            return 0
        
    def get_parking_config(self):
        config = {}
        try:
            with open(self.parking_config_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    config[row['config_key']] = row['config_value']
        except Exception as e:
            print(f"Lỗi đọc config: {e}")
        return config
    
    def update_parking_config(self, key, value):
        try:
            configs = []
            updated = False
            
            with open(self.parking_config_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                configs = list(reader)
            
            for config in configs:
                if config['config_key'] == key:
                    config['config_value'] = value
                    updated = True
                    break
            
            if not updated:
                configs.append({'config_key': key, 'config_value': value})
            
            with open(self.parking_config_file, 'w', newline='', encoding='utf-8') as file:
                writer = csv.DictWriter(file, fieldnames=['config_key', 'config_value'])
                writer.writeheader()
                writer.writerows(configs)
            
            return True
        except Exception as e:
            print(f"Lỗi cập nhật config: {e}")
            return False
    
    def get_available_spots(self):
        config = self.get_parking_config()
        all_spots = config.get('parking_spots', '').split(',')
        
        # Lấy các spot đang được sử dụng
        occupied_spots = set()
        try:
            with open(self.parking_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    if row['status'] == 'checked_in':
                        occupied_spots.add(row['parking_spot'])
        except Exception as e:
            print(f"Lỗi đọc spots: {e}")
        
        available_spots = [spot for spot in all_spots if spot not in occupied_spots]
        return available_spots
    
    def get_current_parking_cost(self, ticket_id):
        """Tính chi phí hiện tại cho xe đang gửi"""
        try:
            with open(self.parking_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    if row['ticket_id'] == ticket_id and row['status'] == 'checked_in':
                        try:
                            current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
                            cost = self.calculate_cost(row['checkin_time'], current_time)
                            return f"{cost:,} VND"  # Format với dấu phân cách
                        except Exception as e:
                            print(f"Lỗi tính cost cho {ticket_id}: {e}")
                            return "0 VND"
        except Exception as e:
            print(f"Lỗi đọc file tính cost: {e}")
        return "0 VND"
    def get_username_by_license_plate(self, license_plate):
        """Tìm username dựa trên biển số xe"""
        try:
            with open("users.csv", 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    if row['license_plate'] == license_plate and row['role'] == 'driver':
                        return row['username']
        except Exception as e:
            print(f"Lỗi tìm username: {e}")
        return None
    def get_user_parking_history(self, username):
        try:
            history = []
        # Lấy biển số xe của user
            user_license_plate = self.get_license_plate_by_username(username)
        
            with open(self.parking_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                # Hiển thị cả xe của user và xe được check-in bởi user
                    if row['username'] == username or row['license_plate'] == user_license_plate:
                        history.append(row)
            return history
        except Exception as e:
            print(f"Lỗi đọc lịch sử: {e}")
            return []
        
    def get_license_plate_by_username(self, username):
        """Lấy biển số xe dựa trên username"""
        try:
            with open("users.csv", 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    if row['username'] == username and row['role'] == 'driver':
                        return row['license_plate']
        except Exception as e:
            print(f"Lỗi lấy biển số xe: {e}")
        return ""
    # parking_manager.py - Sửa phương thức get_active_parking
    def get_active_parking(self, username):
        """Lấy xe đang gửi của user (cả xe được check-in hộ)"""
        try:
            active = []
        
            # Lấy biển số xe của driver
            user_license_plate = self.get_license_plate_by_username(username)
        
            with open(self.parking_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    # Hiển thị cả xe của user và xe được check-in bởi user
                    if (row['username'] == username and row['status'] == 'checked_in') or \
                        (row['license_plate'] == user_license_plate and row['status'] == 'checked_in'):
                        active.append(row)
            return active
        except Exception as e:
            print(f"Lỗi đọc parking active: {e}")
            return []
    def format_currency(self, amount):
        """Format số tiền với dấu phân cách"""
        try:
            return f"{int(float(amount)):,} VND"
        except:
            return f"{amount} VND"