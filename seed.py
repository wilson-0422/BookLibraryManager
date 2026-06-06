import sqlite3
import os
import sys
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import Config


def seed_database():
    db_path = Config.DATABASE_PATH

    if os.path.exists(db_path):
        os.remove(db_path)

    from database import init_db, SCHEMA
    from flask import Flask

    app = Flask(__name__)
    app.config.from_object(Config)

    with app.app_context():
        db = sqlite3.connect(db_path)
        db.execute("PRAGMA foreign_keys = ON")
        db.executescript(SCHEMA)
        db.commit()

        password_hash = generate_password_hash

        users = [
            ('admin', password_hash('admin123'), 'admin', '系统管理员', 'admin@library.com'),
            ('librarian', password_hash('lib123'), 'librarian', '图书管理员', 'librarian@library.com'),
        ]
        db.executemany(
            "INSERT INTO users (username, password_hash, role, display_name, email) VALUES (?, ?, ?, ?, ?)",
            users
        )

        books = [
            ('978-7-111-00001', '深入理解计算机系统', 'Randal E. Bryant', '机械工业出版社', 2016, '计算机科学', '本书从程序员的视角，看计算机系统', 3, 3, 'A-01-01'),
            ('978-7-111-00002', '算法导论', 'Thomas H. Cormen', '机械工业出版社', 2013, '计算机科学', '算法领域的经典参考书', 2, 2, 'A-01-02'),
            ('978-7-111-00003', '设计模式', 'Erich Gamma', '机械工业出版社', 2004, '软件工程', '可复用面向对象软件的基础', 2, 2, 'A-01-03'),
            ('978-7-111-00004', '代码整洁之道', 'Robert C. Martin', '人民邮电出版社', 2010, '软件工程', '编写可维护代码的实践指南', 3, 3, 'A-02-01'),
            ('978-7-111-00005', '重构：改善既有代码的设计', 'Martin Fowler', '人民邮电出版社', 2019, '软件工程', '在不改变代码外在行为的前提下改进代码', 2, 2, 'A-02-02'),
            ('978-7-111-00006', '数据库系统概念', 'Abraham Silberschatz', '机械工业出版社', 2012, '数据库', '数据库系统领域的权威教材', 2, 2, 'B-01-01'),
            ('978-7-111-00007', '计算机网络：自顶向下方法', 'James F. Kurose', '机械工业出版社', 2018, '计算机网络', '采用自顶向下方法讲授计算机网络', 3, 3, 'B-01-02'),
            ('978-7-111-00008', '操作系统概念', 'Abraham Silberschatz', '机械工业出版社', 2018, '操作系统', '操作系统经典教材', 2, 2, 'B-01-03'),
            ('978-7-111-00009', '编译原理', 'Alfred V. Aho', '机械工业出版社', 2008, '编译原理', '编译器设计的经典之作', 2, 2, 'B-02-01'),
            ('978-7-111-00010', '人工智能：一种现代方法', 'Stuart Russell', '清华大学出版社', 2010, '人工智能', 'AI领域的标准教材', 2, 2, 'C-01-01'),
            ('978-7-111-00011', '深度学习', 'Ian Goodfellow', '人民邮电出版社', 2017, '人工智能', '深度学习领域的奠基性教材', 2, 2, 'C-01-02'),
            ('978-7-111-00012', 'Python编程：从入门到实践', 'Eric Matthes', '人民邮电出版社', 2016, '编程语言', 'Python入门经典教程', 3, 3, 'C-02-01'),
            ('978-7-111-00013', 'JavaScript高级程序设计', 'Matt Frisbie', '人民邮电出版社', 2020, '编程语言', 'JavaScript经典红宝书', 2, 2, 'C-02-02'),
            ('978-7-111-00014', '数据结构与算法分析', 'Mark Allen Weiss', '机械工业出版社', 2013, '计算机科学', '数据结构与算法经典教材', 2, 2, 'A-01-04'),
            ('978-7-111-00015', '人月神话', 'Frederick P. Brooks', '清华大学出版社', 2002, '软件工程', '软件工程管理的经典之作', 2, 2, 'A-02-03'),
        ]

        for book in books:
            db.execute(
                """INSERT INTO books (isbn, title, author, publisher, publish_year, category,
                   description, total_copies, available_copies, location)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                (*book,)
            )

        members = [
            ('M20240001', '张三', '男', '13800138001', 'zhangsan@example.com', '北京市海淀区', 'regular', 5),
            ('M20240002', '李四', '女', '13800138002', 'lisi@example.com', '上海市浦东新区', 'regular', 5),
            ('M20240003', '王五', '男', '13800138003', 'wangwu@example.com', '广州市天河区', 'premium', 10),
            ('M20240004', '赵六', '女', '13800138004', 'zhaoliu@example.com', '深圳市南山区', 'regular', 5),
            ('M20240005', '孙七', '男', '13800138005', 'sunqi@example.com', '杭州市西湖区', 'premium', 10),
            ('M20240006', '周八', '女', '13800138006', 'zhouba@example.com', '成都市高新区', 'regular', 5),
            ('M20240007', '吴九', '男', '13800138007', 'wujiu@example.com', '南京市鼓楼区', 'regular', 5),
            ('M20240008', '郑十', '女', '13800138008', 'zhengshi@example.com', '武汉市洪山区', 'regular', 5),
        ]

        for member in members:
            db.execute(
                """INSERT INTO members (card_number, name, gender, phone, email, address,
                   membership_type, max_borrow_limit)
                   VALUES (?, ?, ?, ?, ?, ?, ?, ?)""",
                member
            )

        now = datetime.now()
        borrows = [
            (1, 1, (now - timedelta(days=20)).strftime('%Y-%m-%d %H:%M:%S'),
             (now + timedelta(days=10)).strftime('%Y-%m-%d %H:%M:%S'), 1),
            (4, 2, (now - timedelta(days=15)).strftime('%Y-%m-%d %H:%M:%S'),
             (now + timedelta(days=15)).strftime('%Y-%m-%d %H:%M:%S'), 1),
            (7, 3, (now - timedelta(days=35)).strftime('%Y-%m-%d %H:%M:%S'),
             (now - timedelta(days=5)).strftime('%Y-%m-%d %H:%M:%S'), 1),
        ]

        for borrow in borrows:
            db.execute(
                """INSERT INTO borrows (book_id, member_id, borrow_date, due_date, created_by)
                   VALUES (?, ?, ?, ?, ?)""",
                borrow
            )

        db.execute(
            "UPDATE books SET available_copies = available_copies - 1 WHERE id IN (1, 4, 7)"
        )

        db.execute(
            "INSERT INTO fines (borrow_id, member_id, amount, reason, status) VALUES (?, ?, ?, ?, ?)",
            (3, 3, 2.5, '逾期归还', 'unpaid')
        )

        db.execute(
            """INSERT INTO reservations (book_id, member_id, reserve_date, expire_date, status)
               VALUES (?, ?, ?, ?, ?)""",
            (2, 4, now.strftime('%Y-%m-%d %H:%M:%S'),
             (now + timedelta(days=3)).strftime('%Y-%m-%d %H:%M:%S'), 'pending')
        )

        db.commit()
        db.close()

    print("数据库初始化完成！")
    print("默认管理员账号: admin / admin123")
    print("默认工作人员账号: librarian / lib123")


if __name__ == '__main__':
    seed_database()