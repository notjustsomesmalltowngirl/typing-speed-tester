import csv

def get_high_score(filepath='scores.csv'):
    """Returns the highest CPM stored in the CSV file."""
    try:
        with open(filepath, 'r', newline='') as file:
            reader = csv.DictReader(file)
            all_cpm = [int(row["CPM"]) for row in reader if row["CPM"].isdigit()]
        return max(all_cpm) if all_cpm else 0
    except FileNotFoundError:
        return 0



def save_score(wpm, cpm, filepath='scores.csv'):
    """Appends a new typing score to the CSV file."""
    fieldnames = ['WPM', 'CPM']
    with open(filepath, 'a', newline='') as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writerow({'WPM': wpm, 'CPM': cpm})
