# 图书管理系统 (BookLibraryManager)

## 项目简介

图书管理系统是一个基于 Python Flask 框架开发的专业图书借阅管理平台。系统采用 B/S 架构，支持图书管理、会员管理、借阅归还、预约管理和罚款计算等核心功能，适用于中小型图书馆的日常运营管理。

## 技术栈

- **后端框架**: Python 3.11 + Flask 3.0
- **模板引擎**: Jinja2
- **数据库**: SQLite
- **前端框架**: Bootstrap 5
- **容器化**: Docker

## 功能特性

### 核心功能
- **图书管理**: 图书录入、编辑、删除、分类管理、库存追踪
- **会员管理**: 会员注册、信息编辑、会员类型管理（普通/高级）
- **借阅管理**: 借书登记、归还操作、续借功能、逾期检测
- **预约管理**: 图书预约、履约处理、取消预约、自动过期
- **罚款管理**: 逾期罚款自动计算、罚款缴纳、罚款免除（管理员）
- **仪表盘**: 图书/会员/借阅/预约/罚款统计数据可视化

### 系统特性
- 用户认证与权限管理（管理员/工作人员）
- 安全的密码哈希存储
- 完善的错误处理与提示
- 响应式界面设计，适配桌面与移动端
- 分页浏览与多条件筛选

## 快速开始

### 环境要求
- Python 3.9+
- pip

### 安装与运行

1. **克隆项目**
```bash
cd BookLibraryManager/repo
```

2. **安装依赖**
```bash
pip install -r requirements.txt
```

3. **初始化数据库**
```bash
python seed.py
```

4. **启动应用**
```bash
python app.py
```

5. **访问系统**
打开浏览器访问 `http://localhost:5000`

### 默认账户

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 管理员 | admin | admin123 |
| 工作人员 | librarian | lib123 |

### Docker 部署

```bash
cd BookLibraryManager
docker build -t book-library-manager .
docker run -p 5000:5000 book-library-manager
```

## 项目结构

```
BookLibraryManager/
├── Dockerfile
└── repo/
    ├── app.py                 # Flask 应用入口
    ├── config.py              # 应用配置
    ├── database.py            # 数据库初始化与工具
    ├── requirements.txt       # Python 依赖
    ├── seed.py                # 数据库种子数据
    ├── models/                # 数据模型层
    │   ├── __init__.py
    │   ├── book.py            # 图书模型
    │   ├── member.py          # 会员模型
    │   ├── borrow.py          # 借阅模型
    │   ├── reservation.py     # 预约模型
    │   ├── fine.py            # 罚款模型
    │   └── user.py            # 用户模型
    ├── services/              # 业务逻辑层
    │   ├── __init__.py
    │   ├── book_service.py
    │   ├── member_service.py
    │   ├── borrow_service.py
    │   ├── reservation_service.py
    │   └── fine_service.py
    ├── blueprints/            # 路由蓝图
    │   ├── __init__.py
    │   ├── auth/              # 认证模块
    │   ├── books/             # 图书模块
    │   ├── members/           # 会员模块
    │   ├── borrows/           # 借阅模块
    │   ├── reservations/      # 预约模块
    │   ├── fines/             # 罚款模块
    │   └── dashboard/         # 仪表盘模块
    ├── middleware/            # 中间件
    │   ├── __init__.py
    │   └── auth.py            # 登录验证装饰器
    ├── templates/             # Jinja2 模板
    │   ├── base.html
    │   ├── index.html
    │   ├── auth/
    │   ├── books/
    │   ├── members/
    │   ├── borrows/
    │   ├── reservations/
    │   ├── fines/
    │   ├── dashboard/
    │   └── errors/
    └── static/                # 静态资源
        ├── css/style.css
        └── js/main.js
```

## 配置说明

主要配置项在 `config.py` 中：

| 配置项 | 默认值 | 说明 |
|--------|--------|------|
| SECRET_KEY | 自动生成 | 会话密钥 |
| DATABASE_PATH | library.db | 数据库路径 |
| BORROW_DURATION_DAYS | 30 | 默认借阅天数 |
| FINE_PER_DAY | 0.5 | 每日逾期罚款金额 |
| MAX_BORROW_LIMIT | 5 | 默认最大借阅数 |
| RESERVATION_EXPIRE_DAYS | 3 | 预约过期天数 |

## 许可证

本项目仅供学习和内部使用。

## 联系方式

如有问题或建议，请联系系统管理员。