"""CLI script to create or update an admin account in PostgreSQL (no hardcoded passwords)."""

import argparse
import getpass
import os
import sys

from werkzeug.security import generate_password_hash

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from db.db import upsert_admin  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Tạo hoặc cập nhật tài khoản quản trị viên (admins table)."
    )
    parser.add_argument("--email", required=True, help="Email quản trị viên")
    parser.add_argument("--role", default="admin", help="Vai trò (mặc định: admin)")
    parser.add_argument(
        "--password",
        default=None,
        help="Mật khẩu (tùy chọn; nếu bỏ trống sẽ nhập ẩn bằng getpass)",
    )
    args = parser.parse_args()

    email = args.email.strip().lower()
    if not email or "@" not in email:
        print("Lỗi: Email không hợp lệ.", file=sys.stderr)
        sys.exit(1)

    password = args.password
    if password is None:
        password = getpass.getpass("Nhập mật khẩu admin: ")
        confirm = getpass.getpass("Xác nhận mật khẩu admin: ")
        if password != confirm:
            print("Lỗi: Mật khẩu xác nhận không khớp.", file=sys.stderr)
            sys.exit(1)

    if len(password) < 8:
        print("Lỗi: Mật khẩu phải có ít nhất 8 ký tự.", file=sys.stderr)
        sys.exit(1)

    password_hash = generate_password_hash(password)
    admin = upsert_admin(email=email, password_hash=password_hash, role=args.role.strip() or "admin")
    print(f"Đã tạo/cập nhật tài khoản admin: id={admin['id']}, email={admin['email']}, role={admin['role']}")


if __name__ == "__main__":
    main()
