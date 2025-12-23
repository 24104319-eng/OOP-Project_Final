import tkinter as tk
from tkinter import ttk, messagebox
import csv
import os
from datetime import datetime

class NotificationSystem:
    def __init__(self):
        self.notifications_file = "notifications.csv"
        self.setup_notifications_file()
    
    def setup_notifications_file(self):
        if not os.path.exists(self.notifications_file):
            with open(self.notifications_file, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow(['notification_id', 'username', 'message', 'timestamp', 'read_status'])
    
    def add_notification(self, username, message):
        notification_id = f"NOTIF{datetime.now().strftime('%Y%m%d%H%M%S')}"
        timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        try:
            with open(self.notifications_file, 'a', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow([notification_id, username, message, timestamp, 'unread'])
            return True
        except Exception as e:
            print(f"Lỗi thêm thông báo: {e}")
            return False
    
    def get_user_notifications(self, username, unread_only=False):
        try:
            notifications = []
            with open(self.notifications_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    # Hiển thị thông báo chung (driver) và thông báo riêng của user
                    if row['username'] == username or row['username'] == 'driver':
                        if unread_only and row['read_status'] == 'read':
                            continue
                        notifications.append(row)
        
        # Sắp xếp theo thời gian mới nhất
            notifications.sort(key=lambda x: x['timestamp'], reverse=True)
            return notifications
        except Exception as e:
            print(f"Lỗi đọc thông báo: {e}")
            return []
    
    def mark_as_read(self, notification_id):
        try:
            notifications = []
            with open(self.notifications_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                notifications = list(reader)
            
            for notif in notifications:
                if notif['notification_id'] == notification_id:
                    notif['read_status'] = 'read'
                    break
            
            with open(self.notifications_file, 'w', newline='', encoding='utf-8') as file:
                writer = csv.DictWriter(file, fieldnames=reader.fieldnames)
                writer.writeheader()
                writer.writerows(notifications)
            
            return True
        except Exception as e:
            print(f"Lỗi đánh dấu đã đọc: {e}")
            return False

class NotificationWindow:
    def __init__(self, parent, username):
        self.parent = parent
        self.username = username
        self.window = tk.Toplevel(parent)
        self.window.title("Thông Báo")
        self.window.geometry("600x400")
        
        self.notification_system = NotificationSystem()
        
        self.create_widgets()
        self.load_notifications()
    
    def create_widgets(self):
        # Main frame
        main_frame = tk.Frame(self.window, padx=20, pady=20)
        main_frame.pack(expand=True, fill='both')
        
        # Title
        title_label = tk.Label(main_frame, text="THÔNG BÁO CỦA BẠN", 
                              font=("Arial", 16, "bold"), fg="#2c3e50")
        title_label.pack(pady=10)
        
        # Notification list
        self.notification_frame = tk.Frame(main_frame)
        self.notification_frame.pack(expand=True, fill='both', pady=10)
        
        # Buttons frame
        button_frame = tk.Frame(main_frame)
        button_frame.pack(pady=10)
        
        refresh_btn = tk.Button(button_frame, text="Làm Mới", 
                               command=self.load_notifications,
                               bg="#3498db", fg="white", font=("Arial", 10, "bold"))
        refresh_btn.pack(side='left', padx=5)
        
        mark_all_read_btn = tk.Button(button_frame, text="Đánh Dấu Đã Đọc Tất Cả", 
                                     command=self.mark_all_as_read,
                                     bg="#27ae60", fg="white", font=("Arial", 10, "bold"))
        mark_all_read_btn.pack(side='left', padx=5)
    
    def load_notifications(self):
        # Clear existing notifications
        for widget in self.notification_frame.winfo_children():
            widget.destroy()
        
        # Get notifications
        notifications = self.notification_system.get_user_notifications(self.username)
        
        if not notifications:
            no_notif_label = tk.Label(self.notification_frame, text="Không có thông báo nào", 
                                     font=("Arial", 12), fg="gray")
            no_notif_label.pack(pady=20)
            return
        
        # Create scrollable frame
        canvas = tk.Canvas(self.notification_frame)
        scrollbar = ttk.Scrollbar(self.notification_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = ttk.Frame(canvas)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Add notifications
        for notif in notifications:
            self.create_notification_item(scrollable_frame, notif)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
    
    def create_notification_item(self, parent, notification):
        frame = tk.Frame(parent, relief='groove', bd=1, bg='white')
        frame.pack(fill='x', pady=2, padx=5)
        
        # Color based on read status
        bg_color = '#e8f4fd' if notification['read_status'] == 'unread' else 'white'
        frame.configure(bg=bg_color)
        
        message_label = tk.Label(frame, text=notification['message'], 
                                font=("Arial", 10), wraplength=500, justify='left',
                                bg=bg_color)
        message_label.pack(anchor='w', padx=10, pady=5)
        
        time_label = tk.Label(frame, text=notification['timestamp'], 
                             font=("Arial", 8), fg='gray', bg=bg_color)
        time_label.pack(anchor='w', padx=10, pady=(0, 5))
        
        # Mark as read button for unread notifications
        if notification['read_status'] == 'unread':
            def mark_read():
                self.notification_system.mark_as_read(notification['notification_id'])
                self.load_notifications()
            
            read_btn = tk.Button(frame, text="Đánh Dấu Đã Đọc", 
                               command=mark_read, font=("Arial", 8))
            read_btn.pack(anchor='e', padx=10, pady=(0, 5))
    
    def mark_all_as_read(self):
        notifications = self.notification_system.get_user_notifications(self.username, unread_only=True)
        for notif in notifications:
            self.notification_system.mark_as_read(notif['notification_id'])
        self.load_notifications()