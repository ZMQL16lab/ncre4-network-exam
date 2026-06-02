"""
四级网络工程师刷题系统
支持：单选练习、多选练习、综合模考（单选+多选混合）
"""

import json
import random
import tkinter as tk
from tkinter import ttk, messagebox, Toplevel
from PIL import Image, ImageTk  # 需要安装：pip install pillow

class ExamApp:
    def __init__(self, root):
        self.root = root
        self.root.title("四级网络工程师刷题系统")
        self.root.geometry("800x600")
            # 背景图片相关bug
        self.bg_image = None
        self.bg_photo = None   
        self.bg_label = None   

        # 加载背景图片（请替换成你的图片路径）
        try:
            self.original_bg = Image.open("exam_bg.png")
            self.bg_photo = None
        except:
            self.original_bg = None
                    # 绑定窗口大小变化事件
        self.root.bind("<Configure>", self.resize_background)
        # 加载题库
        try:
            with open("danxuan.json", "r", encoding="utf-8") as f:
                self.danxuan_db = json.load(f)
        except FileNotFoundError:
            self.danxuan_db = []
            messagebox.showwarning("警告", "未找到 danxuan.json，单选练习不可用")

        try:
            with open("duoxuan.json", "r", encoding="utf-8") as f:
                self.duoxuan_db = json.load(f)
        except FileNotFoundError:
            self.duoxuan_db = []
            messagebox.showwarning("警告", "未找到 duoxuan.json，多选练习不可用")

        # 加载错题本（分别存储单选和多选错题）
        self.load_mistakes()

        # 默认设置
        self.danxuan_count = 40    # 综合模式中单选数量
        self.duoxuan_count = 10    # 综合模式中多选数量
        self.time_minutes = 60

        self.setup_start_page()
    def resize_background(self, event=None):
        """窗口大小改变时，重新缩放背景图片"""
        if not self.original_bg:
            return

        # 获取当前窗口的实际尺寸
        width = self.root.winfo_width()
        height = self.root.winfo_height()

        if width > 10 and height > 10:  # 避免初始时尺寸过小
            # 缩放图片到窗口大小
            resized = self.original_bg.resize((width, height), Image.Resampling.LANCZOS)
            self.bg_photo = ImageTk.PhotoImage(resized)

            # 更新背景标签（如果已存在）
            if hasattr(self, 'bg_label') and self.bg_label:
                self.bg_label.config(image=self.bg_photo)
            else:
                # 首次创建背景标签
                self.bg_label = tk.Label(self.root, image=self.bg_photo)
                self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
                self.bg_label.lower()  # 将背景置于最底层
    def load_databases(self):
        try:
            with open("danxuan.json", "r", encoding="utf-8") as f:
                self.danxuan_db = json.load(f)
        except:
            self.danxuan_db = []
        try:
            with open("duoxuan.json", "r", encoding="utf-8") as f:
                self.duoxuan_db = json.load(f)
        except:
            self.duoxuan_db = []

    def load_mistakes(self):
        try:
            with open("mistakes_danxuan.json", "r") as f:
                self.mistakes_danxuan = json.load(f)
        except:
            self.mistakes_danxuan = []
        try:
            with open("mistakes_duoxuan.json", "r") as f:
                self.mistakes_duoxuan = json.load(f)
        except:
            self.mistakes_duoxuan = []

    def load_mistakes(self):
        try:
            with open("mistakes_danxuan.json", "r", encoding="utf-8") as f:
                self.mistakes_danxuan = json.load(f)
        except FileNotFoundError:
            self.mistakes_danxuan = []

        try:
            with open("mistakes_duoxuan.json", "r", encoding="utf-8") as f:
                self.mistakes_duoxuan = json.load(f)
        except FileNotFoundError:
            self.mistakes_duoxuan = []

    def save_mistakes(self):
        with open("mistakes_danxuan.json", "w", encoding="utf-8") as f:
            json.dump(self.mistakes_danxuan, f, ensure_ascii=False, indent=2)
        with open("mistakes_duoxuan.json", "w", encoding="utf-8") as f:
            json.dump(self.mistakes_duoxuan, f, ensure_ascii=False, indent=2)

    def setup_start_page(self):        
        self.clear_window()

        # 背景图片
        if self.bg_photo is not None:
            bg_label = tk.Label(self.root, image=self.bg_photo)
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
            bg_label.lower()

        # 标题（带阴影效果）
        title = tk.Label(self.root, text="全国计算机四级网络工程师考试", 
                         font=("微软雅黑", 24, "bold"), fg="white", bg="#2c3e50")
        title.pack(pady=30)

        # 按钮样式
        btn_style = {
            "font": ("微软雅黑", 14),
            "width": 20,
            "height": 1,
            "bg": "#3498db",
            "fg": "white",
            "activebackground": "#2980b9",
            "activeforeground": "white",
            "bd": 0,
            "relief": tk.FLAT,
            "cursor": "hand2"
        }

        btn_frame = tk.Frame(self.root, bg="#2c3e50", bd=0)
        btn_frame.pack(pady=20)

        tk.Button(btn_frame, text="📖 单选练习", command=lambda: self.start_exam("danxuan"), **btn_style).pack(pady=10)
        tk.Button(btn_frame, text="📚 多选练习", command=lambda: self.start_exam("duoxuan"), **btn_style).pack(pady=10)
        tk.Button(btn_frame, text="🎯 综合模考", command=self.show_combine_settings, **btn_style).pack(pady=10)
        tk.Button(btn_frame, text="❌ 错题本", command=self.show_mistake_menu, **btn_style).pack(pady=10)
        tk.Button(btn_frame, text="⚙️ 设置", command=self.show_settings, **btn_style).pack(pady=10)

        # 底部状态栏
        status = tk.Label(self.root, text=f"题库状态：单选 {len(self.danxuan_db)} 题 | 多选 {len(self.duoxuan_db)} 题",
                          font=("微软雅黑", 10), fg="white", bg="#2c3e50")
        status.pack(side=tk.BOTTOM, pady=10)

    def show_settings(self):
        win = Toplevel(self.root)
        win.title("设置")
        win.geometry("300x200")

        ttk.Label(win, text="综合模考单选题数量:").pack(pady=5)
        dan_var = tk.IntVar(value=self.danxuan_count)
        ttk.Spinbox(win, from_=1, to=100, textvariable=dan_var, width=10).pack()

        ttk.Label(win, text="综合模考多选题数量:").pack(pady=5)
        duo_var = tk.IntVar(value=self.duoxuan_count)
        ttk.Spinbox(win, from_=1, to=100, textvariable=duo_var, width=10).pack()

        ttk.Label(win, text="考试时长(分钟):").pack(pady=5)
        time_var = tk.IntVar(value=self.time_minutes)
        ttk.Spinbox(win, from_=1, to=180, textvariable=time_var, width=10).pack()

        def save():
            self.danxuan_count = dan_var.get()
            self.duoxuan_count = duo_var.get()
            self.time_minutes = time_var.get()
            win.destroy()

        ttk.Button(win, text="保存", command=save).pack(pady=20)

    def show_combine_settings(self):
        win = Toplevel(self.root)
        win.title("综合模考设置")
        win.geometry("300x250")

        ttk.Label(win, text="单选题抽取数量:").pack(pady=5)
        dan_var = tk.IntVar(value=self.danxuan_count)
        ttk.Spinbox(win, from_=1, to=50, textvariable=dan_var, width=10).pack()

        ttk.Label(win, text="多选题抽取数量:").pack(pady=5)
        duo_var = tk.IntVar(value=self.duoxuan_count)
        ttk.Spinbox(win, from_=1, to=50, textvariable=duo_var, width=10).pack()

        ttk.Label(win, text="考试时长(分钟):").pack(pady=5)
        time_var = tk.IntVar(value=self.time_minutes)
        ttk.Spinbox(win, from_=1, to=180, textvariable=time_var, width=10).pack()

        def start():
            self.danxuan_count = dan_var.get()
            self.duoxuan_count = duo_var.get()
            self.time_minutes = time_var.get()
            win.destroy()
            self.start_exam("combine")

        ttk.Button(win, text="开始考试", command=start).pack(pady=20)

    def show_mistake_menu(self):
        win = Toplevel(self.root)
        win.title("错题本")
        win.geometry("300x200")

        ttk.Label(win, text=f"单选错题: {len(self.mistakes_danxuan)} 道").pack(pady=10)
        ttk.Label(win, text=f"多选错题: {len(self.mistakes_duoxuan)} 道").pack(pady=10)

        ttk.Button(win, text="练习单选错题", command=lambda: [win.destroy(), self.start_exam("danxuan", mistake_mode=True)]).pack(pady=5)
        ttk.Button(win, text="练习多选错题", command=lambda: [win.destroy(), self.start_exam("duoxuan", mistake_mode=True)]).pack(pady=5)
        ttk.Button(win, text="清空错题本", command=self.clear_mistakes).pack(pady=5)

    def clear_mistakes(self):
        self.mistakes_danxuan = []
        self.mistakes_duoxuan = []
        self.save_mistakes()
        messagebox.showinfo("提示", "错题本已清空")
        self.setup_start_page()

    def start_exam(self, mode, mistake_mode=False):
        """
        mode: 'danxuan', 'duoxuan', 'combine'
        mistake_mode: 是否只练习错题（仅对单选/多选有效）
        """
        self.mode = mode
        self.mistake_mode = mistake_mode

        if mode == "danxuan":
            if mistake_mode:
                source_db = self.mistakes_danxuan
                if not source_db:
                    messagebox.showerror("提示", "单选错题本为空")
                    return
            else:
                source_db = self.danxuan_db
                if not source_db:
                    messagebox.showerror("提示", "未找到单选题库")
                    return
            self.questions = random.sample(source_db, min(50, len(source_db)))
            self.is_multiple = [False] * len(self.questions)

        elif mode == "duoxuan":
            if mistake_mode:
                source_db = self.mistakes_duoxuan
                if not source_db:
                    messagebox.showerror("提示", "多选错题本为空")
                    return
            else:
                source_db = self.duoxuan_db
                if not source_db:
                    messagebox.showerror("提示", "未找到多选题库")
                    return
            self.questions = random.sample(source_db, min(50, len(source_db)))
            self.is_multiple = [True] * len(self.questions)

        else:  # combine
            dan_count = min(self.danxuan_count, len(self.danxuan_db))
            duo_count = min(self.duoxuan_count, len(self.duoxuan_db))
            dan_samples = random.sample(self.danxuan_db, dan_count)
            duo_samples = random.sample(self.duoxuan_db, duo_count)
            self.questions = dan_samples + duo_samples
            self.is_multiple = [False] * dan_count + [True] * duo_count
            random.shuffle(self.questions)
            # 同步打乱 is_multiple 列表
            temp = list(zip(self.questions, self.is_multiple))
            random.shuffle(temp)
            self.questions, self.is_multiple = zip(*temp)
            self.questions = list(self.questions)
            self.is_multiple = list(self.is_multiple)

        self.total = len(self.questions)
        self.user_answers = [None] * self.total
        self.current_index = 0
        self.time_left = self.time_minutes * 60

        self.build_exam_ui()
        self.update_timer()
        self.show_question()

    def build_exam_ui(self):
        self.clear_window()

        self.top_frame = ttk.Frame(self.root)
        self.top_frame.pack(fill=tk.X, padx=10, pady=5)

        self.progress_label = ttk.Label(self.top_frame, text="")
        self.progress_label.pack(side=tk.LEFT)

        self.timer_label = ttk.Label(self.top_frame, text="", font=("Courier", 14))
        self.timer_label.pack(side=tk.RIGHT)

        self.question_frame = ttk.Frame(self.root)
        self.question_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)

        self.question_label = tk.Label(self.question_frame, wraplength=700, justify=tk.LEFT, font=("Arial", 12))
        self.question_label.pack(anchor=tk.W, pady=5)

        self.options_frame = ttk.Frame(self.question_frame)
        self.options_frame.pack(anchor=tk.W, pady=10)

        self.option_vars = []
        self.option_checkboxes = []

        self.nav_frame = ttk.Frame(self.root)
        self.nav_frame.pack(fill=tk.X, padx=10, pady=10)

        self.prev_btn = ttk.Button(self.nav_frame, text="上一题", command=self.prev_question)
        self.prev_btn.pack(side=tk.LEFT, padx=5)

        self.next_btn = ttk.Button(self.nav_frame, text="下一题", command=self.next_question)
        self.next_btn.pack(side=tk.LEFT, padx=5)

        self.submit_btn = ttk.Button(self.nav_frame, text="交卷", command=self.submit_exam)
        self.submit_btn.pack(side=tk.RIGHT, padx=5)

    def show_question(self):
        q = self.questions[self.current_index]
        is_multi = self.is_multiple[self.current_index]

        # 清空旧的选项控件
        for widget in self.options_frame.winfo_children():
            widget.destroy()
        self.option_vars.clear()
        self.option_checkboxes.clear()

        self.question_label.config(text=f"第 {self.current_index+1}/{self.total} 题\n{q['question']}")

        if is_multi:
            # 多选题：使用 Checkbutton
            for i, opt in enumerate(q['options']):
                var = tk.BooleanVar(value=False)
                cb = ttk.Checkbutton(self.options_frame, text=f"{chr(65+i)}. {opt}", variable=var)
                cb.pack(anchor=tk.W, pady=2)
                self.option_vars.append(var)
                self.option_checkboxes.append(cb)

            # 恢复已选答案
            saved = self.user_answers[self.current_index]
            if saved:
                for idx, ch in enumerate(saved):
                    if idx < len(self.option_vars):
                        self.option_vars[idx].set(True)
        else:
            # 单选题：使用 Radiobutton
            self.option_var = tk.StringVar()
            for i, opt in enumerate(q['options']):
                rb = ttk.Radiobutton(self.options_frame, text=f"{chr(65+i)}. {opt}", variable=self.option_var, value=chr(65+i), command=self.save_answer)
                rb.pack(anchor=tk.W, pady=2)
                self.option_checkboxes.append(rb)

            # 恢复已选答案
            saved = self.user_answers[self.current_index]
            if saved:
                self.option_var.set(saved)

        self.update_progress_label()

    def save_answer(self):
        """单选题保存"""
        self.user_answers[self.current_index] = self.option_var.get()

    def save_multiple_answer(self):
        """多选题保存（每次点击 Checkbutton 时调用）"""
        selected = ''.join([chr(65+i) for i, var in enumerate(self.option_vars) if var.get()])
        self.user_answers[self.current_index] = selected

    def update_progress_label(self):
        answered = sum(1 for a in self.user_answers if a is not None and a != '')
        self.progress_label.config(text=f"已答: {answered}/{self.total}")

    def update_timer(self):
        if self.time_left <= 0:
            self.submit_exam()
            return
        mins, secs = divmod(self.time_left, 60)
        self.timer_label.config(text=f"剩余时间: {mins:02d}:{secs:02d}")
        self.time_left -= 1
        self.root.after(1000, self.update_timer)

    def prev_question(self):
        if self.current_index > 0:
            self.current_index -= 1
            self.show_question()

    def next_question(self):
        if self.current_index < self.total - 1:
            # 保存当前答案（多选需要手动保存）
            if self.is_multiple[self.current_index]:
                selected = ''.join([chr(65+i) for i, var in enumerate(self.option_vars) if var.get()])
                self.user_answers[self.current_index] = selected
            self.current_index += 1
            self.show_question()
        else:
            # 最后一题，询问是否交卷
            if messagebox.askyesno("提示", "已完成最后一题，是否交卷？"):
                self.submit_exam()

    def check_answer(self, q, user_ans, is_multi):
        if not user_ans:
            return False
        if is_multi:
            # 多选：比较集合
            user_set = set(user_ans)
            correct_set = set(q['answer'].replace(",", ""))
            return user_set == correct_set
        else:
            # 单选：直接比较字符串
            return user_ans == q['answer']

    def submit_exam(self):
        correct_count = 0
        new_mistakes_danxuan = []
        new_mistakes_duoxuan = []

        for i, q in enumerate(self.questions):
            user_ans = self.user_answers[i]
            is_multi = self.is_multiple[i]
            if self.check_answer(q, user_ans, is_multi):
                correct_count += 1
            else:
                # 记录错题
                if is_multi:
                    new_mistakes_duoxuan.append(q)
                else:
                    new_mistakes_danxuan.append(q)

        score = (correct_count / self.total) * 100

        # 更新错题本（仅在非错题模式下更新）
        if not self.mistake_mode:
            # 去重合并
            dan_ids = {m['id'] for m in self.mistakes_danxuan}
            for m in new_mistakes_danxuan:
                if m['id'] not in dan_ids:
                    self.mistakes_danxuan.append(m)
                    dan_ids.add(m['id'])

            duo_ids = {m['id'] for m in self.mistakes_duoxuan}
            for m in new_mistakes_duoxuan:
                if m['id'] not in duo_ids:
                    self.mistakes_duoxuan.append(m)
                    duo_ids.add(m['id'])

            self.save_mistakes()

        self.show_result(score, correct_count, self.total, new_mistakes_danxuan + new_mistakes_duoxuan)

    def show_result(self, score, correct, total, mistakes):
        win = Toplevel(self.root)
        win.title("考试成绩")
        win.geometry("600x400")

        ttk.Label(win, text=f"得分: {score:.1f} 分", font=("Arial", 18)).pack(pady=10)
        ttk.Label(win, text=f"正确: {correct}/{total}").pack()

        if mistakes:
            ttk.Button(win, text="查看错题", command=lambda: self.show_mistakes(mistakes)).pack(pady=10)
        else:
            ttk.Label(win, text="🎉 恭喜！全对！", foreground="green").pack(pady=10)

        ttk.Button(win, text="返回首页", command=lambda: [win.destroy(), self.setup_start_page()]).pack(pady=10)

    def show_mistakes(self, mistakes):
        win = Toplevel(self.root)
        win.title("错题详情")
        win.geometry("700x500")

        text_widget = tk.Text(win, wrap=tk.WORD)
        text_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        for idx, m in enumerate(mistakes, 1):
            text_widget.insert(tk.END, f"【错题 {idx}】\n{m['question']}\n")
            text_widget.insert(tk.END, f"选项: {', '.join(m['options'])}\n")
            text_widget.insert(tk.END, f"正确答案: {m['answer']}\n\n")
        text_widget.config(state=tk.DISABLED)

        ttk.Button(win, text="关闭", command=win.destroy).pack(pady=10)

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = ExamApp(root)
    root.mainloop()