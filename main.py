import tkinter as tk
import csv
from words import all_words
import random
from itertools import zip_longest

class TypingSpeedTester():
    def __init__(self, root):
        self.root = root
        self.root.geometry('600x900')
        self.root.title("Typing Speed Tester")
        self.root.configure(bg='#842A3B')
        self.root.resizable(False, True)
        self.word_list = random.choice(all_words)
        self.high_score = 0
        random.shuffle(self.word_list)  # shuffle whatever list was randomly picked
        self.label_color = '#F5DAA7'
        self.word_count = 0
        self.corrected_cpm = 0
        self.wpm = 0
        self.time_left = 60
        self.typed_words_list = []
        self.font = ("poppins", 15, 'italic')
        self.first_key_pressed = True

        self.canvas = tk.Canvas(self.root, width=600, height=100, bg='#842A3B', highlightthickness=0)
        self.canvas.pack()
        self.welcome_text = self.canvas.create_text(280, 50, text='How fast are your fingers?\n'
                                              'Do the one-minute typing test to find out!\n'
                                              'Press the space bar after each word. At the end, you\'ll\n'
                                              'get your typing speed in CPM and WPM. Good luck!', font=("poppins", 15, 'italic'),
                                            fill='#F5DAA7', anchor='center')

        self.timer_label = tk.Label(self.root, font=self.font, text=f'Time left: {self.time_left}', bg=self.label_color)
        self.timer_label.place(x=404, y=110)

        self.ccpm_label = tk.Label(self.root, font=self.font, text=f'Corrected CPM: ?', bg=self.label_color)
        self.ccpm_label.place(x=80, y=110)

        self.wpm_label = tk.Label(self.root, font=self.font, text=f'WPM: ?', bg=self.label_color)
        self.wpm_label.place(x=290, y=110)

        self.high_score_label = tk.Label(self.root, font=self.font, bg=self.label_color)
        self.update_high_score()
        self.stats_label = tk.Label(self.root, font=self.font, bg=self.label_color)

        self.text_area_width, self.text_area_height = 40, 8
        self.text_area = tk.Text(self.root, wrap=tk.WORD, width=self.text_area_width,
                                 height=self.text_area_height, font=self.font)
        self.text_area.place(x=80, y=140)
        # Disable mouse wheel scrolling
        self.text_area.bind('<MouseWheel>', self.disable_event)
        self.prevent_event(self.text_area)
        self.populate_text_area(' '.join(self.word_list))

        self.entry = tk.Entry(root, width=73, borderwidth=1, bg=self.label_color)
        self.entry.place(x=80, y=340)
        self.entry.insert(0, 'Type the words here')
        self.entry.configure(state='disabled')
        self.on_click_id = self.entry.bind('<Button-1>', self.on_click_of_entry)
        self.entry.bind('<KeyRelease>', self.on_key_release)
        self.entry.bind('<space>', self.on_space_click)
        self.prevent_event(self.entry)

        self.root.bind("<Button-1>", self.show_coordinates)

    def first_key_clicked(self, event):
        """Handles the special case of the first keypress."""
        self.countdown()


    def on_key_release(self, event):
        """This method controls the flow based on the flag."""
        if event.keysym != 'space':
            if self.first_key_pressed:
                self.first_key_clicked(event)
                self.first_key_pressed = False

    def calculate_and_update_cpm(self):
        self.corrected_cpm = 0
        self.actual_cpm = 0
        expected_vs_typed_list = []
        for expected, typed in zip_longest(self.word_list, self.typed_words_list, ):
            expected_vs_typed_list.append((expected, typed))
        # print(expected_vs_typed_list)
        self.mistakes = 0
        self.correction_text = []
        for word_tuple in expected_vs_typed_list:
            if word_tuple[1] is not None:
                self.actual_cpm += len(word_tuple[1])
                if word_tuple[0] == word_tuple[1]:
                    self.corrected_cpm += len(word_tuple[1])
                    # self.rt_cpm = int(self.corrected_cpm/((60-self.time_left)/60))  # real time cpm
                elif word_tuple[0] != word_tuple[1]:
                    self.mistakes +=1
                    self.correction_text.append(f'Instead of "{word_tuple[0]}", you typed "{word_tuple[1]}".\n')
        # print('corrected cpm', self.corrected_cpm)
        # print('rt cpm', self.rt_cpm)
        # self.wpm = self.rt_cpm//5
        if self.word_count > 4:
            self.ccpm_label.config(text=f'Corrected CPM: {self.rt_cpm}')
            self.wpm_label.config(text=f'WPM: {self.wpm}')


    def update_high_score(self):
        all_cpm_list = []
        with open('scores.csv', 'r', newline='') as file:
            reader = csv.DictReader(file)
            for row in reader:
                all_cpm_list.append(int(row["CPM"]))
        if all_cpm_list:
            self.high_score = max(all_cpm_list)
            self.high_score_label.config(text=f'Your best: {self.high_score}')
            self.high_score_label.place(x=4, y=424)

    def display_stats(self):
        if not self.text_area.place_info() and not self.entry.place_info():
            fieldnames = ['WPM', 'CPM']
            with open('scores.csv', 'a', newline='') as file:
                writer = csv.DictWriter(file, fieldnames=fieldnames)
                writer.writerow({'WPM':self.wpm, 'CPM':self.rt_cpm})
            text = (f'In reality, you typed {self.actual_cpm} CPM,\nbut you made {self.mistakes} mistake(s) '
                    f'out of {self.word_count} word(s),\nwhich were not counted in the '
                    f'corrected scores\n\n'
                    f' Your mistakes were: \n\n {" ".join(self.correction_text)}') if self.correction_text else \
                   (f'Congratulations! You typed all {self.word_count} words correctly!')
            if self.high_score < self.rt_cpm:
                self.canvas.itemconfig(self.welcome_text,
                                       text=f'New high score 🎈: {self.rt_cpm} CPM (that is {self.wpm} WPM).\n'
                                            f'Your-ex best 💅🏿: {self.high_score}')

            else:
                self.canvas.itemconfig(self.welcome_text, text=f'Your score: {self.rt_cpm} CPM (that is {self.wpm} WPM).')
            self.high_score_label.place_forget()
            self.stats_label.config(text=text)
            self.stats_label.place(x=70, y=140)
            self.ccpm_label.place_forget()
            self.wpm_label.place_forget()

    def show_coordinates(self, event):
        x, y = event.x, event.y
        print(f"Clicked at: ({x}, {y})")
    def on_space_click(self, event):
        # add text typed by the user into a list
        if self.entry.get().strip():
            self.typed_words_list.append(self.entry.get().strip())
            self.word_count += 1
            self.calculate_and_update_cpm()
            # get how many characters are no longer being displayed on the screen

            total_expected_chars = sum(len(word) for word in self.word_list[:len(self.typed_words_list)])
            # if the number of chars removed is >= the width, reduce height as required
            if total_expected_chars >= self.text_area_width:
                self.text_area.configure(height=self.text_area_height-int(total_expected_chars/self.text_area_width))

            self.entry.delete(0, tk.END)  # clear the entry field on click of space

            self.text_area.configure(state='normal')  # make the text area writable
            self.text_area.delete('1.0', tk.END)  # clear text_area
            self.words_left_list = self.word_list[len(self.typed_words_list):]
            self.populate_text_area(' '.join(self.words_left_list))  # re-populate the text_area with text as required
            text_content = self.text_area.get("1.0", "end-1c")  # get the text on the text_area
            if not text_content:
                self.remove_text_area_and_entry()
            self.text_area.configure(state='disabled')

    def remove_text_area_and_entry(self):
        if self.text_area.place_info():
            self.text_area.place_forget()
        if self.entry.place_info():
            self.entry.place_forget()
        self.display_stats()
        self.timer_label.place_forget()


    def countdown(self):
        if self.time_left > 1:
            self.time_left -= 1
            self.timer_label.config(text=f'Time Left: {self.time_left}')
            self.rt_cpm = int(self.corrected_cpm / ((60 - self.time_left) / 60))  # real time cpm put in here so it gets updates irt
            self.wpm = self.rt_cpm // 5
            self.root.after(1000, self.countdown)
            if self.time_left < 6:  # once the timer hits 5 seconds
                self.timer_label.config(fg='#662222')
                self.blink_timer()
        else:
            self.timer_label.config(text='Time\'s up')
            self.remove_text_area_and_entry()

    def blink_timer(self):
        if self.timer_label.place_info() or self.stats_label.place_info():
            self.timer_label.place_forget()
        elif self.stats_label.place_info():
            self.timer_label.place_forget()
        else:
            self.timer_label.place(x=407, y=110)
    def prevent_event(self, widget):
        """Disable copy, cut, and paste shortcuts"""
        widget.bind("<Control-c>", self.disable_event)
        widget.bind("<Control-v>", self.disable_event)
        widget.bind("<Control-x>", self.disable_event)
    def disable_event(self, event):
        return 'break'


    def on_click_of_entry(self, event):
        """clears placeholder text and re-enables the entry widget"""
        self.entry.configure(state='normal')
        self.entry.delete(0, tk.END)
        self.entry.unbind('<Button-1>', self.on_click_id)
    def populate_text_area(self, word):
        """Adds text to the read-only text area."""
        long_text = word

        # 1. Temporarily enable the widget to allow insertion
        self.text_area.configure(state='normal', bg=self.label_color)

        # 2. Insert the text at the end of the widget
        self.text_area.insert(tk.END, long_text)

        # 3. Scroll to the bottom to make the new text visible
        self.text_area.see(tk.END)

        # 4. Disable the widget again to make it read-only
        self.text_area.configure(state='disabled')





def restart_test(root, keep_widget):
    # Forget (hide) all widgets except the one we want to keep
    for widget in root.winfo_children():
        if widget != keep_widget:
            try:
                widget.pack_forget()
            except tk.TclError:
                pass
            try:
                widget.place_forget()
            except tk.TclError:
                pass
    # Recreate TypingSpeedTester UI
    TypingSpeedTester(root)

if __name__ == "__main__":
    root = tk.Tk()
    typing_speed_tester = TypingSpeedTester(root)

    restart_button = tk.Button(typing_speed_tester.root, text='restart',
                               font=typing_speed_tester.font,
                               bg=typing_speed_tester.label_color, command=lambda: restart_test(root, restart_button))
    restart_button.place(x=414, y=361)
    root.mainloop()