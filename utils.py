from itertools import zip_longest


def calculate_typing_metrics(expected_words, typed_words):
    """Returns corrected_cpm, actual_cpm, mistakes, correction_text."""
    corrected_cpm = 0
    actual_cpm = 0
    mistakes = 0
    correction_text = []
    for expected, typed in zip_longest(expected_words, typed_words, ):
        if typed is not None:
            actual_cpm += len(typed)
            if expected == typed:
                corrected_cpm += len(typed)
            else:
                mistakes += 1
                correction_text.append(f'Instead of "{expected}", you typed "{typed}".\n')
    return corrected_cpm, actual_cpm, mistakes, correction_text


# if self.word_count > 4:
#     self.ccpm_label.config(text=f'Corrected CPM: {self.rt_cpm}')
#     self.wpm_label.config(text=f'WPM: {self.wpm}')