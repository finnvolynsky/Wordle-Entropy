import math
import os
import csv
import json
from collections import defaultdict


# -------------------------------------
# Load word lists
# -------------------------------------

CACHE_FILE = "opening_guess_cache.json"


def load_words(path):
    with open(path, "r") as f:
        return [line.strip() for line in f]

ANSWERS = load_words("/Users/finn/Downloads/wordle-answers-alphabetical.txt")
GUESSES = load_words("/Users/finn/Downloads/valid-wordle-words.txt")

# -------------------------------------
# Wordle pattern logic
# -------------------------------------

def wordle_pattern(answer, guess):
    """
    Returns base-3 encoded Wordle feedback.
    0 = gray, 1 = yellow, 2 = green
    """
    result = [0] * 5
    used = [False] * 5

    # Green pass
    for i in range(5):
        if guess[i] == answer[i]:
            result[i] = 2
            used[i] = True

    # Yellow pass
    for i in range(5):
        if result[i] == 0:
            for j in range(5):
                if not used[j] and guess[i] == answer[j]:
                    result[i] = 1
                    used[j] = True
                    break

    code = 0
    for r in result:
        code = code * 3 + r

    return code


def parse_feedback(feedback):
    """
    Converts emoji/string feedback to base-3 code.
    Example: ⬛🟨🟩⬛⬛
    """
    mapping = {"⬛": 0, "🟨": 1, "🟩": 2}
    code = 0
    for c in feedback:
        code = code * 3 + mapping[c]
    return code


# -------------------------------------
# Constraint filtering
# -------------------------------------

def filter_answers(possible_answers, guess, feedback_code):
    return [
        w for w in possible_answers
        if wordle_pattern(w, guess) == feedback_code
    ]


# -------------------------------------
# Entropy scoring (guesses vs answers)
# -------------------------------------

def score_guess(guess, possible_answers):
    buckets = defaultdict(int)

    for answer in possible_answers:
        p = wordle_pattern(answer, guess)
        buckets[p] += 1

    total = len(possible_answers)
    entropy = 0.0

    for count in buckets.values():
        prob = count / total
        entropy -= prob * math.log2(prob)

    return entropy


def rank_guesses(guesses, possible_answers, top_n=10, progress_step=100):
    scores = []
    total = len(guesses)

    #print(f"\nScoring guesses (0/{total})")

    for i, g in enumerate(guesses, start=1):
        s = score_guess(g, possible_answers)
        scores.append((s, g))

        if i % progress_step == 0 or i == total:
            #print(f"Scoring guesses ({i}/{total})")
            pass

    scores.sort(reverse=True)
    return scores[:top_n]

def compute_opening_guess():
    print("Computing optimal opening guess (this may take a while)...")
    best_score = -1
    best_word = None

    total = len(GUESSES)

    for i, g in enumerate(GUESSES, start=1):
        s = score_guess(g, ANSWERS)

        if s > best_score:
            best_score = s
            best_word = g

        if i % 100 == 0 or i == total:
            print(f"Opening guess progress: {i}/{total}")

    return best_word, best_score


def get_opening_guess():
    if os.path.exists(CACHE_FILE):
        with open(CACHE_FILE, "r") as f:
            data = json.load(f)
            print(f"Loaded cached opening guess: {data['word']}")
            return data["word"], data["score"]

    word, score = compute_opening_guess()

    with open(CACHE_FILE, "w") as f:
        json.dump({"word": word, "score": score}, f)

    print(f"Cached opening guess: {word}")
    return word, score

def play_single_game_entropy(answer, opening_guess, max_guesses=6):
    possible_answers = ANSWERS[:]
    entropy_per_guess = []
    turn = 1

    while True:
        if len(possible_answers) == 1:
            guess = possible_answers[0]
            entropy = 0.0
        elif turn == 1:
            guess = opening_guess
            entropy = score_guess(guess, possible_answers)
        else:
            ranked = rank_guesses(GUESSES, possible_answers, top_n=1)
            entropy, guess = ranked[0]

        if turn <= max_guesses:
            entropy_per_guess.append(entropy)

        if guess == answer or turn >= max_guesses:
            break

        feedback_code = wordle_pattern(answer, guess)
        possible_answers = filter_answers(possible_answers, guess, feedback_code)

        turn += 1

    total_guesses = turn
    # Pad entropy list to 6 columns
    while len(entropy_per_guess) < max_guesses:
        entropy_per_guess.append("")

    return [answer, total_guesses] + entropy_per_guess


def self_play_to_csv(csv_path, max_guesses=6):
    opening_guess, opening_entropy = get_opening_guess()

    with open(csv_path, "w", newline="") as f:
        writer = csv.writer(f)
        # Header
        header = ["answer", "total_guesses"] + [f"guess_{i+1}_entropy" for i in range(max_guesses)]
        writer.writerow(header)

        total = len(ANSWERS)
        for i, answer in enumerate(ANSWERS, start=1):
            print(f"Playing game {i}/{total}: answer = {answer}")
            row = play_single_game_entropy(answer, opening_guess, max_guesses)
            writer.writerow(row)




self_play_to_csv("solverdata.csv")