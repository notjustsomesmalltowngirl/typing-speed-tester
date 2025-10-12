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
            if expected == typed: # if they got the word exactly right
                corrected_cpm += len(typed)
            else:
                for expected_char, typed_char in zip_longest(expected, typed):
                    # check for rightness inside the wrongness
                    if expected_char == typed_char:
                        print('e:', expected_char)
                        print('t:', typed_char)
                        corrected_cpm += 1
                else:
                    mistakes += 1
                correction_text.append(f'Instead of "{expected}", you typed "{typed}".\n')
    return corrected_cpm, actual_cpm, mistakes, correction_text

# for testing or adding functionality, you're welcome.
if __name__ == "__main__":
    print(calculate_typing_metrics(["apple", "chair", "river", "table", "cloud", "grass",],
                         ["apple", "chir", "raver", "table", "clad", "grossses",]))