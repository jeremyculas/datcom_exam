"""Download 50MB+ corpus for RAG task."""

import os
import requests
from concurrent.futures import ThreadPoolExecutor

# List of large public domain books (approx sizes)
BOOKS = [
    # PREVIOUS BATCH
    ("https://www.gutenberg.org/files/1661/1661-0.txt", "sherlock_holmes.txt"),
    ("https://www.gutenberg.org/files/84/84-0.txt", "frankenstein.txt"),
    ("https://www.gutenberg.org/cache/epub/345/pg345.txt", "dracula.txt"),
    ("https://www.gutenberg.org/files/2701/2701-0.txt", "moby_dick.txt"),
    ("https://www.gutenberg.org/files/1342/1342-0.txt", "pride_and_prejudice.txt"),
    ("https://www.gutenberg.org/files/2600/2600-0.txt", "war_and_peace.txt"),
    ("https://www.gutenberg.org/files/135/135-0.txt", "les_miserables.txt"),
    ("https://www.gutenberg.org/files/1184/1184-0.txt", "monte_cristo.txt"),
    ("https://www.gutenberg.org/files/4300/4300-0.txt", "ulysses.txt"),
    ("https://www.gutenberg.org/files/28054/28054-0.txt", "brothers_karamazov.txt"),
    ("https://www.gutenberg.org/files/2554/2554-0.txt", "crime_and_punishment.txt"),
    ("https://www.gutenberg.org/files/1400/1400-0.txt", "great_expectations.txt"),
    ("https://www.gutenberg.org/files/1399/1399-0.txt", "anna_karenina.txt"),
    ("https://www.gutenberg.org/cache/epub/996/pg996.txt", "don_quixote.txt"),
    ("https://www.gutenberg.org/files/98/98-0.txt", "tale_of_two_cities.txt"),
    ("https://www.gutenberg.org/files/1260/1260-0.txt", "jane_eyre.txt"),
    ("https://www.gutenberg.org/files/768/768-0.txt", "wuthering_heights.txt"),
    ("https://www.gutenberg.org/cache/epub/1727/pg1727.txt", "odyssey.txt"),
    ("https://www.gutenberg.org/cache/epub/6130/pg6130.txt", "iliad.txt"),
    ("https://www.gutenberg.org/cache/epub/1513/pg1513.txt", "romeo_and_juliet.txt"),
    ("https://www.gutenberg.org/cache/epub/1524/pg1524.txt", "hamlet.txt"),
    ("https://www.gutenberg.org/cache/epub/1533/pg1533.txt", "macbeth.txt"),
    ("https://www.gutenberg.org/cache/epub/1514/pg1514.txt", "midsummer_nights_dream.txt"),
    ("https://www.gutenberg.org/cache/epub/1531/pg1531.txt", "othello.txt"),
    ("https://www.gutenberg.org/cache/epub/1532/pg1532.txt", "king_lear.txt"),
    ("https://www.gutenberg.org/files/35/35-0.txt", "time_machine.txt"),
    ("https://www.gutenberg.org/files/36/36-0.txt", "war_of_the_worlds.txt"),
    ("https://www.gutenberg.org/files/120/120-0.txt", "treasure_island.txt"),
    ("https://www.gutenberg.org/files/236/236-0.txt", "jungle_book.txt"),
    ("https://www.gutenberg.org/files/16/16-0.txt", "peter_pan.txt"),
    ("https://www.gutenberg.org/files/11/11-0.txt", "alice_in_wonderland.txt"),
    ("https://www.gutenberg.org/files/55/55-0.txt", "wizard_of_oz.txt"),
    
    # NEW BATCH
    # Middlemarch
    ("https://www.gutenberg.org/files/145/145-0.txt", "middlemarch.txt"),
    # Bleak House
    ("https://www.gutenberg.org/files/1023/1023-0.txt", "bleak_house.txt"),
    # David Copperfield
    ("https://www.gutenberg.org/files/766/766-0.txt", "david_copperfield.txt"),
    # Oliver Twist
    ("https://www.gutenberg.org/files/730/730-0.txt", "oliver_twist.txt"),
    # The Three Musketeers
    ("https://www.gutenberg.org/files/1259/1259-0.txt", "three_musketeers.txt"),
    # Twenty Years After
    ("https://www.gutenberg.org/files/1257/1257-0.txt", "twenty_years_after.txt"),
    # Vanity Fair
    ("https://www.gutenberg.org/files/599/599-0.txt", "vanity_fair.txt"),
    # Emma
    ("https://www.gutenberg.org/files/158/158-0.txt", "emma.txt"),
    # Sense and Sensibility
    ("https://www.gutenberg.org/files/161/161-0.txt", "sense_and_sensibility.txt"),
    # Huckleberry Finn
    ("https://www.gutenberg.org/files/76/76-0.txt", "huckleberry_finn.txt"),
    # Tom Sawyer
    ("https://www.gutenberg.org/files/74/74-0.txt", "tom_sawyer.txt"),
    # The Prince and the Pauper
    ("https://www.gutenberg.org/files/1837/1837-0.txt", "prince_and_pauper.txt"),
    # A Connecticut Yankee in King Arthur's Court
    ("https://www.gutenberg.org/files/86/86-0.txt", "connecticut_yankee.txt"),
    # Little Women
    ("https://www.gutenberg.org/files/514/514-0.txt", "little_women.txt"),
    # The Scarlet Letter
    ("https://www.gutenberg.org/files/25344/25344-0.txt", "scarlet_letter.txt"),
    # Heart of Darkness
    ("https://www.gutenberg.org/files/219/219-0.txt", "heart_of_darkness.txt"),
    # Lord Jim
    ("https://www.gutenberg.org/files/5658/5658-0.txt", "lord_jim.txt"),
    # The Secret Agent
    ("https://www.gutenberg.org/files/974/974-0.txt", "secret_agent.txt"),
    # Nostromo
    ("https://www.gutenberg.org/files/20203/20203-0.txt", "nostromo.txt"),
    # Portrait of a Lady
    ("https://www.gutenberg.org/files/208/208-0.txt", "portrait_of_a_lady.txt"),
    # The Ambassadors
    ("https://www.gutenberg.org/files/432/432-0.txt", "ambassadors.txt")
]

DATA_DIR = "data/pdfs"

def download_book(url, filename):
    path = os.path.join(DATA_DIR, filename)
    if os.path.exists(path):
        print(f"Skipping {filename} (already exists)")
        return
        
    try:
        print(f"Downloading {filename}...")
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        with open(path, 'w', encoding='utf-8') as f:
            f.write(response.text)
    except Exception as e:
        print(f"Error downloading {filename}: {e}")

def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    
    print(f"Downloading corpus to {DATA_DIR}...")
    
    # Download in parallel
    with ThreadPoolExecutor(max_workers=10) as executor:
        for url, filename in BOOKS:
            executor.submit(download_book, url, filename)
    
    # Check total size
    total_size = 0
    for f in os.listdir(DATA_DIR):
        fp = os.path.join(DATA_DIR, f)
        if os.path.isfile(fp):
            total_size += os.path.getsize(fp)
    
    size_mb = total_size / (1024 * 1024)
    print(f"\nTotal Corpus Size: {size_mb:.2f} MB")
    
    if size_mb < 50:
        print("Warning: Less than 50MB. You may need more books.")
    else:
        print("Success: >50MB target reached!")

if __name__ == "__main__":
    main()
