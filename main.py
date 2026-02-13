"""PktGen main application entry point."""

import tkinter as tk

from src.gui.main_window import MainWindow


def main() -> None:
    """Main entry point for PktGen application."""
    root = tk.Tk()
    root.title("PktGen - 报文构造工具")
    root.geometry("1200x800")

    # 移除默认的窗口内边距
    root.configure(padx=0, pady=0)

    # 设置最小窗口大小
    root.minsize(1000, 600)

    # 创建主窗口
    _ = MainWindow(root)

    # 运行应用
    root.mainloop()


if __name__ == "__main__":
    main()
