import flet as ft
import time
import threading
import json
import os
from datetime import date

DATA_FILE = "water_data.json"

def load_data():
    today_str = str(date.today())
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if data.get("date") == today_str:
                    return data.get("water", 0)
        except Exception:
            pass
    return 0

def save_data(water_amount):
    data = {
        "date": str(date.today()),
        "water": water_amount
    }
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=4)

def main(page: ft.Page):
    page.title = "مُذكّر شرب الماء - 4 لتر"
    page.theme_mode = ft.ThemeMode.DARK
    page.rtl = True
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.vertical_alignment = ft.MainAxisAlignment.CENTER

    daily_goal = 4000
    current_water = load_data()
    reminder_active = False

    status_color = ft.Colors.GREEN_400 if current_water >= daily_goal else ft.Colors.BLUE_300
    status_text = ft.Text(f"{current_water} / {daily_goal} مل", size=30, weight=ft.FontWeight.BOLD, color=status_color)
    progress_bar = ft.ProgressBar(width=300, value=current_water / daily_goal, color=ft.Colors.BLUE_400, bgcolor=ft.Colors.GREY_800)
    reminder_status = ft.Text("التذكير التلقائي: متوقف", color=ft.Colors.RED_300, size=16)

    def show_message(msg, color=ft.Colors.BLUE_700):
        snack = ft.SnackBar(ft.Text(msg, size=16), bgcolor=color)
        page.overlay.append(snack)
        snack.open = True
        page.update()

    def add_water(amount):
        nonlocal current_water
        current_water += amount
        if current_water > daily_goal:
            current_water = daily_goal
        
        save_data(current_water)
        
        status_text.value = f"{current_water} / {daily_goal} مل"
        progress_bar.value = current_water / daily_goal
        
        if current_water == daily_goal:
            status_text.color = ft.Colors.GREEN_400
            show_message("ممتاز! أكملت هدفك اليومي (4 لتر) بنجاح!", ft.Colors.GREEN_700)
        
        page.update()

    def reset_water(e):
        nonlocal current_water
        current_water = 0
        save_data(0)
        status_text.value = "0 / 4000 مل"
        status_text.color = ft.Colors.BLUE_300
        progress_bar.value = 0
        page.update()

    def reminder_loop():
        while reminder_active:
            time.sleep(3600)
            if reminder_active:
                show_message(f"⏰ حان وقت شرب الماء! المتبقي: {daily_goal - current_water} مل")

    reminder_btn = ft.Button(content=ft.Text("تفعيل التذكير كل ساعة"), on_click=lambda e: toggle_reminder(e))

    def toggle_reminder(e):
        nonlocal reminder_active
        reminder_active = not reminder_active
        if reminder_active:
            reminder_status.value = "التذكير التلقائي: يعمل (كل ساعة)"
            reminder_status.color = ft.Colors.GREEN_300
            reminder_btn.content = ft.Text("إيقاف التذكير")
            show_message("تم تفعيل التنبيه كل ساعة 💧", ft.Colors.GREEN_700)
            threading.Thread(target=reminder_loop, daemon=True).start()
        else:
            reminder_status.value = "التذكير التلقائي: متوقف"
            reminder_status.color = ft.Colors.RED_300
            reminder_btn.content = ft.Text("تفعيل التذكير كل ساعة")
        page.update()

    page.add(
        ft.Column(
            [
                ft.Icon(ft.Icons.WATER_DROP, size=70, color=ft.Colors.BLUE_400),
                ft.Text("هدفك اليومي: 4 لتر", size=22, weight=ft.FontWeight.BOLD),
                status_text,
                progress_bar,
                ft.Divider(height=25, color=ft.Colors.TRANSPARENT),
                ft.Text("إضافة كمية سريعة:", size=16),
                ft.Row(
                    [
                        ft.Button(content=ft.Text("+250 مل (كوب)"), on_click=lambda _: add_water(250)),
                        ft.Button(content=ft.Text("+500 مل (علبة)"), on_click=lambda _: add_water(500)),
                    ],
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
                ft.Button(content=ft.Text("+1000 مل (لتر كامل)"), on_click=lambda _: add_water(1000)),
                ft.Divider(height=25, color=ft.Colors.TRANSPARENT),
                reminder_status,
                reminder_btn,
                ft.TextButton(content=ft.Text("تصفير العداد (يوم جديد)"), on_click=reset_water),
            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        )
    )

ft.run(main, view=ft.AppView.WEB_BROWSER, port=8550, host="0.0.0.0")