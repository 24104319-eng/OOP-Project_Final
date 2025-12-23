# notification_management.py - Quản lý thông báo cho manager

import tkinter as tk
from tkinter import ttk, messagebox
import csv
from datetime import datetime

class NotificationManagementWindow:
    def __init__(self, parent, notification_system):
        self.parent = parent
        self.notification_system = notification_system
        
        self.window = tk.Toplevel(parent)
        self.window.title("Quản Lý Thông Báo - Manager")
        self.window.geometry("900x600")
        self.window.transient(parent)
        
        self.create_widgets()
        self.load_all_notifications()
    
    def create_widgets(self):
        # Main frame
        main_frame = tk.Frame(self.window, padx=20, pady=20)
        main_frame.pack(expand=True, fill='both')
        
        # Tiêu đề
        title_label = tk.Label(main_frame, text="🔔 QUẢN LÝ THÔNG BÁO HỆ THỐNG", 
                              font=("Arial", 16, "bold"), fg="#2c3e50")
        title_label.pack(pady=10)
        
        # Filter frame
        filter_frame = tk.Frame(main_frame)
        filter_frame.pack(fill='x', pady=10)
        
        tk.Label(filter_frame, text="Lọc theo:").pack(side='left', padx=5)
        
        self.filter_var = tk.StringVar(value="all")
        tk.Radiobutton(filter_frame, text="Tất cả", variable=self.filter_var, 
                      value="all", command=self.load_all_notifications).pack(side='left', padx=5)
        tk.Radiobutton(filter_frame, text="Chưa đọc", variable=self.filter_var, 
                      value="unread", command=self.load_all_notifications).pack(side='left', padx=5)
        tk.Radiobutton(filter_frame, text="Đã đọc", variable=self.filter_var, 
                      value="read", command=self.load_all_notifications).pack(side='left', padx=5)
        
        # Treeview cho thông báo
        columns = ('notification_id', 'username', 'message', 'timestamp', 'read_status')
        self.notification_tree = ttk.Treeview(main_frame, columns=columns, show='headings', height=20)
        
        self.notification_tree.heading('notification_id', text='Mã thông báo')
        self.notification_tree.heading('username', text='Người nhận')
        self.notification_tree.heading('message', text='Nội dung')
        self.notification_tree.heading('timestamp', text='Thời gian')
        self.notification_tree.heading('read_status', text='Trạng thái')
        
        self.notification_tree.column('notification_id', width=120)
        self.notification_tree.column('username', width=100)
        self.notification_tree.column('message', width=300)
        self.notification_tree.column('timestamp', width=150)
        self.notification_tree.column('read_status', width=100)
        
        scrollbar = ttk.Scrollbar(main_frame, orient="vertical", command=self.notification_tree.yview)
        self.notification_tree.configure(yscrollcommand=scrollbar.set)
        
        self.notification_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Button frame
        button_frame = tk.Frame(main_frame)
        button_frame.pack(pady=10)
        
        mark_read_btn = tk.Button(button_frame, text="Đánh dấu đã đọc", 
                                 command=self.mark_as_read,
                                 bg="#27ae60", fg="white")
        mark_read_btn.pack(side='left', padx=5)
        
        delete_btn = tk.Button(button_frame, text="Xóa thông báo", 
                              command=self.delete_notification,
                              bg="#e74c3c", fg="white")
        delete_btn.pack(side='left', padx=5)
        
        refresh_btn = tk.Button(button_frame, text="Làm mới", 
                               command=self.load_all_notifications,
                               bg="#3498db", fg="white")
        refresh_btn.pack(side='left', padx=5)
        
        send_btn = tk.Button(button_frame, text="Gửi thông báo", 
                            command=self.send_notification,
                            bg="#9b59b6", fg="white")
        send_btn.pack(side='left', padx=5)
    
    def load_all_notifications(self):
        """Tải tất cả thông báo"""
        # Xóa dữ liệu cũ
        for item in self.notification_tree.get_children():
            self.notification_tree.delete(item)
        
        try:
            notifications = []
            with open(self.notification_system.notifications_file, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    notifications.append(row)
            
            # Lọc theo trạng thái
            filter_status = self.filter_var.get()
            filtered_notifications = []
            for notif in notifications:
                if filter_status == "all" or notif['read_status'] == filter_status:
                    filtered_notifications.append(notif)
            
            # Sắp xếp theo thời gian (mới nhất trước)
            filtered_notifications.sort(key=lambda x: x['timestamp'], reverse=True)
            
            # Thêm vào treeview
            for notif in filtered_notifications:
                status_text = "✅ Đã đọc" if notif['read_status'] == 'read' else "❌ Chưa đọc"
                self.notification_tree.insert('', 'end', values=(
                    notif['notification_id'],
                    notif['username'],
                    notif['message'][:50] + "..." if len(notif['message']) > 50 else notif['message'],
                    notif['timestamp'],
                    status_text
                ))
        
        except Exception as e:
            print(f"Lỗi tải thông báo: {e}")
    
    def mark_as_read(self):
        """Đánh dấu đã đọc"""
        selected = self.notification_tree.selection()
        if not selected:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn thông báo!")
            return
        
        for item in selected:
            notif_id = self.notification_tree.item(item)['values'][0]
            self.notification_system.mark_as_read(notif_id)
        
        messagebox.showinfo("Thành công", "Đã đánh dấu đã đọc!")
        self.load_all_notifications()
    
    def delete_notification(self):
        """Xóa thông báo"""
        selected = self.notification_tree.selection()
        if not selected:
            messagebox.showwarning("Cảnh báo", "Vui lòng chọn thông báo!")
            return
        
        if messagebox.askyesno("Xác nhận", "Bạn có chắc chắn muốn xóa thông báo này?"):
            # Thực hiện xóa
            messagebox.showinfo("Thông báo", "Chức năng xóa đang phát triển!")
    
    def send_notification(self):
        """Gửi thông báo mới"""
        # Tạo cửa sổ gửi thông báo
        send_window = tk.Toplevel(self.window)
        send_window.title("Gửi Thông Báo")
        send_window.geometry("500x300")
        
        tk.Label(send_window, text="Gửi Thông Báo Cho:", font=("Arial", 12, "bold")).pack(pady=10)
        
        # Chọn người nhận
        recipient_frame = tk.Frame(send_window)
        recipient_frame.pack(pady=10)
        
        self.recipient_var = tk.StringVar(value="all")
        tk.Radiobutton(recipient_frame, text="Tất cả driver", variable=self.recipient_var, 
                      value="driver").pack(side='left', padx=10)
        tk.Radiobutton(recipient_frame, text="Tất cả staff", variable=self.recipient_var, 
                      value="staff").pack(side='left', padx=10)
        tk.Radiobutton(recipient_frame, text="Người dùng cụ thể", variable=self.recipient_var, 
                      value="specific").pack(side='left', padx=10)
        
        # Username cụ thể
        tk.Label(send_window, text="Username (nếu chọn cụ thể):").pack(pady=5)
        self.specific_user_entry = tk.Entry(send_window, width=30)
        self.specific_user_entry.pack(pady=5)
        
        # Nội dung
        tk.Label(send_window, text="Nội dung thông báo:").pack(pady=5)
        self.message_text = tk.Text(send_window, height=5, width=50)
        self.message_text.pack(pady=5)
        
        # Nút gửi
        send_btn = tk.Button(send_window, text="Gửi Thông Báo", 
                            command=lambda: self.process_send_notification(send_window),
                            bg="#27ae60", fg="white")
        send_btn.pack(pady=10)
    
    def process_send_notification(self, window):
        """Xử lý gửi thông báo"""
        recipient_type = self.recipient_var.get()
        message = self.message_text.get("1.0", tk.END).strip()
        
        if not message:
            messagebox.showerror("Lỗi", "Vui lòng nhập nội dung thông báo!")
            return
        
        if recipient_type == "specific":
            username = self.specific_user_entry.get().strip()
            if not username:
                messagebox.showerror("Lỗi", "Vui lòng nhập username!")
                return
            self.notification_system.add_notification(username, message)
        else:
            self.notification_system.add_notification(recipient_type, message)
        
        messagebox.showinfo("Thành công", "Đã gửi thông báo!")
        window.destroy()
        self.load_all_notifications()