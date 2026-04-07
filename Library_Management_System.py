from tkinter import *
from tkinter import ttk, messagebox
import psycopg2

# ---------------- DATABASE ----------------
conn = psycopg2.connect(
    host="localhost",
    database="library",
    user="postgres",
    password="sql"
)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    student_id SERIAL PRIMARY KEY,
    student_name VARCHAR(100) UNIQUE,
    password TEXT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS books (
    id SERIAL PRIMARY KEY,
    book_id VARCHAR(20) UNIQUE,
    title VARCHAR(100),
    author VARCHAR(100),
    quantity INT
)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS issued_books (
    id SERIAL PRIMARY KEY,
    book_id VARCHAR(20),
    student_name VARCHAR(100)
)
""")

conn.commit()

# ---------------- LIBRARY SYSTEM ----------------
def open_library(role="student", student_name=""):
    lib = Tk()
    lib.title("Library Management System")
    lib.geometry("1000x700")
    lib.configure(bg="#0f172a")
    lib.grid_columnconfigure(0, weight=1)
    lib.grid_columnconfigure(1, weight=1)

    book_id = StringVar()
    title = StringVar()
    author = StringVar()
    qty = StringVar()
    search_var = StringVar()
    student_var = StringVar()
    return_student = StringVar(value=student_name)

    # -------- COMMON FUNCTIONS --------
    def show_books():
        tree.delete(*tree.get_children())
        cursor.execute("SELECT * FROM books")
        for row in cursor.fetchall():
            tree.insert("", END, values=row)

    def search_books():
        tree.delete(*tree.get_children())
        cursor.execute(
            "SELECT * FROM books WHERE title ILIKE %s OR author ILIKE %s",
            ('%' + search_var.get() + '%', '%' + search_var.get() + '%')
        )
        for row in cursor.fetchall():
            tree.insert("", END, values=row)

    def select_book(event):
        data = tree.item(tree.focus(), "values")
        if data:
            book_id.set(data[1])
            title.set(data[2])
            author.set(data[3])
            qty.set(data[4])

    # -------- ADMIN --------
    def add_book():
        cursor.execute(
            "INSERT INTO books VALUES (DEFAULT,%s,%s,%s,%s)",
            (book_id.get(), title.get(), author.get(), int(qty.get()))
        )
        conn.commit()
        show_books()

    def update_book():
        cursor.execute(
            "UPDATE books SET title=%s, author=%s, quantity=%s WHERE book_id=%s",
            (title.get(), author.get(), int(qty.get()), book_id.get())
        )
        conn.commit()
        show_books()

    def delete_book():
        cursor.execute("DELETE FROM books WHERE book_id=%s", (book_id.get(),))
        conn.commit()
        show_books()

    def issue_book():
        cursor.execute("SELECT quantity FROM books WHERE book_id=%s", (book_id.get(),))
        result = cursor.fetchone()

        if result and result[0] > 0:
            cursor.execute(
                "INSERT INTO issued_books (book_id, student_name) VALUES (%s,%s)",
                (book_id.get(), student_var.get())
            )
            cursor.execute(
                "UPDATE books SET quantity = quantity - 1 WHERE book_id=%s",
                (book_id.get(),)
            )
            conn.commit()
            show_books()
            messagebox.showinfo("Success", "Book Issued")
        else:
            messagebox.showerror("Error", "Not Available")

    # -------- STUDENT --------
    def return_book():
        cursor.execute(
            "SELECT * FROM issued_books WHERE book_id=%s AND student_name=%s",
            (book_id.get(), return_student.get())
        )
        if not cursor.fetchone():
            messagebox.showerror("Error", "Not issued by you")
            return

        cursor.execute(
            "DELETE FROM issued_books WHERE book_id=%s AND student_name=%s",
            (book_id.get(), return_student.get())
        )
        cursor.execute(
            "UPDATE books SET quantity = quantity + 1 WHERE book_id=%s",
            (book_id.get(),)
        )
        conn.commit()
        show_books()
        messagebox.showinfo("Success", "Book Returned")

    # -------- UI --------
    label_style = {"bg": "#0f172a", "fg": "#e2e8f0", "font": ("Arial", 11, "bold")}
    entry_style = {"bg": "#1e293b", "fg": "white", "insertbackground": "white"}

        Label(lib, text="Library Management System", bg="#0f172a", fg="white",
                    font=("Arial", 16, "bold")).grid(
                row=0, column=0, columnspan=2, padx=10, pady=(10, 4)
        )

    dashboard_title = "Admin Dashboard" if role == "admin" else "Student Dashboard"
    Label(lib, text=dashboard_title, bg="#0f172a", fg="white", font=("Arial", 12, "bold")).grid(
        row=1, column=0, columnspan=2, padx=10, pady=(0, 8)
    )

    search_frame = Frame(lib, bg="#0f172a")
    search_frame.grid(row=2, column=0, columnspan=2, padx=10, pady=6, sticky="ew")
    search_frame.grid_columnconfigure(1, weight=1)
    Label(search_frame, text="Search", **label_style).grid(row=0, column=0, padx=6, pady=4, sticky="w")
    Entry(search_frame, textvariable=search_var, **entry_style).grid(row=0, column=1, padx=6, pady=4, sticky="ew")
    Button(search_frame, text="Search", bg="#06b6d4", fg="white", command=search_books).grid(
        row=1, column=0, padx=6, pady=4, sticky="ew"
    )
    Button(search_frame, text="Show All", bg="#64748b", fg="white", command=show_books).grid(
        row=1, column=1, padx=6, pady=4, sticky="ew"
    )

    details_frame = Frame(lib, bg="#0f172a")
    details_frame.grid(row=3, column=0, columnspan=2, padx=10, pady=6, sticky="ew")
    details_frame.grid_columnconfigure(1, weight=1)
    Label(details_frame, text="Book Details", **label_style).grid(row=0, column=0, columnspan=2, sticky="w")
    Label(details_frame, text="Book ID", **label_style).grid(row=1, column=0, padx=6, pady=4, sticky="w")
    Entry(details_frame, textvariable=book_id, **entry_style).grid(row=1, column=1, padx=6, pady=4, sticky="ew")
    Label(details_frame, text="Title", **label_style).grid(row=2, column=0, padx=6, pady=4, sticky="w")
    Entry(details_frame, textvariable=title, **entry_style).grid(row=2, column=1, padx=6, pady=4, sticky="ew")
    Label(details_frame, text="Author", **label_style).grid(row=3, column=0, padx=6, pady=4, sticky="w")
    Entry(details_frame, textvariable=author, **entry_style).grid(row=3, column=1, padx=6, pady=4, sticky="ew")
    Label(details_frame, text="Quantity", **label_style).grid(row=4, column=0, padx=6, pady=4, sticky="w")
    Entry(details_frame, textvariable=qty, **entry_style).grid(row=4, column=1, padx=6, pady=4, sticky="ew")

    if role == "admin":
        actions_frame = Frame(lib, bg="#0f172a")
        actions_frame.grid(row=4, column=0, columnspan=2, padx=10, pady=6, sticky="ew")
        actions_frame.grid_columnconfigure(1, weight=1)
        Label(actions_frame, text="Actions", **label_style).grid(row=0, column=0, columnspan=2, sticky="w")
        Button(actions_frame, text="Add", bg="#22c55e", fg="white", command=add_book).grid(
            row=1, column=0, padx=6, pady=4, sticky="ew"
        )
        Button(actions_frame, text="Update", bg="#f59e0b", fg="white", command=update_book).grid(
            row=1, column=1, padx=6, pady=4, sticky="ew"
        )
        Button(actions_frame, text="Delete", bg="#ef4444", fg="white", command=delete_book).grid(
            row=2, column=0, padx=6, pady=4, sticky="ew"
        )

        issue_frame = Frame(lib, bg="#0f172a")
        issue_frame.grid(row=5, column=0, columnspan=2, padx=10, pady=6, sticky="ew")
        issue_frame.grid_columnconfigure(1, weight=1)
        Label(issue_frame, text="Issue Book", **label_style).grid(row=0, column=0, columnspan=2, sticky="w")
        Label(issue_frame, text="Student Name", **label_style).grid(row=1, column=0, padx=6, pady=4, sticky="w")
        Entry(issue_frame, textvariable=student_var, **entry_style).grid(row=1, column=1, padx=6, pady=4, sticky="ew")
        Button(issue_frame, text="Issue Book", bg="#3b82f6", fg="white", command=issue_book).grid(
            row=2, column=0, columnspan=2, padx=6, pady=4, sticky="ew"
        )

    if role == "student":
        return_frame = Frame(lib, bg="#0f172a")
        return_frame.grid(row=4, column=0, columnspan=2, padx=10, pady=6, sticky="ew")
        return_frame.grid_columnconfigure(0, weight=1)
        Label(return_frame, text="Return Book", **label_style).grid(row=0, column=0, sticky="w")
        Button(return_frame, text="Return Book", bg="#a855f7", fg="white", command=return_book).grid(
            row=1, column=0, padx=6, pady=4, sticky="ew"
        )

    # Table Style
    style = ttk.Style()
    style.theme_use("default")
    style.configure("Treeview",
                    background="#1e293b",
                    foreground="white",
                    rowheight=25,
                    fieldbackground="#1e293b")
    style.configure("Treeview.Heading",
                    background="#334155",
                    foreground="white",
                    font=("Arial", 11, "bold"))

    tree = ttk.Treeview(lib, columns=("ID","BookID","Title","Author","Qty"), show='headings')
    for col in ("ID","BookID","Title","Author","Qty"):
        tree.heading(col, text=col)

    tree.grid(row=0, column=3, rowspan=13, padx=20, pady=8)
    tree.bind("<ButtonRelease-1>", select_book)

    show_books()
    lib.mainloop()

# ---------------- LOGIN ----------------
def open_admin_login():
    admin_win = Toplevel(root)
    admin_win.title("Admin Login")
    admin_win.geometry("350x260")
    admin_win.configure(bg="#1e1e2f")
    admin_win.grab_set()

    user_var = StringVar()
    pass_var = StringVar()

    def admin_login():
        username = user_var.get()
        password = pass_var.get()

        if username != "admin":
            messagebox.showerror("Error", "Incorrect Username")
        elif password != "admin1234":
            messagebox.showerror("Error", "Incorrect Password")
        else:
            messagebox.showinfo("Success", "Login Successful")
            admin_win.destroy()
            root.destroy()
            open_library(role="admin")

    Label(admin_win, text="Admin Login", font=("Arial", 16), bg="#1e1e2f", fg="white").pack(pady=15)
    Label(admin_win, text="Username", bg="#1e1e2f", fg="white").pack()
    Entry(admin_win, textvariable=user_var).pack()
    Label(admin_win, text="Password", bg="#1e1e2f", fg="white").pack()
    Entry(admin_win, textvariable=pass_var, show="*").pack()
    Button(admin_win, text="Login", bg="#4CAF50", fg="white", command=admin_login).pack(pady=10)


def open_student_login():
    student_win = Toplevel(root)
    student_win.title("Student Login")
    student_win.geometry("350x280")
    student_win.configure(bg="#1e1e2f")
    student_win.grab_set()

    student_var = StringVar()
    pass_var = StringVar()

    def student_login():
        name = student_var.get().strip()
        password = pass_var.get()
        if name == "" or password == "":
            messagebox.showerror("Error", "All fields are required")
            return
        cursor.execute(
            "SELECT password FROM students WHERE student_name=%s",
            (name,)
        )
        result = cursor.fetchone()
        if not result:
            messagebox.showerror("Error", "Student not found")
            return
        if password != result[0]:
            messagebox.showerror("Error", "Incorrect password")
            return
        messagebox.showinfo("Success", "Login Successful")
        student_win.destroy()
        root.destroy()
        open_library(role="student", student_name=name)

    def open_student_signup():
        signup_win = Toplevel(student_win)
        signup_win.title("Student Sign Up")
        signup_win.geometry("350x300")
        signup_win.configure(bg="#1e1e2f")
        signup_win.grab_set()

        new_student_var = StringVar()
        new_pass_var = StringVar()
        confirm_var = StringVar()

        def student_signup():
            name = new_student_var.get().strip()
            password = new_pass_var.get()
            confirm = confirm_var.get()

            if name == "" or password == "" or confirm == "":
                messagebox.showerror("Error", "All fields are required")
                return
            if password != confirm:
                messagebox.showerror("Error", "Passwords do not match")
                return
            try:
                cursor.execute(
                    "INSERT INTO students (student_name, password) VALUES (%s,%s)",
                    (name, password)
                )
                conn.commit()
            except:
                conn.rollback()
                messagebox.showerror("Error", "Student already exists")
                return
            messagebox.showinfo("Success", "Account created")
            signup_win.destroy()

        Label(signup_win, text="Student Sign Up", font=("Arial", 16), bg="#1e1e2f", fg="white").pack(pady=15)
        Label(signup_win, text="Student Name", bg="#1e1e2f", fg="white").pack()
        Entry(signup_win, textvariable=new_student_var).pack()
        Label(signup_win, text="Password", bg="#1e1e2f", fg="white").pack()
        Entry(signup_win, textvariable=new_pass_var, show="*").pack()
        Label(signup_win, text="Confirm Password", bg="#1e1e2f", fg="white").pack()
        Entry(signup_win, textvariable=confirm_var, show="*").pack()
        Button(signup_win, text="Create Account", bg="#4CAF50", fg="white", command=student_signup).pack(pady=10)

    Label(student_win, text="Student Login", font=("Arial", 16), bg="#1e1e2f", fg="white").pack(pady=15)
    Label(student_win, text="Student Name", bg="#1e1e2f", fg="white").pack()
    Entry(student_win, textvariable=student_var).pack()
    Label(student_win, text="Password", bg="#1e1e2f", fg="white").pack()
    Entry(student_win, textvariable=pass_var, show="*").pack()
    Button(student_win, text="Login", bg="#4CAF50", fg="white", command=student_login).pack(pady=10)
    Button(student_win, text="Student Sign Up", bg="#3b82f6", fg="white", command=open_student_signup).pack(pady=5)


root = Tk()
root.title("Access")
root.geometry("350x260")
root.configure(bg="#0f172a")

Label(root, text="Library Management System", bg="#0f172a", fg="white",
      font=("Arial", 16, "bold")).pack(pady=20)

Button(root, text="Admin Login", bg="#22c55e", fg="black",
       command=open_admin_login).pack(pady=8)

Button(root, text="Student Login", bg="#3b82f6", fg="black",
       command=open_student_login).pack(pady=5)

root.mainloop()