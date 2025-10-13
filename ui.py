import tkinter as tk
from utils import calculate_typing_metrics
from words import all_words
import random
from score_manager import get_high_score, save_score
class TypingSpeedTester():
    def __init__(self, root):
        self.root = root
        self.root.geometry('600x900')
        self.root.title('Typing Speed Tester')
        self.root.configure(bg='#842A3B')
        self.root.resizable(False, True)
        self.word_list = random.choice(all_words)
        self.high_score = 0
        random.shuffle(self.word_list)  # shuffle whatever list was randomly picked
        # print(self.word_list)
        self.LABEL_COLOR = '#F5DAA7'
        self.word_count = 0
        self.corrected_cpm = 0
        self.wpm = 0
        self.time_left = 60
        self.typed_words_list = []
        self.FONT = ('poppins', 15, 'italic')
        self.first_key_pressed = True

        self.canvas = tk.Canvas(self.root, width=600, height=100, bg='#842A3B', highlightthickness=0)
        self.canvas.pack()
        self.welcome_text = self.canvas.create_text(280, 50, text='How fast are your fingers?\n'
                                              'Do the one-minute typing test to find out!\n'
                                              'Press the space bar after each word. At the end, you\'ll\n'
                                              'get your typing speed in CPM and WPM. Good luck!', font=self.FONT,
                                            fill='#F5DAA7', anchor='center')

        self.timer_label = tk.Label(self.root, font=self.FONT, text=f'Time left: {self.time_left}', bg=self.LABEL_COLOR)
        self.timer_label.place(x=404, y=110)

        self.ccpm_label = tk.Label(self.root, font=self.FONT, text=f'Corrected CPM: ?', bg=self.LABEL_COLOR)
        self.ccpm_label.place(x=80, y=110)

        self.wpm_label = tk.Label(self.root, font=self.FONT, text=f'WPM: ?', bg=self.LABEL_COLOR)
        self.wpm_label.place(x=290, y=110)

        self.high_score_label = tk.Label(self.root, font=self.FONT, bg=self.LABEL_COLOR)
        self.update_high_score()
        self.stats_label = tk.Label(self.root, font=self.FONT, bg=self.LABEL_COLOR)

        self.text_area_width, self.text_area_height = 40, 8
        self.text_area = tk.Text(self.root, wrap=tk.WORD, width=self.text_area_width,
                                 height=self.text_area_height, font=self.FONT)
        self.text_area.place(x=80, y=140)
        # Disable mouse wheel scrolling
        self.text_area.bind('<MouseWheel>', self._block_event)
        self.disable_shortcuts(self.text_area)
        self.populate_text_area(' '.join(self.word_list))

        self.entry = tk.Entry(root, width=73, borderwidth=1, bg=self.LABEL_COLOR)
        self.entry.place(x=80, y=340)
        self.entry.insert(0, 'Type the words here')
        self.entry.configure(state='disabled')
        self.on_click_id = self.entry.bind('<Button-1>', self.activate_entry_field)
        self.entry.bind('<KeyRelease>', self.on_key_release)
        self.entry.bind('<space>', self.handle_space_click)
        self.disable_shortcuts(self.entry)

        self.root.bind('<Button-1>', self.show_coordinates)

    def start_timer_on_first_key(self, event):
        """Handles the special case of the first keypress."""
        self.countdown()


    def on_key_release(self, event):
        """This method controls the flow based on the flag."""
        if event.char and event.keysym not in ['space', 'Tab', 'Return']:
            if self.first_key_pressed:
                self.start_timer_on_first_key(event)
                self.first_key_pressed = False
        elif event.keysym == 'BackSpace' and not self.entry.get() and self.typed_words_list:
            word_last_typed = self.typed_words_list[len(self.typed_words_list) -1]
            self.entry.insert(0, word_last_typed)
            self.words_left_list.insert(0, self.word_list[len(self.typed_words_list) - 1])
            self.typed_words_list.remove(word_last_typed)
            # print('typed', self.typed_words_list)
            # print('elif', self.words_left_list)
            self.text_area.configure(state='normal')
            self.text_area.delete('1.0', tk.END)
            self.populate_text_area(' '.join(self.words_left_list))
        # else:
        #     print('else', self.words_left_list)


    def display_typing_metrics(self):
        self.corrected_cpm, self.actual_cpm, self.mistakes, self.correction_text = (
            calculate_typing_metrics(self.word_list, self.typed_words_list))
        if self.word_count > 2:
            self.ccpm_label.config(text=f'Corrected CPM: {self.rt_cpm}')
            self.wpm_label.config(text=f'WPM: {self.wpm}')


    def update_high_score(self):
        self.high_score = get_high_score()
        if self.high_score != 0:
            self.high_score_label.config(text=f'Your best: {self.high_score}')
            self.high_score_label.place(x=4, y=424)


    def show_results_summary(self):
        if not self.text_area.place_info() and not self.entry.place_info():
            save_score(self.wpm, self.rt_cpm)
            text = (f'In reality, you typed {self.actual_cpm} CPM,\nbut you made {self.mistakes} mistake(s) '
                    f'out of {len(self.typed_words_list)} word(s),\nwhich were not counted in the '
                    f'corrected scores\n\n'
                    f' Your mistakes were: \n\n {" ".join(self.correction_text)}') if self.correction_text else \
                   (f'Congratulations! You typed all {len(self.typed_words_list)} words correctly!')
            if self.high_score < self.rt_cpm:
                self.canvas.itemconfig(self.welcome_text,
                                       text=f'New high score 🎈: {self.rt_cpm} CPM (that is {self.wpm} WPM).\n'
                                            f'Your-ex best 💅🏿: {self.high_score}')

            else:
                self.canvas.itemconfig(self.welcome_text, text=f'Your score: {self.rt_cpm} CPM (that is {self.wpm} WPM).')
            self.high_score_label.place_forget()
            self.stats_label.config(text=text)
            self.stats_label.place(x=70, y=140)
            self.restart_button = tk.Button(
                self.root,
                text='Start New Test',
                font=self.FONT,
                bg=self.LABEL_COLOR,
                command=lambda: restart_test(self.root, self.restart_button)
            )
            self.restart_button.place(x=240, y=400)


    def show_coordinates(self, event):
        """Very effective for using place"""
        x, y = event.x, event.y
        print(f"Clicked at: ({x}, {y})")


    def handle_space_click(self, event):
        """Handles the spacebar press event.
            This method:
            - Adds the current typed word to a list
            - Calculates updated CPM/WPM
            - Refreshes the displayed words
            - Clears the input box
            - Ends the test if all words are completed
            """
        if self.entry.get().strip():
            self.typed_words_list.append(self.entry.get().strip())
            self.word_count += 1
            self.display_typing_metrics()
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
            text_content = self.text_area.get('1.0', 'end-1c')  # get the text on the text_area
            if not text_content:
                self.hide_typing_widgets()
            self.text_area.configure(state='disabled')


    def hide_typing_widgets(self):
        if self.text_area.place_info():
            self.text_area.place_forget()
        if self.entry.place_info():
            self.entry.place_forget()
        self.ccpm_label.place_forget()
        self.wpm_label.place_forget()
        self.timer_label.place_forget()
        self.show_results_summary()
        self.restart_button = tk.Button(self.root, text='Try again',
                                   font=self.FONT,
                                   bg=self.LABEL_COLOR)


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
            self.hide_typing_widgets()


    def blink_timer(self):
        if self.timer_label.place_info() or self.stats_label.place_info():
            self.timer_label.place_forget()
        elif self.stats_label.place_info():
            self.timer_label.place_forget()
        else:
            self.timer_label.place(x=407, y=110)


    def disable_shortcuts(self, widget):
        """Disable copy, cut, and paste shortcuts"""
        widget.bind('<Control-c>', self._block_event)
        widget.bind('<Control-v>', self._block_event)
        widget.bind('<Control-x>', self._block_event)


    def _block_event(self, event):
        return 'break'


    def activate_entry_field(self, event):
        """clears placeholder text and re-enables the entry widget"""
        self.entry.configure(state='normal')
        self.entry.delete(0, tk.END)
        self.entry.unbind('<Button-1>', self.on_click_id)


    def populate_text_area(self, word):
        """Adds text to the read-only text area."""
        long_text = word
        self.text_area.configure(state='normal', bg=self.LABEL_COLOR)
        self.text_area.insert(tk.END, long_text)
        self.text_area.see(tk.END)
        self.text_area.configure(state='disabled')


def restart_test(root, keep_widget):
    """Restart the typing test UI while keeping the restart button visible."""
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

