import flet as ft
import sqlite3

# =========================
# DATABASE
# =========================

conn = sqlite3.connect("tasks.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS tasks(
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    task TEXT NOT NULL,
    completed INTEGER DEFAULT 0
)
""")
conn.commit()


# =========================
# APP
# =========================

def main(page: ft.Page):
    page.title = "Study Planner Pro"
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 15
    page.scroll = ft.ScrollMode.AUTO
    page.window_width = 400
    page.window_height = 800

    # -------------------------
    # UI ELEMENTS
    # -------------------------

    task_input = ft.TextField(
        hint_text="Add a study task...",
        border_radius=15,
        expand=True,
    )

    task_list = ft.Column(spacing=10)

    progress_text = ft.Text(
        size=16,
        weight=ft.FontWeight.BOLD
    )

    # -------------------------
    # LOAD TASKS
    # -------------------------

    def load_tasks():
        task_list.controls.clear()

        cursor.execute("SELECT * FROM tasks")
        tasks = cursor.fetchall()

        total = len(tasks)
        completed_count = sum(task[2] for task in tasks)

        if total == 0:
            progress_text.value = "No tasks yet"
        else:
            percent = int((completed_count / total) * 100)
            progress_text.value = (
                f"Completed {completed_count}/{total} Tasks ({percent}%)"
            )

        for task_id, task_name, completed in tasks:

            checkbox = ft.Checkbox(
                value=bool(completed),
                label=task_name,
                expand=True,
            )

            def update_status(e, id=task_id):
                cursor.execute(
                    "UPDATE tasks SET completed=? WHERE id=?",
                    (1 if e.control.value else 0, id),
                )
                conn.commit()
                load_tasks()

            checkbox.on_change = update_status

            delete_btn = ft.IconButton(
                icon=ft.Icons.DELETE_OUTLINE,
                tooltip="Delete Task",
            )

            def delete_task(e, id=task_id):
                cursor.execute(
                    "DELETE FROM tasks WHERE id=?",
                    (id,),
                )
                conn.commit()
                load_tasks()

            delete_btn.on_click = delete_task

            card = ft.Card(
                content=ft.Container(
                    padding=15,
                    content=ft.Row(
                        [
                            checkbox,
                            delete_btn,
                        ],
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    ),
                )
            )

            task_list.controls.append(card)

        page.update()

    # -------------------------
    # ADD TASK
    # -------------------------

    def add_task(e):
        if task_input.value.strip():

            cursor.execute(
                "INSERT INTO tasks(task) VALUES(?)",
                (task_input.value.strip(),),
            )

            conn.commit()

            task_input.value = ""

            load_tasks()

    add_btn = ft.FilledButton(
        "Add",
        icon=ft.Icons.ADD,
        on_click=add_task,
    )

    # -------------------------
    # HEADER
    # -------------------------

    header = ft.Container(
        content=ft.Column(
            [
                ft.Text(
                    "📚 Study Planner Pro",
                    size=30,
                    weight=ft.FontWeight.BOLD,
                ),
                ft.Text(
                    "Stay organized and productive",
                    size=14,
                ),
            ]
        ),
        padding=10,
    )

    # -------------------------
    # STATS CARD
    # -------------------------

    stats_card = ft.Card(
        content=ft.Container(
            padding=20,
            content=ft.Column(
                [
                    ft.Text(
                        "Your Progress",
                        size=20,
                        weight=ft.FontWeight.BOLD,
                    ),
                    progress_text,
                ]
            ),
        )
    )

    # -------------------------
    # PAGE CONTENT
    # -------------------------

    page.add(
        header,
        stats_card,
        ft.Row(
            [
                task_input,
                add_btn,
            ]
        ),
        ft.Divider(),
        task_list,
    )

    load_tasks()


ft.app(main)